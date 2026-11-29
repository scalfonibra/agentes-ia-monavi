# Tarefa: Executar Sub-etapa 7.4 (`estudar-regiao-ifood`) — Pizzaria Monavi - Maceio

Execute a skill `estudar-regiao-ifood` completa para a loja **Pizzaria Monavi - Maceio** usando o navegador conectado ao Chrome do usuário (com a conta do iFood já logada).

## Pasta de trabalho e caminhos obrigatórios
- **Raiz do workspace:** `E:\Agentes IA Monavi`
- **Skill a seguir fielmente:** `E:\Agentes IA Monavi\.claude\skills\estudar-regiao-ifood\SKILL.md`
- **Scripts da skill:** `E:\Agentes IA Monavi\.claude\skills\estudar-regiao-ifood\scripts\` (`loja.py`, `lote.py`, `rodada.py`, `acompanhamento.py`, `leitor-loja.js`)
- **Pasta da rotina:** `E:\Agentes IA Monavi\Recursos\Rotinas\Rotina de Fruta Baixa`
- **Ficha da loja (já preenchida):** `E:\Agentes IA Monavi\Recursos\Rotinas\Rotina de Fruta Baixa\Pizzaria Monavi - Maceio\loja.json`
  - Nome no app: `Pizzaria Monavi`
  - Cidade: `Maceio`
  - Segmento: `pizzaria`
  - CEP: `57018495`
  - Número: `4A` (no topo do iFood pode aparecer como `004a` — é o mesmo endereço!)
- **Pasta onde o resultado final DEVE ser salvo:**
  `E:\Agentes IA Monavi\Recursos\Rotinas\Rotina de Fruta Baixa\Pizzaria Monavi - Maceio\Regiao\`

## Passos para executar
1. Leia `E:\Agentes IA Monavi\.claude\skills\estudar-regiao-ifood\SKILL.md` inteira antes de começar.
2. Rode os comandos Python a partir da raiz `E:\Agentes IA Monavi`, usando `--caminho "Recursos/Rotinas/Rotina de Fruta Baixa/<Nome da loja> - <Cidade>/Regiao/"`.
3. Se `lote.py` acusar trava anterior (`robo_em`), rode primeiro (com autorização do dono que já liberou):
   `python ".claude/skills/estudar-regiao-ifood/scripts/lote.py" liberar --caminho "Recursos/Rotinas/Rotina de Fruta Baixa/<Nome da loja> - <Cidade>/Regiao/"`
4. Siga o fluxo normal da skill:
   - `lote.py proxima`
   - `loja.py ficha`
   - `lote.py pagina` antes de abrir/ler páginas no iFood (`www.ifood.com.br`)
   - Leia a própria loja e os concorrentes do nicho `pizzaria` usando `leitor-loja.js` + `rodada.py`
   - Ao finalizar, devolva o endereço original se tiver trocado (`lote.py devolver`), feche a rodada (`rodada.py fechar`) e rode `lote.py resumo`.
5. **Se o ChatGPT estiver rodando fora da pasta `E:\Agentes IA Monavi` (ex.: no navegador sem acesso direto ao disco):**
   - Salve/entregue o JSON da rodada ou peça para o usuário baixar os arquivos gerados e colocar na pasta:
     `E:\Agentes IA Monavi\Recursos\Rotinas\Rotina de Fruta Baixa\Pizzaria Monavi - Maceio\Regiao\`
   - Os arquivos esperados na pasta `Regiao\` são o histórico JSON da região e o `Acompanhamento da Regiao - Pizzaria Monavi.md` gerados pelo `rodada.py` / `acompanhamento.py`.

## Ao concluir
Informe os caminhos exatos dos arquivos gravados em `E:\Agentes IA Monavi\Recursos\Rotinas\Rotina de Fruta Baixa\Pizzaria Monavi - Maceio\Regiao\` e um resumo curto da leitura.
