import requests
import streamlit as st

API_URL = "http://localhost:8000/chat"

st.set_page_config(page_title="Travel Chatbot Demo", page_icon="✈️")
st.title("✈️ Travel Chatbot Demo")

if "session_id" not in st.session_state:
    st.session_state.session_id = "demo-session"

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("Say something")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
    })

    with st.chat_message("user"):
        st.write(prompt)

    response = requests.post(
        API_URL,
        json={
            "session_id": st.session_state.session_id,
            "message": prompt,
        },
        timeout=30,
    )

    data = response.json()
    reply = data["reply"]

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
    })

    with st.chat_message("assistant"):
        st.write(reply)