"""
Testes ponta a ponta (E2E) da camada de servico, agendamento semanal
e dos 5 criterios binarios da Etapa 5 do Engenheiro de Cardapio Monavi.
"""

import datetime
import sqlite3
import unittest

from engenheiro_cardapio_service import (
    decidir_teste,
    encerrar_teste,
    inicializar_tabelas,
    listar_medicoes_pendentes,
    listar_testes,
    marcar_rotina_semanal_executada,
    montar_pacote_matriz,
    obter_agendamento,
    registrar_medicao_teste,
    salvar_agendamento,
    salvar_diagnostico_e_propostas,
    verificar_agendamento_devido,
)


class TestEngenheiroCardapioServiceE2E(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        inicializar_tabelas(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_criterio_1_e_2_e_3_e_4_matriz_semaforo_p0_e_fruta_baixa(self):
        itens_ifood = [
            {"codigo_pdv": "1556753", "nome": "1x Pizza G + Refri 1l", "unidades": 46, "margem_unitaria": 29.53},
            {"codigo_pdv": "1556751", "nome": "Combo G Guarana 1l", "unidades": 20, "margem_unitaria": 22.00},
            {"codigo_pdv": "", "nome": "Pizza G + Doce P + Refrigrante 2l", "unidades": 4, "margem_unitaria": 35.00},
        ]
        mock_fb = {
            "coleta_portal": {
                "coleta_id": "2026-12-01",
                "coletado_em": "2026-12-01T10:00:00-03:00",
                "funil": {"fechamento_ultima_tela_sua_pct": 19.2},
                "operacao": {"cancelamentos_pct": 0.5},
                "marketing_30d": {"investimento": 180.0},
                "super": {"ativo": True},
            },
            "regiao": {"comparativo": {"top10_qtd": 10}, "insights": []},
            "acoes": [{"chave": "a1", "titulo": "Foto capa", "decisao_do_dono": "fiz"}],
        }

        pacote = montar_pacote_matriz(
            canal="ifood",
            periodo_inicio="2026-11-01",
            periodo_fim="2026-11-30",
            itens_raiox=itens_ifood,
            pedidos_app_pendentes=2,
            painel_fruta_baixa=mock_fb,
            grupo="combos_1g",
        )
        # Criterio 2: semaforo provisorio quando ha pedidos pendentes
        self.assertEqual(pacote["semaforo_conciliacao"]["status"], "provisorio")
        # Criterio 3: matriz Kasavana & Smith calculada
        self.assertEqual(pacote["matriz_kasavana_smith"]["total_unidades"], 70.0)
        # Criterio 4: P0 (1556751 e sem PDV) + Fruta Baixa presentes
        self.assertEqual(len(pacote["alertas_p0"]), 2)
        self.assertTrue(pacote["fruta_baixa"]["disponivel"])
        self.assertEqual(len(pacote["fruta_baixa"]["acoes_ja_feitas"]), 1)

    def test_criterio_5_ciclo_completo_diagnostico_aprovacao_medicao_encerramento(self):
        pacote = montar_pacote_matriz(
            canal="cardapioweb",
            periodo_inicio="2026-11-01",
            periodo_fim="2026-11-30",
            itens_raiox=[
                {"codigo_pdv": "1556753", "nome": "Monte Seu Combo G + Refri 1l", "unidades": 90, "margem_unitaria": 28.23},
                {"codigo_pdv": "1556757", "nome": "Duas Pizza Grande", "unidades": 34, "margem_unitaria": 43.66},
            ],
            pagamentos_diretos_nao_conferidos=0,
        )
        analise_ia = {
            "resumo_executivo": "Combo G + Refri 1l lidera volume; testar descricao mais clara sem mudar preco.",
            "alertas_p0": [],
            "propostas_teste": [
                {
                    "canal": "cardapioweb",
                    "codigo_pdv": "1556753",
                    "item_nome": "Monte Seu Combo G + Refri 1l",
                    "prioridade": "P1",
                    "tipo_mudanca": "descricao",
                    "problema_observado": "Descricao com erro de concordancia ('Uma pizzas grandes').",
                    "fonte_especialista": "Cadastro iFood / Estudo de palavras (Etapa 1)",
                    "antes": {"titulo": "Monte Seu Combo", "descricao": "Uma pizzas grandes..."},
                    "depois": {"titulo": "Monte Seu Combo", "descricao": "1 Pizza Grande (8 fatias) + Refri 1L..."},
                    "efeito_substitutos": "Monitorar Pizza G avulsa (#1658829)",
                    "metrica_principal": "Margem total da categoria",
                    "guardrail": "Cancelamentos pela loja e tempo de preparo",
                }
            ],
        }

        salvo = salvar_diagnostico_e_propostas(self.conn, pacote, analise_ia)
        self.assertEqual(len(salvo["testes_criados"]), 1)
        tid = salvo["testes_criados"][0]

        # Aprovar teste com inicio ha 8 dias (ja bateu janela de 7d)
        dt_inicio = (datetime.date.today() - datetime.timedelta(days=8)).isoformat()
        dec = decidir_teste(self.conn, tid, aprovado=True, data_inicio_teste=dt_inicio)
        self.assertEqual(dec["status"], "aprovado")

        # Agendamento deve detectar medicao de 7 dias pendente
        pend = listar_medicoes_pendentes(self.conn)
        self.assertEqual(len(pend), 1)
        self.assertEqual(pend[0]["janela_devida"], 7)

        # Medir 7 dias (subiu item e categoria -> manter)
        med = registrar_medicao_teste(
            self.conn,
            teste_id=tid,
            janela_dias=7,
            unidades_antes=20,
            margem_unit_antes=28.0,
            unidades_depois=26,
            margem_unit_depois=28.5,
            margem_categoria_antes=1500.0,
            margem_categoria_depois=1720.0,
        )
        self.assertEqual(med["recomendacao"], "manter")

        # Encerrar teste como mantido
        enc = encerrar_teste(self.conn, tid, decisao_final="mantido", observacoes="Validado em 7 dias")
        self.assertEqual(enc["status"], "mantido")
        lista = listar_testes(self.conn, canal="cardapioweb")
        self.assertEqual(lista[0]["status"], "mantido")

    def test_agendamento_semanal_dispara_e_marca_executado(self):
        cfg = salvar_agendamento(self.conn, {"ativo": True, "dia_semana": 0, "hora": "09:00"})
        self.assertTrue(cfg["ativo"])

        segunda_10h = datetime.datetime(2026, 12, 7, 10, 0, 0)  # segunda-feira
        st1 = verificar_agendamento_devido(self.conn, agora=segunda_10h)
        self.assertTrue(st1["devido"])

        marcar_rotina_semanal_executada(self.conn, agora=segunda_10h)
        st2 = verificar_agendamento_devido(self.conn, agora=segunda_10h + datetime.timedelta(hours=2))
        self.assertFalse(st2["devido"])
        self.assertTrue(st2["ja_rodou_esta_semana"])

        # Mesmo com medicao pendente, NAO deve disparar rotina semanal em loop
        pacote = montar_pacote_matriz(
            canal="cardapioweb",
            periodo_inicio="2026-11-01",
            periodo_fim="2026-11-30",
            itens_raiox=[{"codigo_pdv": "1556753", "nome": "Combo G", "unidades": 50, "margem_unitaria": 28.0}],
        )
        salvo = salvar_diagnostico_e_propostas(
            self.conn,
            pacote,
            {
                "resumo_executivo": "Teste",
                "alertas_p0": [],
                "propostas_teste": [
                    {
                        "canal": "cardapioweb",
                        "item_nome": "Combo G",
                        "prioridade": "P1",
                        "tipo_mudanca": "descricao",
                        "problema_observado": "Ajuste texto",
                        "antes": {"descricao": "a"},
                        "depois": {"descricao": "b"},
                        "efeito_substitutos": "Nenhum",
                        "metrica_principal": "Margem",
                        "guardrail": "Cancelamentos",
                    }
                ],
            },
        )
        decidir_teste(self.conn, salvo["testes_criados"][0], aprovado=True, data_inicio_teste="2026-11-25")
        st3 = verificar_agendamento_devido(self.conn, agora=segunda_10h + datetime.timedelta(hours=3))
        self.assertFalse(st3["devido"])
        self.assertTrue(st3["tem_medicoes_pendentes"])

        # Teste inexistente deve levantar LookupError
        with self.assertRaises(LookupError):
            decidir_teste(self.conn, 999999, aprovado=True)
        with self.assertRaises(LookupError):
            encerrar_teste(self.conn, 999999, decisao_final="mantido")


if __name__ == "__main__":
    unittest.main()
