from datetime import date
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Boolean
from app.bookings.dao import BookingDAO
from app.bookings.schemas import SGetBookingsResponse
from app.exception import (
    AccessIsdDenied,
    BookingNotFound,
    RemoveFailed,
    RoomCannotBeBooked,
)
from app.hotels.rooms.dao import RoomDAO
from app.users.dependencies import get_current_user
from app.users.models import Users

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.post("")
async def add_booking(
    room_id: int,
    date_from: date,
    date_to: date,
    user: Users = Depends(get_current_user),
):
    booking = await BookingDAO.add(user.id, room_id, date_from, date_to)
    if not booking:
        raise RoomCannotBeBooked


@router.get("")
async def get_bookings(
    user: Users = Depends(get_current_user),
) -> List[SGetBookingsResponse]:
    bookings = await BookingDAO.find_all(user_id=user.id)

    result = []
    for b in bookings:
        room = await RoomDAO.find_by_id(b.room_id)
        total_days = (b.date_to - b.date_from).days
        result.append(
            {
                "room_id": b.room_id,
                "user_id": b.user_id,
                "date_from": b.date_from,
                "date_to": b.date_to,
                "price": room.price,
                "total_cost": room.price * total_days,
                "total_days": total_days,
                "image_id": room.image_id,
                "name": room.name,
                "description": room.description,
                "services": room.services,
            }
        )
    return result


@router.delete("/{boooking_id}")
async def remove_booking(booking_id: int, user: Users = Depends(get_current_user)) -> bool:
    booking = await BookingDAO.find_by_id(booking_id)
    if not booking:
        raise BookingNotFound

    if booking.user_id != user.id:
        raise AccessIsdDenied

    deleted = await BookingDAO.delete(booking_id)
    if not deleted:
        raise RemoveFailed

    return await BookingDAO.delete(booking_id)
