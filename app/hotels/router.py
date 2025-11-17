from typing import Annotated
from datetime import date
from fastapi import Depends, Query, APIRouter
from fastapi_cache.decorator import cache
import asyncio

from app.hotels.schemas import HotelResponse, SHotels
from app.hotels.dao import HotelDAO

router = APIRouter(prefix="/hotels", tags={"Отели"})


class HotelsSearchArgs:
    def __init__(
        self,
        location: str,
        date_from: date,
        date_to: date,
        stars: Annotated[int | None, Query(ge=1, le=1)] = None,
        has_spa: bool | None = None,
    ):
        self.location = location
        self.date_from = (date_from,)
        self.date_to = (date_to,)
        self.stars = (stars,)
        self.has_spa = has_spa


@router.get("/{hotel_id}")
def get_hotels(search_args: HotelsSearchArgs = Depends()):
    return search_args


@router.get("/{location}")
@cache(expire=20)
async def get_hotels_by_location(
    location: str, date_from: date, date_to: date
) -> list[SHotels]:
    await asyncio.sleep(3)
    hotels = await HotelDAO.get_hotel_by_location(location, date_from, date_to)
    return hotels

@router.get("/id/{hotel_id}")
async def get_hotel_by_id(hotel_id: int) -> HotelResponse:
    return await HotelDAO.find_by_id(hotel_id)
