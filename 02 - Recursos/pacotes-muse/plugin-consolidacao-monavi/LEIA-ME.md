# Plugin + Skill — Consolidação de Portais Monavi (Muse)

Pacote autossuficiente (`plugin` + `skill` + `references` + `scripts`) no formato padrão DellOS/Claude para o **Muse** instalar a partir deste `.zip` em **qualquer ambiente (Linux, macOS ou Windows)** — sem precisar de acesso ao drive `E:\`.

> **Segurança:** este `.zip` **não contém senhas, tokens nem chaves SSH**. Após instalar, basta configurar a variável `GESTAOCERTA_API_TOKEN` (ou criar um arquivo `.env.gestaocerta` na pasta da skill ou em `~/.env.gestaocerta` com `GESTAOCERTA_URL=https://app.gestaocerta.io` e `GESTAOCERTA_API_TOKEN=<SUA_CHAVE>`).

---

## O que vem no pacote

- `.claude-plugin/plugin.json` — manifesto do plugin (`monavi-consolidacao-portais` v1.2.0).
- `skills/consolidar-portais-monavi/SKILL.md` — rotina principal fail-closed com pré-voo único de logins, subagente de triagem e auditoria independente (sem Pluggy).
- `skills/consolidar-portais-monavi/references/`:
  - `mapa-01-99food.md` — 99Food Admin (enfileirar primeiro, trava `'ID do pedido'` no DOM para garantir `7001_`, modal loja, 41 métricas, calendário Vue `.pb-picker-panel`, interceptação `window.open` retornando `null` sem popup + `--url-99`).
  - `mapa-02-ifood.md` — iFood (`/orders` → Exportar → fallback Gmail `pizzariamonavi@gmail.com` + `.zip` OOXML salvo como `.xlsx`, sem `read_only=True`).
  - `mapa-03-rede.md` — Rede (`a.-Excel` → modal `relatório detalhado` → `gerar arquivo para baixar` → `#download-start` via DOM contra `.backdrop-target`).
  - `mapa-04-pluxee.md` — Pluxee Flutter Web (`flt-semantics-placeholder`, Alimentação + Refeição, regra `EM PROCESSAMENTO` vs `ANTECIPADO`).
  - `mapa-05-tuna.md` — Tuna CSV/XLSX (`D-1..D`).
  - `mapa-06-cruzamento-caixa.md` — cruzamento pedido a pedido pelo horário real de entrega (`Despacho`), trocas de pagamento, fiado, Ton e vouchers.
- `skills/consolidar-portais-monavi/scripts/`:
  - `coletar_downloads_muse.py` — portável (Linux/Windows): varre `Downloads`, `/tmp` ou `--pasta-downloads`, identifica os 5 portais pelo conteúdo binário, baixa URLs assinadas (`--url-99`, `--url-ifood`), consolida via API e roda o gate.
  - `consolidar_planilhas.py` — envia os arquivos para `POST /api/v1/canais/importar-universal` e organiza em `Processados/` ou `Erro/`.
  - `verificar_consolidacao_dia.py` — trava fail-closed consultando `GET /api/v1/canais/faltantes` (retorna código `0` somente quando `dias_faltantes = []` no dia alvo).
  - `auditar_vinculos_caixa.py` — auditoria `?mode=ro` que separa vínculos `1:1` seguros (`AUTO_SEGUROS_1A1`) do que exige decisão humana (`EXIGE_DECISAO_HUMANA`).

---

## Como instalar no Muse

1. Anexe o arquivo **`plugin-consolidacao-monavi-v1.2.zip`** direto no chat do Muse.
2. Envie junto:
   > *"Instale este plugin/skill (`skills/consolidar-portais-monavi`, mantendo `references/` e `scripts/`). Depois leia o `SKILL.md` e teste `python scripts/verificar_consolidacao_dia.py` (se faltar `GESTAOCERTA_API_TOKEN`, me peça para configurar em `.env.gestaocerta`)."*
3. No dia a dia, basta pedir: **`iniciar consolidação`**.
