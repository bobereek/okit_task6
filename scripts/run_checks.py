"""Run the assignment checks in order and save their output as Markdown."""

import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "static-analysis-report.md"

CHECKS = [
    ("Black", ["black", "--check", "--diff", "."]),
    ("Flake8", ["flake8", "src", "--extend-ignore=CCR001"]),
    (
        "Когнитивная сложность",
        ["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"],
    ),
    ("Pyrefly", ["pyrefly", "check"]),
    ("Vulture", ["vulture", "src", "vulture_whitelist.py"]),
    ("Bandit", ["bandit", "-r", "src"]),
    ("Pytest", ["pytest", "-q"]),
]


def run_checks() -> int:
    with REPORT.open("w", encoding="utf-8") as report:
        print("# Результаты статического анализа и тестов\n", file=report)
        print(f"Python {sys.version.split()[0]}\n", file=report)

        for number, (name, command) in enumerate(CHECKS, start=1):
            command_text = shlex.join(command)
            print(f"\n[{number}/{len(CHECKS)}] {command_text}", flush=True)
            try:
                result = subprocess.run(
                    command,
                    cwd=ROOT,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                output, exit_code = result.stdout, result.returncode
            except OSError as error:
                output, exit_code = str(error), 1

            print(output, end="" if output.endswith("\n") else "\n", flush=True)
            longest_run = max(map(len, re.findall(r"`+", output)), default=0)
            fence = "`" * max(3, longest_run + 1)
            print(
                f"## {number}. {name}\n\n"
                f"Код выхода: **{exit_code}**\n\n"
                f"{fence}text\n$ {command_text}\n"
                f"{output.rstrip() or '(нет вывода)'}\n{fence}\n",
                file=report,
                flush=True,
            )
            if exit_code:
                if os.environ.get("GITHUB_ACTIONS") == "true":
                    lines = output.splitlines()
                    errors = [
                        line
                        for line in lines
                        if re.search(r"^E\s+|error|fail", line, re.IGNORECASE)
                    ]
                    detail = "\n".join(errors[-12:] or lines[-12:])[-2500:]
                    message = f"{command_text} returned {exit_code}\n{detail}"
                    message = message.replace("%", "%25").replace("\r", "%0D")
                    print("::error::" + message.replace("\n", "%0A"), flush=True)
                print("Следующие проверки не запускались.\n", file=report)
                return exit_code if exit_code > 0 else 1
    return 0


def main() -> int:
    status = run_checks()
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as stream:
            stream.write(REPORT.read_text(encoding="utf-8"))
    return status


if __name__ == "__main__":
    sys.exit(main())
