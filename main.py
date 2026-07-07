from fastapi import FastAPI
from pydantic import BaseModel

from booking import BookingData
from executor import execute_booking_action
from history import get_recent_messages, init_db, save_message
from planner import plan_next_action
from router import route_message
from state_machine import fill_next_field, start_booking

app = FastAPI()

session_store = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str


init_db()


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    session = session_store.get(
        request.session_id,
        {
            "state": "conversation",
            "booking": BookingData(),
        }
    )

    current_state = session["state"]
    booking = session["booking"]

    history = get_recent_messages(request.session_id, limit=6)

    route = route_message(
        message=request.message,
        current_state=current_state,
        history=history,
    )

    save_message(request.session_id, "user", request.message)

    if current_state == "conversation":
        if route["action"] == "conversation":
            session_store[request.session_id] = {
                "state": "conversation",
                "booking": BookingData(),
            }
            save_message(request.session_id, "assistant", route["reply"])
            return ChatResponse(reply=route["reply"])

        booking = start_booking()
        planner_action = plan_next_action(booking)
        reply = execute_booking_action(planner_action, booking, request.message)

        session_store[request.session_id] = {
            "state": "booking",
            "booking": booking,
        }
        save_message(request.session_id, "assistant", reply)
        return ChatResponse(reply=reply)

    if route["action"] == "cancel_booking":
        reply = "No problem — I’ve cancelled the booking."
        session_store[request.session_id] = {
            "state": "conversation",
            "booking": BookingData(),
        }
        save_message(request.session_id, "assistant", reply)
        return ChatResponse(reply=reply)

    if route["action"] == "switch_to_conversation":
        reply = "Sure — we can talk about something else."
        session_store[request.session_id] = {
            "state": "conversation",
            "booking": BookingData(),
        }
        save_message(request.session_id, "assistant", reply)
        return ChatResponse(reply=reply)

    booking = fill_next_field(booking, request.message)
    planner_action = plan_next_action(booking)
    reply = execute_booking_action(planner_action, booking, request.message)

    if planner_action == "SAVE_BOOKING":
        session_store[request.session_id] = {
            "state": "conversation",
            "booking": BookingData(),
        } 
    else:
        session_store[request.session_id] = {
            "state": "booking",
            "booking": booking,
        }

    save_message(request.session_id, "assistant", reply)
    return ChatResponse(reply=reply)