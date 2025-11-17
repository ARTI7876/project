from datetime import date

from app.hotels.rooms.dao import RoomDAO


class RooomService:

    @staticmethod
    def calculate_total_cost(
        price_per_night: int, date_from: date, date_to: date
    ) -> int:
        quantity_nights = (date_to - date_from).days
        if quantity_nights <= 0:
            return 0
        result = price_per_night * quantity_nights
        return result

    @classmethod
    async def get_available_rooms(cls, hotel_id: int, date_from: date, date_to: date):
        rooms = await RoomDAO.find_rooms_by_hotel_id(hotel_id)
        booked_counts = await RoomDAO.get_count_booked_rooms(hotel_id, date_from, date_to)

        result = []
        for room in rooms:
            booked_count = booked_counts.get(room.id, 0)
            available_quantity = room.quantity - booked_count

            if available_quantity <= 0:
                continue

            total_cost = cls.calculate_total_cost(room.price, date_from, date_to)

            result.append({
                'id': room.id,
                'hotel_id': room.hotel_id,
                'name': room.name,
                'description': room.description,
                'services': room.services,
                'price': room.price,
                'quantity': room.quantity,
                'image_id': room.image_id,
                'total_cost': total_cost,
                'rooms_left': available_quantity
            })

            return result