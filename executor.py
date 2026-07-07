from booking import BookingData
from booking import save_booking


def execute_action(action: str, booking: BookingData) -> str:
    if action == "ASK_ORIGIN":
        return "Where are you flying from?"

    if action == "ASK_DESTINATION":
        return "Where are you going?"

    if action == "ASK_DATE":
        return "What date would you like to travel?"

    if action == "SAVE_BOOKING":
        save_booking(booking)
        return "Booking saved."

    return "Let's chat normally."