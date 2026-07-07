from fastapi import FastAPI
from pydantic import BaseModel
from router import route_message
from booking import BookingData
from state_machine import handle_booking_message, start_booking
from executor import execute_action

app = FastAPI()

session_store = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    session = session_store.get(
        request.session_id,
        {
            "state": "conversation",
            "booking": BookingData()
        }
    )

    current_state = session["state"]
    booking = session["booking"]

    result = route_message(request.message, current_state)

    if result["intent"] == "conversation":
        session_store[request.session_id] = {
            "state": "conversation",
            "booking": BookingData()
        }
        return ChatResponse(reply=result["reply"])

    is_new_booking = current_state != "booking"

    if is_new_booking:
        booking = start_booking()

    booking_result = handle_booking_message(
        booking=booking,
        message=request.message,
        is_new_booking=is_new_booking
    )

    booking = booking_result["booking"]
    action = booking_result["action"]
    reply = execute_action(action, booking)

    if action == "SAVE_BOOKING":
        session_store[request.session_id] = {
            "state": "conversation",
            "booking": BookingData()
        }
    else:
        session_store[request.session_id] = {
            "state": "booking",
            "booking": booking
        }

    return ChatResponse(reply=reply)