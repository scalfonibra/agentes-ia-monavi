#!/usr/bin/env python3
"""Cria descritores e instaladores portáveis de execuções agendadas."""
from __future__ import annotations

import argparse
import json
import os
import platform
import plistlib
import re
import shutil
import subprocess
import sys
import textwrap
import unicodedata
from datetime import datetime, timezone
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
RUNTIME = SCRIPT_DIR / "executar_execucao.py"
RESOURCE_RE = re.compile(r"^(?:\d+\s*-\s*)?recursos$", re.IGNORECASE)
SECRET_RE = re.compile(r"(?i)(?:access[_-]?token|api[_-]?key|password|secret)\s*[:=]\s*[^\s'\"]+")


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    if not value:
        raise ValueError("titulo nao produziu slug")
    return value


def resources_candidates(root: Path) -> list[Path]:
    return [path for path in root.iterdir() if path.is_dir() and RESOURCE_RE.fullmatch(path.name.strip())]


def discover(root: Path) -> dict:
    candidates = resources_candidates(root)
    if len(candidates) != 1:
        return {"status": "ambiguous" if candidates else "missing", "candidates": [str(path) for path in candidates]}
    resources = candidates[0]
    system = platform.system().lower()
    agent = detect_agent(root)
    return {"status": "ok", "root": str(root), "resources": str(resources), "system": system, "agent": agent}


def detect_agent(root: Path) -> str | None:
    explicit = os.environ.get("PROGRAMAR_EXECUCOES_AGENTE", "").strip().lower()
    if explicit in {"codex", "claude", "gemini", "antigravity"}:
        return explicit
    if os.environ.get("CODEX_HOME") or (root / ".codex").exists():
        return "codex"
    if (root / ".claude").exists():
        return "claude"
    return None


def load_json(value: str, label: str) -> dict:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as error:
        raise SystemExit(f"{label} invalido: {error}") from error
    if not isinstance(parsed, dict):
        raise SystemExit(f"{label} precisa ser objeto JSON")
    return parsed


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def linux_files(job: Path, slug: str, agenda: dict) -> dict[str, str]:
    on_calendar = agenda.get("on_calendar")
    cron = agenda.get("cron")
    if not on_calendar and not cron:
        raise ValueError("agenda Linux exige on_calendar do systemd ou cron de compatibilidade")
    service = textwrap.dedent(f"""\
    [Unit]
    Description=Execucao agendada {slug}

    [Service]
    Type=oneshot
    WorkingDirectory={job}
    ExecStart=/usr/bin/env python3 {job / 'executar.py'}
    """)
    timer = textwrap.dedent(f"""\
    [Unit]
    Description=Agenda {slug}

    [Timer]
    OnCalendar={on_calendar}
    Persistent=false
    Unit=programar-execucao-{slug}.service

    [Install]
    WantedBy=timers.target
    """)
    install = textwrap.dedent(f"""\
    #!/usr/bin/env bash
    set -euo pipefail
    mkdir -p "$HOME/.config/systemd/user"
    cp "{job / 'scheduler' / f'programar-execucao-{slug}.service'}" "$HOME/.config/systemd/user/"
    cp "{job / 'scheduler' / f'programar-execucao-{slug}.timer'}" "$HOME/.config/systemd/user/"
    systemctl --user daemon-reload
    systemctl --user enable --now "programar-execucao-{slug}.timer"
    systemctl --user list-timers "programar-execucao-{slug}.timer"
    """)
    files = {f"programar-execucao-{slug}.service": service}
    if on_calendar:
        files["instalar-linux-systemd.sh"] = install
        files[f"programar-execucao-{slug}.timer"] = timer
    if cron:
        wrapper = job / "executar.py"
        cron_install = textwrap.dedent(f"""\
        #!/usr/bin/env bash
        set -euo pipefail
        marker='# [PROGRAMAR-EXECUCAO:{slug}]'
        line='{cron} /usr/bin/env python3 "{wrapper}"'
        (crontab -l 2>/dev/null | grep -Fv "$marker" || true; printf '%s\\n%s\\n' "$marker" "$line") | crontab -
        crontab -l | grep -A1 -F "$marker"
        """)
        files["instalar-linux-cron.sh"] = cron_install
    return files


def windows_file(job: Path, slug: str, agenda: dict) -> dict[str, str]:
    schedule = json.dumps(agenda, ensure_ascii=False).replace("'", "''")
    script = textwrap.dedent(f"""\
    $ErrorActionPreference = 'Stop'
    $name = 'ProgramarExecucao\\{slug}'
    $python = (Get-Command python -ErrorAction Stop).Source
    $action = New-ScheduledTaskAction -Execute $python -Argument '"{job / 'executar.py'}"' -WorkingDirectory '{job}'
    $agenda = ConvertFrom-Json '{schedule}'
    if ($agenda.kind -eq 'once') {{
      $trigger = New-ScheduledTaskTrigger -Once -At ([datetime]$agenda.at)
    }} elseif ($agenda.kind -eq 'daily') {{
      $trigger = New-ScheduledTaskTrigger -Daily -At ([datetime]$agenda.at)
    }} elseif ($agenda.kind -eq 'weekly') {{
      $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $agenda.days -At ([datetime]$agenda.at)
    }} else {{
      throw 'Agenda Windows deve ser once, daily ou weekly.'
    }}
    $principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\\$env:USERNAME" -LogonType InteractiveOrPassword -RunLevel Limited
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Force
    Get-ScheduledTask -TaskName $name
    """)
    return {"instalar-windows.ps1": script}


