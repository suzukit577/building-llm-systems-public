"""Browser向けJSON modelの共通規約"""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    """Python内部のsnake_caseをbrowserではcamelCaseとして公開する"""

    # PythonとTypeScriptの慣習をAPI境界で変換し、各handlerでの手作業をなくす
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
