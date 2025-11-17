from datetime import date
from sqlalchemy import func, select
from app.dao.base import BaseDAO
from app.hotels.dao import BookingsTable
from app.hotels.rooms.models import Rooms
from app.database import async_session_maker
from app.bookings.models import Bookings

BookingsTable = Bookings.__table__


class RoomDAO(BaseDAO):
    model = Rooms

    @classmethod
    async def find_rooms_by_hotel_id(cls, hotel_id: int):
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.hotel_id == hotel_id)
            result = await session.execute(query)
            return result.scalars().all()

    # получаем ид комнат
    @classmethod
    async def get_current_room_id(cls, hotel_id: int) -> tuple[int]:
        rooms = await cls.find_rooms_by_hotel_id(hotel_id)
        return tuple(room.id for room in rooms)

    @classmethod
    async def get_count_booked_rooms(cls, hotel_id: int, date_from: date, date_to: date):
        room_ids: tuple[int] = await RoomDAO.get_current_room_id(hotel_id)

        async with async_session_maker() as session:
            query = (
                select(BookingsTable.c.room_id, func.count().label("bookings_count"))
                .where(
                    BookingsTable.c.room_id.in_(room_ids),
                    BookingsTable.c.date_from < date_to,
                    BookingsTable.c.date_to > date_from,
                )
                .group_by(BookingsTable.c.room_id)
            )
            result = await session.execute(query)
            return dict(result.all())
