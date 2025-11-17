from datetime import date
from typing import Any, Dict, List
from fastapi import APIRouter
from app.hotels.rooms.schemas import RoomResponse
from app.hotels.rooms.service import RooomService

router = APIRouter(prefix="/hotels", tags=["Комнаты"])


@router.get("/{hotel_id}/rooms")
async def get_free_rooms(hotel_id: int, date_from: date, date_to: date) -> List[RoomResponse]:
    result = await RooomService.get_available_rooms(hotel_id, date_from, date_to)
    return result

