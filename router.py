from llm import classify_conversation_node
from llm import classify_booking_node
from llm import generate_conversation_reply


def route_message(message: str, current_state: str, history: list[dict]) -> dict:
    if current_state == "conversation":
        action = classify_conversation_node(message)

        if action == "conversation":
            reply = generate_conversation_reply(message, history)
            return {
                "state": "conversation",
                "action": "conversation",
                "reply": reply,
            }

        return {
            "state": "booking",
            "action": "start_booking",
            "reply": "",
        }

    action = classify_booking_node(message)

    return {
        "state": "booking",
        "action": action,
        "reply": "",
    }