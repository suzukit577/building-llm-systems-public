"""Model requestの反復と観測recordの逐次保存を調整する"""

import sqlite3
from hashlib import sha256
from uuid import uuid4

from building_llm_systems.config import Settings
from building_llm_systems.infrastructure.run_repository import save_run
from building_llm_systems.models.records import ExperimentRun
from building_llm_systems.models.requests import LOCAL_MODELS, RunRequest
from building_llm_systems.services.ollama import LocalModelError, OllamaRunner
from building_llm_systems.services.openai_runner import OpenAIRunner, ProviderRequestError


class RunBatchError(RuntimeError):
    """Batch途中のprovider failureと保存済み件数"""

    def __init__(self, saved_count: int) -> None:
        super().__init__("model run batch failed")
        self.saved_count = saved_count


class RunStorageError(RuntimeError):
    """応答受領後にDB保存を確認できなかった時点までの保存確認済み件数"""

    def __init__(self, saved_count: int) -> None:
        super().__init__("model run storage failed")
        self.saved_count = saved_count


def execute_and_record_runs(request: RunRequest, settings: Settings) -> list[ExperimentRun]:
    """各callの完了直後にrecordを保存してから次の反復へ進む"""

    # ローカル実行の失敗を課金のある外部呼び出しへ切り替えない
    runner = OllamaRunner() if request.model in LOCAL_MODELS else OpenAIRunner(settings)
    runs: list[ExperimentRun] = []
    batch_id = str(uuid4())
    instruction_sha256 = sha256(request.developer_instruction.encode("utf-8")).hexdigest()
    for _ in range(request.repetitions):
        try:
            run = runner.execute(request, batch_id=batch_id, instruction_sha256=instruction_sha256)
        except (ProviderRequestError, LocalModelError) as error:
            # 後続callが失敗しても、すでに費用が発生した観測recordは失わない
            raise RunBatchError(saved_count=len(runs)) from error
        try:
            save_run(settings.database_path, run)
        except (sqlite3.Error, OSError) as error:
            raise RunStorageError(saved_count=len(runs)) from error
        runs.append(run)
    return runs
