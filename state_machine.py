from booking import BookingData
from planner import plan_next_action


def start_booking() -> BookingData:
    return BookingData()


def fill_next_field(booking: BookingData, message: str) -> BookingData:
    if booking.origin is None:
        booking.origin = message
        return booking

    if booking.destination is None:
        booking.destination = message
        return booking

    if booking.departure_date is None:
        booking.departure_date = message
        return booking

    return booking


def handle_booking_message(
    booking: BookingData,
    message: str,
    is_new_booking: bool
) -> dict:
    if is_new_booking:
        action = plan_next_action(booking)
        return {
            "booking": booking,
            "action": action
        }

    booking = fill_next_field(booking, message)
    action = plan_next_action(booking)

    return {
        "booking": booking,
        "action": action
    }