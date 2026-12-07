# Historico de trafego pago: <Nome do Cliente>

Linha do tempo do caso. Quem escreve: a skill `iniciar-trabalho-de-trafego` (entrevista, mudancas, pausas) e as skills de subir, analisar e otimizar (o que cada uma fez). Cada entrada vai no fim do arquivo, com data, e nunca se apaga.

Formato de cada entrada:

```
## AAAA-MM-DD - <tipo>: <resumo em uma linha>
- O que foi feito: ...
- O que mudou no caso (campo: antes -> depois): ...
- Por que: ...
- Quem: skill <nome> | integrante
```

Tipos de entrada: `entrevista`, `meta`, `atualizacao`, `pausa`, `reativacao`, `subida`, `analise`, `otimizacao`, `erro`.

---

## AAAA-MM-DD - entrevista: caso criado
- O que foi feito: entrevista inicial respondida pelo integrante; pasta, `dados.json` e este historico criados; cliente cadastrado em `clientes.json` com status ativo.
- Respostas principais: tipo (pronta entrega, encomenda ou os dois); verba mensal; objetivo (eficiencia ou crescimento); presenca da marca; cidade e raio; lista de compradores (sim ou nao); pixel (sim ou nao); WhatsApp; destino (cardapio ou site); posts no Instagram (sim ou nao).
- Divisao de verba escolhida: compra / mensagem / engajamento / seguidor, com o motivo.
- Padroes usados porque o dono nao soube responder (cada um marcado [padrao Claudio]): tipo, objetivo, presenca da marca, faixa de verba, raio.
- Origem dos numeros da meta: cliente, historico da conta ou primeiro ciclo.
- Meta e prazo: de AAAA-MM-DD ate AAAA-MM-DD.
- Plano do trimestre: (texto simples, o mesmo gravado em `metas.plano_trimestre`).
- Quem: skill iniciar-trabalho-de-trafego
