"""Validation rules for external input"""

from typing import Literal, cast, get_args

from pydantic import Field, model_validator

from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.records import ResponseFormat

ChatModel = Literal["qwen2.5:3b", "qwen2.5:7b", "gemma3:4b", "llama3.1:8b"]
LOCAL_MODELS = cast(tuple[ChatModel, ...], get_args(ChatModel))
AllowedModel = Literal["gpt-6-luna", "gpt-6.1-sol", ChatModel]
ALLOWED_MODELS = cast(tuple[AllowedModel, ...], get_args(AllowedModel))
MAX_DEVELOPER_INSTRUCTION_CHARS = 4_000
MAX_INPUT_CHARS = 8_000
MAX_REPETITIONS = 5
MAX_OUTPUT_TOKENS = 800


class RunRequest(ApiModel):
    """Models and inputs permitted for chapter comparisons"""

    chapter_slug: str = Field(min_length=1, max_length=80)
    model: AllowedModel
    developer_instruction: str = Field(min_length=1, max_length=MAX_DEVELOPER_INSTRUCTION_CHARS)
    input: str = Field(min_length=1, max_length=MAX_INPUT_CHARS)
    repetitions: int = Field(ge=1, le=MAX_REPETITIONS)
    response_format: ResponseFormat = "text"

    @model_validator(mode="after")
    def validate_response_format_scope(self) -> "RunRequest":
        """Vary structured output only in the chapter on contract evaluation"""

        if self.response_format == "json_schema" and self.chapter_slug != "contracts-evaluation":
            raise ValueError("Structured output is available only in the contracts chapter.")
        return self
