#!/usr/bin/env python3
"""TOR 1.1.0: estado e proteções sobre uma raiz de trabalhos existente.

Controles estruturais não autenticam aprovação humana nem provam qualidade.
Todos os caminhos são relativos à raiz de trabalhos. Nenhuma chamada de rede.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import hashlib
import html
import json
import os
import platform
import re
import shutil
import sys
import tempfile
import unicodedata
import uuid
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Iterator
from urllib.parse import quote

VERSION = "1.1.0"
SCHEMA = 1
LAYOUT = 3
SYSTEM = "Sistema TOR"
WORKS = "."
GENERAL = "estado-geral.json"
PANEL = "Painel.html"
LEGACY_COLLISIONS = (".tor", "trabalhos", "Trabalhos", "Sistema", "estado-geral.json", "estado-geral.md")
TEMPLATES = {
    "01-intencao.md": "01 - Intencao.md",
    "02-especificacao.md": "02 - Especificação.md",
    "03-contrato.md": "03 - Contrato de Trabalho.md",
    "04-execucao.md": "04 - Execução.md",
    "05-verificacao.md": "05 - Verificação.md",
    "06-automacao.md": "06 - Automação.md",
}
PHASES = ("visao", "especificacao", "contrato", "execucao", "verificacao", "automacao")
STATUSES = ("em_preparacao", "aguardando_aprovacao", "pronto_para_executar", "em_execucao",
            "em_verificacao", "em_correcao", "aguardando_decisao", "bloqueado",
            "aguardando_evento_externo", "pausado", "sem_progresso", "limite_atingido",
            "inconclusivo", "cancelado", "concluido")
CRITERIA = ("pendente", "atendido", "falhou", "inconclusivo", "nao_aplicavel")
PHASE_LABELS = {"visao": "Intenção", "especificacao": "Especificação", "contrato": "Contrato de Trabalho",
                "execucao": "Execução", "verificacao": "Verificação", "automacao": "Automação"}
STATUS_LABELS = {"em_preparacao": "Em preparação", "aguardando_aprovacao": "Aguardando aprovação",
                 "pronto_para_executar": "Pronto para executar", "em_execucao": "Em execução",
                 "em_verificacao": "Em verificação", "em_correcao": "Em correção",
                 "aguardando_decisao": "Aguardando decisão", "bloqueado": "Bloqueado",
                 "aguardando_evento_externo": "Aguardando evento externo", "pausado": "Pausado",
                 "sem_progresso": "Sem progresso", "limite_atingido": "Limite atingido",
                 "inconclusivo": "Inconclusivo",
                 "cancelado": "Cancelado", "concluido": "Concluído"}
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\Z")
EDITABLE = {"titulo", "objetivo", "etapa", "situacao", "responsavel", "documentos",
            "aprovacoes", "criterios", "entregaveis", "pendencias", "proxima_acao", "esforco", "notas",
            "automacao"}
PACKAGE = Path(__file__).resolve().parents[1]
MODEL_MARKER_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")


class TorError(Exception):
    """Falha esperada; não deve ser convertida em sucesso pelo agente."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise TorError(f"Não foi possível ler JSON válido: {path}: {e}") from e
    if not isinstance(data, dict):
        raise TorError(f"Era esperado um objeto JSON: {path}")
    return data


def relpath(value: Any) -> PurePosixPath:
    if not isinstance(value, str) or not value or "\\" in value:
        raise TorError("Caminho relativo vazio/inválido.")
    p = PurePosixPath(value)
    if p.is_absolute() or ".." in p.parts or p == PurePosixPath(".") or ":" in p.parts[0]:
        raise TorError(f"Caminho fora do escopo: {value}")
    return p


def safe_path(root: Path, value: Any) -> Path:
    p = root.joinpath(*relpath(value).parts)
    if not p.resolve().is_relative_to(root.resolve()):
        raise TorError(f"Caminho sai da raiz autorizada: {value}")
    return p


def no_symlinks(path: Path, boundary: Path) -> None:
    """Recusa links nos componentes administrados; não examina a home inteira."""
    current = path
    while current != boundary:
        if current.is_symlink():
            raise TorError(f"Link simbólico exige revisão manual: {current}")
        if current.parent == current:
            raise TorError("Caminho não está sob a raiz indicada.")
        current = current.parent


