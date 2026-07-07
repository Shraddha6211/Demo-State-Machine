import os
from typing import Literal
from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4.1-nano")


class IntentResult(BaseModel):
    intent: Literal["booking", "conversation"]


def classify_intent_with_llm(message: str) -> str:
    response = client.responses.parse(
        model="gpt-4.1-nano",
        input=[
            {
                "role": "system",
                "content": (
                    "Classify the user's message into exactly one intent. "
                    "Valid intents are: booking or conversation. "
                    # "Return JSON only."
                ),
            },
            {
                "role": "user",
                "content": message,
            },
        ],
        text_format=IntentResult,
    )

    result = response.output_parsed
    return result.intent

def generate_conversation_reply(message: str) -> str:
    response = client.responses.create(
        model="gpt-4.1-nano",
        input=[
            {
                "role": "system",
                "content": (
                    "You are a helpful travel chatbot. "
                    "If the user is just chatting, reply naturally and briefly."
                    "Reply in a warm, short, human way. "
                    "Do not sound robotic."
                ),
            },
            {
                "role": "user",
                "content": message,
            },
        ],
    )

    return response.output_text