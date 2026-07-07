import os
from typing import Literal
from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4.1-nano")



class ConversationNodeDecision(BaseModel):
    action: Literal["conversation", "start_booking"]


class BookingNodeDecision(BaseModel):
    action: Literal["provide_value", "cancel_booking", "switch_to_conversation"]


def classify_conversation_node(message: str) -> str:
    response = client.responses.parse(
        model=MODEL_NAME,
        input=[
            {
                "role": "system",
                "content": (
                    "You are deciding what to do in the conversation state. "
                    "Return exactly one action: conversation or start_booking. "
                    "Use start_booking when the user is asking to travel, fly, book, or plan a trip."
                ),
            },
            {
                "role": "user",
                "content": message,
            },
        ],
        text_format=ConversationNodeDecision,
    )

    return response.output_parsed.action


def classify_booking_node(message: str) -> str:
    response = client.responses.parse(
        model=MODEL_NAME,
        input=[
            {
                "role": "system",
                "content": (
                    "You are deciding what to do in the booking state. "
                    "Return exactly one action: provide_value, cancel_booking, or switch_to_conversation. "
                    "Use provide_value when the user is answering a booking question like origin, destination, or date. "
                    "Use cancel_booking when the user wants to stop or no longer book. "
                    "Use switch_to_conversation when the user changes topic and wants normal chat."
                ),
            },
            {
                "role": "user",
                "content": message,
            },
        ],
        text_format=BookingNodeDecision,
    )

    return response.output_parsed.action


def generate_conversation_reply(message: str, history: list[dict]) -> str:
    input_messages = [
        {
            "role": "system",
            "content": (
                "You are a friendly travel assistant. "
                "Reply naturally, warmly, and briefly. "
                "Use recent conversation context when relevant. "
                "Do not sound robotic."
            ),
        }
    ]

    input_messages.extend(history)
    input_messages.append({"role": "user", "content": message})

    response = client.responses.create(
        model=MODEL_NAME,
        input=input_messages,
    )

    return response.output_text.strip()


def generate_booking_prompt(
    latest_message: str,
    missing_field: str,
    booking_context: dict
) -> str:
    response = client.responses.create(
        model=MODEL_NAME,
        input=[
            {
                "role": "system",
                "content": (
                    "You are a warm travel booking assistant. "
                    "Reply naturally and briefly. "
                    "Acknowledge the user's context when helpful. "
                    "Then ask for the missing booking field. "
                    "Do not ask for more than one field."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Latest user message: {latest_message}\n"
                    f"Missing field: {missing_field}\n"
                    f"Current booking data: {booking_context}"
                ),
            },
        ],
    )

    return response.output_text.strip()