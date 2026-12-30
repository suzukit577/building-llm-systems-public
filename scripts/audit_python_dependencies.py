"""Check dependencies pinned in uv.lock against published advisories"""

import subprocess
import sys
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Audit every dependency group strictly, excluding the local project"""

    uv_executable = which("uv")
    if uv_executable is None:
        raise RuntimeError("uv executable not found")

    with TemporaryDirectory(prefix="building-llm-systems-audit-") as temporary_directory:
        requirements = Path(temporary_directory) / "requirements.txt"
        # Use fixed arguments and an explicit executable without shell expansion or user input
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
