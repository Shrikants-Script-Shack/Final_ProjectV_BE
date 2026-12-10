import re
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator


class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    message: str

    @field_validator("name")
    @classmethod
    def name_must_be_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Name must be at least 2 characters")
        if len(v) > 100:
            raise ValueError("Name must be at most 100 characters")
        return v

    @field_validator("phone")
    @classmethod
    def phone_must_be_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v.strip() == "":
            return None
        v = v.strip()
        # Allow international formats: +966 50 123 4567, +1-234-567-8900, etc.
        pattern = r"^\+?[\d\s\-\(\)]{7,20}$"
        if not re.match(pattern, v):
            raise ValueError("Please enter a valid phone number")
        return v

    @field_validator("message")
    @classmethod
    def message_must_be_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("Message must be at least 10 characters")
        if len(v) > 2000:
            raise ValueError("Message must be at most 2000 characters")
        return v


class ContactResponse(BaseModel):
    success: bool
    message: str


# ── Order Tracking ──

class TrackOrderRequest(BaseModel):
    order_id: str
    mobile: str

    @field_validator("order_id")
    @classmethod
    def order_id_must_be_valid(cls, v: str) -> str:
        v = v.strip().upper()
        if not v:
            raise ValueError("Order ID is required")
        return v

    @field_validator("mobile")
    @classmethod
    def mobile_must_be_valid(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Mobile number is required")
        pattern = r"^\+?[\d\s\-\(\)]{7,20}$"
        if not re.match(pattern, v):
            raise ValueError("Please enter a valid mobile number")
        return v


class TrackingMilestone(BaseModel):
    label: str
    status: str  # "completed" | "active" | "pending"
    date: Optional[str] = None
    description: Optional[str] = None


class TrackOrderResponse(BaseModel):
    found: bool
    order_id: Optional[str] = None
    overall_status: Optional[str] = None
    milestones: Optional[list[TrackingMilestone]] = None
    message: Optional[str] = None


# ── Orders / Checkout ──

class OrderItemRequest(BaseModel):
    product_id: str
    name: str
    quantity: int
    price_per_carton: float

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Quantity must be at least 1")
        return v


class CustomerInfo(BaseModel):
    name: str
    mobile: str
    email: EmailStr
    company: Optional[str] = None
    city: str
    address: str
    notes: Optional[str] = None

    @field_validator("name")
    @classmethod
    def customer_name_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Name must be at least 2 characters")
        return v

    @field_validator("mobile")
    @classmethod
    def customer_mobile_valid(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Mobile number is required")
        pattern = r"^\+?[\d\s\-\(\)]{7,20}$"
        if not re.match(pattern, v):
            raise ValueError("Please enter a valid mobile number")
        return v

    @field_validator("city")
    @classmethod
    def city_valid(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("City is required")
        return v

    @field_validator("address")
    @classmethod
    def address_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 5:
            raise ValueError("Please enter a valid delivery address")
        return v


class OrderRequest(BaseModel):
    items: list[OrderItemRequest]
    customer: CustomerInfo

    @field_validator("items")
    @classmethod
    def items_not_empty(cls, v: list) -> list:
        if len(v) == 0:
            raise ValueError("Order must contain at least one item")
        return v


class OrderResponse(BaseModel):
    success: bool
    order_id: str
    message: str
    username: Optional[str] = None
    generated_password: Optional[str] = None
    is_new_account: bool = False


# ── Authentication ──


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserInfo(BaseModel):
    email: str
    name: str
    mobile: str
    company: Optional[str] = None
    created_at: Optional[str] = None


class LoginResponse(BaseModel):
    success: bool
    token: str
    user: UserInfo


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def new_password_valid(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UpdateAddressRequest(BaseModel):
    city: str
    address: str

    @field_validator("address")
    @classmethod
    def address_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 5:
            raise ValueError("Please enter a valid delivery address")
        return v


class OrderActionResponse(BaseModel):
    success: bool
    message: str
