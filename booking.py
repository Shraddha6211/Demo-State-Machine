import json
from pathlib import Path
from pydantic import BaseModel


BOOKINGS_FILE = Path("bookings.json")


class BookingData(BaseModel):
    origin: str | None = None
    destination: str | None = None
    departure_date: str | None = None


def load_bookings() -> list:
    if not BOOKINGS_FILE.exists():
        return []

    with open(BOOKINGS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_booking(booking: BookingData) -> None:
    bookings = load_bookings()
    bookings.append(booking.model_dump())

    with open(BOOKINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(bookings, file, indent=2)