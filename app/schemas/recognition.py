from decimal import Decimal

from pydantic import BaseModel, Field


class RecognizedItem(BaseModel):
    """Recognized product in a customer order."""

    product_id: int = Field(
        description="ID of the product from the provided catalog",
    )

    quantity: Decimal = Field(
        description="Requested product quantity",
    )

    unit_id: int = Field(
        description="ID of the measurement unit from the provided catalog",
    )


class UnrecognizedItem(BaseModel):
    """Product that could not be matched with the catalog."""

    original_text: str = Field(
        description="Original product description from customer messages",
    )

    reason: str = Field(
        description="Reason why the product could not be recognized",
    )


class OrderRecognitionResult(BaseModel):
    """AI recognition result for a customer order."""

    items: list[RecognizedItem] = Field(
        default_factory=list,
        description="Successfully recognized order items",
    )

    unrecognized_items: list[UnrecognizedItem] = Field(
        default_factory=list,
        description="Products that could not be matched with the catalog",
    )
