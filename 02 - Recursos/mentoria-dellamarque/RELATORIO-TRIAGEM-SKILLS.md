---
tags: mentoria, foodgrowth, skills, triagem
Data de Criacao: 2026-12-07
Ultima Atualizacao: 2026-12-07
connects_to:
  - {doc: 'MAPA-GERAL-MENTORIA.md', why: 'O mapa localiza os materiais da mentoria que fundamentam esta triagem.'}
---

SE instalando, consultando ou atualizando skills recebidas da FoodGrowth:
  consultar este relatório e preservar as customizações locais da Monavi
SENAO:
  nenhuma ação necessária

> Escopo: comparação dos 11 pacotes extraídos com `.claude/skills/` e `rotina-fruta-baixa/`, registro de instalação das skills da Etapa 7 e orientação de uso na Pizzaria Monavi | não autoriza alteração de credenciais, portais ou rotinas externas

# Relatório de Triagem de Skills — Mentoria Dellamarque (FoodGrowth)

## Regra de integridade

A comparação foi validada via script Python por caminhos de fonte, existência do destino, tamanho e SHA-256. Nenhum arquivo protegido foi sobrescrito (`CLAUDE.md`, `01 - Sistema/Estado.json`, `.claude/rules/*`, `.claude/memory/*` nem as skills pré-existentes da Monavi). As cinco skills de `rotina-fruta-baixa/` permanecem intactas.

## Resultado por pacote (FoodGrowth + Skills Próprias Etapa 7)

| Pacote / Frente | Conteúdo de skill encontrado | Status e destino | Função e uso na Pizzaria Monavi |
|---|---|---|---|
| `alinhar-expectativa` | `alinhar-expectativa` (`8.615 B`) | **Já existia — mantida** em `.claude/skills/alinhar-expectativa/` (`2.028 B`). Versão do Club arquivada em `skills-extraidas/alinhar-expectativa/`. | Clareia pedidos e premissas antes da execução. A versão DellOS local foi mantida sem sobrescrita. |
| `coletar-relatorio-ifood` | `coletar-relatorio-ifood` + `LEIA-ME.md` + `procedimento-coleta.md` | **Instalada em `.claude/skills/coletar-relatorio-ifood/`** (`4` arquivos). | Coleta relatórios financeiros, de vendas e desempenho mensal no portal iFood (somente leitura; complementar a `coletar-dados-ifood`). |
| `conexao-cardapio-web` | `conexao-cardapio-web`, `Configurações/`, `Documentação/`, 32 scripts e exemplos | **Instalada em `.claude/skills/conexao-cardapio-web/`** (`47` arquivos, pastas normalizadas sem mojibake e `clientes.json` apenas template). | Referência oficial da API Cardápio Web. Credenciais reais ficam fora da skill (`~/.conexao-cardapio-web/`). |
| `conexao-instagram` | `Manual - Conexao Instagram.md` e `config.exemplo.json` (sem `SKILL.md`) | **Arquivada em Recursos:** `skills-extraidas/conexao-instagram/`. | Manual de conexão à API do Instagram para futura frente de conteúdo/tráfego. |
| `executar-fotorad` | `executar-fotorad` + 8 referências | **Instalada em `.claude/skills/executar-fotorad/`** (`10` arquivos; SHA-256 idêntico ao de `plugin-dellos`). | Gera prompts e direcionamento visual no padrão FotoRAD para fotos de pizzas, combos e banners. |
| `escrever-whatsapp` | `escrever-whatsapp` (`9.375 B`) | **Já existia — mantida** (conteúdo 100% idêntico em `.claude/skills/escrever-whatsapp/`). | Redige mensagens no WhatsApp sem enviar sozinha (toda saída exige revisão). |
| `meta-ads` (legado) | `analisar-campanha-meta-ads` (`9.797 B`) e `gerenciar-campanha-meta-ads` (`11.250 B`, 6 arquivos) | `gerenciar-campanha-meta-ads` presente em `.claude/skills/gerenciar-campanha-meta-ads/` (legado com scripts Graph API); `analisar-campanha-meta-ads` substituída pela versão mais recente de `trafego-ia`. Pacote integral preservado em `skills-extraidas/meta-ads/`. | **Recomendação:** usar a suíte atualizada `trafego-ia` (`30/11/2026`) no fluxo semanal; consultar `gerenciar-campanha-meta-ads` / `skills-extraidas/meta-ads/` apenas se precisar dos scripts diretos em Python. |
| `operar-notebooklm` | `operar-notebooklm` + 7 referências (`9` arquivos) | **Instalada em `.claude/skills/operar-notebooklm/`**. | **Aviso de segurança:** conector `notebooklm-mcp-cli` não é oficial e pode gerar bloqueio de conta Google (`LEIA-ME.md`). Na Monavi, optou-se por usar apenas a **interface web oficial** na conta `pizzariamonavi@gmail.com`. |
| `plugin-dellos` | 16 skills internas + base | **Comparadas uma a uma; existentes mantidas.** Única ausência local (`executar-fotorad`) instalada acima. | Base DellOS e referências do sistema; customizações locais da Monavi preservadas. |
| `programar-execucoes` | `programar-execucoes` + scripts (`5` arquivos) | **Instalada em `.claude/skills/programar-execucoes/`**. | Prepara agendamentos locais. Pela regra do projeto, rotinas só rodam após autorização explícita do Leonardo. |
| `trafego-ia` (suíte `30/11/2026`) | `iniciar-trabalho-de-trafego`, `operar-meta-ads`, `analisar-campanha-meta-ads`, `otimizar-campanha-meta-ads`, `subir-campanha-meta-ads` | **Cinco skills instaladas** em `.claude/skills/<nome>/`. | Fluxo semanal completo de Meta Ads para delivery. Análise é somente leitura; qualquer gasto ou mudança exige confirmação humana. |
| `rotina-fruta-baixa` (pré-existente) | `acompanhar-acoes-ifood`, `analisar-dados-ifood`, `ativar-rotina`, `coletar-dados-ifood`, `estudar-regiao-ifood` | **Já existiam — mantidas.** | Engenharia de cardápio, funil iFood e estudo regional. |
| **Etapa 7.2 (Monavi Proativa)** | `alerta-proativo-monavi` e `atualizar-insumos-monavi` | **Criadas em `.claude/skills/`** (ligadas a `02 - Recursos/scripts/alerta_proativo_monavi.py`). | Monitoramento semanal/sob demanda de margem, CMV, promoções 99Food/iFood, DRE e revisão de preços de insumos/fornecedores (somente leitura). |

