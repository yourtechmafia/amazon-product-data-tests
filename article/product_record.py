from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

ASIN = r"^[A-Z0-9]{10}$"


class ProductRecord(BaseModel):
    source: Literal["scrapingbee"]
    marketplace: str
    asin: str = Field(pattern=ASIN)
    parent_asin: str | None = Field(pattern=ASIN)
    captured_at: datetime
    request_context: dict[str, str]
    title: str = Field(min_length=1)
    brand: str | None
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    price: float | None = Field(gt=0)
    list_price: float | None = Field(gt=0)
    shipping: float | None = Field(ge=0)
    availability_raw: str | None
    availability_normalized: Literal["in_stock", "low_stock", "out_of_stock", "unavailable", "unknown"]
    rating: float | None = Field(ge=1, le=5)
    review_count: int | None = Field(ge=0)
    buy_box_seller: str | None
    variation_count: int = Field(ge=0)
    flags: list[str]
