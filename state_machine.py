from booking import BookingData
from planner import plan_next_action


def start_booking() -> BookingData:
    return BookingData()


def normalize_booking_value(message: str) -> str:
    text = message.strip()

    lower_text = text.lower()

    if lower_text.startswith("from "):
        return text[5:].strip()

    if lower_text.startswith("to "):
        return text[3:].strip()

    return text


def fill_next_field(booking: BookingData, message: str) -> BookingData:
    value = normalize_booking_value(message)

    if booking.origin is None:
        booking.origin = value
        return booking

    if booking.destination is None:
        booking.destination = value
        return booking

    if booking.departure_date is None:
        booking.departure_date = value
        return booking

    return booking


def next_missing_field(booking: BookingData) -> str:
    if booking.origin is None:
        return "origin"

    if booking.destination is None:
        return "destination"

    if booking.departure_date is None:
        return "departure_date"

    return "complete"