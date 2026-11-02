import requests

from app.core.config import MODEL_NAME, OLLAMA_URL


class OllamaClientError(Exception):
    """Raised when the Ollama request fails."""
    pass


class OllamaClient:

    def __init__(self, timeout: int = 120):
        self.base_url = OLLAMA_URL.rstrip("/")
        self.model_name = MODEL_NAME
        self.timeout = timeout

    def generate(self, prompt: str, system_prompt: str = "") -> str:

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string.")

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": 0,
            },
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

            data = response.json()

            answer = data.get("response")

            if not isinstance(answer, str) or not answer.strip():
                raise OllamaClientError(
                    "Ollama returned an empty or invalid response."
                )

            return answer.strip()

        except requests.Timeout as error:
            raise OllamaClientError(
                "Ollama request timed out."
            ) from error

        except requests.RequestException as error:
            raise OllamaClientError(
                f"Ollama connection failed: {error}"
            ) from error

        except ValueError as error:
            raise OllamaClientError(
                "Ollama returned invalid JSON."
            ) from error

    def chat(self, messages: list[dict[str, str]]) -> str:
        if not isinstance(messages, list) or not messages:
            raise ValueError("Messages must be a non-empty list.")

        allowed_roles = {"system", "user", "assistant"}

        for message in messages:
            if (
                not isinstance(message, dict)
                or message.get("role") not in allowed_roles
                or not isinstance(message.get("content"), str)
                or not message["content"].strip()
            ):
                raise ValueError("Invalid chat message.")

        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0},
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()

            data = response.json()
            answer = data.get("message", {}).get("content")

            if not isinstance(answer, str) or not answer.strip():
                raise OllamaClientError(
                    "Ollama returned an empty or invalid chat response."
                )

            return answer.strip()

        except requests.Timeout as error:
            raise OllamaClientError(
                "Ollama chat request timed out."
            ) from error

        except requests.RequestException as error:
            raise OllamaClientError(
                f"Ollama chat connection failed: {error}"
            ) from error

        except ValueError as error:
            raise OllamaClientError(
                "Ollama returned invalid chat JSON."
            ) from error
