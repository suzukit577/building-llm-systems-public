"""uv.lockで固定したPython依存関係を既知脆弱性データベースと照合する"""

import subprocess
import sys
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """ローカルprojectを除く全依存グループを厳格監査する"""

    uv_executable = which("uv")
    if uv_executable is None:
        raise RuntimeError("uv executable not found")

    with TemporaryDirectory(prefix="building-llm-systems-audit-") as temporary_directory:
        requirements = Path(temporary_directory) / "requirements.txt"
        # 実行ファイルと引数を固定し、shell展開と利用者入力を介さない
        subprocess.run(  # noqa: S603
            [
                uv_executable,
                "export",
                "--locked",
                "--all-groups",
                "--no-emit-project",
                "--format",
                "requirements.txt",
                "--output-file",
                str(requirements),
                "--cache-dir",
                ".uv-cache",
                "--quiet",
            ],
            cwd=PROJECT_ROOT,
            check=True,
        )
        subprocess.run(  # noqa: S603
            [
                sys.executable,
                "-m",
                "pip_audit",
                "--requirement",
                str(requirements),
                "--strict",
                "--no-deps",
                "--disable-pip",
                "--progress-spinner",
                "off",
            ],
            cwd=PROJECT_ROOT,
            check=True,
        )


if __name__ == "__main__":
    main()
