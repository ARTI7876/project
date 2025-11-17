from pydantic import BaseModel
from typing import List

class RoomResponse(BaseModel):
    id: int
    hotel_id: int
    name: str
    description: str
    services: List[str]
    price: int
    quantity: int
    image_id: int
    total_cost: int
    rooms_left: int