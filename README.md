# Conversational State Machine Travel Chatbot Demo

A small learning project that demonstrates how to build a conversational state machine for a travel booking chatbot using only Python, FastAPI, the OpenAI API, Pydantic, and a JSON file for persistence. The project uses a single `POST /chat` endpoint, in-memory session state, structured output classification, a planner/executor pattern for booking, and `bookings.json` for storing completed bookings.[1][2][3]

## Goal

The demo is designed to teach the basics of:

- Intent routing between normal conversation and booking flows.
- State machines with explicit conversation and booking states.
- A simple plan-execute workflow for collecting booking information.
- Structured output classification with OpenAI and Pydantic models.
- File-based persistence using `bookings.json` instead of a database.[1][4][5]

This is intentionally a learning project, not a production system. That means it favors readability and explicit logic over advanced tooling or infrastructure.[2]

## Allowed stack

The project uses only the following tools, as requested:

- Python
- FastAPI
- OpenAI API
- Pydantic
- JSON file storage (`bookings.json`)

The project avoids orchestration and infrastructure frameworks such as LangGraph, LangChain, CrewAI, AutoGen, Redis, databases, and Docker, keeping the architecture beginner-friendly and easy to inspect.[2]

## Project structure

```text
project/
├── main.py
├── router.py
├── state_machine.py
├── planner.py
├── executor.py
├── llm.py
├── booking.py
└── bookings.json
```

Each file has a narrow responsibility so the flow stays easy to follow.[2]

## Architecture summary

The chatbot is organized around two top-level states:

- `conversation`
- `booking`

At a high level, the app receives a user message, validates it with FastAPI and Pydantic, looks up the current session state, routes the message, updates the state machine, and returns a single reply through the `/chat` endpoint.[2][3]

The booking flow collects exactly three fields:

- `origin`
- `destination`
- `departure_date`

Once all three fields are available, the booking is saved to `bookings.json`.[5][3]

## What has been built so far

### 1. FastAPI app with one endpoint

The project starts with a minimal FastAPI application exposing one endpoint:

- `POST /chat`

Input schema:

```json
{
  "session_id": "abc",
  "message": "I need a flight."
}
```

Output schema:

```json
{
  "reply": "Where are you flying from?"
}
```

FastAPI request and response bodies are represented with Pydantic `BaseModel` classes, which keeps the API contract simple and validated.[2][3]

### 2. In-memory session store

The app uses a Python dictionary as a lightweight in-memory session store keyed by `session_id`. Each session keeps track of:

- current state (`conversation` or `booking`)
- current partially filled booking data

This is enough for a demo and avoids introducing external storage or caching systems.[2]

### 3. OpenAI-based routing

Routing evolved from a simple root-level classifier into a node-aware design. OpenAI Structured Outputs can return schema-shaped responses that match Pydantic models, which makes them suitable for explicit routing decisions.[1][4]

The current design concept includes classification inside both major nodes:

- In the `conversation` node, decide whether to keep chatting or start booking.
- In the `booking` node, decide whether the user is providing a field value, cancelling the booking, or switching back to general conversation.

This addresses cases where a user changes their mind mid-booking or switches topic while a booking is in progress.[1][6]

### 4. Planner / executor pattern

The booking workflow uses a simple planner-executor split:

- The **planner** decides the next action.
- The **executor** performs that action.

Planner outputs are simple action names such as:

- `ASK_ORIGIN`
- `ASK_DESTINATION`
- `ASK_DATE`
- `SAVE_BOOKING`

This pattern keeps decision-making separate from side effects and reply generation, which is useful for teaching and debugging.[1]

### 5. Booking state machine

The state machine manages the booking flow by:

- creating a fresh booking when booking starts,
- filling the next empty field,
- tracking which field is still missing,
- switching back to conversation when needed,
- saving once all fields are present.

A `BookingData` Pydantic model holds the booking fields, and optional values remain `None` until collected. Pydantic serialization methods such as `model_dump()` make it straightforward to convert the model into plain Python data before saving.[3][7]

### 6. JSON persistence

Completed bookings are saved into `bookings.json` using Python's `json` module. The save flow reads the current list, appends the new booking, and writes the updated list back to disk using `json.dump(...)`.[5]

Example `bookings.json` content:

```json
[
  {
    "origin": "Kathmandu",
    "destination": "Tokyo",
    "departure_date": "July 20"
  }
]
```

### 7. Natural conversation replies

The conversation branch was later improved so it no longer returns a rigid placeholder like "Let's chat normally." Instead, the OpenAI API is used to generate short, warm conversational replies with a travel-assistant tone.[6][8]

### 8. Contextual booking prompts

A later refinement introduced the idea of generating **context-aware booking prompts** with the model, instead of using only blunt fixed questions. Prompt guidance emphasizes giving the model relevant context and style instructions when natural tone and consistency matter.[6][9]

For example, instead of only saying:

- "Where are you flying from?"

The assistant should be able to say something more natural, such as:

- "Italy for pizza sounds great. Where are you planning to fly from?"

That makes the demo feel more human while keeping the state machine explicit.[6]

## Important design changes discovered during testing

Testing uncovered several important problems and led to design improvements:

