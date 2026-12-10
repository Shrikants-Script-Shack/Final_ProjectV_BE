import logging
import secrets
import string
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from pymongo.errors import DuplicateKeyError

from app.models import OrderRequest, OrderResponse
from app.database import get_collection
from app.auth import hash_password
from app.limiter import limiter
from app.audit import log_order_action

router = APIRouter()

# Valid product prices (server-side source of truth)
PRODUCT_PRICES = {
    "v300": 150,
    "v600": 220,
    "v2000": 350,
}


async def get_next_order_id() -> str:
    """Auto-increment order ID using a MongoDB counter."""
    counters = get_collection("counters")
    result = await counters.find_one_and_update(
        {"_id": "order_id"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True,
    )
    return f"VS-{result['seq']:05d}"


@router.post("/orders", response_model=OrderResponse)
@limiter.limit("10/minute")
async def create_order(request: Request, data: OrderRequest):
    """Place a new COD order."""
    orders_col = get_collection("customer_orders")
    tracking_col = get_collection("order_tracking")

    # Calculate total server-side using trusted prices
    total = 0
    for item in data.items:
        trusted_price = PRODUCT_PRICES.get(item.product_id)
        if trusted_price is None:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown product: {item.product_id}",
            )
        total += trusted_price * item.quantity

    order_id = await get_next_order_id()
    now = datetime.now(timezone.utc)
    now_str = now.strftime("%b %d, %Y")

    # Build order document
    order_doc = {
        "order_id": order_id,
        "items": [
            {
                "product_id": item.product_id,
                "name": item.name,
                "quantity": item.quantity,
                "price_per_carton": PRODUCT_PRICES[item.product_id],
            }
            for item in data.items
        ],
        "customer": {
            "name": data.customer.name,
            "mobile": data.customer.mobile,
            "email": data.customer.email,
            "company": data.customer.company,
            "city": data.customer.city,
            "address": data.customer.address,
            "notes": data.customer.notes,
        },
        "total": total,
        "payment_method": "cod",
        "status": "placed",
        "created_at": now,
    }

    # Build tracking milestones
    tracking_doc = {
        "order_id": order_id,
        "mobile": data.customer.mobile,
        "overall_status": "placed",
        "milestones": [
            {
                "label": "Order Placed",
                "status": "completed",
                "date": now_str,
                "description": "Your order has been received",
            },
            {"label": "Order Confirmed", "status": "active", "date": now_str},
            {"label": "Processing", "status": "pending"},
            {"label": "Packed", "status": "pending"},
            {"label": "Shipped", "status": "pending"},
            {"label": "Out for Delivery", "status": "pending"},
            {"label": "Delivered", "status": "pending"},
        ],
    }

    try:
        await orders_col.insert_one(order_doc)
        await tracking_col.insert_one(tracking_doc)
    except Exception as e:
        logging.getLogger("vtissue.orders").error(f"Order creation failed: {e}")
        raise HTTPException(status_code=500, detail="Unable to process your order. Please try again later.")

    log_order_action("CREATE", order_id, data.customer.email,
                     ip=request.client.host if request.client else "unknown")

    # Auto-create user account
    users_col = get_collection("users")
    existing_user = await users_col.find_one({"email": data.customer.email})

    generated_password = None
    is_new_account = False

    if not existing_user:
        alphabet = string.ascii_letters + string.digits
        generated_password = "".join(secrets.choice(alphabet) for _ in range(8))
        user_doc = {
            "email": data.customer.email,
            "name": data.customer.name,
            "mobile": data.customer.mobile,
            "company": data.customer.company,
            "password_hash": hash_password(generated_password),
            "created_at": now,
        }
        try:
            await users_col.insert_one(user_doc)
            is_new_account = True
        except DuplicateKeyError:
            # Race condition: another request created the user first
            generated_password = None

    return OrderResponse(
        success=True,
        order_id=order_id,
        message="Order placed successfully! Payment will be collected on delivery.",
        username=data.customer.email,
        generated_password=generated_password,
        is_new_account=is_new_account,
    )
