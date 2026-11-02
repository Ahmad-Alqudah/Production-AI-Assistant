from pydantic import BaseModel, Field, field_validator


class AssistantInput(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Message cannot be empty.")

        if "\x00" in value:
            raise ValueError("Null characters are not allowed.")

        return value
