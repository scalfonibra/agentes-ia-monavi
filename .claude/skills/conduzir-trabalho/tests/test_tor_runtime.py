"""Regressões de estado e segurança. Aceites aqui são fixtures sintéticas."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
SCRIPT = PACKAGE / "scripts" / "tor_runtime.py"
spec = importlib.util.spec_from_file_location("tor_runtime", SCRIPT)
tor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tor)
structure_spec = importlib.util.spec_from_file_location("tor_structure", PACKAGE / "scripts" / "tor.py")
structure = importlib.util.module_from_spec(structure_spec)
structure_spec.loader.exec_module(structure)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tor-101-")
        self.addCleanup(self.temp.cleanup)
        self.ws = Path(self.temp.name) / "Trabalhos"
        self.ws.mkdir()
        self.work = self.ws / "Exemplo"
        self.work.mkdir()
        (self.work / "Estado.md").write_text("# Exemplo\n", encoding="utf-8")
        for name in ("Insumos", "Em Producao", "Pronto"):
            (self.work / name).mkdir()

    def adopt(self):
        tor.initialize(self.ws, "host_sintetico", "portable")
        return tor.adopt_work(self.ws, self.work, "EX-1", "Exemplo", "Resultado de teste")

    def documents(self):
        contents = {
            "visao": "# Intenção sintética\nResultado de teste.\n",
            "especificacao": ("# Especificação sintética\n\n## Requisitos\n"
                              "| ID | Exigência | Obrigatório? | Critério | Evidência |\n"
                              "| --- | --- | --- | --- | --- |\n"
                              "| R1 | Entrega | Sim | Arquivo presente | Arquivo |\n"),
            "contrato": "# Contrato sintético\nReutilizar a casa; criar o arquivo de prova.\n",
            "verificacao": ("# Verificação sintética\n\n## Matriz\n"
                            "| ID | Exigido | Realizado | Evidência | Método | Situação | Limite |\n"
                            "| --- | --- | --- | --- | --- | --- | --- |\n"
                            "| R1 | Arquivo | Arquivo | prova.md | Leitura | Atendido | Nenhum |\n"),
        }
        docs, approvals = {}, {}
        for name, content in contents.items():
            path = self.work / "Em Producao" / f"{name}.md"
            path.write_text(content, encoding="utf-8")
            docs[name] = {"path": f"Exemplo/Em Producao/{name}.md", "versao": "fixture-1"}
            if name != "verificacao":
                approvals[name] = {"situacao": "aprovado", "versao": "fixture-1", "sha256": tor.digest(path),
                                   "fonte": "aceite sintético desta suíte", "responsavel": "AVALIADOR_SINTETICO"}
        return docs, approvals

    def completion(self, docs, approvals):
        artifact = self.work / "Pronto" / "prova.md"
        artifact.write_text("# Prova sintética\n", encoding="utf-8")
        reference = "Exemplo/Pronto/prova.md"
        return {"etapa": "verificacao", "situacao": "concluido", "documentos": docs,
                "aprovacoes": approvals, "criterios": [{"id": "R1", "obrigatorio": True,
                "situacao": "atendido", "evidencias": [reference]}],
                "entregaveis": [{"tipo": "arquivo", "referencia": reference}],
                "automacao": {"situacao": "nao_aplicavel", "fonte": "pedido pontual sintético"}}

    def test_existing_root_and_house_are_preserved(self):
        before = (self.work / "Estado.md").read_bytes()
        tor.initialize(self.ws, "host_sintetico", "portable")
        self.assertEqual(tor.all_states(self.ws), [])
        self.assertEqual(before, (self.work / "Estado.md").read_bytes())
        self.assertEqual(tor.initialize(self.ws, "outro_host", "portable")["situacao"], "reutilizado")
        self.assertEqual(before, (self.work / "Estado.md").read_bytes())

    def test_adopt_and_resume_from_own_state(self):
        self.adopt()
        self.assertEqual(tor.read_json(self.work / "estado.json")["ancora"], "Estado.md")
        self.assertEqual(tor.read_json(self.ws / "Sistema TOR" / "estado-geral.json")["trabalhos"][0]["id"], "EX-1")
        self.assertTrue((self.ws / "Painel.html").is_file())
        self.assertTrue((self.work / "index.html").is_file())
        with self.assertRaises(tor.TorError):
            self.adopt()

    def test_revision_conflict_and_lock_protect_writes(self):
        self.adopt()
        tor.update_work(self.ws, "EX-1", 1, {"proxima_acao": "Passo novo"})
        with self.assertRaisesRegex(tor.TorError, "Conflito de revisão"):
            tor.update_work(self.ws, "EX-1", 1, {"proxima_acao": "Gravador atrasado"})
        with tor.lock(self.ws / "Sistema TOR" / "escrita.lock"):
            with self.assertRaises(tor.TorError):
                tor.update_work(self.ws, "EX-1", 2, {"proxima_acao": "Concorrente"})
        self.assertEqual(tor.read_json(self.work / "estado.json")["revisao"], 2)

    def test_gate_rejects_missing_approval_and_modified_version(self):
        self.adopt()
        with self.assertRaises(tor.TorError):
            tor.update_work(self.ws, "EX-1", 1, {"etapa": "especificacao"})
        docs, approvals = self.documents()
        tor.update_work(self.ws, "EX-1", 1, {"etapa": "especificacao", "documentos": docs, "aprovacoes": approvals})
        (self.work / "Em Producao" / "visao.md").write_text("Alteração sem aceite", encoding="utf-8")
        with self.assertRaises(tor.TorError):
            tor.all_states(self.ws)

    def test_approved_revision_needs_new_path_and_keeps_history(self):
        self.adopt()
        docs, approvals = self.documents()
        tor.update_work(self.ws, "EX-1", 1, {"etapa": "especificacao", "documentos": docs, "aprovacoes": approvals})
        same_path_docs = dict(docs)
        same_path_docs["visao"] = dict(docs["visao"], versao="fixture-2")
        same_path_approvals = dict(approvals)
        same_path_approvals["visao"] = dict(approvals["visao"], versao="fixture-2")
        with self.assertRaisesRegex(tor.TorError, "novo caminho"):
            tor.update_work(self.ws, "EX-1", 2, {"documentos": same_path_docs,
                                                  "aprovacoes": same_path_approvals})
        revised = self.work / "Em Producao" / "visao-v2.md"
        revised.write_text("# Intenção sintética revista\n", encoding="utf-8")
        new_docs = dict(docs)
        new_docs["visao"] = {"path": "Exemplo/Em Producao/visao-v2.md", "versao": "fixture-2"}
        new_approvals = dict(approvals)
        new_approvals["visao"] = dict(approvals["visao"], versao="fixture-2", sha256=tor.digest(revised))
        result = tor.update_work(self.ws, "EX-1", 2, {"documentos": new_docs, "aprovacoes": new_approvals})
        self.assertEqual(result["revisao"], 3)
        self.assertTrue((self.work / "Historico" / "estado-r2.json").is_file())
        self.assertTrue((self.work / "Em Producao" / "visao.md").is_file())

    def test_completion_needs_evidence_matrix_and_automation_decision(self):
        self.adopt()
        docs, approvals = self.documents()
        patch = self.completion(docs, approvals)
        without_automation = dict(patch, automacao={"situacao": "pendente"})
        with self.assertRaisesRegex(tor.TorError, "automação"):
            tor.update_work(self.ws, "EX-1", 1, without_automation)
        patch["criterios"] = [{"id": "R1", "obrigatorio": True, "situacao": "atendido", "evidencias": []}]
        with self.assertRaises(tor.TorError):
            tor.update_work(self.ws, "EX-1", 1, patch)
        patch = self.completion(docs, approvals)
        (self.work / "Em Producao" / "verificacao.md").write_text("# Sem matriz\n", encoding="utf-8")
        with self.assertRaisesRegex(tor.TorError, "Matriz"):
            tor.update_work(self.ws, "EX-1", 1, patch)
        (self.work / "Em Producao" / "verificacao.md").write_text(
            "# Verificação\n\n## Matriz\n| ID | Situação |\n| --- | --- |\n| R1 | Atendido |\n", encoding="utf-8")
        self.assertEqual(tor.update_work(self.ws, "EX-1", 1, patch)["situacao"], "concluido")

    def test_completed_file_must_live_in_ready_folder(self):
        self.adopt()
        docs, approvals = self.documents()
        patch = self.completion(docs, approvals)
        in_progress = self.work / "Em Producao" / "prova.md"
        in_progress.write_text("Ainda em produção", encoding="utf-8")
        patch["entregaveis"][0]["referencia"] = "Exemplo/Em Producao/prova.md"
        with self.assertRaisesRegex(tor.TorError, "Pronto"):
            tor.update_work(self.ws, "EX-1", 1, patch)

    def test_decision_idempotent_and_projection_rebuilt(self):
        self.adopt()
        entry = {"id": "D1", "data": "2026-09-30", "decisor": "Humano", "texto": "Seguir",
                 "alcance": "Fixture", "fonte": "Mensagem sintética"}
        self.assertEqual(tor.add_decision(self.ws, "EX-1", entry)["situacao"], "registrada")
        self.assertEqual(tor.add_decision(self.ws, "EX-1", entry)["situacao"], "reutilizada")
        self.assertEqual(len(tor.read_json(self.work / "decisoes.json")["decisoes"]), 1)
        (self.work / "estado.md").write_text("Projeção defasada", encoding="utf-8")
        with tor.lock(self.ws / "Sistema TOR" / "escrita.lock"):
            tor.rebuild(self.ws)
        self.assertIn("Fonte canônica", (self.work / "estado.md").read_text(encoding="utf-8"))

    def test_legacy_names_and_anchor_are_adopted_without_renaming(self):
        self.work.joinpath("Registro Antigo.md").write_text("# Histórico\n", encoding="utf-8")
        for name in ("Fontes", "Fazendo", "Feito"):
            self.work.joinpath(name).mkdir()
        tor.initialize(self.ws, "host", "portable")
        state = tor.adopt_work(self.ws, self.work, "EX-1", "Exemplo", "Resultado",
                               "Registro Antigo.md", {"insumos": "Fontes", "producao": "Fazendo", "pronto": "Feito"})
        self.assertEqual(state["pastas"]["pronto"], "Feito")
        self.assertTrue((self.work / "Estado.md").is_file())

    def test_relative_path_escape_is_rejected(self):
        self.adopt()
        with self.assertRaises(tor.TorError):
            tor.update_work(self.ws, "EX-1", 1, {"entregaveis": [{"tipo": "arquivo", "referencia": "../outside"}]})

    def test_cli_check_and_package(self):
        self.adopt()
        result = subprocess.run([sys.executable, str(SCRIPT), "check", "--workspace", str(self.ws)],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["situacao"], "coerente_estruturalmente")
        self.assertEqual(tor.validate_package()["version"], "1.1.0")

    def test_new_house_and_runtime_use_the_same_portable_location(self):
        created = structure.new_work(self.ws, "portable", "Outra", "Objetivo", "3 dias", "Peça verificada", "Pedido")
        house = Path(created["trabalho"])
        self.assertEqual(structure.check_work(house, None, None)["situacao"], "estrutura_conferida")
        tor.initialize(self.ws, "host", "portable")
        tor.adopt_work(self.ws, house, "EX-2", "Outra", "Objetivo")
        self.assertEqual(structure.check_work(house, None, None)["situacao"], "estrutura_conferida")
        self.assertEqual(tor.find_work_folder(self.ws, "EX-2"), house)

    def test_dellos_house_uses_abc_and_own_state(self):
        repo = Path(self.temp.name) / "DellOS"
        root = repo / "05 - Trabalho"
        root.mkdir(parents=True)
        (repo / "01 - Sistema").mkdir()
        (repo / "01 - Sistema" / "Arquitetura.md").write_text("# Arquitetura\n", encoding="utf-8")
        created = structure.new_work(root, "dellos", "Entrega", "Objetivo", "5 dias", "Peça verificada", "Pedido")
        house = Path(created["trabalho"])
        tor.initialize(root, "host", "dellos")
        state = tor.adopt_work(root, house, "EX-D", "Entrega", "Objetivo")
        self.assertEqual(state["pastas"], {"insumos": "A - Insumos", "producao": "B - Em Produção", "pronto": "C - Pronto"})
        self.assertEqual(structure.check_work(house, None, None)["situacao"], "estrutura_conferida")

    def test_install_dry_run_repeat_and_modified_target_protection(self):
        plan = tor.install(self.ws, "project", False, "portable")
        target = Path(plan["destino_skill"])
        self.assertFalse(target.exists())
        result = tor.install(self.ws, "project", True, "portable")
        self.assertEqual(result["acao"], "arquivos_instalados")
        self.assertTrue((target / "SKILL.md").is_file())
        profile_id = tor.assert_profile(self.ws)["profile_id"]
        tor.install(self.ws, "project", True, "portable")
        self.assertEqual(tor.assert_profile(self.ws)["profile_id"], profile_id)
        (target / "SKILL.md").write_text("# Alterado depois da instalação\n", encoding="utf-8")
        with self.assertRaisesRegex(tor.TorError, "modificada"):
            tor.install(self.ws, "project", True, "portable")
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "# Alterado depois da instalação\n")

    def test_corrupted_state_and_missing_decisions_block_reconcile(self):
        self.adopt()
        (self.work / "estado.json").write_text("{", encoding="utf-8")
        with self.assertRaises(tor.TorError):
            tor.rebuild(self.ws)
        self.assertEqual((self.work / "estado.json").read_text(encoding="utf-8"), "{")

    def test_missing_decision_registry_is_not_hidden_by_reconcile(self):
        self.adopt()
        (self.work / "decisoes.json").rename(self.work / "decisoes-preservadas.json")
        with self.assertRaises(tor.TorError):
            tor.rebuild(self.ws)
        self.assertFalse((self.work / "decisoes.json").exists())

    def test_stale_human_page_is_detected_before_resume(self):
        self.adopt()
        (self.work / "index.html").write_text("Página antiga", encoding="utf-8")
        check = subprocess.run([sys.executable, str(SCRIPT), "check", "--workspace", str(self.ws)],
                               text=True, capture_output=True, check=False)
        self.assertEqual(check.returncode, 2)
        self.assertIn("defasada", check.stderr)
        with tor.lock(self.ws / "Sistema TOR" / "escrita.lock"):
            tor.rebuild(self.ws)
        check = subprocess.run([sys.executable, str(SCRIPT), "check", "--workspace", str(self.ws)],
                               text=True, capture_output=True, check=False)
        self.assertEqual(check.returncode, 0, check.stderr)

    def test_symlink_cannot_claim_external_evidence(self):
        self.adopt()
        outside = Path(self.temp.name) / "fora.md"
        outside.write_text("Prova fora da raiz", encoding="utf-8")
        (self.work / "Em Producao" / "prova-link.md").symlink_to(outside)
        with self.assertRaises(tor.TorError):
            tor.update_work(self.ws, "EX-1", 1, {"criterios": [{"id": "R1", "obrigatorio": True,
                            "situacao": "atendido", "evidencias": ["Exemplo/Em Producao/prova-link.md"]}]})

    def test_attempt_counter_and_approved_objective_do_not_reset(self):
        self.adopt()
        docs, approvals = self.documents()
        tor.update_work(self.ws, "EX-1", 1, {"etapa": "especificacao", "documentos": docs,
                                            "aprovacoes": approvals, "esforco": {"tentativas": 2, "custo": "não medido"}})
        with self.assertRaises(tor.TorError):
            tor.update_work(self.ws, "EX-1", 2, {"esforco": {"tentativas": 0, "custo": "não medido"}})
        with self.assertRaisesRegex(tor.TorError, "nova versão"):
            tor.update_work(self.ws, "EX-1", 2, {"objetivo": "Outro resultado"})

    def test_unfilled_model_does_not_reach_human_page(self):
        self.adopt()
        draft = self.work / "Em Producao" / "visao.md"
        draft.write_text((PACKAGE / "assets" / "modelos" / "01-intencao.md").read_text(encoding="utf-8"),
                         encoding="utf-8")
        with self.assertRaisesRegex(tor.TorError, "marcadores"):
            tor.update_work(self.ws, "EX-1", 1, {"documentos": {"visao": {
                "path": "Exemplo/Em Producao/visao.md", "versao": "proposta-1"}}})
        self.assertNotIn("{{", (self.work / "index.html").read_text(encoding="utf-8"))

    def test_human_page_escapes_untrusted_title(self):
        self.adopt()
        tor.update_work(self.ws, "EX-1", 1, {"titulo": "<script>alert(1)</script>"})
        page = (self.work / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_moved_profile_and_partial_infrastructure_do_not_reset(self):
        tor.initialize(self.ws, "host", "portable")
        profile = tor.assert_profile(self.ws)
        profile["workspace"] = "/outro/local"
        tor.atomic_json(self.ws / "Sistema TOR" / "ambiente.json", profile)
        with self.assertRaises(tor.TorError):
            tor.initialize(self.ws, "host", "portable")
        self.assertEqual(tor.read_json(self.ws / "Sistema TOR" / "ambiente.json")["workspace"], "/outro/local")

    def test_legacy_workspace_blocks_parallel_initialization_and_install(self):
        legacy = self.ws / ".tor"
        legacy.mkdir()
        marker = legacy / "estado-antigo.json"
        marker.write_text('{"preservar": true}\n', encoding="utf-8")
        with self.assertRaisesRegex(tor.TorError, "migração"):
            tor.initialize(self.ws, "host", "portable")
        with self.assertRaises(tor.TorError):
            tor.install(self.ws, "project", True, "portable")
        self.assertEqual(marker.read_text(encoding="utf-8"), '{"preservar": true}\n')
        self.assertFalse((self.ws / "Sistema TOR").exists())
        self.assertFalse((self.ws.parent / ".agents" / "skills" / "conduzir-trabalho").exists())

    def test_pack_contains_only_manifest_files(self):
        destination = Path(self.temp.name) / "tor-101.zip"
        result = subprocess.run([sys.executable, str(SCRIPT), "pack", "--output", str(destination)],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(destination) as archive:
            names = set(archive.namelist())
        expected = {"conduzir-trabalho/" + name for name in tor.validate_package()["files"]}
        expected.add("conduzir-trabalho/manifest.json")
        self.assertEqual(names, expected)
        self.assertFalse(any("estado.json" in name or "ambiente.json" in name for name in names))

    def test_two_processes_cannot_commit_same_revision(self):
        self.adopt()
        patches = []
        for number in (1, 2):
            path = Path(self.temp.name) / f"patch-{number}.json"
            path.write_text(json.dumps({"proxima_acao": f"Processo {number}"}), encoding="utf-8")
            patches.append(path)
        processes = [subprocess.Popen([sys.executable, str(SCRIPT), "update", "--workspace", str(self.ws),
                                       "--id", "EX-1", "--expected-revision", "1", "--patch", str(path)],
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for path in patches]
        codes = []
        for process in processes:
            process.communicate(timeout=10)
            codes.append(process.returncode)
        self.assertEqual(sorted(codes), [0, 2])
        self.assertEqual(tor.read_json(self.work / "estado.json")["revisao"], 2)


if __name__ == "__main__":
    unittest.main()