def mac_file(job: Path, slug: str, agenda: dict) -> dict[str, str]:
    calendar = agenda.get("start_calendar_interval")
    if not calendar:
        raise ValueError("agenda Mac exige start_calendar_interval")
    plist = plistlib.dumps(
        {
            "Label": f"br.com.club.programar-execucao.{slug}",
            "ProgramArguments": ["/usr/bin/env", "python3", str(job / "executar.py")],
            "WorkingDirectory": str(job),
            "StandardOutPath": str(job / "logs" / "stdout.log"),
            "StandardErrorPath": str(job / "logs" / "stderr.log"),
            "StartCalendarInterval": calendar,
        },
        fmt=plistlib.FMT_XML,
        sort_keys=False,
    ).decode("utf-8")
    install = textwrap.dedent(f"""\
    #!/usr/bin/env bash
    set -euo pipefail
    label="br.com.club.programar-execucao.{slug}"
    destination="$HOME/Library/LaunchAgents/$label.plist"
    mkdir -p "$HOME/Library/LaunchAgents"
    cp "{job / 'scheduler' / f'$label.plist'}" "$destination"
    plutil -lint "$destination"
    launchctl bootout "gui/$(id -u)/$label" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$destination"
    launchctl print "gui/$(id -u)/$label"
    """)
    return {f"br.com.club.programar-execucao.{slug}.plist": plist, "instalar-macos.sh": install}


