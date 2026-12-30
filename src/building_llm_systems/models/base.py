"""Common conventions for JSON returned to the browser"""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    """Expose Python snake_case fields as camelCase in browser responses"""

    # Translate field names at the API boundary to avoid manual conversions in handlers
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
