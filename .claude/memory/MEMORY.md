# Memoria do Agente

> Escopo: indice curto de memoria estatica do agente. Cobre fatos persistentes e ponteiros para topicos. Nao e diario, backlog nem historico de projeto.

## Como usar

Leia este arquivo no inicio da sessao quando precisar de preferencias persistentes, decisoes estaveis ou topicos reutilizaveis.

Mantenha curto. Se um assunto pedir detalhes, crie um topico em `.claude/memory/Topicos/` e deixe aqui apenas o ponteiro.

## Fatos persistentes

- A direcao final pertence ao Leonardo (dono da Pizzaria Monavi: funcionamento ao publico terca a domingo 18h-00h + todos os feriados; corte de `dia_operacional` no Gestao Certa as 06h da manha para entregas finalizadas na madrugada).
- **Formato obrigatorio de retorno apos concluir tarefa:** exibir sempre o quadro "Visao do Projeto Inteiro (Etapas 1 a 7)" marcando onde estamos, com sub-etapas de revisao aninhadas logo abaixo da etapa ativa.
- O agente deve buscar contexto real antes de responder sobre arquivos, projeto ou estado.
- Historico vai para diario (`01 - Sistema/Diario/`). Estado vai para `01 - Sistema/Estado.json`. Preferencias do usuario vao para `01 - Sistema/Usuario.md`.
- **VPS de producao (exclusiva do ERP Gestao Certa):** `root@189.24.7.6` (`srv2187616.hstgr.cloud`), acesso apenas por chave SSH (`C:\Users\Home\.ssh\monavi_vps_ed25519`), dominio `https://app.gestaocerta.io/`. Roda arquitetura Citadel (`gc-core:8770`, `gc-atendimento:8771`, `gc-worker-ia`, `gc-worker-integracoes` atras do Caddy, com `gestaocerta.service` parado/desabilitado), Swap `2 GB` e tempo real SSE via `postgres_listen`. OpenBot desabilitado (`0` processos).
- **Bancos na VPS:** PostgreSQL `18.7` (`18/main`, `DB_ENGINE=postgres`, `DATABASE_URL` em `/etc/gestaocerta/app.env` `root:gestaocerta 0640`) com `Schema-por-Empresa` (`public` para `master_*` e `emp_1..5`, `cw_pedidos_bruto` 7d). SQLite anterior congelado em `/var/lib/gestaocerta/db/legado_pre_pg/` (`0440`, rollback via `provisionar_postgres_vps.sh --rollback-sqlite --confirmar`). Backup diario as `06:15` via `/opt/gestaocerta/app/deploy/backup_diario.sh` (`pg_*.dump` + poda + espelho SQLite `app_*.db.gz`).
- **Codigo e Git do ERP + Workspace:** checkout oficial de trabalho do ERP no PC em `E:\Banco de Dados Monavi\app`, espelho em `E:\Agentes IA Monavi\backup-vps\gestaocerta`, producao em `/opt/gestaocerta/app`, repositorio GitHub privado `git@github.com:scalfonibra/monavi-app-web.git` (em producao direta da branch local `paegc/t01-t06` commit `deec687`; `main` ainda em `c01589c` pendente de merge/push). Workspace DellOS (`E:\Agentes IA Monavi`) versionado em `git@github.com:scalfonibra/agentes-ia-monavi.git` via chave SSH dedicada `C:\Users\Home\.ssh\monavi_github_ed25519`.
- **Scripts operacionais no PC:** `02 - Recursos/scripts/deploy_gestaocerta_vps.ps1` (deploy seguro Local -> VPS), `02 - Recursos/scripts/sincronizar_backups.ps1` (copia off-site para `backups-vps-offsite/`) e `02 - Recursos/scripts/consolidar_planilhas.py` (consolidador sob demanda da pasta `Planilhas Monavi Entrada/` acionado pelo botao **Consolidar pasta do PC** no site via protocolo `monaviconsolidar://` ou via `Consolidar_Agora.bat`).
- **Regra contábil do Leonardo (carro/combustível):** todas as despesas do carro (gasolina, manutenção, etc.) são sempre divididas **50% empresa / 50% pessoal** (`valor_empresa_centavos` / `valor_pessoal_centavos` na DRE).
- **Protocolo Unificado de Fechamento de Caixa & Mobile (`conferir-caixa-diario` + `extratos-vendas-mobile`):** usar **`Orchestrator (Argon)`** (ou `Claude Sonnet 5.5`) na conversa principal e subagentes `flash` (`invoke_subagent`) para triagem (`auditar_vinculos_caixa.py` v2.0, sempre na janela `D-2` e `D-1`) e auditoria independente pós-escrita ("quem faz não confere"). Fluxo contínuo pós-login: **Fase 0** pede todos os logins de uma vez; **Fase 1** (`coletar_mobile_t3.py`) lê iFood Pago/Ton Lourdes/Ton Galego (proibido `open` no Dual App Galego) e **encerra imediatamente** `agent-device.cmd close` + `device_close` avisando o Leonardo para desligar o celular; **Fase 2** coleta 99Food (`7001_` travado por `'ID do pedido'` + `window.open` retornando `null` sem popup) e os outros 4 portais; **Fases 3–4** revisam vínculos `1:1` (auto-conferem `fiado`/`debt_book`, filtram Rede estritamente por vendas pagas/aprovadas, checam `forma_pagamento_cobrada` e `caixa_pedido_pagamentos_override`, cruzam `PIX QRS` + complementos `idx>=1` + compostos `1:N`/`N:1`) e reportam **somente** exceções reais (cartão ausente, vendas pagas soltas e extratos sem par + informativo de gaveta).

## Topicos

- [Cardápio e Método Monavi de Atendimento](Topicos/cardapio-e-metodo-monavi.md): v1.0 fechada (13/12/2026) — preços `1/2`, proativo 50 min universal, recado/alerta ao entregador, previsão dinâmica real (preparo 5–10 min, retirada 20 min em `Rua São João, 4A`), pagamentos + pontos do site, follow-up 3 min filtrado e corte 23:59.