def atomic_text(path: Path, text: str) -> None:
    if path.is_symlink():
        raise TorError(f"Recusado substituir link: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".tor-write-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def atomic_json(path: Path, data: dict[str, Any]) -> None:
    atomic_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


@contextlib.contextmanager
def lock(path: Path) -> Iterator[None]:
    """Um gravador por raiz; lock órfão exige decisão de recuperação, nunca timeout cego."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as e:
        raise TorError(f"Outra escrita ou lock órfão: {path}. Não remover sem confirmar o executor.") from e
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"pid": os.getpid(), "created_at": now()}, stream)
        yield
    finally:
        path.unlink(missing_ok=True)


def workspace(raw: str) -> Path:
    requested = Path(raw).expanduser()
    if requested.is_symlink():
        raise TorError("Raiz de trabalhos não pode ser link simbólico.")
    p = requested.resolve()
    if p == Path(p.anchor):
        raise TorError("Não usar raiz do sistema como workspace.")
    return p


def system_path(ws: Path, name: str) -> Path:
    return ws / SYSTEM / name


def display_folder(ident: str, title: str) -> str:
    """Nome legível, estável e sem separadores de caminho ou controles."""
    clean = unicodedata.normalize("NFC", title)
    clean = re.sub(r'[\\/:*?"<>|\x00-\x1f\x7f]+', " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip(" .")[:72].rstrip(" .")
    return f"{ident} - {clean or 'Trabalho'}"


def find_work_folder(ws: Path, ident: str) -> Path:
    if not ID_RE.fullmatch(ident):
        raise TorError("ID inválido.")
    root = ws / WORKS
    matches = []
    for folder in root.iterdir():
        if folder.is_symlink() or not folder.is_dir() or folder.name == SYSTEM:
            continue
        state = folder / "estado.json"
        if not state.exists():
            continue
        no_symlinks(state, ws)
        if read_json(state).get("id") == ident:
            matches.append(folder)
    if len(matches) != 1:
        raise TorError(f"Trabalho {ident} ausente ou duplicado; revisar as pastas antes de escrever.")
    return matches[0]


def inspect(ws: Path, host: str = "desconhecido") -> dict[str, Any]:
    ancestor = ws
    while not ancestor.exists() and ancestor != ancestor.parent:
        ancestor = ancestor.parent
    profile = system_path(ws, "ambiente.json")
    return {"schema_version": SCHEMA, "diagnostico_em": now(), "workspace": str(ws),
            "sistema": platform.system(), "arquitetura": platform.machine(),
            "python": platform.python_version(), "host_declarado": host,
            "binario_codex_encontrado": shutil.which("codex") is not None,
            "perfil_existe": profile.is_file(), "workspace_existe": ws.is_dir(),
            "escrita_prevista_nao_testada": os.access(ancestor, os.W_OK),
            "ferramentas_conectadas": "desconhecidas; o agente deve observar o registro real",
            "autenticacao_host": "nao_verificada", "escrita_real": "nao_testada"}


def assert_profile(ws: Path) -> dict[str, Any]:
    profile = system_path(ws, "ambiente.json")
    no_symlinks(profile, ws)
    p = read_json(profile)
    if p.get("schema_version") != SCHEMA or p.get("layout_version") != LAYOUT or p.get("tor_workspace") is not True:
        raise TorError("Perfil incompatível. Não sobrescrever: requer revisão/migração.")
    if p.get("workspace") != str(ws):
        raise TorError("Workspace movido/copiado: revalidar o perfil antes de escrever.")
    if p.get("sistema") != platform.system():
        raise TorError("Sistema mudou: revalidar o perfil e permissões.")
    if not ws.is_dir():
        raise TorError("Raiz de trabalhos ausente. Recuperar em vez de reiniciar silenciosamente.")
    if p.get("profile") not in {"dellos", "portable"}:
        raise TorError("Perfil TOR ausente ou inválido.")
    return p


def initialize(ws: Path, host: str, profile: str) -> dict[str, Any]:
    if os.name != "posix" or sys.version_info < (3, 10):
        raise TorError("Utilitários desta versão exigem POSIX e Python 3.10+. Não instalados.")
    if not ws.is_dir() or ws.is_symlink():
        raise TorError("A raiz de trabalhos precisa existir e não pode ser um link.")
    if profile not in {"dellos", "portable"}:
        raise TorError("Perfil de raiz inválido.")
    if profile == "dellos":
        repo = ws.parent
        if ws.name not in ("05 - Trabalho", "08 - Trabalho") or not (repo / "01 - Sistema" / "Arquitetura.md").is_file():
            raise TorError("Raiz DellOS não reconhecida; preservar o local e conferir o destino.")
    profile_path = system_path(ws, "ambiente.json")
    no_symlinks(profile_path, ws)
    no_symlinks(ws / WORKS, ws)
    if profile_path.exists():
        p = assert_profile(ws)
        if p["profile"] != profile:
            raise TorError("Perfil existente difere do solicitado; não alterar sem migração.")
        with lock(system_path(ws, "escrita.lock")):
            rebuild(ws)
        return {"situacao": "reutilizado", "profile_id": p["profile_id"], "workspace": str(ws)}
    # Casas prévias são preservadas; layouts antigos ou infraestrutura parcial exigem migração explícita.
    if any((ws / name).exists() or (ws / name).is_symlink() for name in (SYSTEM, PANEL, *LEGACY_COLLISIONS)):
        raise TorError("Há infraestrutura TOR prévia ou parcial sem perfil compatível. Revisão de migração necessária.")
    with lock(system_path(ws, "escrita.lock")):
        probe = system_path(ws, ".teste-leitura-escrita")
        token = str(uuid.uuid4())
        if probe.exists():
            raise TorError("Resíduo de teste de primeiro uso. Revisar antes de prosseguir.")
        try:
            with probe.open("x", encoding="utf-8") as stream:
                stream.write(token)
            if probe.read_text(encoding="utf-8") != token:
                raise TorError("Teste de leitura/escrita falhou.")
        finally:
            probe.unlink(missing_ok=True)
        p = inspect(ws, host)
        p.update({"tor_workspace": True, "schema_version": SCHEMA, "layout_version": LAYOUT,
                  "profile_id": str(uuid.uuid4()),
                  "profile": profile,
                  "versao_instalador": VERSION, "escrita_real": "testada", "criado_em": now(),
                  "fonte_canonica": "<Casa existente>/estado.json + decisoes.json", "perfil_existe": True})
        atomic_json(profile_path, p)
        atomic_text(system_path(ws, "ambiente.md"), "# Ambiente TOR\n\n" +
                    "Leitura humana do perfil JSON; não contém credenciais.\n\n```json\n" +
                    json.dumps(p, indent=2, ensure_ascii=False) + "\n```\n\n" +
                    "Ferramentas, autenticação, subagentes e agendadores: NÃO confirmados por este teste.\n")
        atomic_text(system_path(ws, "capacidades.md"), "# Capacidades observadas do TOR\n\n"
                    "Preencher depois de observar a ferramenta real; binário encontrado não prova conexão.\n\n"
                    "| Capacidade | Situação | Comprovante | Escopo e efeito | Verificado em |\n"
                    "| --- | --- | --- | --- | --- |\n")
        rebuild(ws)
        return {"situacao": "preparado", "profile_id": p["profile_id"], "workspace": str(ws),
                "limite": "Arquivos testados; comportamento do agente/host não testado."}


def validate_package(source: Path = PACKAGE) -> dict[str, Any]:
    m = read_json(source / "manifest.json")
    if m.get("name") != "conduzir-trabalho" or m.get("version") != VERSION or not isinstance(m.get("files"), dict) or not m["files"]:
        raise TorError("Manifesto inválido.")
    required = {"SKILL.md", "scripts/tor.py", "scripts/tor_runtime.py"}
    if not required.issubset(m["files"]):
        raise TorError("Pacote incompleto.")
    for name, sha in m["files"].items():
        p = safe_path(source, name)
        no_symlinks(p, source)
        if not p.is_file() or not isinstance(sha, str) or digest(p) != sha:
            raise TorError(f"Arquivo ausente/alterado: {name}")
    return m


def install(ws: Path, scope: str, apply: bool, profile: str, home: Path | None = None) -> dict[str, Any]:
    m = validate_package()
    base = (home or Path.home()).resolve() if scope == "user" else ws.parent
    target = base / ".agents/skills/conduzir-trabalho"
    no_symlinks(target, base)
    if target.exists():
        existing = read_json(target / "manifest.json")
        if existing != m:
            raise TorError("Outra versão TOR já está no destino. Atualização/migração não será automática.")
        for name, sha in m["files"].items():
            p = safe_path(target, name)
            no_symlinks(p, target)
            if not p.is_file() or digest(p) != sha:
                raise TorError(f"Instalação existente modificada: {name}. Preservada.")
    result = {"acao": "planejada", "destino_skill": str(target), "workspace": str(ws),
              "escopo": scope, "host": "codex", "dados_legados": "preservados"}
    if not apply:
        return result
    if os.name != "posix":
        raise TorError("Instalador automático desta versão exige POSIX.")
    if system_path(ws, "ambiente.json").exists():
        assert_profile(ws)
    elif any((ws / n).exists() or (ws / n).is_symlink() for n in (SYSTEM, PANEL, *LEGACY_COLLISIONS)):
        raise TorError("Infraestrutura TOR prévia ou parcial sem perfil; nenhuma instalação aplicada.")
    # Preparar o workspace antes de registrar a skill no host. Se falhar aqui,
    # o destino da skill permanece intocado e uma nova tentativa é segura.
    result.update(initialize(ws, "codex", profile))
    target.parent.mkdir(parents=True, exist_ok=True)
    with lock(target.parent / ".tor-install.lock"):
        if not target.exists():
            temp = Path(tempfile.mkdtemp(prefix=".tor-install-", dir=str(target.parent)))
            try:
                for name in m["files"]:
                    p = safe_path(temp, name)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(safe_path(PACKAGE, name), p)
                shutil.copy2(PACKAGE / "manifest.json", temp / "manifest.json")
                validate_package(temp)
                if target.exists():
                    raise TorError("Destino passou a existir durante instalação; preservado.")
                os.rename(temp, target)
            finally:
                if temp.exists():
                    shutil.rmtree(temp)  # only the private staging directory created by this call
    result.update({"acao": "arquivos_instalados", "descoberta_pelo_host": "pendente_de_observacao"})
    return result


def esc(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def document(ws: Path, state: dict[str, Any], name: str) -> Path:
    data = state.get("documentos", {}).get(name)
    if not isinstance(data, dict) or not data.get("versao"):
        raise TorError(f"Referência de documento {name} ausente/sem versão.")
    p = safe_path(ws, data.get("path"))
    if not p.is_file():
        raise TorError(f"Documento {name} não existe: {p}")
    return p


def validate_human_stage_drafts(ws: Path, state: dict[str, Any]) -> None:
    """Não projeta modelos ainda incompletos na página de leitura humana."""
    for name, model_name in (("visao", "01-intencao.md"), ("especificacao", "02-especificacao.md")):
        if name not in state.get("documentos", {}):
            continue
        path = document(ws, state, name)
        model = (PACKAGE / "assets" / "modelos" / model_name).read_text(encoding="utf-8")
        markers = set(MODEL_MARKER_RE.findall(model))
        remaining = sorted(markers.intersection(MODEL_MARKER_RE.findall(path.read_text(encoding="utf-8"))))
        if remaining:
            raise TorError(f"Documento {name} ainda contém marcadores do modelo: {', '.join(remaining)}")


def approval(ws: Path, state: dict[str, Any], name: str) -> None:
    p = document(ws, state, name)
    a = state.get("aprovacoes", {}).get(name)
    if not isinstance(a, dict) or a.get("situacao") != "aprovado":
        raise TorError(f"Aprovação/autorização {name} não registrada.")
    for key in ("fonte", "responsavel", "versao", "sha256"):
        if not isinstance(a.get(key), str) or not a[key].strip():
            raise TorError(f"Falta {key} na aprovação {name}.")
    if a["versao"] != state["documentos"][name]["versao"] or a["sha256"] != digest(p):
        raise TorError(f"Documento {name} difere da versão/hash autorizada.")


def spec_requirements(ws: Path, state: dict[str, Any]) -> dict[str, str]:
    """Lê os IDs da tabela de requisitos da Spec cujo hash foi aprovado."""
    path = document(ws, state, "especificacao")
    requirements: dict[str, str] = {}
    in_section = False
    saw_header = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.casefold() == "## requisitos":
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if not in_section or not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [value.strip() for value in line.strip("|").split("|")]
        if len(cells) < 3:
            continue
        if cells[0].casefold() == "id":
            saw_header = True
            continue
        if all(set(value) <= {"-", ":", " "} for value in cells):
            continue
        if not saw_header:
            raise TorError("Tabela de requisitos da Spec sem cabeçalho ID.")
        ident = cells[0]
        if not ID_RE.fullmatch(ident) or ident in requirements:
            raise TorError(f"ID de requisito inválido/duplicado na Spec: {ident}")
        obligation = cells[2].casefold()
        aliases = {"sim": "obrigatorio", "obrigatorio": "obrigatorio",
                   "não": "opcional", "nao": "opcional", "opcional": "opcional",
                   "desejável": "opcional", "desejavel": "opcional",
                   "condicional": "condicional"}
        if obligation not in aliases:
            raise TorError(f"Obrigatoriedade inválida do requisito {ident}: {cells[2]}")
        requirements[ident] = aliases[obligation]
    if not saw_header or not requirements:
        raise TorError("Spec aprovada precisa de tabela '## Requisitos' com IDs e obrigatoriedade.")
    return requirements


def verification_ids(ws: Path, state: dict[str, Any]) -> set[str]:
    path = document(ws, state, "verificacao")
    found: set[str] = set()
    in_matrix = False
    header = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.casefold() == "## matriz":
            in_matrix = True
            continue
        if in_matrix and line.startswith("## "):
            break
        if not in_matrix or not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [value.strip() for value in line.strip("|").split("|")]
        if not cells:
            continue
        if cells[0].casefold() == "id":
            header = True
            continue
        if all(set(value) <= {"-", ":", " "} for value in cells):
            continue
        if not header or not ID_RE.fullmatch(cells[0]) or cells[0] in found:
            raise TorError("Matriz de Verificação sem cabeçalho ou com ID inválido/duplicado.")
        found.add(cells[0])
    if not header:
        raise TorError("Verificação precisa de tabela '## Matriz' com IDs.")
    return found


def validate_deliverables(ws: Path, deliverables: Any) -> None:
    if not isinstance(deliverables, list):
        raise TorError("Entregáveis devem ser uma lista.")
    for item in deliverables:
        if not isinstance(item, dict) or item.get("tipo") not in {"arquivo", "externo"}:
            raise TorError("Entregável precisa ter tipo arquivo ou externo.")
        reference = item.get("referencia")
        if not isinstance(reference, str) or not reference.strip():
            raise TorError("Entregável sem referência identificável.")
        if item["tipo"] == "arquivo" and not safe_path(ws, reference).is_file():
            raise TorError(f"Arquivo entregável não existe: {reference}")
        evidence = item.get("evidencias", [])
        if not isinstance(evidence, list):
            raise TorError("Evidências do entregável devem ser lista.")
        if item["tipo"] == "externo" and not evidence:
            raise TorError("Entregável externo exige comprovante local.")
        for value in evidence:
            if not safe_path(ws, value).is_file():
                raise TorError(f"Comprovante do entregável não existe: {value}")


def validate_decision(item: Any) -> None:
    if not isinstance(item, dict):
        raise TorError("Decisão deve ser um objeto.")
    for key in ("id", "data", "decisor", "texto", "alcance", "fonte"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise TorError(f"Decisão sem {key}.")
    if not ID_RE.fullmatch(item["id"]):
        raise TorError("ID de decisão inválido.")
    for key in ("efeito", "documento"):
        if key in item and not isinstance(item[key], str):
            raise TorError(f"Campo {key} da decisão deve ser texto.")


def read_decisions(folder: Path, ident: str) -> dict[str, Any]:
    path = folder / "decisoes.json"
    no_symlinks(path, folder.parent)
    data = read_json(path)
    if data.get("schema_version") != SCHEMA or data.get("work_id") != ident or type(data.get("revisao")) is not int or data["revisao"] < 1 or not isinstance(data.get("decisoes"), list):
        raise TorError(f"Registro de decisões incompatível: {path}")
    seen: set[str] = set()
    for item in data["decisoes"]:
        validate_decision(item)
        if item["id"] in seen:
            raise TorError(f"Decisão duplicada: {item['id']}")
        seen.add(item["id"])
    return data


def add_decision(ws: Path, ident: str, entry: dict[str, Any]) -> dict[str, Any]:
    assert_profile(ws)
    validate_decision(entry)
    with lock(system_path(ws, "escrita.lock")):
        all_states(ws)
        folder = find_work_folder(ws, ident)
        data = read_decisions(folder, ident)
        previous = next((item for item in data["decisoes"] if item["id"] == entry["id"]), None)
        if previous is not None:
            if previous == entry:
                return {"situacao": "reutilizada", "id": entry["id"], "trabalho": ident}
            raise TorError(f"ID de decisão já existe com outro conteúdo: {entry['id']}")
        history = folder / "Historico" / f"decisoes-r{data['revisao']}.json"
        no_symlinks(history, ws)
        if history.exists():
            if read_json(history) != data:
                raise TorError("Histórico de decisões desta revisão difere; recuperar antes de continuar.")
        else:
            atomic_json(history, data)
        data["decisoes"].append(entry)
        data["revisao"] += 1
        atomic_json(folder / "decisoes.json", data)
        rebuild(ws)
        return {"situacao": "registrada", "id": entry["id"], "trabalho": ident}


def validate_state(ws: Path, s: dict[str, Any]) -> None:
    if s.get("schema_version") != SCHEMA or not ID_RE.fullmatch(s.get("id", "")):
        raise TorError("ID/schema de estado inválido.")
    casa = s.get("casa")
    if (not isinstance(casa, str) or not casa or casa in {".", ".."}
            or "/" in casa or "\\" in casa or not (ws / casa).is_dir()
            or (ws / casa).is_symlink()):
        raise TorError("Casa do estado ausente ou inválida.")
    anchor = safe_path(ws / casa, s.get("ancora"))
    no_symlinks(anchor, ws)
    if not anchor.is_file():
        raise TorError("Âncora da casa ausente.")
    folders = s.get("pastas")
    if (not isinstance(folders, dict) or set(folders) != {"insumos", "producao", "pronto"}
            or any(not isinstance(name, str) for name in folders.values())
            or len(set(folders.values())) != 3):
        raise TorError("Mapa das três pastas ausente.")
    for name in folders.values():
        target = safe_path(ws / casa, name)
        no_symlinks(target, ws)
        if not target.is_dir():
            raise TorError(f"Pasta do trabalho ausente: {name}")
    for key in ("titulo", "objetivo", "responsavel", "proxima_acao"):
        if not isinstance(s.get(key), str) or not s[key].strip():
            raise TorError(f"Campo obrigatório vazio/inválido: {key}")
    if type(s.get("revisao")) is not int or s["revisao"] < 1:
        raise TorError("Revisão deve ser inteiro positivo.")
    if s.get("etapa") not in PHASES or s.get("situacao") not in STATUSES:
        raise TorError("Etapa/situação não reconhecida.")
    for key in ("documentos", "aprovacoes", "esforco"):
        if not isinstance(s.get(key), dict):
            raise TorError(f"{key} deve ser objeto.")
    automation = s.get("automacao")
    if not isinstance(automation, dict) or automation.get("situacao") not in {"pendente", "nao_aplicavel", "ativa"}:
        raise TorError("Situação de automação ausente/inválida.")
    if automation["situacao"] != "pendente" and not automation.get("fonte"):
        raise TorError("Automação ativa ou não aplicável exige fonte da decisão.")
    if automation["situacao"] == "ativa":
        evidence = automation.get("evidencias", [])
        if not isinstance(evidence, list) or not evidence or any(not safe_path(ws, value).is_file() for value in evidence):
            raise TorError("Automação ativa exige comprovante local real.")
    validate_human_stage_drafts(ws, s)
    if not isinstance(s.get("pendencias"), list) or not isinstance(s.get("criterios"), list):
        raise TorError("Pendências/critérios devem ser listas.")
    deliverables = s.get("entregaveis", [])
    validate_deliverables(ws, deliverables)
    n = s["esforco"].get("tentativas", 0)
    if type(n) is not int or n < 0:
        raise TorError("Tentativas inválidas.")
    seen: set[str] = set()
    for criterion in s["criterios"]:
        if not isinstance(criterion, dict) or not isinstance(criterion.get("id"), str) or not criterion["id"]:
            raise TorError("Critério sem ID.")
        if criterion["id"] in seen:
            raise TorError("Critério duplicado.")
        seen.add(criterion["id"])
        if criterion.get("situacao") not in CRITERIA or type(criterion.get("obrigatorio")) is not bool:
            raise TorError("Situação/obrigatoriedade do critério inválida.")
        evidence = criterion.get("evidencias", [])
        if not isinstance(evidence, list):
            raise TorError("Evidências precisam ser lista de caminhos relativos.")
        for value in evidence:
            p = safe_path(ws, value)
            if not p.is_file():
                raise TorError(f"Evidência declarada não existe: {value}")
        if criterion["situacao"] == "atendido" and not evidence:
            raise TorError("Atendimento sem evidência não é aceito nem estruturalmente.")
        if criterion["situacao"] == "nao_aplicavel" and not criterion.get("justificativa"):
            raise TorError("Não aplicável exige justificativa.")
    phase = PHASES.index(s["etapa"])
    if phase >= 1:
        approval(ws, s, "visao")
    spec_approved = s.get("aprovacoes", {}).get("especificacao", {}).get("situacao") == "aprovado"
    if phase >= 2 or spec_approved:
        approval(ws, s, "especificacao")
        requirements = spec_requirements(ws, s)
        for criterion in s["criterios"]:
            ident = criterion["id"]
            if ident not in requirements:
                raise TorError(f"Critério {ident} não consta da Spec aprovada.")
            mandatory = requirements[ident] == "obrigatorio"
            if criterion["obrigatorio"] != mandatory:
                raise TorError(f"Obrigatoriedade de {ident} difere da Spec aprovada.")
    if phase >= 3:
        approval(ws, s, "contrato")
    if s["situacao"] == "concluido":
        if automation["situacao"] == "pendente":
            raise TorError("Conclusão exige automação ativa comprovada ou não aplicável com fonte.")
        if phase < 4 or not s["criterios"]:
            raise TorError("Conclusão exige verificação e critérios.")
        if not deliverables:
            raise TorError("Conclusão exige ao menos um entregável real identificado.")
        by_id = {item["id"]: item for item in s["criterios"]}
        for ident, obligation in requirements.items():
            if obligation in {"obrigatorio", "condicional"} and ident not in by_id:
                raise TorError(f"Requisito obrigatório/condicional omitido: {ident}")
            if obligation == "obrigatorio" and by_id[ident]["situacao"] != "atendido":
                raise TorError(f"Requisito obrigatório não atendido: {ident}")
            if obligation == "condicional" and by_id[ident]["situacao"] not in {"atendido", "nao_aplicavel"}:
                raise TorError(f"Requisito condicional sem decisão: {ident}")
        covered = verification_ids(ws, s)
        if covered != set(requirements):
            raise TorError("Matriz de Verificação difere dos IDs da Especificação aprovada.")
        ready = safe_path(ws / casa, folders["pronto"]).resolve()
        for item in deliverables:
            if item["tipo"] == "arquivo" and not safe_path(ws, item["referencia"]).resolve().is_relative_to(ready):
                raise TorError("Arquivo entregável concluído precisa estar na pasta Pronto da casa.")
        if s["pendencias"]:
            raise TorError("Conclusão com pendências não resolvidas. Separe melhorias não bloqueantes em notas.")


def all_states(ws: Path, exclude: str | None = None) -> list[dict[str, Any]]:
    states = []
    seen: set[str] = set()
    for folder in sorted((ws / WORKS).iterdir()):
        if folder.is_symlink() or not folder.is_dir() or folder.name == SYSTEM:
            continue
        f = folder / "estado.json"
        if not f.exists():
            continue  # casa legada não adotada: preservar, sem criar estado paralelo
        no_symlinks(f, ws)
        s = read_json(f)
        if exclude and s.get("id") == exclude:
            continue
        validate_state(ws, s)
        if s.get("casa") != folder.name or s["id"] in seen:
            raise TorError(f"ID e pasta diferem ou ID está duplicado: {folder}")
        read_decisions(folder, s["id"])
        seen.add(s["id"])
        states.append(s)
    return states


def render_state(s: dict[str, Any]) -> str:
    return (f"# Estado - {s['id']} / {s['titulo']}\n\n"
            "Fonte canônica: `estado.json`; esta é projeção regenerável.\n\n"
            f"Revisão: {s['revisao']} | Etapa: {s['etapa']} | Situação: {s['situacao']}\n\n"
            f"Objetivo: {s['objetivo']}\n\nPróxima ação: {s['proxima_acao']}\n\n"
            "## Registro completo\n```json\n" + json.dumps(s, indent=2, ensure_ascii=False) + "\n```\n")


HTML_STYLE = """
<style>
:root{color-scheme:light dark;font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#f4f5f7;color:#192334}
*{box-sizing:border-box}body{margin:0;line-height:1.55}main{max-width:980px;margin:auto;padding:36px 20px 80px}
h1{font-size:clamp(1.8rem,4vw,2.8rem);line-height:1.2;margin:.3rem 0 1rem}h2{font-size:1.18rem;margin:0 0 .7rem}
p{margin:.45rem 0 1rem}.subtle{color:#506176}.eyebrow{text-transform:uppercase;letter-spacing:.09em;font-size:.78rem;font-weight:700;color:#415a77}
a{color:#174d9b}a:hover{text-decoration-thickness:2px}.back{display:inline-block;margin-bottom:24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin:24px 0}
.card{display:block;background:#fff;border:1px solid #dce2e9;border-radius:14px;padding:20px;color:inherit;text-decoration:none}
a.card:hover,a.card:focus-visible{border-color:#386fbc;box-shadow:0 4px 18px #1b376119}.card h2{margin:.4rem 0}.card p:last-child{margin-bottom:0}
.section{background:#fff;border:1px solid #dce2e9;border-radius:14px;padding:22px;margin:18px 0}
.meta{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.pill{background:#eaf0f7;border-radius:999px;padding:5px 11px;font-size:.85rem}
.list{padding-left:20px;margin:0}.list li+li{margin-top:10px}.decision{padding:12px 0;border-top:1px solid #e4e9ef}.decision:first-of-type{border-top:0}
.decision small{display:block;color:#506176}.empty{color:#506176;font-style:italic}footer{margin-top:28px;color:#506176;font-size:.85rem}
.stage-doc summary{font-size:1.18rem;font-weight:600;cursor:pointer}.stage-doc[open] summary{margin-bottom:16px}
.stage-doc .status{display:inline-block;margin-left:8px;font-size:.8rem;font-weight:400;color:#506176}
.markdown h3{font-size:1.1rem;margin:1.3rem 0 .45rem}.markdown h4{font-size:1rem;margin:1rem 0 .4rem}
.markdown p,.markdown ul,.markdown ol{margin:.45rem 0 1rem}.markdown blockquote{border-left:3px solid #aabbd0;margin:1rem 0;padding-left:14px}
.markdown code{background:#eaf0f7;padding:1px 4px;border-radius:4px}.markdown pre{overflow-x:auto;background:#eaf0f7;padding:12px;border-radius:8px}
.table-wrap{overflow-x:auto;margin:12px 0}.markdown table{border-collapse:collapse;width:100%;min-width:560px;font-size:.9rem}
.markdown th,.markdown td{text-align:left;vertical-align:top;border-bottom:1px solid #dce2e9;padding:8px}.markdown th{background:#f1f5f9}
@media(prefers-color-scheme:dark){:root{background:#111820;color:#eaf0f8}.subtle,.empty,footer,.decision small{color:#aabbd0}.eyebrow{color:#a9c9f2}a{color:#9cc8ff}.card,.section{background:#1b2530;border-color:#364658}.pill{background:#2a3b4f}.decision{border-color:#364658}a.card:hover,a.card:focus-visible{border-color:#83b4f4;box-shadow:none}}
@media(prefers-color-scheme:dark){.stage-doc .status{color:#aabbd0}.markdown code,.markdown pre{background:#2a3b4f}.markdown th{background:#273647}.markdown th,.markdown td{border-color:#364658}}
</style>"""


def h(value: Any) -> str:
    return html.escape(str(value), quote=True)


def html_page(title: str, content: str) -> str:
    return ('<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{h(title)} · TOR</title>{HTML_STYLE}</head><body><main>{content}</main></body></html>\n')


def inline_markdown(value: str) -> str:
    """Formatação pequena e segura para os modelos TOR, sem executar HTML da fonte."""
    escaped = h(value)
    def replace_link(match: re.Match[str]) -> str:
        label, target = match.group(1), match.group(2)
        if target.startswith(("https://", "http://")):
            return f'<a href="{target}" rel="noopener noreferrer">{label}</a>'
        return label
    escaped = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_link, escaped)
    escaped = re.sub(r'`([^`]+)`', lambda m: f'<code>{m.group(1)}</code>', escaped)
    return re.sub(r'\*\*(.+?)\*\*', lambda m: f'<strong>{m.group(1)}</strong>', escaped)


def render_markdown_for_human(source: str) -> str:
    """Renderiza títulos, parágrafos, listas, tabelas e código dos documentos de etapa."""
    lines = source.splitlines()
    output: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line in {"---", "***"}:
            output.append("<hr>")
            i += 1
            continue
        if line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            output.append(f'<pre><code>{h(chr(10).join(code))}</code></pre>')
            i += 1 if i < len(lines) else 0
            continue
        heading = re.match(r'^(#{1,4})\s+(.+)$', line)
        if heading:
            level = min(len(heading.group(1)) + 2, 6)
            output.append(f'<h{level}>{inline_markdown(heading.group(2))}</h{level}>')
            i += 1
            continue
        if line.startswith("|") and line.endswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                cells = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
                if not all(set(cell) <= {"-", ":", " "} for cell in cells):
                    rows.append(cells)
                i += 1
            if rows:
                width = len(rows[0])
                header = "".join(f'<th scope="col">{inline_markdown(cell)}</th>' for cell in rows[0])
                body = "".join('<tr>' + "".join(f'<td>{inline_markdown(cell)}</td>' for cell in (row + [""] * width)[:width]) + '</tr>' for row in rows[1:])
                output.append(f'<div class="table-wrap"><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        bullet = re.match(r'^([-*]|\d+\.)\s+(.+)$', line)
        if bullet:
            ordered = bullet.group(1).endswith(".")
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines):
                match = re.match(r'^([-*]|\d+\.)\s+(.+)$', lines[i].strip())
                if not match or match.group(1).endswith(".") != ordered:
                    break
                items.append(f'<li>{inline_markdown(match.group(2))}</li>')
                i += 1
            output.append(f'<{tag}>{"".join(items)}</{tag}>')
            continue
        if line.startswith("> "):
            quoted = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                quoted.append(lines[i].strip()[2:])
                i += 1
            output.append(f'<blockquote>{inline_markdown(" ".join(quoted))}</blockquote>')
            continue
        paragraph = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{1,4}\s|[-*]\s|\d+\.\s|\||```|>\s)', lines[i].strip()):
            paragraph.append(lines[i].strip())
            i += 1
        output.append(f'<p>{inline_markdown(" ".join(paragraph))}</p>')
    return "".join(output)


def render_stage_document(ws: Path, state: dict[str, Any], name: str, label: str) -> str:
    if name not in state.get("documentos", {}):
        return ""
    path = document(ws, state, name)
    no_symlinks(path, ws)
    approved = state.get("aprovacoes", {}).get(name, {}).get("situacao") == "aprovado"
    if approved:
        approval(ws, state, name)
    version = state["documentos"][name]["versao"]
    status = "Aprovada" if approved else "Proposta · sem aceite"
    current = {"visao": "visao", "especificacao": "especificacao"}[name] == state["etapa"]
    opened = " open" if current else ""
    body = render_markdown_for_human(path.read_text(encoding="utf-8"))
    return (f'<details class="section stage-doc"{opened}><summary>{h(label)}'
            f'<span class="status">Versão {h(version)} · {h(status)}</span></summary>'
            f'<div class="markdown">{body}</div></details>')


def render_panel(summaries: list[dict[str, Any]]) -> str:
    cards = []
    for s in summaries:
        href = h(quote(s["pagina"], safe="/"))
        decision_text = s["ultima_decisao"] or ""
        preview = decision_text[:107].rstrip() + "…" if len(decision_text) > 110 else decision_text
        decision_summary = (f'<p><strong>Última decisão:</strong> {h(preview)}</p>'
                            if s["quantidade_decisoes"] else '')
        cards.append(f'<a class="card" href="{href}"><span class="eyebrow">{h(s["id"])}</span>'
                     f'<h2>{h(s["titulo"])}</h2><div class="meta"><span class="pill">{h(PHASE_LABELS[s["etapa"]])}</span>'
                     f'<span class="pill">{h(STATUS_LABELS[s["situacao"]])}</span></div>'
                     f'<p><strong>Próxima ação:</strong> {h(s["proxima_acao"])}</p>{decision_summary}</a>')
    body = ('<header><div class="eyebrow">TOR · Panorama geral</div><h1>Meus trabalhos</h1>'
            '<p class="subtle">Escolha um trabalho para ver sua situação, entregas e decisões.</p></header>'
            + (f'<div class="grid">{"".join(cards)}</div>' if cards else '<section class="section"><p class="empty">Nenhum trabalho foi criado ainda.</p></section>')
            + '<footer>Esta página é gerada a partir dos registros dos trabalhos; não é a fonte das decisões.</footer>')
    return html_page("Meus trabalhos", body)


def render_work_page(ws: Path, s: dict[str, Any], decisions: dict[str, Any]) -> str:
    stage_documents = (render_stage_document(ws, s, "visao", "Intenção")
                       + render_stage_document(ws, s, "especificacao", "Especificação"))
    delivery_items = []
    for item in s.get("entregaveis", []):
        label = h(Path(item["referencia"]).name if item["tipo"] == "arquivo" else item["referencia"])
        if item["tipo"] == "arquivo":
            href = h("../" + quote(item["referencia"], safe="/"))
            delivery_items.append(f'<li><a href="{href}">{label}</a></li>')
        else:
            delivery_items.append(f'<li>{label} <span class="subtle">(resultado externo; veja o comprovante)</span></li>')
    deliveries = f'<ul class="list">{"".join(delivery_items)}</ul>' if delivery_items else '<p class="empty">Ainda não há entregáveis registrados.</p>'
    pending = (f'<ul class="list">{"".join(f"<li>{h(item)}</li>" for item in s["pendencias"])}</ul>'
               if s["pendencias"] else '<p class="empty">Nenhuma pendência registrada.</p>')
    rows = []
    for item in reversed(decisions["decisoes"]):
        rows.append(f'<div class="decision"><strong>{h(item["texto"])}</strong>'
                    f'<small>{h(item["data"])} · {h(item["decisor"])} · {h(item["id"])}</small>'
                    f'<p><strong>Alcance:</strong> {h(item["alcance"])}</p>'
                    f'<p><strong>Fonte:</strong> {h(item["fonte"])}</p>'
                    + (f'<p><strong>Efeito:</strong> {h(item["efeito"])}</p>' if item.get("efeito") else '') + '</div>')
    decision_html = "".join(rows) if rows else '<p class="empty">Nenhuma decisão registrada ainda.</p>'
    content = (f'<a class="back" href="../{PANEL}">← Todos os trabalhos</a>'
               f'<header><div class="eyebrow">Estado do trabalho · {h(s["id"])}</div><h1>{h(s["titulo"])}</h1>'
               f'<p class="subtle">{h(s["objetivo"])}</p><div class="meta">'
               f'<span class="pill">Etapa: {h(PHASE_LABELS[s["etapa"]])}</span>'
               f'<span class="pill">Situação: {h(STATUS_LABELS[s["situacao"]])}</span>'
               f'<span class="pill">Revisão {h(s["revisao"])}</span></div></header>'
               f'<section class="section"><h2>Próxima ação</h2><p>{h(s["proxima_acao"])}</p></section>'
               + stage_documents
               + f'<section class="section"><h2>Entregáveis</h2>{deliveries}</section>'
               f'<section class="section"><h2>Decisões</h2>{decision_html}</section>'
               f'<section class="section"><h2>Pendências</h2>{pending}</section>'
               '<footer>Esta página é gerada dos registros do trabalho. Os documentos detalhados permanecem com os agentes.</footer>')
    return html_page(s["titulo"], content)


def rebuild(ws: Path) -> dict[str, Any]:
    states = all_states(ws)
    summaries = []
    for s in states:
        folder = find_work_folder(ws, s["id"])
        decisions = read_decisions(folder, s["id"])
        atomic_text(folder / "estado.md", render_state(s))
        atomic_text(folder / "index.html", render_work_page(ws, s, decisions))
        relative = folder.name
        summaries.append({k: s[k] for k in ("id", "titulo", "etapa", "situacao", "revisao", "proxima_acao")}
                         | {"estado": f"{relative}/estado.json", "pagina": f"{relative}/index.html",
                            "quantidade_decisoes": len(decisions["decisoes"]),
                            "ultima_decisao": decisions["decisoes"][-1]["texto"] if decisions["decisoes"] else None})
    result = {"schema_version": SCHEMA, "atualizado_em": now(), "escopo": str(ws),
              "fonte": "estados individuais; índice derivado", "trabalhos": summaries}
    atomic_json(system_path(ws, GENERAL), result)
    atomic_text(ws / PANEL, render_panel(summaries))
    return result


def adopt_work(ws: Path, folder: Path, ident: str, title: str, objective: str,
               anchor_name: str | None = None, folder_names: dict[str, str] | None = None) -> dict[str, Any]:
    profile = assert_profile(ws)
    if not ID_RE.fullmatch(ident):
        raise TorError("ID inválido; usar letras, números, hífen ou sublinhado.")
    folder = folder.expanduser()
    if folder.is_symlink() or folder.resolve().parent != ws or not folder.is_dir() or folder.name == SYSTEM:
        raise TorError("A casa indicada precisa existir diretamente na raiz de trabalhos.")
    folder = folder.resolve()
    expected_anchor = f"Ancora - {folder.name}.md" if profile["profile"] == "dellos" else "Estado.md"
    if profile["profile"] == "dellos" and anchor_name not in (None, expected_anchor):
        raise TorError("Casa DellOS exige a âncora canônica.")
    anchor_name = anchor_name or expected_anchor
    anchor = safe_path(folder, anchor_name)
    if not anchor.is_file() or anchor.is_symlink():
        raise TorError(f"Registro do trabalho ausente: {anchor}")
    folders = folder_names or ({"insumos": "A - Insumos", "producao": "B - Em Produção", "pronto": "C - Pronto"}
                               if profile["profile"] == "dellos" else
                               {"insumos": "Insumos", "producao": "Em Producao", "pronto": "Pronto"})
    for name in folders.values():
        target = safe_path(folder, name)
        no_symlinks(target, ws)
        if not target.is_dir():
            raise TorError(f"Pasta {name} ausente; informar os nomes reais antes de adotar.")
    for name in ("estado.json", "decisoes.json", "estado.md", "index.html"):
        if (folder / name).exists() or (folder / name).is_symlink():
            raise TorError(f"Casa já tem {name}; reconciliar antes de adotar.")
    with lock(system_path(ws, "escrita.lock")):
        existing = all_states(ws)
        if any(item["id"] == ident or item["casa"] == folder.name for item in existing):
            raise TorError("Trabalho já adotado; retomar, não substituir.")
        s: dict[str, Any] = {"schema_version": SCHEMA, "id": ident, "casa": folder.name,
            "ancora": anchor_name, "pastas": folders,
            "titulo": title, "objetivo": objective, "revisao": 1, "etapa": "visao",
            "situacao": "em_preparacao", "responsavel": "agente_da_sessao", "documentos": {},
            "aprovacoes": {}, "criterios": [], "entregaveis": [], "pendencias": [],
            "proxima_acao": "Esclarecer e confirmar a Intenção com uma pergunta por vez.",
            "esforco": {"tentativas": 0, "custo": "nao_medido"}, "notas": [],
            "automacao": {"situacao": "pendente"},
            "criado_em": now(), "atualizado_em": now()}
        validate_state(ws, s)
        atomic_json(folder / "decisoes.json", {"schema_version": SCHEMA, "work_id": ident,
                                                 "revisao": 1, "decisoes": []})
        atomic_json(folder / "estado.json", s)
        rebuild(ws)
        return s


def approved_version_changed(ws: Path, before: dict[str, Any], after: dict[str, Any], name: str) -> bool:
    old_approval = before.get("aprovacoes", {}).get(name)
    if not isinstance(old_approval, dict) or old_approval.get("situacao") != "aprovado":
        return False
    old_document = before.get("documentos", {}).get(name, {})
    new_approval = after.get("aprovacoes", {}).get(name, {})
    new_document = after.get("documentos", {}).get(name, {})
    changed = old_approval != new_approval or old_document != new_document
    if not changed:
        return False
    approval(ws, before, name)  # a versão anterior precisa continuar recuperável
    if (not isinstance(new_approval, dict) or new_approval.get("situacao") != "aprovado"
            or not isinstance(new_document, dict)
            or new_approval.get("versao") == old_approval.get("versao")
            or new_approval.get("sha256") == old_approval.get("sha256")
            or new_document.get("path") == old_document.get("path")):
        raise TorError(f"Mudança de {name} exige documento versionado em novo caminho e nova aprovação.")
    return True


def update_work(ws: Path, ident: str, expected: int, changes: dict[str, Any]) -> dict[str, Any]:
    assert_profile(ws)
    if not ID_RE.fullmatch(ident) or set(changes) - EDITABLE:
        raise TorError("ID ou campos de atualização inválidos; ID/revisão não são editáveis.")
    with lock(system_path(ws, "escrita.lock")):
        all_states(ws, exclude=ident)
        path = find_work_folder(ws, ident) / "estado.json"
        no_symlinks(path, ws)
        s = read_json(path)
        if s.get("id") != ident:
            raise TorError("ID do estado não coincide com a casa do trabalho.")
        if s["revisao"] != expected:
            raise TorError(f"Conflito de revisão: esperada {expected}, atual {s['revisao']}. Releia e reconcilie.")
        proposed = copy.deepcopy(s)
        proposed.update(changes)
        proposed["revisao"] += 1
        proposed["atualizado_em"] = now()
        material = {"objetivo", "documentos", "aprovacoes", "criterios", "entregaveis"}
        if s.get("situacao") == proposed.get("situacao") == "concluido" and material.intersection(changes):
            raise TorError("Trabalho concluído exige reabertura antes de alterar objetivo, referências, critérios ou entregáveis.")
        vision_changed = approved_version_changed(ws, s, proposed, "visao")
        spec_changed = approved_version_changed(ws, s, proposed, "especificacao")
        if s.get("objetivo") != proposed.get("objetivo") and s.get("aprovacoes", {}).get("visao", {}).get("situacao") == "aprovado":
            if not vision_changed:
                raise TorError("Mudar objetivo aprovado exige nova versão da Intenção e decisão registrada.")
            if s.get("aprovacoes", {}).get("especificacao", {}).get("situacao") == "aprovado" and not spec_changed:
                raise TorError("Mudar objetivo aprovado exige reconciliar a Especificação aprovada.")
        validate_state(ws, proposed)
        if proposed["esforco"].get("tentativas", 0) < s["esforco"].get("tentativas", 0):
            raise TorError("Retomada/atualização não pode zerar tentativas acumuladas.")
        history = path.parent / "Historico" / f"estado-r{s['revisao']}.json"
        no_symlinks(history, ws)
        if history.exists():
            if read_json(history) != s:
                raise TorError("Histórico dessa revisão difere: revisão de recuperação necessária.")
        else:
            atomic_json(history, s)
        atomic_json(path, proposed)
        rebuild(ws)
        return proposed


POSITION_FILE = "posicao.json"
POSITION_BAR = 12
EXECUTOR_STATES = {"trabalhando": "trabalhando", "aguardando": "aguardando", "parada": "parada",
                   "fora_do_ar": "fora do ar", "nao_observado": "não observado"}
OFFSET_RE = re.compile(r"([+-])(\d{2}):(\d{2})\Z")


def one_line_text(value: Any, label: str, required: bool = True) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()):
        raise TorError(f"Posição: campo {label} precisa ser texto não vazio.")
    return re.sub(r"\s+", " ", value).strip()


def position_offset(raw: str) -> timezone:
    match = OFFSET_RE.fullmatch(raw)
    if not match:
        raise TorError("Fuso inválido; usar +HH:MM ou -HH:MM.")
    sign = -1 if match.group(1) == "-" else 1
    return timezone(sign * timedelta(hours=int(match.group(2)), minutes=int(match.group(3))))


def position_scoreboard(ws: Path, s: dict[str, Any]) -> dict[str, Any]:
    """Placar só a partir da Especificação aceita e de critérios com prova no estado."""
    spec = s.get("aprovacoes", {}).get("especificacao", {})
    if not isinstance(spec, dict) or spec.get("situacao") != "aprovado":
        return {"prontos": None, "total": None, "ids_prontos": [], "ids_pendentes": [], "nao_aplicaveis": [],
                "fonte": "sem Especificação aceita; nenhum requisito para contar"}
    approval(ws, s, "especificacao")
    requirements = spec_requirements(ws, s)
    by_id = {item["id"]: item for item in s.get("criterios", [])}
    done = [i for i in requirements if by_id.get(i, {}).get("situacao") == "atendido" and by_id[i].get("evidencias")]
    out = [i for i in requirements if by_id.get(i, {}).get("situacao") == "nao_aplicavel"]
    pending = [i for i in requirements if i not in done and i not in out]
    return {"prontos": len(done), "total": len(requirements) - len(out), "ids_prontos": done,
            "ids_pendentes": pending, "nao_aplicaveis": out,
            "fonte": (f"requisitos com prova no estado.json (revisão {s['revisao']}) contra a "
                      f"Especificação versão {s['documentos']['especificacao']['versao']}")}


def position_bar(done: int, total: int) -> str:
    filled = 0 if total <= 0 else (POSITION_BAR * done) // total
    return "█" * filled + "░" * (POSITION_BAR - filled)


def read_observation(data: dict[str, Any]) -> dict[str, Any]:
    executors = data.get("executores", [])
    if not isinstance(executors, list):
        raise TorError("Posição: executores precisa ser lista.")
    seen: set[str] = set()
    clean_executors = []
    for item in executors:
        if not isinstance(item, dict):
            raise TorError("Posição: cada executor precisa ser objeto.")
        name = one_line_text(item.get("nome"), "executores.nome")
        if name in seen:
            raise TorError(f"Posição: executor repetido: {name}")
        seen.add(name)
        if item.get("estado") not in EXECUTOR_STATES:
            raise TorError(f"Posição: estado do executor {name} fora do vocabulário: {sorted(EXECUTOR_STATES)}")
        clean_executors.append({"nome": name, "estado": item["estado"],
                                "faz": one_line_text(item.get("faz"), f"executores[{name}].faz"),
                                "fonte": one_line_text(item.get("fonte"), f"executores[{name}].fonte (de onde o estado foi observado)")})
    waiting = data.get("espera_de_fora", [])
    if not isinstance(waiting, list):
        raise TorError("Posição: espera_de_fora precisa ser lista.")
    label = one_line_text(data.get("rotulo_executores"), "rotulo_executores", required=False) or "Sessões"
    return {"agora": one_line_text(data.get("agora"), "agora"),
            "depois": one_line_text(data.get("depois"), "depois"),
            "executores": clean_executors,
            "espera_de_fora": [one_line_text(v, "espera_de_fora") for v in waiting],
            "preciso_de_voce": one_line_text(data.get("preciso_de_voce"), "preciso_de_voce", required=False),
            "por_que_placar_parado": one_line_text(data.get("por_que_placar_parado"), "por_que_placar_parado", required=False),
            "rotulo_executores": label}


def position_changes(previous: dict[str, Any] | None, current: dict[str, Any], reason: str) -> list[str]:
    if previous is None:
        return ["Primeira posição deste trabalho; ainda não há com o que comparar."]
    lines: list[str] = []
    before_done, before_total = previous.get("prontos"), previous.get("total")
    done, total = current["prontos"], current["total"]
    if done is not None and before_done is not None and done == before_done and total == before_total:
        if not reason:
            raise TorError("Placar não andou desde a última posição: informar por_que_placar_parado em uma frase.")
        lines.append(f"Placar parado em {done} de {total}: {reason}")
    elif (done, total) != (before_done, before_total):
        new_ids = [i for i in current["ids_prontos"] if i not in previous.get("ids_prontos", [])]
        lost = [i for i in previous.get("ids_prontos", []) if i not in current["ids_prontos"]]
        detail = []
        if new_ids:
            detail.append("com prova nova: " + ", ".join(new_ids))
        if lost:
            detail.append("perdeu prova: " + ", ".join(lost))
        fmt = lambda d, t: "sem placar" if d is None else f"{d} de {t}"
        lines.append(f"Placar: {fmt(before_done, before_total)} → {fmt(done, total)}"
                     + (f" ({'; '.join(detail)})" if detail else ""))
    for key, label in (("agora", "Agora"), ("depois", "Depois")):
        if previous.get(key) != current[key]:
            lines.append(f"{label}: {previous.get(key) or '(vazio)'} → {current[key]}")
    old = {e["nome"]: e for e in previous.get("executores", []) if isinstance(e, dict) and "nome" in e}
    for item in current["executores"]:
        before = old.pop(item["nome"], None)
        state = EXECUTOR_STATES[item["estado"]]
        if before is None:
            lines.append(f"{item['nome']}: entrou ({state})")
        elif before.get("estado") != item["estado"]:
            lines.append(f"{item['nome']}: {EXECUTOR_STATES.get(before.get('estado'), before.get('estado'))} → {state}")
        elif before.get("faz") != item["faz"]:
            lines.append(f"{item['nome']}: {before.get('faz')} → {item['faz']}")
    for name in old:
        lines.append(f"{name}: saiu da lista")
    before_wait = previous.get("espera_de_fora", [])
    for item in current["espera_de_fora"]:
        if item not in before_wait:
            lines.append(f"Espera de fora nova: {item}")
    for item in before_wait:
        if item not in current["espera_de_fora"]:
            lines.append(f"Não espera mais: {item}")
    return lines or ["Nada mudou desde a última posição."]


def render_position(s: dict[str, Any], current: dict[str, Any], changes: list[str],
                    previous_moment: str | None, tz: timezone) -> str:
    def clock(moment: str) -> str:
        stamp = datetime.fromisoformat(moment).astimezone(tz).strftime("%d/%m %H:%M")
        return stamp + (" UTC" if tz.utcoffset(None).total_seconds() == 0 else "")
    lines = [f"Posição: {s['titulo']}"]
    if current["prontos"] is None:
        lines.append("Placar: ainda sem Especificação aceita; não há requisito para contar.")
    else:
        extra = f" ({len(current['nao_aplicaveis'])} não se aplica)" if current["nao_aplicaveis"] else ""
        lines.append(f"{current['prontos']} de {current['total']} prontos  {position_bar(current['prontos'], current['total'])}{extra}")
    lines.append(f"Fonte: {current['fonte_placar']}.")
    lines += ["", f"Agora: {current['agora']}", f"Depois: {current['depois']}", ""]
    since = f" ({clock(previous_moment)})" if previous_moment else ""
    lines.append(f"O que mudou desde a última{since}:")
    lines += [f"- {item}" for item in changes]
    if current["executores"]:
        lines += ["", f"{current['rotulo_executores']}:"]
        lines += [f"- {e['nome']}: {EXECUTOR_STATES[e['estado']]}, {e['faz']}" for e in current["executores"]]
    if current["espera_de_fora"]:
        lines += ["", "Esperando de fora:"] + [f"- {item}" for item in current["espera_de_fora"]]
    need = current["preciso_de_voce"]
    lines += ["", f"**Preciso de você:** {need}" if need else "**Não preciso de nada seu agora.**"]
    return "\n".join(lines) + "\n"


def position(ws: Path, ident: str, observation: dict[str, Any], tz: timezone = timezone.utc,
             save: bool = True) -> dict[str, Any]:
    """Monta a posição curta e compara com a última entregue; não altera estado nem aceite."""
    assert_profile(ws)
    obs = read_observation(observation)
    folder = find_work_folder(ws, ident)
    s = read_json(folder / "estado.json")
    validate_state(ws, s)
    board = position_scoreboard(ws, s)
    snapshot_path = folder / POSITION_FILE
    no_symlinks(snapshot_path, ws)
    previous = None
    if snapshot_path.exists():
        previous = read_json(snapshot_path)
        if previous.get("schema_version") != SCHEMA or previous.get("work_id") != ident:
            raise TorError(f"{POSITION_FILE} pertence a outro trabalho ou formato; preservar e conferir antes de comparar.")
    current = {"prontos": board["prontos"], "total": board["total"], "ids_prontos": board["ids_prontos"],
               "ids_pendentes": board["ids_pendentes"], "nao_aplicaveis": board["nao_aplicaveis"],
               "fonte_placar": board["fonte"], **obs}
    changes = position_changes(previous, current, obs["por_que_placar_parado"])
    moment = now()
    text = render_position(s, current, changes, previous.get("momento") if previous else None, tz)
    snapshot = {"schema_version": SCHEMA, "work_id": ident, "momento": moment,
                "revisao_estado": s["revisao"],
                "versao_especificacao": s.get("documentos", {}).get("especificacao", {}).get("versao"),
                **{k: current[k] for k in ("prontos", "total", "ids_prontos", "nao_aplicaveis", "agora",
                                           "depois", "executores", "espera_de_fora", "preciso_de_voce")},
                "fonte": "instantâneo da última posição entregue; não governa etapa, aceite nem placar"}
    if save:
        with lock(system_path(ws, "escrita.lock")):
            atomic_json(snapshot_path, snapshot)
    return {"situacao": "posicao_gravada" if save else "posicao_sem_gravar", "trabalho": ident,
            "placar": {k: board[k] for k in ("prontos", "total", "ids_prontos", "ids_pendentes", "nao_aplicaveis", "fonte")},
            "mudancas": changes, "texto": text,
            "limite": "Placar conta só critérios com prova no estado; executores e linhas Agora/Depois vêm da observação informada."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inspect", help="Diagnóstico sem escrita")
    p.add_argument("--workspace", required=True); p.add_argument("--host", default="desconhecido")
    p = sub.add_parser("init", help="Preparar estado sobre raiz de trabalhos existente")
    p.add_argument("--workspace", required=True); p.add_argument("--host", default="desconhecido")
    p.add_argument("--profile", required=True, choices=("dellos", "portable"))
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("install", help="Instalar arquivos para Codex e preparar workspace")
    p.add_argument("--workspace", required=True); p.add_argument("--scope", choices=("project", "user"), default="project")
    p.add_argument("--profile", required=True, choices=("dellos", "portable"))
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("adopt", help="Ligar estado TOR a uma casa existente sem criar outra")
    p.add_argument("--workspace", required=True); p.add_argument("--id", required=True)
    p.add_argument("--work", required=True)
    p.add_argument("--anchor", help="Âncora existente relativa à casa; fora do DellOS pode ter outro nome")
    p.add_argument("--insumos-dir"); p.add_argument("--producao-dir"); p.add_argument("--pronto-dir")
    p.add_argument("--title", required=True); p.add_argument("--objective", required=True)
    p = sub.add_parser("update")
    p.add_argument("--workspace", required=True); p.add_argument("--id", required=True)
    p.add_argument("--expected-revision", type=int, required=True); p.add_argument("--patch", required=True)
    p = sub.add_parser("decision", help="Registrar uma decisão no trabalho e atualizar as páginas")
    p.add_argument("--workspace", required=True); p.add_argument("--id", required=True)
    p.add_argument("--input", required=True, help="Arquivo JSON com uma decisão")
    p = sub.add_parser("posicao", help="Montar a posição curta do trabalho e comparar com a última entregue")
    p.add_argument("--workspace", required=True); p.add_argument("--id", required=True)
    p.add_argument("--observacao", required=True, help="JSON com agora, depois, executores observados e pendências")
    p.add_argument("--fuso", default="+00:00", help="Fuso da pessoa para mostrar horários; escrever junto: --fuso=-03:00")
    p.add_argument("--sem-gravar", action="store_true", help="Prévia sem atualizar posicao.json")
    p.add_argument("--so-texto", action="store_true", help="Imprimir só o texto pronto para o chat")
    for name in ("reconcile", "check"):
        p = sub.add_parser(name); p.add_argument("--workspace", required=True)
    sub.add_parser("check-package")
    p = sub.add_parser("pack"); p.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        if args.cmd == "check-package":
            m = validate_package(); result = {"situacao": "estrutura_integra", "arquivos": len(m["files"]),
                    "limite": "Não comprova comportamento do agente nem instalação."}
        elif args.cmd == "pack":
            m = validate_package(); output = Path(args.output).expanduser().resolve()
            if output.is_relative_to(PACKAGE):
                raise TorError("Saída do ZIP precisa ficar fora do pacote.")
            if output.exists():
                raise TorError("Saída já existe; não sobrescrever.")
            output.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED) as z:
                for name in sorted(m["files"]):
                    z.write(PACKAGE / name, "conduzir-trabalho/" + name)
                z.write(PACKAGE / "manifest.json", "conduzir-trabalho/manifest.json")
            result = {"arquivo": str(output), "sha256": digest(output), "fonte": "lista permitida do manifesto"}
        else:
            ws = workspace(args.workspace)
            if args.cmd == "inspect":
                result = inspect(ws, args.host)
            elif args.cmd == "init":
                result = initialize(ws, args.host, args.profile) if args.apply else inspect(ws, args.host)
            elif args.cmd == "install":
                result = install(ws, args.scope, args.apply, args.profile)
            elif args.cmd == "adopt":
                names = ({"insumos": args.insumos_dir, "producao": args.producao_dir, "pronto": args.pronto_dir}
                         if all((args.insumos_dir, args.producao_dir, args.pronto_dir)) else None)
                if any((args.insumos_dir, args.producao_dir, args.pronto_dir)) and names is None:
                    raise TorError("Informar as três pastas reais juntas.")
                result = adopt_work(ws, Path(args.work), args.id, args.title, args.objective, args.anchor, names)
            elif args.cmd == "update":
                result = update_work(ws, args.id, args.expected_revision, read_json(Path(args.patch)))
            elif args.cmd == "decision":
                result = add_decision(ws, args.id, read_json(Path(args.input)))
            elif args.cmd == "posicao":
                result = position(ws, args.id, read_json(Path(args.observacao)),
                                  position_offset(args.fuso), not args.sem_gravar)
                if args.so_texto:
                    print(result["texto"], end="")
                    return 0
            elif args.cmd == "reconcile":
                assert_profile(ws)
                with lock(system_path(ws, "escrita.lock")):
                    result = rebuild(ws)
            else:
                assert_profile(ws)
                states = all_states(ws)
                general = read_json(system_path(ws, GENERAL))
                expected = []
                for s in states:
                    folder = find_work_folder(ws, s["id"])
                    decisions = read_decisions(folder, s["id"])
                    relative = folder.name
                    expected.append({k: s[k] for k in ("id", "titulo", "etapa", "situacao", "revisao", "proxima_acao")}
                                    | {"estado": f"{relative}/estado.json", "pagina": f"{relative}/index.html",
                                       "quantidade_decisoes": len(decisions["decisoes"]),
                                       "ultima_decisao": decisions["decisoes"][-1]["texto"] if decisions["decisoes"] else None})
                if general.get("schema_version") != SCHEMA or general.get("escopo") != str(ws) or general.get("trabalhos") != expected:
                    raise TorError("Índice geral defasado: reconcile antes de retomar.")
                for s in states:
                    folder = find_work_folder(ws, s["id"])
                    if (folder / "estado.md").read_text(encoding="utf-8") != render_state(s):
                        raise TorError("Projeção individual defasada: reconcile.")
                    if (folder / "index.html").read_text(encoding="utf-8") != render_work_page(ws, s, read_decisions(folder, s["id"])):
                        raise TorError("Página do trabalho defasada: reconcile.")
                if (ws / PANEL).read_text(encoding="utf-8") != render_panel(expected):
                    raise TorError("Painel geral defasado: reconcile.")
                result = {"situacao": "coerente_estruturalmente", "trabalhos": len(states),
                          "limite": "Conferir conteúdo, cobertura de Spec e evidências por agente/revisor."}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (TorError, OSError, ValueError, TypeError, KeyError) as e:
        print(json.dumps({"erro": str(e), "situacao": "nao_concluido"}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
