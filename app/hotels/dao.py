from sqlalchemy import select, func
from app.bookings.models import Bookings
from app.dao.base import BaseDAO
from app.hotels.models import Hotels
from app.database import async_session_maker
from app.hotels.rooms.models import Rooms


HotelsTable = Hotels.__table__
RoomsTable = Rooms.__table__
BookingsTable = Bookings.__table__


class HotelDAO(BaseDAO):
    model = Hotels

    @classmethod
    async def get_hotel_by_location(cls, location, date_from, date_to):
        async with async_session_maker() as session:
            """WITH hotels_with_rooms AS (
                SELECT hotels.*,
                       (
                           SELECT (rooms_quantity - COUNT(*))
                           FROM bookings
                           JOIN rooms ON bookings.room_id = rooms.id
                           WHERE rooms.hotel_id = hotels.id
                             AND bookings.date_from < :date_to
                             AND bookings.date_to > :date_from
                       ) AS rooms_left
                FROM hotels
                WHERE location ILIKE :location
            )
            SELECT *
            FROM hotels_with_rooms
            WHERE rooms_left > 0;
            """
            # подзапрос
            rooms_left_subquery = (
                select(
                    (HotelsTable.c.rooms_quantity - func.count("*")).label("rooms_left")
                )
                .select_from(
                    BookingsTable.join(
                        RoomsTable, BookingsTable.c.room_id == RoomsTable.c.id
                    )
                )
                .where(
                    RoomsTable.c.hotel_id == HotelsTable.c.id,
                    BookingsTable.c.date_from < date_to,
                    BookingsTable.c.date_to > date_from,
                )
                .correlate(HotelsTable)
                .scalar_subquery()
            )
            # CTE с подзапросом
            hotels_with_rooms_cte = (
                select(HotelsTable, rooms_left_subquery.label("rooms_left"))
                .where(HotelsTable.c.location.ilike(f"%{location}%"))
                .cte("hotels_with_rooms")
            )

            # Основной запрос: фильтруем по rooms_left > 0
            query = select(hotels_with_rooms_cte).where(
                hotels_with_rooms_cte.c.rooms_left > 0
            )

        result = await session.execute(query)
        rows = result.mappings().all()
        return rows
