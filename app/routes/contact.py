from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from app.models import ContactRequest, ContactResponse
from app.database import get_collection

router = APIRouter()


@router.post("/contact", response_model=ContactResponse)
async def submit_contact(data: ContactRequest):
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
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return ContactResponse(
        success=True,
        message="Thank you for contacting us! Our team will reach out to you soon.",
    )