### Classification should happen in both nodes

A single root classifier was not enough. Messages inside an active booking flow need their own classification so the assistant can distinguish among:

- a field value,
- a cancellation,
- a switch back to normal conversation.[1][4]

### Booking mode should not blindly consume every message

While in booking mode, the assistant should not assume every message is another field value. Messages like “let's not go to Italy” or “tell me a joke” should change state instead of being stored as booking data.[6]

### The bot must preserve earlier travel details

A major issue discovered during testing was that a sentence like “let's fly to Italy for pizza tomorrow” can start booking, but the app may fail to extract and persist `destination="Italy"` and `departure_date="tomorrow"`. Without a separate extraction step, the system knows the user wants booking but does not retain the actual details from that sentence.[1][8]

This led to the conclusion that the app needs not only intent classification, but also **field extraction** from rich user messages using structured outputs and a Pydantic extraction schema.[1][4]

## Current intended logic

The most up-to-date intended flow is:

1. User sends a message to `POST /chat`.
2. FastAPI validates the request with Pydantic models.[2][3]
3. The session is loaded from in-memory state.
4. If in `conversation`, the conversation node decides whether to keep chatting or start booking.
5. If in `booking`, the booking node decides whether the message is a field value, a cancellation, or a topic switch.
6. Booking data is updated.
7. The planner chooses the next action.
8. The executor generates the next reply or saves the booking.
9. Completed bookings are written to `bookings.json` with `json.dump(...)`.[5][2]

## Current limitations

This remains a demo project, so several rough edges are known:

- Session state is stored only in memory, so restarting the server loses active conversations.
- Booking extraction from free-form travel sentences still needs to be added/refined.
- Date parsing is naive; phrases like “tomorrow” are not normalized into real calendar dates.
- City and country validation is not implemented.
- Conversation memory is short and depends on what context is explicitly passed to the model.[8][9]

These limitations are acceptable for a teaching demo because the goal is to understand state transitions, routing, and plan-execute logic before adding production concerns.[2]

## Example flow

A clean happy-path flow should look like this:

1. User: "I need a flight."
2. Bot: "Where are you flying from?"
3. User: "Kathmandu"
4. Bot: "Where are you going?"
5. User: "Tokyo"
6. Bot: "What date would you like to travel?"
7. User: "July 20"
8. Bot: "Booking saved."

A more natural future flow should support richer context:

1. User: "Let's fly to Italy for pizza tomorrow."
2. Bot: "Italy sounds wonderful. Where would you be flying from?"
3. User: "Kathmandu"
4. Bot: "Perfect — flying from Kathmandu. Do you want to keep Italy as the destination for tomorrow?"

That improved behavior depends on adding structured extraction for fields already mentioned in free-form text.[1][8]

## Core code ideas

### `main.py`

Responsible for:

- creating the FastAPI app,
- defining the `/chat` route,
- loading and saving session state in memory,
- orchestrating router, planner, executor, and state machine.

### `router.py`

Responsible for:

- classifying user intent in the conversation node,
- classifying user actions in the booking node,
- returning the next high-level action.

### `llm.py`

Responsible for:

- OpenAI client setup,
- structured output classification,
- normal conversation reply generation,
- contextual booking prompt generation,
- future extraction of booking fields from rich text.[1][4]

### `booking.py`

Responsible for:

- defining the `BookingData` model,
- reading `bookings.json`,
- writing completed bookings to `bookings.json`.[5][3]

### `planner.py`

Responsible for selecting the next booking action based on which fields are still missing.

### `state_machine.py`

Responsible for:

- starting a booking,
- normalizing input values,
- filling the next empty field,
- determining the next missing field,
- supporting state transitions between booking and conversation.

### `executor.py`

Responsible for:

- turning planner actions into user-facing replies,
- saving bookings when appropriate,
- generating more natural booking prompts with context.

## Suggested next improvement

The next most important improvement is to add a structured field extractor for messages that already contain travel details. OpenAI Structured Outputs are intended for returning data that matches a known schema, and this is a natural fit for extracting `origin`, `destination`, and `departure_date` into a Pydantic model.[1][4]

That would let the bot understand messages such as:

- "Let's fly to Italy for pizza tomorrow"
- "I'm leaving from Kathmandu"
- "Let's go to Tokyo next Friday"

without asking for details the user already provided.[8][9]

## Run instructions

Install dependencies:

```bash
pip install fastapi uvicorn openai pydantic
```

Set the API key in the environment:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

Run the app:

```bash
uvicorn main:app --reload
```

FastAPI supports request and response models through Pydantic, and `uvicorn main:app --reload` runs the app from the `app` object inside `main.py`.[2][3]

## Summary

This project now demonstrates the foundations of a conversational state machine with:

- a single FastAPI endpoint,
- in-memory session state,
- structured-output intent routing,
- conversation and booking states,
- planner/executor booking logic,
- JSON file persistence,
- evolving support for more natural, contextual replies.[1][2][3]

It also surfaced an important lesson: intent classification alone is not enough for good conversational workflows. A useful booking assistant needs node-level decisions, explicit state transitions, natural prompt generation, and field extraction from free-form user messages.[1][6][8]