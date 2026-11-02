import json
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.main import app
from app.core.input_validator import AssistantInput
from app.core.metrics import calculate_metrics
from app.tools.tool_registry import ToolRegistry


# ==========================================
# 01 — CALCULATOR TESTS
# ==========================================

@pytest.mark.parametrize(
    "expression, expected",
    [
        ("25 * 4", "100"),
        ("(10 + 5) / 3", "5.0"),
        ("-20 + 5", "-15"),
    ],
)
def test_calculator_valid(expression, expected):
    result = ToolRegistry().execute("calculator", expression)

    assert result.success is True
    assert result.output == expected


@pytest.mark.parametrize(
    "expression",
    [
        "10 / 0",
        "2 ** 100000",
        "999999 * 999999",
        "__import__('os').system('echo test')",
        "-(" * 15 + "1" + ")" * 15,
    ],
)
def test_calculator_rejects_invalid(expression):
    result = ToolRegistry().execute("calculator", expression)

    assert result.success is False


def test_unknown_tool():
    result = ToolRegistry().execute("unknown", "25 * 4")

    assert result.success is False


# ==========================================
# 02 — INPUT VALIDATION TESTS
# ==========================================

def test_valid_input():
    data = AssistantInput(
        message="Hello assistant",
        conversation_id="session_001",
    )

    assert data.message == "Hello assistant"


@pytest.mark.parametrize(
    "message, conversation_id",
    [
        ("   ", "session_001"),
        ("Hello", "invalid session"),
        ("A" * 2001, "session_001"),
        ("Hello\x00", "session_001"),
    ],
)
def test_invalid_input(message, conversation_id):
    with pytest.raises(ValidationError):
        AssistantInput(
            message=message,
            conversation_id=conversation_id,
        )


# ==========================================
# 03 — FASTAPI TESTS
# ==========================================

@pytest.fixture
def client():
    with patch(
        "app.api.main.AssistantWorkflow",
        return_value=MagicMock(),
    ):
        with TestClient(app) as test_client:
            yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat_endpoint(client):
    client.app.state.workflow.invoke.return_value = {
        "route": "tool",
        "success": True,
        "response": "100",
        "error_code": None,
    }

    response = client.post(
        "/chat",
        json={
            "message": "Calculate 25 * 4",
            "conversation_id": "pytest_session",
        },
    )

    assert response.status_code == 200
    assert response.json()["route"] == "tool"
    assert response.json()["response"] == "100"
    assert response.json()["success"] is True

    client.app.state.workflow.invoke.assert_called_once_with(
        message="Calculate 25 * 4",
        conversation_id="pytest_session",
    )


def test_chat_validation(client):
    response = client.post(
        "/chat",
        json={
            "message": "   ",
            "conversation_id": "pytest_session",
        },
    )

    assert response.status_code == 422


# ==========================================
# 04 — MONITORING TESTS
# ==========================================

def test_metrics_calculation(tmp_path):
    log_file = tmp_path / "assistant.jsonl"

    records = [
        {
            "event": "assistant_request",
            "route": "tool",
            "success": True,
            "duration_ms": 10,
        },
        {
            "event": "assistant_request",
            "route": "knowledge",
            "success": True,
            "duration_ms": 20,
        },
        {
            "event": "assistant_request",
            "route": "tool",
            "success": False,
            "duration_ms": 30,
        },
    ]

    log_file.write_text(
        "\n".join(json.dumps(item) for item in records),
        encoding="utf-8",
    )

    metrics = calculate_metrics(log_file)

    assert metrics["total_requests"] == 3
    assert metrics["successful_requests"] == 2
    assert metrics["failed_requests"] == 1
    assert metrics["success_rate"] == 66.67
    assert metrics["average_latency_ms"] == 20
    assert metrics["p95_latency_ms"] == 30
    assert metrics["routes"]["tool"] == 2


def test_metrics_empty_file(tmp_path):
    log_file = tmp_path / "empty.jsonl"
    log_file.write_text("", encoding="utf-8")

    metrics = calculate_metrics(log_file)

    assert metrics["total_requests"] == 0
    assert metrics["success_rate"] == 0
    assert metrics["p95_latency_ms"] == 0
