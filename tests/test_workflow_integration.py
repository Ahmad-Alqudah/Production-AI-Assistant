from unittest.mock import patch

import pytest

from app.agents.workflow import AssistantWorkflow


@pytest.fixture
def workflow():
    return AssistantWorkflow()


# ==========================================
# 01 — ROUTING & TOOL INTEGRATION
# ==========================================

def test_calculator_workflow(workflow):
    result = workflow.invoke(
        message="Calculate 25 * 4",
        conversation_id="integration_tool",
    )

    assert result["route"] == "tool"
    assert result["success"] is True
    assert result["response"] == "100"


def test_calculator_failure(workflow):
    result = workflow.invoke(
        message="Calculate 10 / 0",
        conversation_id="integration_tool",
    )

    assert result["route"] == "tool"
    assert result["success"] is False
    assert "zero" in result["response"].lower()


# ==========================================
# 02 — KNOWLEDGE INTEGRATION
# ==========================================

def test_refund_knowledge(workflow):
    result = workflow.invoke(
        message="What is the company policy for refunds?",
        conversation_id="integration_knowledge",
    )

    assert result["route"] == "knowledge"
    assert result["success"] is True
    assert "POL-001" in result["response"]


def test_unrelated_knowledge(workflow):
    result = workflow.invoke(
        message="According to the company policy, can I travel to Mars?",
        conversation_id="integration_knowledge",
    )

    assert result["route"] == "knowledge"
    assert result["success"] is False
    assert "could not find" in result["response"].lower()


# ==========================================
# 03 — COMPONENT FAILURE RECOVERY
# ==========================================

@pytest.mark.parametrize(
    "message, component, method, expected_route",
    [
        (
            "Hello assistant",
            "llm",
            "chat",
            "chat",
        ),
        (
            "Hello assistant",
            "memory",
            "get_messages",
            "chat",
        ),
        (
            "What is the company policy for refunds?",
            "retriever",
            "search",
            "knowledge",
        ),
        (
            "Calculate 25 * 4",
            "orchestrator",
            "process_request",
            "tool",
        ),
    ],
)
def test_component_failure_recovery(
    workflow,
    message,
    component,
    method,
    expected_route,
):
    target = getattr(workflow, component)

    with patch.object(
        target,
        method,
        side_effect=RuntimeError("Simulated failure"),
    ):
        result = workflow.invoke(
            message=message,
            conversation_id="integration_failure",
        )

    assert result["route"] == expected_route
    assert result["success"] is False
    assert result["error_code"] == "INTERNAL_COMPONENT_ERROR"
    assert "Simulated failure" not in result["response"]


# ==========================================
# 04 — CONVERSATION MEMORY ISOLATION
# ==========================================

# ==========================================
# 04 ? CONVERSATION MEMORY ISOLATION
# ==========================================

def create_test_memory(tmp_path, filename):
    import sqlite3
    from contextlib import contextmanager
    from app.memory.conversation_memory import ConversationMemory

    database_path = tmp_path / filename

    @contextmanager
    def temporary_connect(self):
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row

        try:
            with connection:
                yield connection
        finally:
            connection.close()

    with patch.object(
        ConversationMemory,
        "_connect",
        temporary_connect,
    ):
        memory = ConversationMemory()

    from types import MethodType
    memory._connect = MethodType(temporary_connect, memory)
    return memory


def test_memory_isolation(tmp_path):
    memory = create_test_memory(
        tmp_path,
        "test_memory.db",
    )

    memory.add_message(
        conversation_id="session_A",
        role="user",
        content="My name is Omar",
    )

    memory.add_message(
        conversation_id="session_B",
        role="user",
        content="My name is Ali",
    )

    session_a = memory.get_messages("session_A")
    session_b = memory.get_messages("session_B")

    assert len(session_a) == 1
    assert len(session_b) == 1

    assert session_a[0]["content"] == "My name is Omar"
    assert session_b[0]["content"] == "My name is Ali"


# ==========================================
# 05 ? CHAT WORKFLOW WITH MOCKED LLM
# ==========================================

def test_chat_workflow_with_mocked_llm(workflow, tmp_path):
    workflow.memory = create_test_memory(
        tmp_path,
        "chat_memory.db",
    )

    with patch.object(
        workflow.llm,
        "chat",
        return_value="Hello! How can I help you?",
    ):
        result = workflow.invoke(
            message="Hello assistant",
            conversation_id="integration_chat",
        )

    assert result["route"] == "chat"
    assert result["success"] is True
    assert result["response"] == "Hello! How can I help you?"

    history = workflow.memory.get_messages("integration_chat")

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
