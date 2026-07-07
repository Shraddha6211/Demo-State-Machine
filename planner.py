from booking import BookingData


def plan_next_action(booking: BookingData) -> str:
    if booking.origin is None:
        return "ASK_ORIGIN"

    if booking.destination is None:
        return "ASK_DESTINATION"

    if booking.departure_date is None:
        return "ASK_DATE"

    return "SAVE_BOOKING"