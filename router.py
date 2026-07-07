from llm import classify_intent_with_llm
from llm import generate_conversation_reply

EXIT_BOOKING_WORDS = {
    "cancel",
    "stop",
    "nevermind",
    "never mind",
    "exit",
    "quit",
    "hello",
    "hi",
    "hey",
    "how are you",
    "tell me a joke"
}

def should_exit_booking(message: str) -> bool:
    text = message.strip().lower()

    for phrase in EXIT_BOOKING_WORDS:
        if phrase in text:
            return True

    return False

def route_message(message: str, current_state: str) -> dict:
    if current_state == "booking" and not should_exit_booking(message):
        return {
            "intent": "booking",
            "state": "booking",
            "reply": ""
        }
    
    intent = classify_intent_with_llm(message)

    if intent == "conversation":
        reply = generate_conversation_reply(message)
        return {
            "intent": "conversation",
            "state": "conversation",
            "reply": reply
        }

    return {
        "intent": "booking",
        "state": "booking",
        "reply": ""
    }