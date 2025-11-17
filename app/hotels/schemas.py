from pydantic import BaseModel
from typing import List


class SHotels(BaseModel):
    id: int
    name: str
    location: str
    services: List[str]
    rooms_quantity: int
    image_id: int


class HotelResponse(BaseModel):
    id: int
    name: str
    location: str
    image_id: int
    rooms_quantity: int
    services: List[str]

    class Config:
        from_attributes = True