## Comparações exatas dos duplicados (`SHA-256`)

| Skill | Origem FoodGrowth (`bytes`; `SHA-256`) | Cópia local (`bytes`; `SHA-256`) | Decisão |
|---|---|---|---|
| `alinhar-expectativa` | `8615`; `21e54f9f11eb138dc3543769b747dc759389ea24d403f30a6985a4854aa15c70` | `2028`; `d358093dec330614a0f6cb2e833dad51ace160fc5219ea0bde0eaf528047b66a` | Diferentes; versão local DellOS mantida sem sobrescrita. |
| `escrever-whatsapp` | `9375`; `fe2c40aefb163a0906670b59a6cb2b89792d72a24f110f3740f8e1580e7ff760` | `9375`; `fe2c40aefb163a0906670b59a6cb2b89792d72a24f110f3740f8e1580e7ff760` | Idênticas; mantida. |

### Comparativo detalhado de `plugin-dellos`

| Skill | Plugin (`bytes`; `SHA-256` 12) | Local (`bytes`; `SHA-256` 12) | Resultado |
|---|---:|---:|---|
| `alinhar-expectativa` | `1980`; `f27c792fcdfe` | `2028`; `d358093dec33` | já existia, diferente; local mantida |
| `buscar-contexto-profundo` | `1489`; `421aebdcddb9` | `1489`; `421aebdcddb9` | idêntica, mantida |
| `concluir-projeto` | `2013`; `f6bbe0163029` | `3431`; `ab0d3ac6a19d` | já existia, diferente; local mantida |
| `conduzir-trabalho` | `22513`; `2d78cf3bdf61` | `22590`; `4a7414160a8b` | já existia, diferente; local mantida |
| `criar-projeto` | `2718`; `91acf73b3519` | `5927`; `4d514c526db3` | já existia, diferente; local mantida |
| `criar-skill` | `1872`; `53e0ec29c680` | `1872`; `53e0ec29c680` | idêntica, mantida |
| `criar-trabalho` | `1985`; `4f7578e2c0b9` | `6651`; `2169b957a6ff` | já existia, diferente; local mantida |
| `curar-memoria` | `1449`; `7d2526689e95` | `1449`; `7d2526689e95` | idêntica, mantida |
| `escrever-prompt-goal` | `1926`; `55cf6825184f` | `1926`; `55cf6825184f` | idêntica, mantida |
| `executar-fotorad` | `12512`; `6afa18a77beb` | `12512`; `6afa18a77beb` | instalada via pacote Club (hash idêntico) |
| `extrair-conhecimento` | `2027`; `cc4e7b247218` | `2027`; `cc4e7b247218` | idêntica, mantida |
| `fechar-sessao` | `3341`; `a35e611991f9` | `3771`; `0381231374fc` | já existia, diferente; local mantida |
| `iniciar-sessao` | `6429`; `d281a5056ddc` | `7621`; `2e447d73f64a` | já existia, diferente; local mantida |
| `registrar-usuario` | `1445`; `de74cf6d1c04` | `1445`; `de74cf6d1c04` | idêntica, mantida |
| `resolver-definitivo` | `2049`; `b7c2ce786737` | `2053`; `dff33b494a7c` | já existia, diferente; local mantida |
| `tensionar-decisao` | `1874`; `f02f1d119817` | `1952`; `cd1f601279e1` | já existia, diferente; local mantida |

### Complementaridade com `rotina-fruta-baixa`

- `coletar-relatorio-ifood` (pacote *Club*): relatórios financeiros, repasses, disponibilidade e fechamento mensal no Portal iFood.
- `coletar-dados-ifood` (pacote *Fruta Baixa*): funil do cardápio, conversão, itens e estudo regional. Ambas convivem sem conflito em `.claude/skills/`.
