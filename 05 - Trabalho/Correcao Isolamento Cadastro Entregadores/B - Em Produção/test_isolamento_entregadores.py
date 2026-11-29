# -*- coding: utf-8 -*-
"""Suíte de testes para isolamento de entregadores, código E## monotônico e reparo Tales x Igor."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import gzip
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

BACKEND_DIR = Path(r"E:\Banco de Dados Monavi\app\backend")
SCRIPT_REPARO = Path(__file__).resolve().parent / "reparar_dados_tales_igor.py"
SSH_KEY = Path(r"C:\Users\Home\.ssh\monavi_vps_ed25519")
VPS_BACKUP_REMOTE = "root@189.24.7.6:/var/lib/gestaocerta/backups/app_2026-11-29_061501.db.gz"


def _carregar_modulos(tmp_db: Path):
    os.environ["DB_PATH"] = str(tmp_db)
    if str(BACKEND_DIR) not in sys.path:
        sys.path.insert(0, str(BACKEND_DIR))
    import db
    import despacho_service
    import entregadores_service
    import equipe_service
    from fichas_service import Erro

    return db, despacho_service, entregadores_service, equipe_service, Erro


def rodar_suite_a() -> dict:
    print("=== SUITE A: Banco novo isolado ===")
    tmp_dir = Path(tempfile.mkdtemp(prefix="monavi_iso_suite_a_"))
    tmp_db = tmp_dir / "teste_iso.db"
    try:
        db, despacho_service, entregadores_service, equipe_service, Erro = _carregar_modulos(tmp_db)
        with db.usar_empresa(1, str(tmp_db)):
            db.migrar()
            agora_dt = datetime(2026, 11, 29, 10, 0, 0, tzinfo=timezone(timedelta(hours=-3)))
            ts = agora_dt.isoformat(timespec="seconds")

            # 1. Cria Tales (E03, inativo, apelido Thales Dimitri, cw_cliente_id=43204080)
            with db.transacao() as con:
                con.execute(
                    """INSERT INTO entregadores (
                           empresa_id, codigo, nome, nome_foody, apelidos_json, cw_cliente_id,
                           telefone, ativo, criado_em, atualizado_em
                       ) VALUES (1, 'E03', 'Tales Dimitri', 'Thales Dimitri', '["Thales Dimitri"]',
                                 '43204080', '82996371697', 0, ?, ?)""",
                    (ts, ts),
                )
                # Entrada pendente Google de "Thales Dimitri" (email novo) -> nasce com E04
                res_p1 = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_thales_1", "email": "thalesdimitri@gmail.com", "nome": "Thales Dimitri"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                assert res_p1["tipo"] == "pendente", res_p1
                p1_id = res_p1["entregador_pendente"]["id"]
                p1_row = con.execute("SELECT codigo FROM entregadores WHERE id=?", (p1_id,)).fetchone()
                assert p1_row["codigo"] == "E04", f"Esperado E04, veio {p1_row['codigo']}"

            entregadores_service.gerenciar_aprovacao_google(p1_id, {"acao": "aprovar_novo"})
            base_res = entregadores_service.garantir_base()
            assert base_res["fundidos"] == [], f"Nao podia fundir: {base_res}"

            with db.leitura() as con:
                tales_r = con.execute("SELECT id, codigo, apelidos_json FROM entregadores WHERE codigo='E03'").fetchone()
                p1_chk = con.execute("SELECT id, codigo FROM entregadores WHERE id=?", (p1_id,)).fetchone()
                assert p1_chk is not None and p1_chk["codigo"] == "E04", "E04 nao podia ter sido apagado!"
                assert "E04" not in json.loads(tales_r["apelidos_json"]), "Codigo E04 vazou em apelidos_json!"

            # 2. Exclui E04 e cria pendente Google "Igor Rafael" -> deve receber E05 (nunca reutiliza E04)
            entregadores_service.excluir_entregador(p1_id)
            with db.transacao() as con:
                res_p2 = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_igor_1", "email": "igor@gmail.com", "nome": "Igor Rafael"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                assert res_p2["tipo"] == "pendente", res_p2
                igor_id = res_p2["entregador_pendente"]["id"]
                igor_row = con.execute("SELECT codigo FROM entregadores WHERE id=?", (igor_id,)).fetchone()
                assert igor_row["codigo"] == "E05", f"Esperado E05 (sem reutilizar E04), veio {igor_row['codigo']}"
            entregadores_service.gerenciar_aprovacao_google(igor_id, {"acao": "aprovar_novo"})

            # 3. Fiado debt_book do cliente Thales Dimitri (43204080) vai para Tales (E03), nunca para Igor (E05)
            with db.transacao() as con:
                con.execute("UPDATE entregadores SET ativo=1 WHERE id=?", (tales_r["id"],))
                raw = json.dumps({
                    "id": 313007600,
                    "display_id": 55,
                    "created_at": "2026-11-28T22:19:08-03:00",
                    "customer": {"id": 43204080, "name": "Thales Dimitri", "phone": "82996371697"},
                    "payments": [{"payment_method": "debt_book", "total": 76.0, "status": "paid"}],
                    "items": [{"name": "Pizza", "quantity": 1}],
                })
                con.execute(
                    """INSERT INTO cw_pedidos (
                           cw_order_id, display_id, dia_operacional, created_at, status,
                           cliente_nome, eh_lanche_equipe, cmv_status, raw_json, atualizado_em
                       ) VALUES ('313007600', '55', '2026-11-28', '2026-11-28T22:19:08-03:00', 'closed',
                                 'Thales Dimitri', 0, 'completo', ?, ?)""",
                    (raw, ts),
                )
                fiado_res = equipe_service.sincronizar_fiados_periodo_con(con, "2026-11-28", "2026-11-28")
                assert fiado_res["entregadores_novos"] == 1, fiado_res
                lanc = con.execute(
                    "SELECT entregador_id, entregador_nome, valor_centavos FROM entregadores_lancamentos WHERE cw_order_id='313007600'"
                ).fetchone()
                assert lanc["entregador_id"] == tales_r["id"] and lanc["valor_centavos"] == -7600, dict(lanc)

            # 4. Bloqueio de vincular pendente Google a entregador que ja tem outra conta Google
            with db.transacao() as con:
                res_p3 = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_terceiro_1", "email": "terceiro@gmail.com", "nome": "Terceiro"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                p3_id = res_p3["entregador_pendente"]["id"]
                p3_row = con.execute("SELECT codigo FROM entregadores WHERE id=?", (p3_id,)).fetchone()
                assert p3_row["codigo"] == "E06", p3_row["codigo"]

            try:
                entregadores_service.gerenciar_aprovacao_google(
                    p3_id, {"acao": "vincular", "entregador_destino_id": igor_id}
                )
                raise AssertionError("Deveria ter bloqueado vincular em quem ja tem Gmail!")
            except Erro as exc:
                assert exc.status == 409, f"Esperado 409, veio {exc.status}: {exc.mensagem}"

            # 5. Bloqueio codigo duplicado (409), cw_cliente_id duplicado (409), e troca de email_google zera google_sub + revoga sessao
            try:
                entregadores_service.atualizar_entregador(igor_id, {"codigo": "E03"})
                raise AssertionError("Deveria ter bloqueado codigo duplicado!")
            except Erro as exc:
                assert exc.status == 409, exc.status

            try:
                entregadores_service.atualizar_entregador(igor_id, {"cw_cliente_id": "43204080"})
                raise AssertionError("Deveria ter bloqueado cw_cliente_id duplicado!")
            except Erro as exc:
                assert exc.status == 409, exc.status

            with db.transacao() as con:
                con.execute(
                    """INSERT INTO despacho_entregador_sessoes
                       (empresa_id, entregador_id, token_hash, criado_em, expira_em, ultimo_uso_em)
                       VALUES (1, ?, 'hash_sessao_igor', ?, ?, ?)""",
                    (igor_id, ts, "2099-01-01T00:00:00-03:00", ts),
                )
            entregadores_service.atualizar_entregador(igor_id, {"email_google": "igor.novo@gmail.com"})
            with db.leitura() as con:
                igor_pos = con.execute("SELECT google_sub, email_google FROM entregadores WHERE id=?", (igor_id,)).fetchone()
                sess = con.execute("SELECT revogado_em FROM despacho_entregador_sessoes WHERE entregador_id=?", (igor_id,)).fetchone()
                assert igor_pos["google_sub"] is None, "google_sub devia ter sido zerado"
                assert igor_pos["email_google"] == "igor.novo@gmail.com"
                assert sess["revogado_em"] is not None, "Sessao devia ter sido revogada"

            # 6. Fallback por email_google NAO sobrescreve google_sub quando ja existe outro sub
            with db.transacao() as con:
                con.execute("UPDATE entregadores SET google_sub='sub_igor_antigo' WHERE id=?", (igor_id,))
                bloq = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_invasor_diferente", "email": "igor.novo@gmail.com", "nome": "Outro"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                assert bloq["tipo"] == "bloqueado", bloq
                igor_chk = con.execute("SELECT google_sub FROM entregadores WHERE id=?", (igor_id,)).fetchone()
                assert igor_chk["google_sub"] == "sub_igor_antigo", "Sobrescreveu google_sub existente!"

            # 7. _fundir_entregador recusa contas com google_sub diferentes
            with db.transacao() as con:
                con.execute("UPDATE entregadores SET google_sub='sub_tales' WHERE id=?", (tales_r["id"],))
                igor_row_full = con.execute("SELECT * FROM entregadores WHERE id=?", (igor_id,)).fetchone()
                try:
                    entregadores_service._fundir_entregador(con, tales_r["id"], igor_row_full)
                    raise AssertionError("Deveria ter bloqueado _fundir_entregador com google_sub distintos!")
                except Erro as exc:
                    assert exc.status == 409, exc.status

            # 8. foody_service.mapa_nomes_entregadores ignora eh_teste, codigo e E## em apelidos
            import foody_service
            with db.transacao() as con:
                con.execute(
                    """INSERT INTO entregadores (
                           empresa_id, codigo, nome, nome_foody, apelidos_json, ativo, criado_em, atualizado_em
                       ) VALUES (1, 'E100', 'Lucas Mota', 'E100', '["E99", "Motoboy Lucas"]', 1, ?, ?)""",
                    (ts, ts),
                )
                mapa = foody_service.mapa_nomes_entregadores(con)
                assert "teste" not in mapa and "entregador teste" not in mapa, f"eh_teste vazou no mapa: {mapa}"
                for cod_vazado in ("e03", "e05", "e99", "e100"):
                    assert cod_vazado not in mapa, f"Codigo {cod_vazado} vazou no mapa: {mapa}"
                assert foody_service.normalizar_nome_entregador("Teste Silva", mapa) == "Teste Silva"
                assert foody_service.normalizar_nome_entregador("E100", mapa) == "E100"
                assert foody_service.normalizar_nome_entregador("Motoboy Lucas", mapa) == "Lucas Mota"

            # 9. gerenciar_aprovacao_google: bloqueio de credencial parcial e acao recusar
            with db.transacao() as con:
                cur_d1 = con.execute(
                    """INSERT INTO entregadores (
                           empresa_id, codigo, nome, google_sub, email_google, ativo, status_aprovacao, criado_em, atualizado_em
                       ) VALUES (1, 'E101', 'Dest Sub Only', 'sub_dest_only', NULL, 1, 'aprovado', ?, ?)""",
                    (ts, ts),
                )
                dest_sub_id = int(cur_d1.lastrowid)
                cur_o1 = con.execute(
                    """INSERT INTO entregadores (
                           empresa_id, codigo, nome, google_sub, email_google, ativo, status_aprovacao, criado_em, atualizado_em
                       ) VALUES (1, 'E102', 'Orig Email Only', NULL, 'orig_only@gmail.com', 0, 'pendente', ?, ?)""",
                    (ts, ts),
                )
                orig_email_id = int(cur_o1.lastrowid)
                cur_d2 = con.execute(
                    """INSERT INTO entregadores (
                           empresa_id, codigo, nome, google_sub, email_google, ativo, status_aprovacao, criado_em, atualizado_em
                       ) VALUES (1, 'E103', 'Dest Email Only', NULL, 'dest_only@gmail.com', 1, 'aprovado', ?, ?)""",
                    (ts, ts),
                )
                dest_email_id = int(cur_d2.lastrowid)
                cur_o2 = con.execute(
                    """INSERT INTO entregadores (
                           empresa_id, codigo, nome, google_sub, email_google, ativo, status_aprovacao, criado_em, atualizado_em
                       ) VALUES (1, 'E104', 'Orig Sub Only', 'sub_orig_only', NULL, 0, 'pendente', ?, ?)""",
                    (ts, ts),
                )
                orig_sub_id = int(cur_o2.lastrowid)
                db._registrar_codigo_entregador_seq_con(con, "E104", empresa_id=1)

            for orig_id, dest_id, msg in (
                (orig_email_id, dest_sub_id, "email sobre destino que ja tem sub"),
                (orig_sub_id, dest_email_id, "sub sobre destino que ja tem email"),
            ):
                try:
                    entregadores_service.gerenciar_aprovacao_google(
                        orig_id, {"acao": "vincular", "entregador_destino_id": dest_id}
                    )
                    raise AssertionError(f"Deveria ter bloqueado vinculo ({msg})!")
                except Erro as exc:
                    assert exc.status == 409, f"{msg}: esperado 409, veio {exc.status}"

            with db.transacao() as con:
                res_rec = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_recusar_1", "email": "recusar1@gmail.com", "nome": "Recusado Um"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                id_rec = res_rec["entregador_pendente"]["id"]
                cod_rec = con.execute("SELECT codigo FROM entregadores WHERE id=?", (id_rec,)).fetchone()["codigo"]
                assert cod_rec == "E105", f"Esperado E105, veio {cod_rec}"
                con.execute(
                    """INSERT INTO despacho_entregador_sessoes
                       (empresa_id, entregador_id, token_hash, criado_em, expira_em, ultimo_uso_em)
                       VALUES (1, ?, 'hash_recusar_1', ?, ?, ?)""",
                    (id_rec, ts, "2099-01-01T00:00:00-03:00", ts),
                )
            entregadores_service.gerenciar_aprovacao_google(id_rec, {"acao": "recusar"})
            with db.transacao() as con:
                row_rec = con.execute(
                    "SELECT ativo, status_aprovacao FROM entregadores WHERE id=?", (id_rec,)
                ).fetchone()
                sess_rec = con.execute(
                    "SELECT revogado_em FROM despacho_entregador_sessoes WHERE entregador_id=?", (id_rec,)
                ).fetchone()
                assert row_rec["ativo"] == 0 and row_rec["status_aprovacao"] == "recusado", dict(row_rec)
                assert sess_rec["revogado_em"] is not None, "Sessao do recusado devia ser revogada"
                res_pos_rec = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_pos_rec", "email": "posrec@gmail.com", "nome": "Pos Recusa"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                id_pos_rec = res_pos_rec["entregador_pendente"]["id"]
                cod_pos_rec = con.execute("SELECT codigo FROM entregadores WHERE id=?", (id_pos_rec,)).fetchone()["codigo"]
                assert cod_pos_rec == "E106", f"Codigo do recusado E105 foi reutilizado: {cod_pos_rec}"

            # 10. despacho_service.atualizar_entregador_despacho e criar_entregador (unicidade, seq manual e sessoes)
            try:
                entregadores_service.criar_entregador({"nome": "lucas mota"})
                raise AssertionError("criar_entregador deveria bloquear nome duplicado!")
            except Erro as exc:
                assert exc.status == 409, exc.status

            entregadores_service.criar_entregador({"nome": "Despacho Teste", "email_google": "desp1@gmail.com"})
            with db.leitura() as con:
                d_row = con.execute("SELECT id FROM entregadores WHERE nome='Despacho Teste'").fetchone()
                d_id = int(d_row["id"])
            with db.transacao() as con:
                con.execute("UPDATE entregadores SET google_sub='sub_desp1' WHERE id=?", (d_id,))
                con.execute(
                    """INSERT INTO despacho_entregador_sessoes
                       (empresa_id, entregador_id, token_hash, criado_em, expira_em, ultimo_uso_em)
                       VALUES (1, ?, 'hash_desp_1', ?, ?, ?)""",
                    (d_id, ts, "2099-01-01T00:00:00-03:00", ts),
                )

            for payload, msg in (
                ({"nome": "tales dimitri"}, "nome duplicado"),
                ({"codigo": "E03"}, "codigo duplicado"),
            ):
                try:
                    despacho_service.atualizar_entregador_despacho(d_id, payload)
                    raise AssertionError(f"atualizar_entregador_despacho deveria bloquear {msg}!")
                except Erro as exc:
                    assert exc.status == 409, f"{msg}: esperado 409, veio {exc.status}"

            despacho_service.atualizar_entregador_despacho(
                d_id, {"codigo": "E150", "email_google": "desp2@gmail.com"}
            )
            with db.transacao() as con:
                seq_v = con.execute(
                    "SELECT valor FROM despacho_config WHERE empresa_id=1 AND chave='entregador_codigo_seq'"
                ).fetchone()["valor"]
                assert int(seq_v) >= 150, f"Seq devia ser >= 150, veio {seq_v}"
                d_pos = con.execute("SELECT google_sub, email_google FROM entregadores WHERE id=?", (d_id,)).fetchone()
                s1 = con.execute(
                    "SELECT revogado_em FROM despacho_entregador_sessoes WHERE token_hash='hash_desp_1'"
                ).fetchone()
                assert d_pos["google_sub"] is None and d_pos["email_google"] == "desp2@gmail.com", dict(d_pos)
                assert s1["revogado_em"] is not None, "Sessao devia ser revogada ao trocar Gmail no despacho"
                con.execute(
                    """INSERT INTO despacho_entregador_sessoes
                       (empresa_id, entregador_id, token_hash, criado_em, expira_em, ultimo_uso_em)
                       VALUES (1, ?, 'hash_desp_2', ?, ?, ?)""",
                    (d_id, ts, "2099-01-01T00:00:00-03:00", ts),
                )

            despacho_service.atualizar_entregador_despacho(d_id, {"ativo": 0})
            with db.leitura() as con:
                d_in = con.execute("SELECT ativo FROM entregadores WHERE id=?", (d_id,)).fetchone()
                s2 = con.execute(
                    "SELECT revogado_em FROM despacho_entregador_sessoes WHERE token_hash='hash_desp_2'"
                ).fetchone()
                assert d_in["ativo"] == 0 and s2["revogado_em"] is not None

            # 11. Isolamento multiempresa: empresa_2.db inicia em E01 e nao enxerga entregadores da empresa 1
            tmp_db_emp2 = tmp_dir / "empresa_2.db"
            with db.usar_empresa(2, str(tmp_db_emp2)):
                db.migrar()
                with db.leitura() as con2:
                    seq_2_row = con2.execute(
                        "SELECT valor FROM despacho_config WHERE empresa_id=1 AND chave='entregador_codigo_seq'"
                    ).fetchone()
                    seq_2 = seq_2_row["valor"] if seq_2_row else "0"
                    assert seq_2 == "0", f"Empresa nova devia iniciar seq em 0 (TESTE=0), veio {seq_2}"
                entregadores_service.criar_entregador({"nome": "Entregador Empresa Dois"})
                with db.leitura() as con2:
                    e2_row = con2.execute(
                        "SELECT codigo FROM entregadores WHERE nome='Entregador Empresa Dois'"
                    ).fetchone()
                    seq_2_pos = con2.execute(
                        "SELECT valor FROM despacho_config WHERE empresa_id=1 AND chave='entregador_codigo_seq'"
                    ).fetchone()
                    assert e2_row is not None and e2_row["codigo"] == "E01", f"Esperado E01, veio {e2_row}"
                    assert seq_2_pos is not None and seq_2_pos["valor"] == "1", f"Esperado seq 1, veio {seq_2_pos}"
                    mapa2 = foody_service.mapa_nomes_entregadores(con2)
                    assert "entregador empresa dois" in mapa2
                    for vazado in ("tales dimitri", "igor rafael", "lucas mota"):
                        assert vazado not in mapa2, f"Vazamento da empresa 1 na empresa 2: {vazado}"
                    assert con2.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

            # Verifica integridade final e indice unico
            with db.leitura() as con:
                idx = con.execute(
                    "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_entregadores_emp_codigo'"
                ).fetchone()
                assert idx is not None, "Indice idx_entregadores_emp_codigo nao criado!"
                assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

        print("SUITE A PASSOU (11/11 cenarios).")
        return {"ok": True, "cenarios": 11}
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def rodar_suite_b() -> dict:
    print("=== SUITE B: Copia temporaria do backup real de hoje (2026-11-29_061501) ===")
    tmp_dir = Path(tempfile.mkdtemp(prefix="monavi_iso_suite_b_"))
    gz_local = tmp_dir / "app_2026-11-29_061501.db.gz"
    db_local = tmp_dir / "backup_real_isolado.db"
    try:
        subprocess.run(
            ["scp", "-i", str(SSH_KEY), "-o", "BatchMode=yes", VPS_BACKUP_REMOTE, str(gz_local)],
            check=True,
        )
        with gzip.open(gz_local, "rb") as f_in, open(db_local, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

        # Dry-run primeiro (somente leitura)
        dry = subprocess.run(
            [sys.executable, str(SCRIPT_REPARO), "--db", str(db_local)],
            check=True,
            capture_output=True,
            text=True,
        )
        dry_json = json.loads(dry.stdout)
        assert dry_json["modo"] == "dry-run"
        assert dry_json["antes"]["lancamento_58"]["entregador_id"] == 70

        # Aplicar reparo na copia temporaria
        apl = subprocess.run(
            [sys.executable, str(SCRIPT_REPARO), "--db", str(db_local), "--aplicar"],
            check=True,
            capture_output=True,
            text=True,
        )
        apl_json = json.loads(apl.stdout)
        assert apl_json["modo"] == "aplicado"
        assert apl_json["integrity_check"] == "ok"
        assert apl_json["fundidos"] == []

        depois = apl_json["depois"]
        assert depois["lancamento_58"]["entregador_id"] == 3
        assert depois["lancamento_58"]["entregador_nome"] == "Tales Dimitri"
        assert depois["idx_entregadores_emp_codigo"] is True
        assert depois["entregador_codigo_seq"] == "21", depois["entregador_codigo_seq"]

        folha_map = {r["entregador_id"]: r for r in depois["folha_2026_11_28"]}
        igor_f = folha_map[70]
        assert igor_f["entregas_qtd"] == 21, igor_f
        assert igor_f["diaria_centavos"] == 7000, igor_f
        assert igor_f["taxas_centavos"] == 4800, igor_f
        assert igor_f["desconto_cw_centavos"] == 0, igor_f
        assert igor_f["total_centavos"] == 11800, igor_f

        tales_f = folha_map[3]
        assert tales_f["entregas_qtd"] == 0, tales_f
        assert tales_f["desconto_cw_centavos"] == -7600, tales_f
        assert tales_f["total_centavos"] == -7600, tales_f

        # Verifica John (66) e Suan (67) intactos
        assert folha_map[66]["total_centavos"] == 14500, folha_map[66]
        assert folha_map[67]["total_centavos"] == 13700, folha_map[67]

        # Consolidado semanal Tales (2026-11-23..29): 35 entregas, total 25200
        assert depois["tales_consolidado_semana"]["entregas"] == 35, depois["tales_consolidado_semana"]
        assert depois["tales_consolidado_semana"]["total_centavos"] == 25200, depois["tales_consolidado_semana"]

        # Ranking semanal 2026-11-23
        rank_map = {r["entregador_nome"]: r for r in depois["ranking_semana_2026_11_23"]}
        assert rank_map["Tales Dimitri"]["entregas"] == 35, rank_map["Tales Dimitri"]
        assert rank_map["Tales Dimitri"]["dias_qtd"] == 3, rank_map["Tales Dimitri"]
        assert rank_map["Igor Rafael"]["entregas"] == 21, rank_map["Igor Rafael"]
        assert rank_map["Igor Rafael"]["dias_qtd"] == 1, rank_map["Igor Rafael"]

        # Testa geracao de proximo codigo E22 -> exclui -> E23 e garantir_base() == []
        db, despacho_service, entregadores_service, _eq, _Err = _carregar_modulos(db_local)
        with db.usar_empresa(1, str(db_local)):
            gb = entregadores_service.garantir_base()
            assert gb["fundidos"] == [], gb
            agora_dt = datetime(2026, 11, 29, 10, 30, 0, tzinfo=timezone(timedelta(hours=-3)))
            with db.transacao() as con:
                p_sim = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_novo_teste", "email": "novoteste22@gmail.com", "nome": "Novo Teste 22"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                id_22 = p_sim["entregador_pendente"]["id"]
                cod_22 = con.execute("SELECT codigo FROM entregadores WHERE id=?", (id_22,)).fetchone()["codigo"]
                assert cod_22 == "E22", f"Esperado E22, veio {cod_22}"
            entregadores_service.gerenciar_aprovacao_google(id_22, {"acao": "aprovar_novo"})
            entregadores_service.excluir_entregador(id_22)
            with db.transacao() as con:
                p_sim2 = despacho_service._aplicar_identidade_google_con(
                    con,
                    {"sub": "sub_novo_teste_2", "email": "novoteste23@gmail.com", "nome": "Novo Teste 23"},
                    {"entregador_sessao_horas": 12},
                    "UA-test",
                    agora_dt,
                )
                id_23 = p_sim2["entregador_pendente"]["id"]
                cod_23 = con.execute("SELECT codigo FROM entregadores WHERE id=?", (id_23,)).fetchone()["codigo"]
                assert cod_23 == "E23", f"Esperado E23 apos excluir E22, veio {cod_23}"
            with db.leitura() as con:
                assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

        print("SUITE B PASSOU (backup real isolado 2026-11-29_061501 validado com sucesso).")
        return {
            "ok": True,
            "igor_folha_28": igor_f,
            "tales_folha_28": tales_f,
            "tales_consolidado_semana": depois["tales_consolidado_semana"],
            "ranking_tales": rank_map["Tales Dimitri"],
            "ranking_igor": rank_map["Igor Rafael"],
            "codigos_simulados": ["E22", "E23"],
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    res_a = rodar_suite_a()
    res_b = rodar_suite_b()
    print(json.dumps({"suite_a": res_a, "suite_b": res_b}, ensure_ascii=False, indent=2))
