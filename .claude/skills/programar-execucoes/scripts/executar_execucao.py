#!/usr/bin/env python3
"""Executor autocontido de uma execução criada por programar-execucoes."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import re
from datetime import datetime, timezone
from pathlib import Path


JOB = Path(__file__).resolve().parent
MANIFEST = JOB / "execucao.json"
LOCK = JOB / ".executando.lock"
LOG = JOB / "logs" / "disparos.jsonl"
SECRET_RE = re.compile(r"(?i)(?:access[_-]?token|api[_-]?key|password|secret)\s*[:=]\s*[^\s'\"]+")


def redact(value):
    if isinstance(value, str):
        return SECRET_RE.sub("[SEGREDO_REMOVIDO]", value)
    if isinstance(value, dict):
        return {key: redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def record(entry: dict) -> None:
    entry["em"] = datetime.now(timezone.utc).isoformat()
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(redact(entry), ensure_ascii=False) + "\n")


def command_for(manifest: dict, prompt: str) -> list[str] | str:
    executor = manifest["executor"]
    if executor["tipo"] == "direto":
        return manifest["comando"]
    agent = executor["agente"]
    binary = {"codex": "codex", "claude": "claude", "gemini": "gemini", "antigravity": "agy"}[agent]
    if not shutil.which(binary):
        raise RuntimeError(f"executavel do agente indisponivel: {binary}")
    if agent == "codex":
        return [binary, "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", prompt]
    if agent == "claude":
        return [binary, "-p", prompt]
    if agent == "gemini":
        return [binary, "-p", prompt]
    return [binary, "-p", prompt]


def main() -> int:
    if LOCK.exists():
        record({"status": "ignorada", "motivo": "execucao concorrente"})
        return 0
    try:
        LOCK.write_text(str(os.getpid()), encoding="utf-8")
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        if manifest["estado"] != "ativa":
            record({"status": "ignorada", "motivo": f"estado={manifest['estado']}"})
            return 0
        prompt = (JOB / "instrução.txt").read_text(encoding="utf-8")
        command = command_for(manifest, prompt)
        completed = subprocess.run(command, shell=isinstance(command, str), cwd=JOB, text=True, capture_output=True, timeout=1800)
        (JOB / "logs" / "stdout.log").write_text(redact(completed.stdout), encoding="utf-8")
        (JOB / "logs" / "stderr.log").write_text(redact(completed.stderr), encoding="utf-8")
        status = "sucesso" if completed.returncode == 0 else "erro"
        record({"status": status, "returncode": completed.returncode, "executor": manifest["executor"]})
        return completed.returncode
    except Exception as error:
        record({"status": "erro", "erro": str(error)})
        return 1
    finally:
        if LOCK.exists():
            LOCK.unlink()


if __name__ == "__main__":
    sys.exit(main())
