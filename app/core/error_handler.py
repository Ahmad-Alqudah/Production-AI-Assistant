import logging

logger = logging.getLogger("production_ai_assistant")


class ErrorHandler:

    @staticmethod
    def handle(error: Exception, component: str) -> dict:
        logger.error(
            "Component failure: %s",
            component,
            exc_info=(
                type(error),
                error,
                error.__traceback__,
            ),
        )

        return {
            "success": False,
            "response": (
                "The request could not be completed. "
                "Please try again later."
            ),
            "error_code": "INTERNAL_COMPONENT_ERROR",
        }
