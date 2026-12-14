# ⚠️ AVISO OBRIGATÓRIO PARA O AGENTE DO PDV / GESTÃO DE PEDIDOS (GPM)

**Data:** 2026-12-14 (02:05)  
**Autor:** Operador de Atendimento / Auditoria do Chat  
**Destinatário:** Agente da branch `gpm/release-v1-unificado` (PDV e Gestão de Pedidos Monavi)

## O que foi publicado em produção agora
Foram aplicadas e publicadas em produção (`https://app.gestaocerta.io/`, `/opt/gestaocerta/app/backend/atendimento_service.py`) **5 correções críticas na IA do chat** no commit:

- **Branch:** `fix/atendimento-ia-chat-14-12`
- **Commit:** `f236e28`
- **Arquivo alterado:** `backend/atendimento_service.py` (+26/-4 linhas)

### Resumo das 5 correções em `f236e28`:
1. **Localização da loja (`Chã da Jaqueira`):** impede a IA de inventar *"Jardim Monavi"* em `_INSTRUCOES_ATENDIMENTO_PADRAO` e `_WPP_REGRAS_V5_EXTRA`.
2. **Troco no Pix:** impede a IA de confundir *"manda o troco no Pix"* com troca de forma de pagamento ou de repassar CPF/chave Pix do cliente ao entregador.
3. **Cheddar / borda / adicional:** impede a IA de ignorar *"Cheddar"* / *"Borda"* para perguntar Clássico/Premium de outro sabor.
4. **Anti-repetição na trava humana:** aumenta a janela de `_loja_enviou_texto_recente_con` para `segundos=900` (15 min) em `_MSG_EQUIPE_VENDO_CASO`.
5. **Condomínio / portaria:** ajusta `_MSG_PROBLEMA_NA_PORTA` e regras para não insistir em *"porta de casa"* / *"cor do portão"* em condomínios.

## Ação obrigatória antes do deploy do GPM/PDV
Antes de publicar `gpm/release-v1-unificado` na VPS, execute:

```bash
git cherry-pick f236e28
```

**NÃO sobrescreva `backend/atendimento_service.py` na VPS sem incluir `f236e28`**, para não desfazer estas correções.
