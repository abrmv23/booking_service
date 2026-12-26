from collections.abc import Iterable

from pydantic import BaseModel, field_validator

ID_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")

class BookingError(Exception):

    def __init__(self, status_code: int, info: str) -> None:
        super().__init__(info)
        self.status_code = status_code
        self.info = info

        
class Booking(BaseModel):

    id: str
    room: str
    start: int
    end: int

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: str) -> str:
        if not value or any(char not in ID_CHARS for char in value):
            raise ValueError("invalid_id")
        return value

    
class BookingService:

    def __init__(self, rooms: Iterable[str]) -> None:
        self.rooms: set[str] = set(rooms)
        self.bookings: dict[str, Booking] = {}
        self.active: set[str] = set()

    @property
    def active_ids(self) -> list[str]:
        return sorted(self.active)

    def create_booking(self, booking_id: str, room: str, start: int, end: int) -> Booking:
        if booking_id in self.bookings:
            raise BookingError(409, "duplicate_id")
        if room not in self.rooms:
            raise BookingError(404, "unknown_room")
        if not (0 <= start < end <= 24):
            raise BookingError(422, "invalid_interval")
        for other_id in self.active:
            other = self.bookings[other_id]
            if other.room == room and other.start < end and start < other.end:
                raise BookingError(409, "overlap")
        booking = Booking(id=booking_id, room=room, start=start, end=end)
        self.bookings[booking_id] = booking
        self.active.add(booking_id)
        return booking

    def cancel_booking(self, booking_id: str) -> None:
        if booking_id not in self.active:
            raise BookingError(404, "not_active")
        self.active.remove(booking_id)