def create(args: argparse.Namespace) -> None:
    root = Path(args.raiz).resolve()
    environment = discover(root)
    if environment["status"] != "ok":
        raise SystemExit(json.dumps(environment, ensure_ascii=False))
    agenda = load_json(args.agenda_json, "agenda")
    if not args.instrucao.strip():
        raise SystemExit("instrucao nao pode ficar vazia")
    if SECRET_RE.search(args.instrucao) or SECRET_RE.search(args.comando):
        raise SystemExit("instrucao ou comando contem segredo; use arquivo local de configuracao em vez do valor")
    if args.executor == "direto" and not args.comando.strip():
        raise SystemExit("execucao direta exige comando local")
    agent = args.agente or environment["agent"]
    if args.executor == "agent" and not agent:
        raise SystemExit("nao foi possivel detectar agente; execute a skill no ambiente do agente")
    resources = Path(environment["resources"])
    base = resources / "Execuções Agendadas"
    base.mkdir(parents=True, exist_ok=True)
    write(base / ".programar-execucoes.json", json.dumps({"resources": str(resources), "root": str(root)}, ensure_ascii=False, indent=2) + "\n")
    slug = slugify(args.titulo)
    job = base / slug
    if job.exists():
        raise SystemExit(f"execucao ja existe: {job}")
    job.mkdir()
    (job / "logs").mkdir()
    (job / "scheduler").mkdir()
    manifest = {
        "version": 1,
        "titulo": args.titulo,
        "slug": slug,
        "criada_em": datetime.now(timezone.utc).isoformat(),
        "estado": "ativa",
        "ambiente": environment,
        "agenda": agenda,
        "politica_atraso": "registrar-como-perdida",
        "executor": {"tipo": args.executor, "agente": agent if args.executor == "agent" else None},
        "comando": args.comando if args.executor == "direto" else None,
        "agendador": {"sistema": environment["system"], "nome": f"programar-execucao-{slug}"},
    }
    write(job / "execucao.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    write(job / "instrução.txt", args.instrucao + "\n")
    shutil.copy2(RUNTIME, job / "executar.py")
    system = environment["system"]
    if system == "linux":
        files = linux_files(job, slug, agenda)
    elif system == "windows":
        files = windows_file(job, slug, agenda)
    elif system == "darwin":
        files = mac_file(job, slug, agenda)
    else:
        raise SystemExit(f"sistema ainda nao suportado: {system}")
    for name, content in files.items():
        path = job / "scheduler" / name
        write(path, content)
        if name.endswith(".sh"):
            path.chmod(0o755)
    print(json.dumps({"status": "created", "job": str(job), "system": system, "agent": agent}, ensure_ascii=False))


def verify_executor(args: argparse.Namespace) -> None:
    binary = {"codex": "codex", "claude": "claude", "gemini": "gemini", "antigravity": "agy"}[args.agente]
    executable = shutil.which(binary)
    if not executable:
        raise SystemExit(f"{args.agente} indisponivel: executavel {binary} nao encontrado")
    prompt = "Responda somente PRONTO. Nao leia, altere nem execute arquivos."
    commands = {
        "codex": [binary, "exec", "--sandbox", "read-only", "--skip-git-repo-check", prompt],
        "claude": [binary, "-p", prompt],
        "gemini": [binary, "-p", prompt],
        "antigravity": [binary, "-p", prompt],
    }
    completed = subprocess.run(commands[args.agente], text=True, capture_output=True, timeout=120)
    result = {"agente": args.agente, "executavel": executable, "returncode": completed.returncode, "stdout": completed.stdout[-500:], "stderr": completed.stderr[-500:]}
    print(json.dumps(result, ensure_ascii=False))
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


def job_path(root: Path, slug: str) -> Path:
    environment = discover(root)
    if environment["status"] != "ok":
        raise SystemExit(json.dumps(environment, ensure_ascii=False))
    path = Path(environment["resources"]) / "Execuções Agendadas" / slug
    if not path.is_dir():
        raise SystemExit(f"execucao nao encontrada: {slug}")
    return path


def list_jobs(args: argparse.Namespace) -> None:
    environment = discover(Path(args.raiz).resolve())
    if environment["status"] != "ok":
        raise SystemExit(json.dumps(environment, ensure_ascii=False))
    base = Path(environment["resources"]) / "Execuções Agendadas"
    jobs = []
    for manifest_path in sorted(base.glob("*/execucao.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        jobs.append({key: manifest.get(key) for key in ("titulo", "slug", "estado", "agenda", "executor")})
    print(json.dumps({"execucoes": jobs}, ensure_ascii=False))


def scheduler_command(manifest: dict, action: str) -> list[str] | None:
    system = manifest["ambiente"]["system"]
    slug = manifest["slug"]
    if system == "linux":
        timer = f"programar-execucao-{slug}.timer"
        return ["systemctl", "--user", "enable", "--now", timer] if action == "reativar" else ["systemctl", "--user", "disable", "--now", timer]
    if system == "windows":
        command = "Enable-ScheduledTask" if action == "reativar" else "Disable-ScheduledTask"
        return ["powershell", "-NoProfile", "-Command", f"{command} -TaskName 'ProgramarExecucao\\{slug}'"]
    if system == "darwin":
        label = f"br.com.club.programar-execucao.{slug}"
        plist = Path.home() / "Library" / "LaunchAgents" / f"{label}.plist"
        return ["launchctl", "bootstrap", f"gui/{os.getuid()}", str(plist)] if action == "reativar" else ["launchctl", "bootout", f"gui/{os.getuid()}/{label}"]
    return None


def manage(args: argparse.Namespace) -> None:
    root = Path(args.raiz).resolve()
    job = job_path(root, args.slug)
    manifest_path = job / "execucao.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    new_state = {"pausar": "pausada", "reativar": "ativa", "cancelar": "cancelada"}[args.acao]
    command = scheduler_command(manifest, args.acao)
    if not args.dry_run and command:
        completed = subprocess.run(command, text=True, capture_output=True)
        if completed.returncode != 0:
            raise SystemExit(f"agendador recusou a alteracao: {completed.stderr.strip()}")
    manifest["estado"] = new_state
    manifest["atualizada_em"] = datetime.now(timezone.utc).isoformat()
    write(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": new_state, "job": str(job), "comando_agendador": command, "dry_run": args.dry_run}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    detect = sub.add_parser("detectar")
    detect.add_argument("--raiz", required=True)
    create_parser = sub.add_parser("criar")
    create_parser.add_argument("--raiz", required=True)
    create_parser.add_argument("--titulo", required=True)
    create_parser.add_argument("--agenda-json", required=True)
    create_parser.add_argument("--executor", choices=["direto", "agent"], required=True)
    create_parser.add_argument("--comando", default="")
    create_parser.add_argument("--instrucao", required=True)
    create_parser.add_argument("--agente", choices=["codex", "claude", "gemini", "antigravity"])
    verify = sub.add_parser("verificar-executor")
    verify.add_argument("--agente", choices=["codex", "claude", "gemini", "antigravity"], required=True)
    listing = sub.add_parser("listar")
    listing.add_argument("--raiz", required=True)
    manage_parser = sub.add_parser("gerenciar")
    manage_parser.add_argument("--raiz", required=True)
    manage_parser.add_argument("--slug", required=True)
    manage_parser.add_argument("--acao", choices=["pausar", "reativar", "cancelar"], required=True)
    manage_parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.command == "detectar":
        print(json.dumps(discover(Path(args.raiz).resolve()), ensure_ascii=False))
    elif args.command == "criar":
        create(args)
    elif args.command == "listar":
        list_jobs(args)
    elif args.command == "gerenciar":
        manage(args)
    else:
        verify_executor(args)


if __name__ == "__main__":
    main()
