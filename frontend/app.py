import uuid

import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Production AI Assistant",
    page_icon="🤖",
    layout="centered",
)


def new_conversation_id():
    return f"session_{uuid.uuid4().hex[:12]}"


if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = new_conversation_id()

if "messages" not in st.session_state:
    st.session_state.messages = []


def send_message(message: str) -> dict:
    payload = {
        "message": message,
        "conversation_id": st.session_state.conversation_id,
    }

    try:
        response = requests.post(
            f"{API_URL}/chat",
            json=payload,
            timeout=120,
        )

        response.raise_for_status()
        return response.json()

    except requests.Timeout:
        return {
            "success": False,
            "response": "The request timed out. Please try again.",
            "route": "error",
            "error_code": "REQUEST_TIMEOUT",
        }

    except requests.ConnectionError:
        return {
            "success": False,
            "response": "Cannot connect to FastAPI. Check that the backend is running.",
            "route": "error",
            "error_code": "CONNECTION_ERROR",
        }

    except requests.RequestException:
        return {
            "success": False,
            "response": "The API request failed.",
            "route": "error",
            "error_code": "API_ERROR",
        }

    except ValueError:
        return {
            "success": False,
            "response": "The server returned an invalid response.",
            "route": "error",
            "error_code": "INVALID_RESPONSE",
        }


with st.sidebar:
    st.header("Assistant Settings")

    st.caption("Current Conversation ID")
    st.code(st.session_state.conversation_id)

    if st.button("New Conversation", use_container_width=True):
        st.session_state.conversation_id = new_conversation_id()
        st.session_state.messages = []
        st.rerun()

    st.divider()

    try:
        health_response = requests.get(
            f"{API_URL}/health",
            timeout=3,
        )

        if health_response.status_code == 200:
            st.success("API Connected")
        else:
            st.warning("API Unavailable")

    except requests.RequestException:
        st.error("API Disconnected")


st.title("🤖 Production AI Assistant")

st.caption(
    "LangGraph · Ollama · Conversation Memory · "
    "Tool Calling · Knowledge Retrieval"
)

st.info(
    "Try: Calculate 25 * 4, "
    "or ask about the company refund policy."
)


for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

        if item["role"] == "assistant":
            route = item.get("route")

            if route and route != "error":
                st.caption(f"Route: {route}")

            if item.get("error_code"):
                st.caption(
                    f"Error: {item['error_code']}"
                )


user_message = st.chat_input("Ask your AI assistant...")

if user_message:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = send_message(user_message)

        answer = result.get(
            "response",
            "No response received.",
        )

        st.markdown(answer)

        route = result.get("route", "unknown")
        error_code = result.get("error_code")

        if route != "error":
            st.caption(f"Route: {route}")

        if error_code:
            st.caption(f"Error: {error_code}")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "route": route,
            "error_code": error_code,
        }
    )
