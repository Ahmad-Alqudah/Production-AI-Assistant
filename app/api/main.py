from contextlib import asynccontextmanager
import time

from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

from app.agents.workflow import AssistantWorkflow
from app.core.input_validator import AssistantInput
from app.core.logger import setup_logger
from app.core.metrics import calculate_metrics


class ChatRequest(AssistantInput):
    pass


class ChatResponse(BaseModel):
    conversation_id: str
    route: str
    success: bool
    response: str
    error_code: str | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.logger = setup_logger()
    app.state.workflow = AssistantWorkflow()
    yield


app = FastAPI(
    title="Production AI Assistant API",
    description="LangGraph AI assistant with memory, tools and retrieval.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Production AI Assistant",
    }


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):

    workflow = request.app.state.workflow
    logger = request.app.state.logger

    start_time = time.perf_counter()

    try:
        result = workflow.invoke(
            message=payload.message,
            conversation_id=payload.conversation_id,
        )

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        logger.info(
            "assistant_request",
            extra={
                "details": {
                    "route": result.get("route", "unknown"),
                    "success": result.get("success", False),
                    "duration_ms": duration_ms,
                    "error_code": result.get("error_code"),
                }
            },
        )

        return ChatResponse(
            conversation_id=payload.conversation_id,
            route=result["route"],
            success=result["success"],
            response=result["response"],
            error_code=result.get("error_code"),
        )

    except Exception:
        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        logger.error(
            "assistant_request_failed",
            extra={
                "details": {
                    "route": "unknown",
                    "success": False,
                    "duration_ms": duration_ms,
                    "error_code": "UNHANDLED_ERROR",
                }
            },
        )

        return ChatResponse(
            conversation_id=payload.conversation_id,
            route="error",
            success=False,
            response="The request could not be completed.",
            error_code="UNHANDLED_ERROR",
        )



@app.get("/metrics")
def metrics():
    return calculate_metrics()
