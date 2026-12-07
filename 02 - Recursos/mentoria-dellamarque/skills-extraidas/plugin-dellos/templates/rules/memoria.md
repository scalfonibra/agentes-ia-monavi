# Memoria

> Escopo: destino correto das informacoes persistentes. Cobre diario, estado, usuario e memoria estatica. Nao cobre backup tecnico.

SE precisar salvar informacao:
  classificar antes de escrever
SENAO:
  nenhuma acao necessaria

## Destinos

SE e historico do que aconteceu:
  escrever em `01 - Sistema/Diario/`
SENAO SE e foto do agora, pendencia ou proximo passo:
  escrever em `01 - Sistema/Estado.json`
SENAO SE e preferencia persistente do humano:
  usar `registrar-usuario` e escrever em `01 - Sistema/Usuario.md`
SENAO SE e aprendizado reutilizavel do agente:
  usar `curar-memoria` e escrever em `.claude/memory/`
SENAO SE e decisao de crescimento, ciclo ou tatica:
  escrever no documento dono em `05 - Crescimento/` e atualizar o Estado apenas como indice
SENAO:
  nao salvar como memoria
