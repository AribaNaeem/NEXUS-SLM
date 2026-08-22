from typing import List, Literal, Optional
from pydantic import BaseModel, Field

class OrderItem(BaseModel):
    sku: str = Field(..., description="Unique stock keeping unit identifier.")
    quantity: int = Field(..., ge=1, description="Requested quantity.")
    unit_price: float = Field(..., ge=0.0, description="Agreed unit price in INR.")

class NegotiationResponse(BaseModel):
    decision: Literal["ACCEPT", "COUNTER", "REJECT"] = Field(
        ..., description="Merchant decision on the negotiation request."
    )
    items: List[OrderItem] = Field(default_factory=list, description="Negotiated order line items.")
    total_amount: float = Field(..., ge=0.0, description="Total order amount in INR.")
    reasoning: str = Field(..., max_length=200, description="Justification for the decision.")
    rejection_code: Optional[Literal["BELOW_MARGIN_FLOOR", "INSUFFICIENT_STOCK", "INVALID_SKU", "NONE"]] = Field(
        default="NONE", description="Compliance or inventory error code."
    )
