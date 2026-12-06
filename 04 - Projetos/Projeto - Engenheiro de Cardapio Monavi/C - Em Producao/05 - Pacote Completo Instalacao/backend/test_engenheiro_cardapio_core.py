"""Testes unitarios do motor do Engenheiro de Cardapio Monavi (Modulo C2)."""

import sqlite3
import unittest

from engenheiro_cardapio_core import (
    ECM_SCHEMA_SQL,
    avaliar_medicao_teste,
    avaliar_semaforo_conciliacao,
    calcular_matriz_kasavana_smith,
    detectar_alertas_p0,
    integrar_fruta_baixa,
    validar_resposta_ia,
)


class TestEngenheiroCardapioCore(unittest.TestCase):
    def test_schema_sqlite_cria_tabelas_sem_erro(self):
        conn = sqlite3.connect(":memory:")
        conn.executescript(ECM_SCHEMA_SQL)
        tabelas = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        self.assertTrue(
            {"ecm_config", "ecm_diagnosticos", "ecm_testes", "ecm_medicoes"}.issubset(tabelas)
        )

    def test_semaforo_conciliacao_marca_provisorio_quando_ha_pendencias(self):
        res_app = avaliar_semaforo_conciliacao("ifood", pedidos_app_pendentes=5)
        self.assertEqual(res_app["status"], "provisorio")
        self.assertFalse(res_app["pode_fechar_preco"])

        res_cw = avaliar_semaforo_conciliacao("cardapioweb", pagamentos_diretos_nao_conferidos=3)
        self.assertEqual(res_cw["status"], "provisorio")
        self.assertFalse(res_cw["pode_fechar_preco"])

        res_ok = avaliar_semaforo_conciliacao("cardapioweb", pagamentos_diretos_nao_conferidos=0)
        self.assertEqual(res_ok["status"], "conciliado")
        self.assertTrue(res_ok["pode_fechar_preco"])

    def test_detectar_alertas_p0_pega_excecoes_reais_da_monavi(self):
        itens_ifood = [
            {"codigo_pdv": "1556751", "nome": "Combo G Guarana 1l"},
            {"codigo_pdv": "", "nome": "Pizza G + Doce P + Refrigrante 2l"},
            {"codigo_pdv": "1556753", "nome": "Monte seu Combo G + Refri 1l"},
        ]
        alertas = detectar_alertas_p0(itens_ifood, "ifood")
        tipos = {a["tipo"] for a in alertas}
        self.assertIn("excecao_pdv", tipos)
        self.assertIn("sem_pdv", tipos)
        self.assertEqual(len(alertas), 2)

        itens_cw = [
            {"codigo_pdv": "3600813", "nome": "Pizza Grande (8 Fatias) - Ate 2 Sabores", "id_interno": "100016"},
            {"codigo_pdv": "1658829", "nome": "Pizza Grande (8 Fatias) - Ate 2 Sabores", "id_interno": "100014"},
        ]
        alertas_cw = detectar_alertas_p0(itens_cw, "cardapioweb")
        self.assertTrue(any(a["tipo"] == "homonimo_mesmo_canal" for a in alertas_cw))

    def test_matriz_kasavana_smith_classifica_os_4_quadrantes(self):
        itens = [
            {"codigo_pdv": "1", "nome": "Estrela", "unidades": 100, "margem_unitaria": 35.0},
            {"codigo_pdv": "2", "nome": "Burro de Carga", "unidades": 90, "margem_unitaria": 15.0},
            {"codigo_pdv": "3", "nome": "Quebra Cabeca", "unidades": 10, "margem_unitaria": 40.0},
            {"codigo_pdv": "4", "nome": "Cao", "unidades": 8, "margem_unitaria": 12.0},
        ]
        res = calcular_matriz_kasavana_smith(itens)
        por_nome = {i["nome"]: i["classificacao"] for i in res["itens"]}
        self.assertEqual(por_nome["Estrela"], "estrela")
        self.assertEqual(por_nome["Burro de Carga"], "burro_de_carga")
        self.assertEqual(por_nome["Quebra Cabeca"], "quebra_cabeca")
        self.assertEqual(por_nome["Cao"], "cao")

    def test_integrar_fruta_baixa_extrai_funil_guardrails_e_acoes_feitas(self):
        mock_painel = {
            "coleta_portal": {
                "coleta_id": "2026-12-01",
                "coletado_em": "2026-12-01T10:00:00-03:00",
                "funil": {"fechamento_ultima_tela_sua_pct": 18.5},
                "operacao": {"cancelamentos_pct": 0.4},
                "marketing_30d": {"investimento": 250.0},
                "super": {"ativo": True},
            },
            "regiao": {"comparativo": {"top10_qtd": 10}, "insights": [{"titulo": "Preco mediano"}]},
            "acoes": [
                {"chave": "a1", "titulo": "Ajustar foto combo", "decisao_do_dono": "fiz", "decidido_em": "2026-11-28"},
                {"chave": "a2", "titulo": "Criar cupom", "decisao_do_dono": None},
            ],
        }
        res = integrar_fruta_baixa(mock_painel)
        self.assertTrue(res["disponivel"])
        self.assertEqual(res["funil_ifood"]["fechamento_ultima_tela_sua_pct"], 18.5)
        self.assertEqual(res["guardrails_ifood"]["cancelamentos_pct"], 0.4)
        self.assertEqual(len(res["acoes_ja_feitas"]), 1)
        self.assertEqual(res["acoes_ja_feitas"][0]["chave"], "a1")

        # Ramo vazio deve manter o mesmo schema (inclusive 'coletado_em')
        vazio = integrar_fruta_baixa(None)
        self.assertFalse(vazio["disponivel"])
        self.assertIn("coletado_em", vazio)
        self.assertIsNone(vazio["coletado_em"])
        self.assertEqual(set(vazio.keys()), set(res.keys()))

    def test_avaliar_medicao_teste_respeita_canibalizacao_guardrail_e_conciliacao(self):
        # Caso 1: item subiu, mas categoria caiu (canibalizacao) -> reverter
        r_canib = avaliar_medicao_teste(
            unidades_antes=20, margem_unit_antes=25.0,
            unidades_depois=30, margem_unit_depois=26.0,
            margem_categoria_antes=2000.0, margem_categoria_depois=1950.0,
        )
        self.assertEqual(r_canib["recomendacao"], "reverter")

        # Caso 2: item e categoria subiram, conciliado, guardrails ok -> manter
        r_ok = avaliar_medicao_teste(
            unidades_antes=20, margem_unit_antes=25.0,
            unidades_depois=30, margem_unit_depois=27.0,
            margem_categoria_antes=2000.0, margem_categoria_depois=2250.0,
            custo_campanha_depois=50.0,
        )
        self.assertEqual(r_ok["recomendacao"], "manter")

        # Caso 3: conciliacao provisoria -> estender
        r_prov = avaliar_medicao_teste(
            unidades_antes=20, margem_unit_antes=25.0,
            unidades_depois=30, margem_unit_depois=27.0,
            status_conciliacao="provisorio",
        )
        self.assertEqual(r_prov["recomendacao"], "estender")

        # Caso 4: guardrail piorou -> reverter
        r_guard = avaliar_medicao_teste(
            unidades_antes=20, margem_unit_antes=25.0,
            unidades_depois=30, margem_unit_depois=27.0,
            guardrails_pioraram=True,
        )
        self.assertEqual(r_guard["recomendacao"], "reverter")

    def test_validar_resposta_ia(self):
        valido = {
            "resumo_executivo": "Resumo da semana.",
            "alertas_p0": [],
            "propostas_teste": [
                {
                    "canal": "cardapioweb",
                    "item_nome": "Combo G + Refri 1l",
                    "prioridade": "P1",
                    "tipo_mudanca": "descricao",
                    "problema_observado": "Margem comprimida",
                    "antes": {"descricao": "antiga"},
                    "depois": {"descricao": "nova"},
                    "efeito_substitutos": "Monitorar Pizza G avulsa",
                    "metrica_principal": "Margem total da categoria",
                    "guardrail": "Cancelamentos",
                }
            ],
        }
        ok, erros = validar_resposta_ia(valido)
        self.assertTrue(ok, erros)

        ok_inv, erros_inv = validar_resposta_ia({"resumo_executivo": ""})
        self.assertFalse(ok_inv)
        self.assertGreaterEqual(len(erros_inv), 2)


if __name__ == "__main__":
    unittest.main()
