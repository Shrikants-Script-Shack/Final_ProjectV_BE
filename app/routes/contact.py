import logging
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request
from app.models import ContactRequest, ContactResponse
from app.database import get_collection
from app.limiter import limiter

router = APIRouter()


@router.post("/contact", response_model=ContactResponse)
@limiter.limit("3/minute")
async def submit_contact(request: Request, data: ContactRequest):
    """Receive a business contact form submission and save to MongoDB."""
    collection = get_collection("business_contact_enquiries")

    document = {
        "name": data.name,
        "email": data.email,
        "phone": data.phone,
        "message": data.message,
        "created_at": datetime.now(timezone.utc),
    }

    try:
        result = await collection.insert_one(document)
        if not result.inserted_id:
            raise HTTPException(status_code=500, detail="Failed to save enquiry")
    except HTTPException:
        raise
    except Exception as e:
        logging.getLogger("vtissue.contact").error(f"Contact submission failed: {e}")
        raise HTTPException(status_code=500, detail="Unable to submit your enquiry. Please try again later.")

    return ContactResponse(
        success=True,
        message="Thank you for contacting us! Our team will reach out to you soon.",
    )
