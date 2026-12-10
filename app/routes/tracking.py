import re
from fastapi import APIRouter, Request
from app.models import TrackOrderRequest, TrackOrderResponse, TrackingMilestone
from app.database import get_collection
from app.limiter import limiter

router = APIRouter()


def normalize_mobile(mobile: str) -> str:
    """Strip all non-digit characters except leading +."""
    if mobile.startswith("+"):
        return "+" + re.sub(r"\D", "", mobile[1:])
    return re.sub(r"\D", "", mobile)


@router.post("/track-order", response_model=TrackOrderResponse)
@limiter.limit("10/minute")
async def track_order(request: Request, data: TrackOrderRequest):
    """Look up an order by Order ID and Mobile Number."""
    collection = get_collection("order_tracking")

    # Normalize the mobile number for comparison
    normalized_input = normalize_mobile(data.mobile)

    # First try exact match
    order = await collection.find_one({
        "order_id": data.order_id,
        "mobile": data.mobile,
    })

    # If no exact match, try normalized comparison
    if not order:
        async for doc in collection.find({"order_id": data.order_id}):
            if normalize_mobile(doc["mobile"]) == normalized_input:
                order = doc
                break

    if not order:
        return TrackOrderResponse(
            found=False,
            message="Order Not Found. Please check your Order ID and Mobile Number.",
        )

    milestones = [
        TrackingMilestone(
            label=m["label"],
            status=m["status"],
            date=m.get("date"),
            description=m.get("description"),
        )
        for m in order["milestones"]
    ]

    return TrackOrderResponse(
        found=True,
        order_id=order["order_id"],
        overall_status=order["overall_status"],
        milestones=milestones,
    )
