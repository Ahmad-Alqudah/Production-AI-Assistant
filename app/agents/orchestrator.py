import re
from enum import Enum

from pydantic import BaseModel

from app.tools.tool_registry import ToolRegistry


class RequestRoute(str, Enum):
    CHAT = "chat"
    TOOL = "tool"
    KNOWLEDGE = "knowledge"


class RoutingResult(BaseModel):
    route: RequestRoute
    reason: str


class ProcessingResult(BaseModel):
    route: RequestRoute
    success: bool
    response: str
    tool_used: str | None = None


class AIOrchestrator:

    def __init__(self):
        self.registry = ToolRegistry()

    def route_request(self, message: str) -> RoutingResult:

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message must be a non-empty string.")

        text = message.lower().strip()

        knowledge_keywords = [
            "according to the document",
            "based on the document",
            "company policy",
            "knowledge base",
        ]

        tool_keywords = [
            "calculate",
            "current time",
            "use a tool",
        ]

        if any(keyword in text for keyword in knowledge_keywords):
            return RoutingResult(
                route=RequestRoute.KNOWLEDGE,
                reason="Knowledge-related request detected.",
            )

        if any(keyword in text for keyword in tool_keywords):
            return RoutingResult(
                route=RequestRoute.TOOL,
                reason="Tool-related request detected.",
            )

        return RoutingResult(
            route=RequestRoute.CHAT,
            reason="General conversation request.",
        )

    def process_request(self, message: str) -> ProcessingResult:

        routing = self.route_request(message)

        if routing.route == RequestRoute.TOOL:

            match = re.fullmatch(
                r"\s*calculate\s+(.+?)\s*[?.]?\s*",
                message,
                flags=re.IGNORECASE | re.DOTALL,
            )

            if match is None:
                return ProcessingResult(
                    route=RequestRoute.TOOL,
                    success=False,
                    response="No supported tool operation was found.",
                )

            expression = match.group(1).strip()

            result = self.registry.execute(
                tool_name="calculator",
                input_text=expression,
            )

            return ProcessingResult(
                route=RequestRoute.TOOL,
                success=result.success,
                response=result.output,
                tool_used="calculator",
            )

        return ProcessingResult(
            route=routing.route,
            success=False,
            response=(
                f"The {routing.route.value} workflow "
                "is not connected yet."
            ),
        )
