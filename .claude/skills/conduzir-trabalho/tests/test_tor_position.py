"""Posição curta do trabalho: placar com prova, comparação com a última e gates. Fixtures sintéticas."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import timezone
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
SCRIPT = PACKAGE / "scripts" / "tor_runtime.py"
spec = importlib.util.spec_from_file_location("tor_runtime_posicao", SCRIPT)
tor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tor)

SPEC = ("# Especificação sintética\n\n## Requisitos\n"
        "| ID | Exigência | Obrigatório? | Critério | Evidência |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| R1 | Entrega | Sim | Arquivo presente | Arquivo |\n"
        "| R2 | Extra | Não | Arquivo extra | Arquivo |\n"
        "| R3 | Caso raro | Condicional | Só se houver o caso | Registro |\n")


class PositionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tor-posicao-")
        self.addCleanup(self.temp.cleanup)
        self.ws = Path(self.temp.name) / "Trabalhos"
        self.work = self.ws / "Exemplo"
        for name in ("Insumos", "Em Producao", "Pronto"):
            (self.work / name).mkdir(parents=True)
        (self.work / "Estado.md").write_text("# Exemplo\n", encoding="utf-8")
        tor.initialize(self.ws, "host_sintetico", "portable")
        tor.adopt_work(self.ws, self.work, "EX-1", "Exemplo", "Resultado de teste")
        self.snapshot = self.work / "posicao.json"

    def approve_spec(self):
        docs, approvals = {}, {}
        for name, content in (("visao", "# Intenção sintética\n"), ("especificacao", SPEC)):
            path = self.work / "Em Producao" / f"{name}.md"
            path.write_text(content, encoding="utf-8")
            docs[name] = {"path": f"Exemplo/Em Producao/{name}.md", "versao": "fixture-1"}
            approvals[name] = {"situacao": "aprovado", "versao": "fixture-1", "sha256": tor.digest(path),
                               "fonte": "aceite sintético", "responsavel": "AVALIADOR_SINTETICO"}
        return tor.update_work(self.ws, "EX-1", 1, {"etapa": "especificacao", "documentos": docs,
                                                    "aprovacoes": approvals})

    def prove(self, revision, criteria):
        proof = self.work / "Em Producao" / "prova.md"
        proof.write_text("# Prova sintética\n", encoding="utf-8")
        return tor.update_work(self.ws, "EX-1", revision, {"criterios": criteria})

    def observation(self, **extra):
        data = {"agora": "Executor A escreve a peça R1", "depois": "Conferir R1 por revisor novo",
                "executores": [{"nome": "Executor A", "estado": "trabalhando", "faz": "escreve R1",
                                "fonte": "lista de sessões observada"}]}
        data.update(extra)
        return data

    def test_first_position_has_order_bar_source_and_snapshot(self):
        self.approve_spec()
        result = tor.position(self.ws, "EX-1", self.observation())
        text = result["texto"]
        self.assertIn("0 de 3 prontos  ░░░░░░░░░░░░", text)
        self.assertIn("Fonte: requisitos com prova no estado.json (revisão 2)", text)
        self.assertIn("Primeira posição", text)
        order = [text.index(mark) for mark in ("prontos", "Agora:", "Depois:", "O que mudou", "Sessões:",
                                               "Não preciso de nada seu agora")]
        self.assertEqual(order, sorted(order))
        saved = tor.read_json(self.snapshot)
        self.assertEqual((saved["prontos"], saved["total"], saved["work_id"]), (0, 3, "EX-1"))

    def test_second_position_shows_before_and_after(self):
        self.approve_spec()
        tor.position(self.ws, "EX-1", self.observation())
        self.prove(2, [{"id": "R1", "obrigatorio": True, "situacao": "atendido",
                        "evidencias": ["Exemplo/Em Producao/prova.md"]}])
        later = self.observation(executores=[{"nome": "Executor A", "estado": "aguardando",
                                              "faz": "espera revisor", "fonte": "registro da sessão"}],
                                 espera_de_fora=["Cliente confirma a data"],
                                 preciso_de_voce="Aprovar o envio da peça R1")
        text = tor.position(self.ws, "EX-1", later)["texto"]
        self.assertIn("1 de 3 prontos  ████░░░░░░░░", text)
        self.assertIn("- Placar: 0 de 3 → 1 de 3 (com prova nova: R1)", text)
        self.assertIn("- Executor A: trabalhando → aguardando", text)
        self.assertIn("- Executor A: aguardando, espera revisor", text)
        self.assertNotIn("\u2014", text)
        self.assertIn("- Espera de fora nova: Cliente confirma a data", text)
        self.assertTrue(text.rstrip().endswith("**Preciso de você:** Aprovar o envio da peça R1"))

    def test_stalled_scoreboard_needs_one_sentence_reason(self):
        self.approve_spec()
        tor.position(self.ws, "EX-1", self.observation())
        before = self.snapshot.read_bytes()
        with self.assertRaisesRegex(tor.TorError, "por_que_placar_parado"):
            tor.position(self.ws, "EX-1", self.observation())
        self.assertEqual(before, self.snapshot.read_bytes())
        text = tor.position(self.ws, "EX-1", self.observation(
            por_que_placar_parado="R1 ainda sem prova; a peça está na metade"))["texto"]
        self.assertIn("Placar parado em 0 de 3: R1 ainda sem prova", text)

    def test_without_accepted_spec_no_number_is_invented(self):
        result = tor.position(self.ws, "EX-1", self.observation())
        self.assertIsNone(result["placar"]["prontos"])
        self.assertIn("ainda sem Especificação aceita", result["texto"])
        self.assertNotIn(" de 0 ", result["texto"])

    def test_claim_without_evidence_does_not_count(self):
        self.approve_spec()
        state_path = self.work / "estado.json"
        state = tor.read_json(state_path)
        state["criterios"] = [{"id": "R1", "obrigatorio": True, "situacao": "atendido", "evidencias": []}]
        tor.atomic_json(state_path, state)
        with self.assertRaises(tor.TorError):
            tor.position(self.ws, "EX-1", self.observation())
        self.assertFalse(self.snapshot.exists())

    def test_not_applicable_leaves_total(self):
        self.approve_spec()
        self.prove(2, [{"id": "R3", "obrigatorio": False, "situacao": "nao_aplicavel",
                        "justificativa": "o caso não ocorreu"}])
        result = tor.position(self.ws, "EX-1", self.observation())
        self.assertEqual((result["placar"]["prontos"], result["placar"]["total"]), (0, 2))
        self.assertIn("(1 não se aplica)", result["texto"])

    def test_executor_needs_observed_source_and_known_state(self):
        self.approve_spec()
        no_source = self.observation(executores=[{"nome": "Executor A", "estado": "trabalhando", "faz": "R1"}])
        with self.assertRaisesRegex(tor.TorError, "fonte"):
            tor.position(self.ws, "EX-1", no_source)
        bad_state = self.observation(executores=[{"nome": "Executor A", "estado": "ocupado", "faz": "R1",
                                                  "fonte": "lista"}])
        with self.assertRaisesRegex(tor.TorError, "vocabulário"):
            tor.position(self.ws, "EX-1", bad_state)
        self.assertFalse(self.snapshot.exists())

    def test_foreign_snapshot_is_preserved(self):
        self.approve_spec()
        self.snapshot.write_text(json.dumps({"schema_version": 1, "work_id": "OUTRO"}), encoding="utf-8")
        with self.assertRaisesRegex(tor.TorError, "outro trabalho"):
            tor.position(self.ws, "EX-1", self.observation())
        self.assertEqual(tor.read_json(self.snapshot)["work_id"], "OUTRO")

    def test_cli_text_preview_and_check_stay_coherent(self):
        self.approve_spec()
        obs = Path(self.temp.name) / "obs.json"
        obs.write_text(json.dumps(self.observation(), ensure_ascii=False), encoding="utf-8")
        run = subprocess.run([sys.executable, str(SCRIPT), "posicao", "--workspace", str(self.ws), "--id", "EX-1",
                              "--observacao", str(obs), "--fuso=-03:00", "--sem-gravar", "--so-texto"],
                             text=True, capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(run.stdout.startswith("Posição: Exemplo\n0 de 3 prontos"))
        self.assertFalse(self.snapshot.exists())
        tor.position(self.ws, "EX-1", self.observation(), tor.position_offset("-03:00"))
        check = subprocess.run([sys.executable, str(SCRIPT), "check", "--workspace", str(self.ws)],
                               text=True, capture_output=True, check=False)
        self.assertEqual(check.returncode, 0, check.stderr)
        with self.assertRaises(tor.TorError):
            tor.position_offset("03h")


if __name__ == "__main__":
    unittest.main()
