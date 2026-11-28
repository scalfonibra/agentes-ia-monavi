"""Ensaio isolado da abertura à retomada. Aceites são somente dados sintéticos."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
STRUCTURE = PACKAGE / "scripts" / "tor.py"
RUNTIME = PACKAGE / "scripts" / "tor_runtime.py"


class DellOSFlowTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tor-flow-101-")
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "DellOS"
        self.root = self.repo / "05 - Trabalho"
        self.root.mkdir(parents=True)
        (self.repo / ".claude").mkdir()
        (self.repo / ".claude" / "CLAUDE.md").write_text("# Fixture DellOS\n", encoding="utf-8")
        (self.repo / "01 - Sistema").mkdir()
        (self.repo / "01 - Sistema" / "Arquitetura.md").write_text("# Anatomia\n", encoding="utf-8")
        self.house = self.root / "Entrega"

    def cli(self, script, *args):
        result = subprocess.run([sys.executable, str(script), *map(str, args)],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def patch(self, number, content):
        file = Path(self.temp.name) / f"patch-{number}.json"
        file.write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
        return self.cli(RUNTIME, "update", "--workspace", self.root, "--id", "ENT-1",
                        "--expected-revision", number, "--patch", file)

    def doc(self, name, content):
        path = self.house / "B - Em Produção" / name
        path.write_text(content, encoding="utf-8")
        return {"path": f"Entrega/B - Em Produção/{name}", "versao": "fixture-1"}, {
            "situacao": "aprovado", "versao": "fixture-1",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "fonte": "decisão sintética D1", "responsavel": "HUMANO_SINTETICO"}

    def test_open_contract_deliver_check_and_resume(self):
        self.cli(STRUCTURE, "new", "--work-root", self.root, "--profile", "dellos",
                 "--name", "Entrega", "--objective", "Produzir uma peça verificada",
                 "--days", "2 dias", "--done-criterion", "ID R1 atendido", "--source", "Pedido sintético")
        self.cli(RUNTIME, "install", "--workspace", self.root, "--profile", "dellos",
                 "--scope", "project", "--apply")
        self.assertTrue((self.repo / ".agents" / "skills" / "conduzir-trabalho" / "SKILL.md").is_file())
        self.cli(RUNTIME, "adopt", "--workspace", self.root, "--work", self.house,
                 "--id", "ENT-1", "--title", "Entrega", "--objective", "Produzir uma peça verificada")
        decision = Path(self.temp.name) / "decision.json"
        decision.write_text(json.dumps({"id": "D1", "data": "2026-09-30", "decisor": "HUMANO_SINTETICO",
                                        "texto": "Aprovar direção e resultado da fixture", "alcance": "ENT-1",
                                        "fonte": "fixture de teste"}), encoding="utf-8")
        self.cli(RUNTIME, "decision", "--workspace", self.root, "--id", "ENT-1", "--input", decision)
        vision, vision_approval = self.doc("01 - Intenção.md", "# Intenção\nPeça verificada para o teste.\n")
        self.patch(1, {"etapa": "especificacao", "documentos": {"visao": vision},
                       "aprovacoes": {"visao": vision_approval}, "proxima_acao": "Definir o requisito R1"})
        spec, spec_approval = self.doc("02 - Especificação.md", "# Especificação\n\n## Requisitos\n"
                                       "| ID | Exigência | Obrigatório? | Critério | Evidência |\n"
                                       "| --- | --- | --- | --- | --- |\n"
                                       "| R1 | Peça | Sim | Arquivo legível | Arquivo |\n")
        self.patch(2, {"etapa": "contrato", "documentos": {"visao": vision, "especificacao": spec},
                       "aprovacoes": {"visao": vision_approval, "especificacao": spec_approval},
                       "proxima_acao": "Registrar contrato e produzir peça"})
        contract, contract_approval = self.doc("03 - Contrato de Trabalho.md", "# Contrato\n"
                                               "R1: CRIAR a peça. Autonomia LIVRE para arquivo local; revisão por leitura.\n")
        self.patch(3, {"etapa": "execucao", "documentos": {"visao": vision, "especificacao": spec,
                                                     "contrato": contract},
                       "aprovacoes": {"visao": vision_approval, "especificacao": spec_approval,
                                      "contrato": contract_approval}, "proxima_acao": "Produzir e verificar R1"})
        artifact = self.house / "B - Em Produção" / "peca.md"
        artifact.write_text("# Peça verificada\nConteúdo da fixture.\n", encoding="utf-8")
        verification, _ = self.doc("05 - Verificação.md", "# Verificação\n\n## Matriz\n"
                                    "| ID | Exigido | Realizado | Evidência | Método | Situação | Limite |\n"
                                    "| --- | --- | --- | --- | --- | --- | --- |\n"
                                    "| R1 | Peça | Peça | peca.md | Leitura | Atendido | Nenhum |\n")
        self.cli(STRUCTURE, "check", "--work", self.house,
                 "--spec", "B - Em Produção/02 - Especificação.md",
                 "--verification", "B - Em Produção/05 - Verificação.md")
        artifact.rename(self.house / "C - Pronto" / "peca.md")
        state = self.patch(4, {"etapa": "verificacao", "situacao": "concluido",
                               "documentos": {"visao": vision, "especificacao": spec, "contrato": contract,
                                              "verificacao": verification},
                               "aprovacoes": {"visao": vision_approval, "especificacao": spec_approval,
                                              "contrato": contract_approval},
                               "criterios": [{"id": "R1", "obrigatorio": True, "situacao": "atendido",
                                              "evidencias": ["Entrega/C - Pronto/peca.md"]}],
                               "entregaveis": [{"tipo": "arquivo", "referencia": "Entrega/C - Pronto/peca.md"}],
                               "automacao": {"situacao": "nao_aplicavel", "fonte": "pedido pontual sintético"},
                               "proxima_acao": "Nenhuma; fixture encerrada"})
        self.assertEqual(state["revisao"], 5)
        self.cli(STRUCTURE, "check", "--work", self.house,
                 "--spec", "B - Em Produção/02 - Especificação.md",
                 "--verification", "B - Em Produção/05 - Verificação.md")
        resumed = self.cli(RUNTIME, "check", "--workspace", self.root)
        self.assertEqual(resumed["situacao"], "coerente_estruturalmente")
        self.assertEqual(json.loads((self.house / "estado.json").read_text(encoding="utf-8"))["situacao"], "concluido")
        self.assertIn("Aprovar direção", (self.house / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(set(p.name for p in self.root.iterdir()), {"Entrega", "Sistema TOR", "Painel.html"})



class DellOSMarkerTest(unittest.TestCase):
    """O CLAUDE.md do DellOS pode morar na raiz do repositório ou em .claude/."""

    def make_repo(self, claude_md_at, root_name="05 - Trabalho"):
        temp = tempfile.TemporaryDirectory(prefix="tor-marker-")
        self.addCleanup(temp.cleanup)
        repo = Path(temp.name) / "DellOS"
        root = repo / root_name
        root.mkdir(parents=True)
        (repo / "01 - Sistema").mkdir()
        (repo / "01 - Sistema" / "Arquitetura.md").write_text("# Anatomia\n", encoding="utf-8")
        if claude_md_at == "raiz":
            (repo / "CLAUDE.md").write_text("# Fixture DellOS\n", encoding="utf-8")
        return root

    def new(self, root):
        return subprocess.run([sys.executable, str(STRUCTURE), "new", "--work-root", str(root), "--profile", "dellos",
                               "--name", "Entrega", "--objective", "Objetivo", "--days", "1",
                               "--done-criterion", "R1", "--source", "Pedido sintético"],
                              text=True, capture_output=True, check=False)

    def test_claude_md_na_raiz_e_reconhecido(self):
        root = self.make_repo("raiz")
        result = self.new(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((root / "Entrega" / "Ancora - Entrega.md").is_file())

    def test_raiz_antiga_da_v3_continua_aceita(self):
        root = self.make_repo("raiz", root_name="08 - Trabalho")
        result = self.new(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((root / "Entrega" / "Ancora - Entrega.md").is_file())

    def test_ancora_nova_traz_as_cinco_perguntas(self):
        root = self.make_repo("raiz")
        self.assertEqual(self.new(root).returncode, 0)
        body = (root / "Entrega" / "Ancora - Entrega.md").read_text(encoding="utf-8")
        for section in ("## Objetivo", "## Contexto e fontes", "## O que falta", "## Caminho",
                        "## Entregaveis esperados", "## Tamanho combinado", "## Fora desta rodada",
                        "## Responsaveis", "## Estado e decisões"):
            self.assertIn(section, body)

    def test_sem_claude_md_e_recusado(self):
        root = self.make_repo("nenhum")
        result = self.new(root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("repositório DellOS reconhecido", result.stdout + result.stderr)
        self.assertFalse((root / "Entrega").exists())

if __name__ == "__main__":
    unittest.main()
