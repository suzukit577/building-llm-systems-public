"""外部入力へ適用するvalidation contract"""

from typing import Literal, cast, get_args

from pydantic import Field, model_validator

from building_llm_systems.models.base import ApiModel
from building_llm_systems.models.records import ResponseFormat

AllowedModel = Literal["gpt-6-luna", "gpt-6.1-sol"]
ALLOWED_MODELS = cast(tuple[AllowedModel, ...], get_args(AllowedModel))
MAX_DEVELOPER_INSTRUCTION_CHARS = 4_000
MAX_INPUT_CHARS = 8_000
MAX_REPETITIONS = 5


class RunRequest(ApiModel):
    """OpenAI comparison runの入力"""

    chapter_slug: str = Field(min_length=1, max_length=80)
    model: AllowedModel
    developer_instruction: str = Field(min_length=1, max_length=MAX_DEVELOPER_INSTRUCTION_CHARS)
    input: str = Field(min_length=1, max_length=MAX_INPUT_CHARS)
    repetitions: int = Field(ge=1, le=MAX_REPETITIONS)
    response_format: ResponseFormat = "text"

    @model_validator(mode="after")
    def validate_response_format_scope(self) -> "RunRequest":
        """構造化出力を契約評価章だけの独立変数に限定する"""

        if self.response_format == "json_schema" and self.chapter_slug != "contracts-evaluation":
            raise ValueError("構造化出力は契約評価章でのみ利用できます")
        return self
