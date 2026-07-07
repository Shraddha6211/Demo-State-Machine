from booking import BookingData
from booking import save_booking
from llm import generate_booking_prompt
from state_machine import next_missing_field


def execute_booking_action(
    planner_action: str,
    booking: BookingData,
    latest_message: str
) -> str:
    if planner_action == "SAVE_BOOKING":
        save_booking(booking)
        return "Got it — your booking has been saved."

    missing_field = next_missing_field(booking)

    return generate_booking_prompt(
        latest_message=latest_message,
        missing_field=missing_field,
        booking_context=booking.model_dump()
    )