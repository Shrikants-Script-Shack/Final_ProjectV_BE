from fastapi import APIRouter, Depends, HTTPException, Request

from app.models import UpdateAddressRequest, OrderActionResponse
from app.database import get_collection
from app.auth import get_current_user
from app.audit import log_order_action

router = APIRouter()


@router.get("/user/orders")
async def list_orders(user=Depends(get_current_user)):
    """Return all orders for the authenticated user, sorted newest first."""
    orders_col = get_collection("customer_orders")
    tracking_col = get_collection("order_tracking")

    cursor = orders_col.find({"customer.email": user["email"]}).sort("created_at", -1)

    orders = []
    async for order in cursor:
        tracking = await tracking_col.find_one({"order_id": order["order_id"]})
        orders.append(
            {
                "order_id": order["order_id"],
                "items": order["items"],
                "total": order["total"],
                "status": order["status"],
                "customer": order["customer"],
                "created_at": (
                    order["created_at"].isoformat() if order.get("created_at") else None
                ),
                "milestones": tracking["milestones"] if tracking else None,
                "overall_status": (
                    tracking["overall_status"]
                    if tracking
                    else order.get("status", "placed")
                ),
            }
        )

    return {"orders": orders}


@router.patch("/user/orders/{order_id}/cancel", response_model=OrderActionResponse)
async def cancel_order(order_id: str, request: Request, user=Depends(get_current_user)):
    orders_col = get_collection("customer_orders")
    tracking_col = get_collection("order_tracking")

    order = await orders_col.find_one(
        {"order_id": order_id, "customer.email": user["email"]}
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    cancellable_statuses = {"placed", "confirmed"}
    if order["status"] not in cancellable_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Order cannot be cancelled (current status: {order['status']})",
        )

    await orders_col.update_one(
        {"order_id": order_id},
        {"$set": {"status": "cancelled"}},
    )
    await tracking_col.update_one(
        {"order_id": order_id},
        {"$set": {"overall_status": "cancelled"}},
    )

    client_ip = request.client.host if request.client else "unknown"
    log_order_action("CANCEL", order_id, user["email"], ip=client_ip)
    return OrderActionResponse(success=True, message="Order cancelled successfully")


@router.patch("/user/orders/{order_id}/address", response_model=OrderActionResponse)
async def update_address(
    order_id: str, data: UpdateAddressRequest, request: Request, user=Depends(get_current_user)
):
    orders_col = get_collection("customer_orders")

    order = await orders_col.find_one(
        {"order_id": order_id, "customer.email": user["email"]}
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    non_editable_statuses = {"shipped", "out_for_delivery", "delivered", "cancelled"}
    if order["status"] in non_editable_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Address cannot be changed (order is {order['status']})",
        )

    await orders_col.update_one(
        {"order_id": order_id},
        {"$set": {"customer.city": data.city, "customer.address": data.address}},
    )

    client_ip = request.client.host if request.client else "unknown"
    log_order_action("ADDRESS_UPDATE", order_id, user["email"], ip=client_ip)
    return OrderActionResponse(
        success=True, message="Delivery address updated successfully"
    )
