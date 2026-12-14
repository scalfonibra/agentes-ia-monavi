# Auditoria de clientes duplicados

Pizzaria Monavi · Gestão Certa · VPS Citadel · esquema `emp_1` · coleta em 14/12/2026 às 02:27:39 (horário de Brasília).

| Categoria no ERP | Grupos | Lote A | Lote B |
| --- | ---: | ---: | ---: |
| `alta_confianca` | 15 | 3 | 12 |
| `familia` | 54 | 0 | 54 |
| **Total** | **69** | **3** | **66** |

As 69 sugestões contêm 145 clientes únicos. Os IDs 2262 e 1786 aparecem nos grupos 02 e 13. As duas sugestões foram avaliadas separadamente e ficaram no Lote B.

## Critérios e fonte

- O Lote A exige nome compatível e telefone pessoal idêntico ou uma unidade residencial exata com evidência forte de identidade. Os três pares atendem ao segundo critério. Em cada caso, o nome curto preserva primeiro nome e último sobrenome, e só foram localizados os dois IDs ativos na unidade ao cruzar a ficha principal e os endereços ativos.
- O Lote B exige revisão humana. Primeiro nome isolado, telefones diferentes, nomes distintos ou indícios de moradores diferentes foram suficientes para manter a sugestão nesse lote. A classificação vale para o grupo inteiro.
- A fonte é `clientes_service.sugerir_duplicados` da VPS, com `limite=100` passado no dicionário de consulta da versão implantada. O serviço foi executado em uma transação PostgreSQL `REPEATABLE READ` e `READ ONLY` em `emp_1`. A preparação e o bootstrap do esquema foram suprimidos no processo de auditoria. O backfill de endereços constava como concluído. Nenhuma mesclagem foi executada.
- Os pedidos seguem os filtros do painel em `cw_pedidos` e `despacho_pedidos_manuais`. As avaliações correspondem às linhas de `emp_1.cliente_avaliacoes` vinculadas diretamente ao `cliente_id`. O principal dos três pares segue a sugestão do painel.
- Os telefones aparecem com um código por número normalizado e os quatro dígitos finais. Códigos diferentes indicam números diferentes mesmo quando os finais coincidem. O endereço mantém o logradouro e número no texto registrado, seguido do complemento e do bairro quando disponíveis. O travessão indica ausência de dado.

## Lote A · mesma pessoa

### `alta_confianca` · 3 grupos

#### Grupo 09 · #5968, #1936

Erickson Lins preserva o primeiro nome e o último sobrenome de Erickson Weslley de Lima Lins. Ambos apontam para o bloco 8, apto 202. Há telefone em apenas um cadastro e somente os dois IDs ativos aparecem na unidade.

- **principal_id** `5968` · **absorvidos_ids** `1936`.
- **Vínculos do grupo** 3 pedidos e 0 avaliações.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5968 | Erickson Lins | T079 (final 0578) | Avenida Sebastião Corrêia da Rocha, 1213 - Res. Mata Das Andorinhas, Maceió - AL, BLOCO 8 APTO 202 | 99Food (2) | 2 | 0 | 2026-12-05 02:13:46-03:00 |
| 1936 | ERICKSON WESLLEY DE LIMA LINS | — | Av. Sebastião Corrêia da Rocha, 1213 - Mata Das Andorinhas - Bloco 8 Apto 202 - Tabuleiro do Martins · Compl. Mata Das Andorinhas - Bloco 8 Apto 202 · Bairro Tabuleiro do Martins | iFood (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 10 · #8078, #1742

Beatriz Viana preserva o primeiro nome e o último sobrenome de Beatriz Melissa Lins de Sousa Viana. Ambos apontam para o bloco 9, apto 203. Há telefone em apenas um cadastro e somente os dois IDs ativos aparecem na unidade.

- **principal_id** `8078` · **absorvidos_ids** `1742`.
- **Vínculos do grupo** 4 pedidos e 0 avaliações.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 8078 | Beatriz Viana | T109 (final 1868) | Avenida Sebastião Corrêia da Rocha, 1213 - Res. Mata Das Andorinhas, Maceió - AL, BL 09 APT 203 | 99Food (2) | 2 | 0 | 2026-12-05 03:22:05-03:00 |
| 1742 | Beatriz Melissa Lins de Sousa Viana | — | Av. Sebastião Corrêia da Rocha, 1213 - BL09 APT 203 - Tabuleiro do Martins · Compl. BL09 APT 203 · Bairro Tabuleiro do Martins | iFood (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 14 · #5411, #7073

Wendell Passos preserva o primeiro nome e o último sobrenome de Wendell Silva Passos. Ambos apontam para o bloco 14, apto 401. Há telefone em apenas um cadastro e somente os dois IDs ativos aparecem na unidade.

- **principal_id** `5411` · **absorvidos_ids** `7073`.
- **Vínculos do grupo** 5 pedidos e 0 avaliações.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5411 | wendell passos | T007 (final 2247) | R . São Luiz, 314 - Petrópolis, Maceió - AL, bloco 14 apartamento 401 | 99Food (4) | 4 | 0 | 2026-12-05 01:57:56-03:00 |
| 7073 | Wendell Silva Passos | — | R. São Luiz, 314 - Bloco 14 Apt 401 - Petropolis · Compl. Bloco 14 Apt 401 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 02:47:32-03:00 |

## Lote B · revisão humana obrigatória

### `alta_confianca` · 12 grupos

#### Grupo 01 · #2898, #9581, #2534, #9616

Primeiro nome isolado, quatro telefones distintos e nenhuma confirmação de sobrenome.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2898 | Gregory | T118 (final 0205) | Alameda Aurélio Buarque de Holanda, 7 - Casa - Petropolis · Compl. Casa · Bairro Petropolis | Catálogo (1) | 1 | 1 | 2026-12-01 22:06:26-03:00 |
| 9581 | Gregory | T097 (final 3894) | Alameda Aurélio Buarque de Holanda, 7 - Casa - Petropolis · Compl. Casa · Bairro Petropolis | Catálogo (1) | 1 | 1 | 2026-12-06 21:12:38-03:00 |
| 2534 | Gregory | T035 (final 5641) | Alameda Aurélio Buarque de Holanda, 7 - Casa - Petropolis · Compl. Casa · Bairro Petropolis | Catálogo (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |
| 9616 | Gregory 😁👌🏼 | T002 (final 5880) | Alameda Aurélio Buarque de Holanda, 7 - Casa - Petropolis · Compl. Casa · Bairro Petropolis | Catálogo (1) | 1 | 1 | 2026-12-08 23:42:53-03:00 |

#### Grupo 02 · #2596, #2262, #1786

Primeiro nome isolado em dois cadastros, telefones distintos e referência à igreja. O par 2262/1786 também aparece no grupo 13.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2596 | Rodolfo Merquides | T066 (final 5546)<br>T063 (final 2653, Rodolfo Merquides) | R. Projetada Duzentos e Quarenta e Três, 284 - Tabuleiro do Martins · Compl. Ao lado da igreja assembléia de Deus · Bairro Tabuleiro do Martins<br>R. Projetada Duzentos e Quarenta e Três, 284 - Tabuleiro do Martins · Bairro Tabuleiro do Martins<br>R. Est. Deninho Dâmaso, 18 - Ao lado da igreja assembléia de Deus - Tabuleiro do Martins · Compl. Ao lado da igreja assembléia de Deus · Bairro Tabuleiro do Martins<br>R. Projetada Duzentos e Quarenta e Três, 18 - Tabuleiro do Martins · Bairro Tabuleiro do Martins | Catálogo (10) | 10 | 2 | 2026-11-23 12:17:22-03:00 |
| 2262 | Rodolfo | T051 (final 3151) | R. Projetada Duzentos e Quarenta e Três, 284 - Tabuleiro do Martins · Compl. na assembleia de Deus · Bairro Tabuleiro do Martins | Catálogo (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |
| 1786 | Rodolfo | T065 (final 3151) | R. Projetada Duzentos e Quarenta e Três, 284 - Tabuleiro do Martins · Bairro Tabuleiro do Martins | Catálogo (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 03 · #5011, #9621

Primeiro nome isolado, telefones distintos e referências a UPA e farmácia.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5011 | Beatriz | T058 (final 1513) | 3A Travessa do Arame, 245 - Upa jaqueira - Chã da Jaqueira · Compl. Upa jaqueira · Bairro Chã da Jaqueira | Catálogo (1) | 1 | 0 | 2026-12-05 01:46:01-03:00 |
| 9621 | Beatriz | T061 (final 1965) | 3A Travessa do Arame, 245 - Na farmácia - Chã da Jaqueira · Compl. Na farmácia · Bairro Chã da Jaqueira | Catálogo (1) | 1 | 1 | 2026-12-09 20:22:58-03:00 |

#### Grupo 04 · #10, #7669

Mesmo bloco e apartamento. Um cadastro tem somente o primeiro nome e nenhum telefone informado.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 10 | lucas | — | Av. Durval de Góes Monteiro, 7803 - Residencial Mata dos Cardeais - B. 2 - Ap. 304 - Tabuleiro do Martins · Compl. Residencial Mata dos Cardeais - B. 2 - Ap. 304 · Bairro Tabuleiro do Martins<br>Av. Durval de Góes Monteiro, s/n - Apt 304, Bloco 2 - Tabuleiro do Martins · Compl. Apt 304, Bloco 2 · Bairro Tabuleiro do Martins | iFood (18) | 18 | 0 | 2026-11-23 12:17:22-03:00 |
| 7669 | Lucas Morais | T042 (final 1106) | Avenida Durval de Góes Monteiro, 7803 - Tabuleiro do Martins, Maceió - AL, apt 304 bloco 2 | 99Food (2) | 2 | 0 | 2026-12-05 03:06:56-03:00 |

#### Grupo 05 · #5482, #4271

Mesmo bloco e apartamento e nomes compatíveis, com telefones distintos nos dois cadastros.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5482 | RHANIELLE CADETE DA SILVA | T090 (final 2338) | Av. Galba Novas de Castro, 881 - Bloco 23 ap 104 - Petropolis · Compl. Bloco 23 ap 104 · Bairro Petropolis | Catálogo (3) | 3 | 0 | 2026-12-05 01:59:22-03:00 |
| 4271 | Rhanielle Cadete | T099 (final 9368) | Avenida Galba Novas de Castro, 881 - Petropolis, Maceió - AL, bloco 23 ap 104 | 99Food (1) | 1 | 0 | 2026-12-05 01:25:52-03:00 |

#### Grupo 06 · #1189, #6705

Mesmo bloco e apartamento e nomes compatíveis, com telefones distintos nos dois cadastros.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1189 | Claudiana amaro Pereira Pereira | T027 (final 7854) | Avenida Galba Novas de Castro, 881 - Petropolis · Compl. Bloco 03 apt 03 · Bairro Petropolis | Catálogo (1), 99Food (2), WhatsApp (2) | 5 | 0 | 2026-11-23 12:17:22-03:00 |
| 6705 | Claudiana Pereira | T095 (final 8233) | Avenida Galba Novas de Castro, 881 - Petropolis, Maceió - AL, bloco 03 apt 03 | 99Food (2) | 2 | 0 | 2026-12-05 02:35:12-03:00 |

#### Grupo 07 · #32, #701

Primeiro nome isolado e telefones distintos. O cadastro 32 também contém outros números de porta.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 32 | Djailson | T081 (final 0155) | Av. Monte Castelo, 14 - Casa em frente ao residencial Luis Pedro - Chã da Jaqueira · Compl. Casa em frente ao residencial Luis Pedro · Bairro Chã da Jaqueira<br>Av . Monte Castelo, 23 - Chã da Jaqueira · Compl. Casa em frente ao residencial Luís Pedro · Bairro Chã da Jaqueira<br>R. Nova, 12 - Casa em frente ao residencial Luís Pedro - Chã da Jaqueira · Compl. Casa em frente ao residencial Luís Pedro · Bairro Chã da Jaqueira | Catálogo (24), 99Food (11) | 35 | 1 | 2026-11-23 12:17:22-03:00 |
| 701 | Djailson | T082 (final 1055) | Av. Monte Castelo, 14 - Casa com grade preta n 14 - Chã da Jaqueira · Compl. Casa com grade preta n 14 · Bairro Chã da Jaqueira | Catálogo (3) | 3 | 2 | 2026-11-23 12:17:22-03:00 |

#### Grupo 08 · #6707, #1551

Mesmo bloco e apartamento, com sobrenomes distintos.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6707 | Jamily Silva | T034 (final 2015) | Avenida Sebastião Corrêia da Rocha, 1165 - Tabuleiro do Martins, Maceió - AL, bloco 8 apto 103 | 99Food (4) | 4 | 0 | 2026-12-05 02:35:12-03:00 |
| 1551 | Jamily Robert | — | Av. Sebastião Corrêia da Rocha, 1165 - Bloco 8 Apto 103 Cond. Mata Dos Canários - Tabuleiro do Martins · Compl. Bloco 8 Apto 103 Cond. Mata Dos Canários · Bairro Tabuleiro do Martins | iFood (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 11 · #3493, #8507

Mesmo bloco e apartamento. Um cadastro tem somente o primeiro nome e o outro não tem telefone cadastrado.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 3493 | Letícia Lima | — | Av. Sebastião Corrêia da Rocha, 471 - Apartamento 304 Bloco 10 - Tabuleiro do Martins · Compl. Apartamento 304 Bloco 10 · Bairro Tabuleiro do Martins | iFood (5) | 5 | 0 | 2026-12-05 01:03:09-03:00 |
| 8507 | Leticia | T024 (final 6015) | Avenida Sebastião Corrêia da Rocha, 471 - Tabuleiro do Martins, Maceió - AL, ap 304 bloco 10 | 99Food (1) | 1 | 0 | 2026-12-05 03:42:21-03:00 |

#### Grupo 12 · #4525, #38

Mesmo bloco e apartamento, com nome comercial em um cadastro e telefones distintos. O rótulo comercial aproxima os perfis, mas a identidade precisa ser confirmada.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4525 | Dayse Anne Matias | T036 (final 6777, Dayse Anne Matias)<br>T070 (final 6770, Studio Dayse Matias) | Rua Gilberto Vieira Leite, 194 - Tabuleiro do Martins, Maceió - AL, bloco g ap 102 | 99Food (21) | 21 | 0 | 2026-12-05 01:32:59-03:00 |
| 38 | Dayse Design Sobrancelha | T074 (final 6161, matias Matias) | R. Gilberto Vieira Leite, 194 - Apto 102 Bloco G - Tabuleiro do Martins · Compl. Apto 102 Bloco G · Bairro Tabuleiro do Martins | 99Food (1), iFood (13) | 14 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 13 · #2262, #1786

Primeiro nome isolado e referência à igreja em um cadastro. A comparação dos números completos confirmou dois telefones distintos, ambos terminados em 3151. O par também aparece no grupo 02.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2262 | Rodolfo | T051 (final 3151) | R. Projetada Duzentos e Quarenta e Três, 284 - Tabuleiro do Martins · Compl. na assembleia de Deus · Bairro Tabuleiro do Martins | Catálogo (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |
| 1786 | Rodolfo | T065 (final 3151) | R. Projetada Duzentos e Quarenta e Três, 284 - Tabuleiro do Martins · Bairro Tabuleiro do Martins | Catálogo (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 15 · #4337, #4441

Mesmo bloco e apartamento. Um cadastro tem somente o primeiro nome e o outro tem um telefone rotulado com o nome de outra pessoa.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4337 | Willian Douglas | T105 (final 0795, Willian Douglas)<br>T037 (final 0825, Karla Danielle) | Rua São Luiz, 400 - Petrópolis, Maceió - AL, Bloco 4 apartamento 302<br>R . Perimetral 4, 150 - Petrópolis, Maceió - AL | 99Food (5) | 5 | 0 | 2026-12-05 01:27:12-03:00 |
| 4441 | WILLIAN | — | R. São Luiz, 400 - Bloco 4 ,302 - Petropolis · Compl. Bloco 4 ,302 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 01:31:44-03:00 |

### `familia` · 54 grupos

#### Grupo 16 · #3332, #8996, #1379, #6309, #7987

Cinco nomes distintos e telefones disponíveis distintos. A porta compartilhada é a única aproximação do grupo.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 3332 | dany | T059 (final 8716) | Alameda Nair de Vasconcelos Cavalcante, 4 - Petrópolis · Bairro Petrópolis | Portal (2) | 2 | 0 | 2026-12-04 18:36:42-03:00 |
| 8996 | Sofia menezes | T031 (final 1090) | Alameda Nair de Vasconcelos Cavalcante, 4 - Petropolis · Compl. Rua sem saída · Bairro Petropolis | 99Food (1), iFood (1) | 2 | 0 | 2026-12-05 04:01:20-03:00 |
| 1379 | Ana Barbosa | T075 (final 5940) | Alameda Nair de Vasconcelos Cavalcante, 4 - Petropolis · Bairro Petropolis | 99Food (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |
| 6309 | Patrícia lima | T045 (final 6704) | Alameda Nair de Vasconcelos Cavalcante, 4 - Petropolis, Maceió - AL, rua do jopino | 99Food (1) | 1 | 0 | 2026-12-05 02:22:22-03:00 |
| 7987 | Livia Danielle | — | Alameda Nair de Vasconcelos Cavalcante, 4 - Rua Sem Saída - Petropolis · Compl. Rua Sem Saída · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 03:20:17-03:00 |

#### Grupo 17 · #704, #1969, #1749, #4014, #8382

Cinco nomes no mesmo número. Emilly e Emily têm grafias compatíveis e a mesma referência ao salão, mas o grupo inclui outros nomes e complementos.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 704 | Emilly Santos | T046 (final 0632) | R. Jequitibá, 46 - Chã da Jaqueira · Compl. Em cima do salão flor de Lis · Bairro Chã da Jaqueira | Catálogo (10), 99Food (6), iFood (2), Portal (2) | 20 | 0 | 2026-11-23 12:17:22-03:00 |
| 1969 | Emily Santos V | — | R. Jequitibá, 46 - Em cima do salão flor de lis - Chã da Jaqueira · Compl. Em cima do salão flor de lis · Bairro Chã da Jaqueira | iFood (6) | 6 | 0 | 2026-11-23 12:17:22-03:00 |
| 1749 | Samuel santos | T052 (final 1414) | R. Jequitibá, 46 - Chã da Jaqueira · Bairro Chã da Jaqueira | Catálogo (1), 99Food (4) | 5 | 0 | 2026-11-23 12:17:22-03:00 |
| 4014 | Fabiana | T084 (final 3964) | R. Jequitibá, 46 - Chã da Jaqueira · Compl. A · Bairro Chã da Jaqueira<br>R. Jequitibá, 46 - Chã da Jaqueira · Bairro Chã da Jaqueira<br>R. Alvorada, 5 - A - Chã da Jaqueira · Compl. A · Bairro Chã da Jaqueira | Catálogo (2) | 2 | 0 | 2026-12-05 01:21:10-03:00 |
| 8382 | Pedro Santos | — | R. Jequitibá, 46 - Casa - Chã da Jaqueira · Compl. Casa · Bairro Chã da Jaqueira | iFood (1) | 1 | 0 | 2026-12-05 03:35:10-03:00 |

#### Grupo 18 · #4529, #7868

Nomes distintos no bloco 14, apto 12. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4529 | natan ribeiro | T017 (final 2624) | Alameda Guiomar Omena, 697 - Petropolis, Maceió - AL, bloco 14 apartamento 12 | 99Food (3) | 3 | 0 | 2026-12-05 01:33:10-03:00 |
| 7868 | Maria Clara Cavalcante | — | Alameda Guiomar Omena, 697 - Bloco 14 Apartamento 12 - Petrópolis · Compl. Bloco 14 Apartamento 12 · Bairro Petrópolis | iFood (1) | 1 | 0 | 2026-12-05 03:16:03-03:00 |

#### Grupo 19 · #5380, #5202

Nomes distintos no bloco 17, apto 01. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5380 | Geovanny Leonardo | T093 (final 4056) | Alameda Guiomar Omena, 697 - Petropolis, Maceió - AL, Bloco 17 Ap 1 | 99Food (3) | 3 | 0 | 2026-12-05 01:54:37-03:00 |
| 5202 | Vitória Silva | — | Alameda Guiomar Omena, 697 - Bloco 17 ap 01 - Petropolis · Compl. Bloco 17 ap 01 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 01:50:21-03:00 |

#### Grupo 20 · #2390, #9723

Nomes e telefones distintos no mesmo número, sem identificação de unidade.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2390 | Robervan Carlos | T022 (final 3666, Robervan Carlos)<br>T064 (final 9270, Jhonatan macena) | Avenida Dr . Jorge Montenegro Barros, 1227 - Santa Amélia · Bairro Santa Amélia | 99Food (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |
| 9723 | Larissa Santos | T033 (final 7900) | Avenida Dr . Jorge Montenegro Barros, 1227 - Santa Amélia · Bairro Santa Amélia | 99Food (1) | 1 | 0 | 2026-12-13 23:45:50-03:00 |

#### Grupo 21 · #550, #9721

Nomes distintos, ambos sem telefone e número registrado como zero. A descrição da casa aparece em apenas um cadastro.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 550 | Midiã Queiroz | — | Av. Francisco Afonso de Melo, 0 - Casa De Primeiro Andar Portão Branco - Santa Lúcia · Compl. Casa De Primeiro Andar Portão Branco · Bairro Santa Lúcia | iFood (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |
| 9721 | Artur Silva | — | Av. Francisco Afonso de Melo, 0 - Santa Lúcia · Bairro Santa Lúcia | iFood (1) | 1 | 0 | 2026-12-13 23:26:58-03:00 |

#### Grupo 22 · #5501, #1710

Nomes e telefones distintos no bloco 16, apto 204.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5501 | Leticia Silva | T110 (final 5239) | Av . Galba Novas de Castro, 881 - Petrópolis, Maceió - AL, Bloco 16 / apt 204 | 99Food (2) | 2 | 0 | 2026-12-05 01:59:44-03:00 |
| 1710 | Felipe Pereira | T087 (final 8182) | Av. Galba Novas de Castro, 881 - AP 204, bloco 16 - Petropolis · Compl. AP 204, bloco 16 · Bairro Petropolis | Catálogo (1) | 1 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 23 · #6398, #8702

Primeiros nomes e telefones distintos. O sobrenome Gonçalves e o apto 408 em comum sugerem possível vínculo familiar.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6398 | Vera Lúcia Gonçalves Neta | T054 (final 0666) | Av. Jorge Montenegro de Barros 1053, 1218 - Santa Amelia, Maceió - AL, bloco 4 ap 408 | 99Food (1) | 1 | 0 | 2026-12-05 02:28:43-03:00 |
| 8702 | ALLAN MOISES GONCALVES PACHECO | T077 (final 3525) | Av. Jorge Montenegro de Barros 1053, 1218 - Bloco 4/Apartamento 408 - Santa Amélia · Compl. Bloco 4/Apartamento 408 · Bairro Santa Amélia | iFood (1) | 1 | 0 | 2026-12-05 03:49:00-03:00 |

#### Grupo 24 · #6389, #3346

Nomes distintos no bloco 4, apto 06. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6389 | wandilson correia | T068 (final 4183) | Av. Jorge Montenegro de Barros 1053, 1218 - Santa Amelia, Maceió - AL, bloco 4 AP 06 | 99Food (3) | 3 | 0 | 2026-12-05 02:28:32-03:00 |
| 3346 | Nicoly Emilly | — | Av. Jorge Montenegro de Barros 1053, 1218 - Bloco 04 ap 006 - Santa Amélia · Compl. Bloco 04 ap 006 · Bairro Santa Amélia | iFood (1) | 1 | 0 | 2026-12-04 18:38:03-03:00 |

#### Grupo 25 · #5864, #7500

Nomes e telefones distintos no bloco 2, apto 408.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5864 | Marcela Ferreira ** ***** | T003 (final 3546) | Avenida Jorge Montenegro de Barros 1053, 1280 - Santa Amélia, Maceió - AL, Mundau condomínio club, ap 408 bloco 2 | 99Food (2) | 2 | 0 | 2026-12-05 02:11:48-03:00 |
| 7500 | Betinho Santos | T001 (final 2540) | Avenida Jorge Montenegro de Barros 1053, 1280 - Santa Amélia, Maceió - AL, bloco b2 ap 408 | 99Food (2) | 2 | 0 | 2026-12-05 03:01:18-03:00 |

#### Grupo 26 · #7389, #8113

Nomes e telefones distintos no bloco 5, apto 402.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 7389 | Gerson Neto | T060 (final 6772) | Av . Maceió, 397 - Tabuleiro do Martins, Maceió - AL, Cidade Jardim Bloco 5 402 | 99Food (1) | 1 | 0 | 2026-12-05 02:55:38-03:00 |
| 8113 | Fernanda Ferro | T114 (final 7413) | Avenida Maceió, 397 - Tabuleiro do Martins, Maceió - AL, Bloco 5 APT 402 | 99Food (1) | 1 | 0 | 2026-12-05 03:23:20-03:00 |

#### Grupo 27 · #4543, #4812

Nomes e telefones distintos no bloco 7. Apenas um endereço informa o apto 507.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4543 | Clevisson ribeiro Dos santos | T062 (final 6577) | Av. Maceió, 397 - Tabuleiro do Martins, Maceió - AL, Residenciales cidade jardim bloco 7 apt | 99Food (1) | 1 | 0 | 2026-12-05 01:33:21-03:00 |
| 4812 | Aryel Gomes | T010 (final 7091) | Av. Maceió, 397 - Tabuleiro do Martins, Maceió - AL, bloco 7, 507 | 99Food (1) | 1 | 0 | 2026-12-05 01:38:46-03:00 |

#### Grupo 28 · #4221, #892

Nomes distintos no bloco 7, apto 407. Um cadastro tem telefones rotulados com dois nomes.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4221 | Meiri Santos | T049 (final 0365, Meiri Santos)<br>T041 (final 5393, Wagner Silva Santos) | Avenida Maceió, 397 - Residencial Cidade Jardim - Tabuleiro do Martins, Maceió - AL, BL 7 AP 407 | 99Food (2) | 2 | 0 | 2026-12-05 01:25:09-03:00 |
| 892 | Rafael Henrique | — | Av. Maceió, 397 - Res. Cidade Jardim BL 7 AP 407 - Tabuleiro do Martins · Compl. Res. Cidade Jardim BL 7 AP 407 · Bairro Tabuleiro do Martins | iFood (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 29 · #6594, #3639

Nomes distintos no bloco 1, apto 108. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6594 | Bianca Barros | T111 (final 2284) | Av. Sebastião Corrêia da Rocha, 1113 - Tabuleiro do Martins, Maceió - AL, Rés. Allegro, Bloco 01 apto 108 | 99Food (1) | 1 | 0 | 2026-12-05 02:32:19-03:00 |
| 3639 | Andrey Matheus Tenorio Barreto | — | Av. Sebastião Corrêia da Rocha, 1113 - Res. Allegro, Bl:01 apto: 108 - Tabuleiro do Martins · Compl. Res. Allegro, Bl:01 apto: 108 · Bairro Tabuleiro do Martins | iFood (1) | 1 | 0 | 2026-12-05 01:09:40-03:00 |

#### Grupo 30 · #6497, #9697

Nomes distintos no bloco 4, apto 405. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6497 | Samuel Moises | T011 (final 9304) | Avenida Sebastião Corrêia da Rocha, 1113 - Tabuleiro do Martins, Maceió - AL, Residencial allegro bloco 4 405 | 99Food (1) | 1 | 0 | 2026-12-05 02:30:43-03:00 |
| 9697 | Weldes Mota | — | Av. Sebastião Corrêia da Rocha, 1113 - Bloco 04, Apto 405 - ALLEGRO · Compl. Bloco 04, Apto 405 · Bairro ALLEGRO | iFood (1) | 1 | 1 | 2026-12-13 20:07:09-03:00 |

#### Grupo 31 · #6636, #821

Nomes e telefones distintos no bloco 3, apto 303.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6636 | Phillip Ramon | T116 (final 2897) | Avenida Sebastião Corrêia da Rocha, 1213 - Res. Mata Das Andorinhas, Maceió - AL, bloco 3, Apt 303 | 99Food (4) | 4 | 0 | 2026-12-05 02:33:47-03:00 |
| 821 | Rebeca Karine | T057 (final 1454) | Av. Sebastião Corrêia da Rocha, 1213 - Bloco 3,Apt 303 - Res. Mata Das Andorinhas · Compl. Bloco 3,Apt 303 · Bairro Res. Mata Das Andorinhas | Catálogo (1), iFood (1) | 2 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 32 · #6803, #3226

Nomes distintos no bloco 5, apto 201. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6803 | João Davi de Moura | T048 (final 3991) | Avenida Sebastião Corrêia da Rocha, 1213 - Res. Mata Das Andorinhas, Maceió - AL, BL 5 apartamento 201 | 99Food (1) | 1 | 0 | 2026-12-05 02:37:26-03:00 |
| 3226 | Rita Santos | — | Av. Sebastião Corrêia da Rocha, 1213 - Bloco 5 Apartamento 201 - Res. Mata Das Andorinhas · Compl. Bloco 5 Apartamento 201 · Bairro Res. Mata Das Andorinhas | iFood (1) | 1 | 0 | 2026-12-04 18:27:27-03:00 |

#### Grupo 33 · #2030, #4108

Nomes distintos no bloco 5, apto 403. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2030 | Deyvid Luiz | — | Av. Sebastião Corrêia da Rocha, 1213 - Bloco 5, Apt 403 - Res. Mata Das Andorinhas · Compl. Bloco 5, Apt 403 · Bairro Res. Mata Das Andorinhas | iFood (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |
| 4108 | Rudson Paulino | T019 (final 6504) | Avenida Sebastião Corrêia da Rocha, 1213 - Res. Mata Das Andorinhas, Maceió - AL, bloco 5 apto 403 | 99Food (1) | 1 | 0 | 2026-12-05 01:22:47-03:00 |

#### Grupo 34 · #6612, #9342

Nomes e telefones distintos no bloco 9, apto 102.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6612 | lorenna eduarda | T069 (final 8743) | Avenida Sebastião Corrêia da Rocha, 1213 - Tabuleiro do Martins, Maceió - AL, bloco 9 ap 102<br>Rua São Luiz, 314 - Petropolis, Maceió - AL, bloco 2 ap 302 residencial mata dos sábi | 99Food (2) | 2 | 0 | 2026-12-05 02:33:25-03:00 |
| 9342 | Fernanda Maria Ferreira da Silva | T102 (final 2762) | Av. Sebastião Corrêia da Rocha, 1213 - Bloco 09 Apartamento 102 - Res. Mata Das Andorinhas · Compl. Bloco 09 Apartamento 102 · Bairro Res. Mata Das Andorinhas | Catálogo (1) | 1 | 0 | 2026-12-05 04:16:16-03:00 |

#### Grupo 35 · #1598, #5451

Nomes distintos no bloco 5, apto 004. Um cadastro tem telefones rotulados com dois nomes.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1598 | Pricylla Gomes | — | Av. Sebastião Corrêia da Rocha, 296 - Bloco 5. Apto:004 - Petrópolis · Compl. Bloco 5. Apto:004 · Bairro Petrópolis | iFood (4) | 4 | 0 | 2026-11-23 12:17:22-03:00 |
| 5451 | Edson Junior | T103 (final 6285, Edson Junior)<br>T115 (final 7673, Mara Oliveira) | Avenida Sebastião Corrêia da Rocha, 296 - Tabuleiro do Martins, Maceió - AL, bloco 05 ap 04 | 99Food (3) | 3 | 0 | 2026-12-05 01:58:39-03:00 |

#### Grupo 36 · #6033, #2593

Nomes distintos no bloco 12, apto 02. Um telefone tem o nome do outro cadastro como rótulo, junto de outros contatos na ficha.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6033 | Luzia Martins | T029 (final 7919, Luzia Martins)<br>T030 (final 4364, Anísio Matias de Andrade Neto)<br>T108 (final 5933, Ana Pimentel) | Avenida Sebastião Corrêia da Rocha, 471 - Tabuleiro do Martins, Maceió - AL, Bl.12 Ap.02 | 99Food (3) | 3 | 0 | 2026-12-05 02:15:47-03:00 |
| 2593 | Ana Pimentel | — | Av. Sebastião Corrêia da Rocha, 471 - Bl.12 AP.02 - Tabuleiro do Martins · Compl. Bl.12 AP.02 · Bairro Tabuleiro do Martins | iFood (3) | 3 | 0 | 2026-11-23 12:17:22-03:00 |

#### Grupo 37 · #3713, #9678

Nomes distintos no bloco 28, apto 104. Nenhum dos dois tem telefone cadastrado.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 3713 | Felipe Matheus | — | Residencial Parque Petrópolis 2, Apartamento 104 - Bloco 28 - Petropolis · Compl. Bloco 28 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 01:11:17-03:00 |
| 9678 | Sabrina da Silva Cunha | — | Residencial Parque Petrópolis 2, Apartamento 104 - Bloco 28 - Petropolis · Compl. Bloco 28 · Bairro Petropolis | iFood (1) | 1 | 1 | 2026-12-13 18:05:23-03:00 |

#### Grupo 38 · #945, #5875

Nomes ou apelidos distintos e telefones distintos no bloco 39, apto 304.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 945 | Myllena Soares | T078 (final 9849, Myllena Soares) | Residencial parque Petrópolis 3, 1270 - Bloco 39 ap 304 - Petropolis · Compl. Bloco 39 ap 304 · Bairro Petropolis | Catálogo (3), 99Food (10), iFood (1) | 14 | 0 | 2026-11-23 12:17:22-03:00 |
| 5875 | Lu Lima | T040 (final 9965) | residencial parque Petrópolis 3, 1270 - Petrópolis , Maceió - AL, bloco 39 apartamento 304 | 99Food (1) | 1 | 0 | 2026-12-05 02:11:59-03:00 |

#### Grupo 39 · #4792, #9716

Nomes e telefones distintos no mesmo número, sem identificação de unidade.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4792 | Maria Inocêncio | T021 (final 3138) | R . Augusto Quintela Cavalcante, 20 - Tabuleiro do Martins, Maceió - AL | 99Food (1) | 1 | 0 | 2026-12-05 01:38:25-03:00 |
| 9716 | Andrea Silva | T073 (final 5941) | Rua Augusto Quintela Cavalcante, 20 - Tabuleiro do Martins · Bairro Tabuleiro do Martins | 99Food (1) | 1 | 0 | 2026-12-13 21:55:39-03:00 |

#### Grupo 40 · #5699, #7972

Primeiros nomes e telefones distintos. O sobrenome Marques e a referência a Ivo sugerem possível vínculo entre moradores.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5699 | José Marques | T014 (final 2484, José Marques)<br>T013 (final 8078, Ivo marquês) | Rua Belmiro Amorim, 26 - B-101 - Santa Lúcia · Compl. B-101 · Bairro Santa Lúcia | Catálogo (2) | 2 | 0 | 2026-12-05 02:04:32-03:00 |
| 7972 | Brennda Marques | T067 (final 3196) | Rua Belmiro Amorim, 26 - B-101 / Ivo - Santa Lúcia · Compl. B-101 / Ivo · Bairro Santa Lúcia | Catálogo (1) | 1 | 0 | 2026-12-05 03:19:42-03:00 |

#### Grupo 41 · #6992, #2790

Nomes distintos no bloco 20, apto 202. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6992 | Débora Ferreira | T044 (final 6196) | Rua Bernardino de Souza Ferreira, 87 - Tabuleiro do Martins, Maceió - AL, Bloco 20 Apto 202 | 99Food (3) | 3 | 0 | 2026-12-05 02:45:11-03:00 |
| 2790 | Arthur Emanuel | — | R. Bernardino de Souza Ferreira, 87 - Bloco 20 - AP 202 - Tabuleiro do Martins · Compl. Bloco 20 - AP 202 · Bairro Tabuleiro do Martins | iFood (2) | 2 | 2 | 2026-11-27 22:33:24-03:00 |

#### Grupo 42 · #2469, #2223

Primeiros nomes e telefones distintos. O sobrenome Ramos e o endereço em comum sugerem possível vínculo familiar.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2469 | Amélia Ramos | T043 (final 7532) | R. Carlos Antônio, 9 - Luiz Pedro I - Petropolis · Compl. Luiz Pedro I · Bairro Petropolis | Catálogo (16), 99Food (2), iFood (1), WhatsApp (1) | 20 | 0 | 2026-11-23 12:17:22-03:00 |
| 2223 | Júlia Ramos | T020 (final 1462) | R. Carlos Antônio, 9 - luiz pedro 1 - Petropolis · Compl. luiz pedro 1 · Bairro Petropolis | Catálogo (8), WhatsApp (1) | 9 | 2 | 2026-11-23 12:17:22-03:00 |

#### Grupo 43 · #4834, #8229

Nomes e telefones distintos no apto 04. Um cadastro tem somente o primeiro nome.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4834 | Jocasta | T085 (final 8750, Jocasta) | R. Carteiro Jose Barbosa da Silva, 661 - Apto 04 - Santa Lúcia · Compl. Apto 04 · Bairro Santa Lúcia | Catálogo (2), iFood (2) | 4 | 0 | 2026-12-05 01:39:34-03:00 |
| 8229 | Jakson Nascimento | T091 (final 9019) | Rua Carteiro Jose Barbosa da Silva, 661 - Santa Lúcia, Maceió - AL, Apartamento 04 | 99Food (1) | 1 | 0 | 2026-12-05 03:29:42-03:00 |

#### Grupo 44 · #4976, #4327

Nomes e telefones distintos na casa 2.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4976 | Thalita silva | T047 (final 1947) | R . Carteiro José Florentino, 830 - Santa Lúcia, Maceió - AL, rés santa Verônica casa 2 por trás do an | 99Food (4) | 4 | 0 | 2026-12-05 01:45:18-03:00 |
| 4327 | Oliver Oliver | T089 (final 7833) | R . Carteiro José Florentino, 830 - Santa Lúcia, Maceió - AL, rés santa Verônica casa 2 | 99Food (2) | 2 | 0 | 2026-12-05 01:26:46-03:00 |

#### Grupo 45 · #4407, #5706

Nomes e telefones distintos no bloco 1, apto 101.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4407 | Pedro Soares | T100 (final 6046, Pedro Soares) | Rua de Acesso, 1270 - Petropolis, Maceió - AL, Bloco 01, ap 101 - parque petrópolis III · Compl. bloco 01 apto 101 | 99Food (4), iFood (2) | 6 | 0 | 2026-12-05 01:28:27-03:00 |
| 5706 | Monique Evelin | T117 (final 2553) | Rua de Acesso, 1270 - Petropolis, Maceió - AL, bloco 01 /apto 101 | 99Food (2) | 2 | 0 | 2026-12-05 02:04:43-03:00 |

#### Grupo 46 · #7242, #8912

Nomes e telefones distintos no bloco 2. A indicação de apartamento está ausente em um cadastro e ambígua no outro.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 7242 | Matheus Sena | T012 (final 1218) | Rua de Acesso, 1270 - Petropolis, Maceió - AL, Residencial parque Petrópolis 3, bloco 2 | 99Food (1) | 1 | 0 | 2026-12-05 02:51:46-03:00 |
| 8912 | Amanda | T098 (final 5359) | R. de Acesso, 1270 - Bloco 02 ao 302 - Petropolis · Compl. Bloco 02 ao 302 · Bairro Petropolis | — | 0 | 0 | 2026-12-05 03:58:44-03:00 |

#### Grupo 47 · #4785, #3665

Nomes distintos no bloco 27, apto 01. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4785 | Maria Rejane | T107 (final 4205) | Rua de Acesso, 1270 - Petropolis, Maceió - AL, Bloco 27, Apto 001 | 99Food (1) | 1 | 0 | 2026-12-05 01:38:25-03:00 |
| 3665 | Alqnay Gouveia | — | R. de Acesso, 1270 - Bloco 27, Apartamento 01 - Petrópolis · Compl. Bloco 27, Apartamento 01 · Bairro Petrópolis | iFood (1) | 1 | 0 | 2026-12-05 01:10:23-03:00 |

#### Grupo 48 · #1593, #9681

Nomes distintos no bloco 33, apto 104. O cadastro 1593 tem vários contatos, inclusive com o sobrenome Aquino.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1593 | Bruno Rodrigues | T006 (final 6538, Bruno Rodrigues)<br>T008 (final 0306, Miriam Aquino)<br>T009 (final 0798, Gilton Aquino)<br>T005 (final 4298, Rico sales) | R. de Acesso, 1270 - Ap 104, bloco 33 - Petropolis · Compl. Ap 104, bloco 33 · Bairro Petropolis | Catálogo (4) | 4 | 0 | 2026-11-23 12:17:22-03:00 |
| 9681 | TIBNI RIBEIRO DE AQUINO | — | R. de Acesso, 1270 - Bloco 33, apartamento 104 - Petropolis · Compl. Bloco 33, apartamento 104 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-13 18:44:01-03:00 |

#### Grupo 49 · #3802, #5261

Nomes e telefones distintos no bloco 45, apto 202.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 3802 | Marília Brandão 🦋 | T113 (final 4464) | R. de Acesso, 1270 - Bloco 45 apto 202 - Petropolis · Compl. Bloco 45 apto 202 · Bairro Petropolis | Catálogo (1), 99Food (5) | 6 | 0 | 2026-12-05 01:14:33-03:00 |
| 5261 | Guilherme Almeida | T088 (final 0782) | Rua de Acesso, 1270 - Petropolis, Maceió - AL, bloco 45 apartamento 202 | 99Food (6) | 6 | 0 | 2026-12-05 01:51:52-03:00 |

#### Grupo 50 · #7234, #6732

Nomes distintos no bloco 8, apto 102. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 7234 | Deyse Rayanny | T026 (final 9842) | Rua de Acesso, 1270 - Petropolis, Maceió - AL, bloco 8 Ap 102 | 99Food (1) | 1 | 0 | 2026-12-05 02:51:36-03:00 |
| 6732 | Pedro Victor | — | R. de Acesso, 1270 - Bloco 8 AP102 - Petropolis · Compl. Bloco 8 AP102 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 02:35:45-03:00 |

#### Grupo 51 · #5375, #6952

Primeiros nomes distintos no bloco 18, apto 104. Santos em comum sugere possível vínculo familiar.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 5375 | Marilia santos silva | T018 (final 8463) | Rua de Acesso, 894 - Petropolis, Maceió - AL, bloco 18 apartamento 104<br>Av. jorge montenegro de barros, 1053 3098 - Santa Amélia, Maceió - AL, D 208 | 99Food (2) | 2 | 0 | 2026-12-05 01:54:26-03:00 |
| 6952 | Mônica Santos | — | R. de Acesso, 894 - Bloco 18 Apto 104 - Petropolis · Compl. Bloco 18 Apto 104 · Bairro Petropolis | iFood (1) | 1 | 0 | 2026-12-05 02:40:32-03:00 |

#### Grupo 52 · #6194, #7662

Primeiros nomes e telefones distintos. O sobrenome Medeiros e a unidade em comum sugerem possível vínculo familiar.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6194 | Maria Medeiros | T112 (final 6631) | R . Dilermando Réis, 305 - Santa Lúcia, Maceió - AL, apto 306 bloco 02 | 99Food (1) | 1 | 0 | 2026-12-05 02:19:36-03:00 |
| 7662 | Amanda Medeiros | T096 (final 0174) | R . Dilermando Réis, 305 - Santa Lúcia, Maceió - AL, Bloco 2 Apt 306 | 99Food (1) | 1 | 0 | 2026-12-05 03:06:45-03:00 |

#### Grupo 53 · #262, #5360

Nomes distintos no bloco 4, apto 303. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 262 | Franklin Fidelis | — | R. Dilermando Réis, 305 - B4 AP303 Res. Jardim Brasileto - Santa Lúcia · Compl. B4 AP303 Res. Jardim Brasileto · Bairro Santa Lúcia | iFood (3) | 3 | 0 | 2026-11-23 12:17:22-03:00 |
| 5360 | Anderson Wanderley | T053 (final 9750) | R . Dilermando Réis, 305 - Santa Lúcia, Maceió - AL, bloco 04 Apartamento 303 | 99Food (1) | 1 | 0 | 2026-12-05 01:54:05-03:00 |

#### Grupo 54 · #2217, #5129

Nomes e telefones distintos no bloco 6, apto 01. Um telefone tem rótulo de outra pessoa.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 2217 | MAYARA A | T038 (final 8947, Alberto Silva) | R. Dilermando Réis, 305 - Santa Lúcia · Compl. Bloco 06 AP. 001. Condomínio Jardim Brasileto · Bairro Santa Lúcia | Catálogo (1), 99Food (2), iFood (7) | 10 | 1 | 2026-11-23 12:17:22-03:00 |
| 5129 | María Helena Silva Lourenço | T039 (final 4960) | R . Dilermando Réis, 305 - Santa Lúcia, Maceió - AL, bloco 6 apto 01 | 99Food (3) | 3 | 0 | 2026-12-05 01:48:55-03:00 |

#### Grupo 55 · #1207, #5550

Nomes e telefones distintos no bloco 6, apto 101.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1207 | Laís Omena | T101 (final 0774) | Rua Gilberto Vieira Leite, 318 - Tabuleiro do Martins · Compl. Bloco 06 ap 101 · Bairro Tabuleiro do Martins<br>Rua Gilberto Vieira Leite, 318 - Tabuleiro do Martins · Bairro Tabuleiro do Martins<br>R. Doná Maria Adalgisa Bastos, 12 - Bloco 06 ap 101 - Tabuleiro do Martins · Compl. Bloco 06 ap 101 · Bairro Tabuleiro do Martins | Catálogo (1), 99Food (3) | 4 | 0 | 2026-11-23 12:17:22-03:00 |
| 5550 | Marcos Silva | T016 (final 0273) | Rua Gilberto Vieira Leite, 318 - Tabuleiro do Martins, Maceió - AL, Bloco 6 apto 101 | 99Food (2) | 2 | 0 | 2026-12-05 02:00:53-03:00 |

#### Grupo 56 · #9628, #5227

Nomes distintos no bloco 5, apto 202, com divergência de bairro. A ficha de Andreza inclui um contato rotulado Iago Santos, além de contato próprio.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 9628 | Iago Santos | — | R. Gilberto Vieira Leite, 73 - Reserva Do Parque 2 , Bloco 5 Apt 202 - Tabuleiro do Martins · Compl. Reserva Do Parque 2 , Bloco 5 Apt 202 · Bairro Tabuleiro do Martins | iFood (1) | 1 | 1 | 2026-12-10 18:51:27-03:00 |
| 5227 | Andreza Karolina | T083 (final 6325, Andreza Karolina)<br>T023 (final 0789, Iago Santos) | R . Gilberto Vieira Leite, 73 - Santa Amélia, Maceió - AL, Reserva do parque 2, bloco 5 Apto 202 | 99Food (2) | 2 | 0 | 2026-12-05 01:50:54-03:00 |

#### Grupo 57 · #6423, #9694

Nomes distintos e descrições diferentes do local. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6423 | Dackson Alves | T092 (final 7612) | R . Ipiranga, 21 - Chã de Bebedouro, Maceió - AL, casa ceramica | 99Food (1) | 1 | 0 | 2026-12-05 02:29:15-03:00 |
| 9694 | Ed Santos | — | R. Ipiranga, 21 - Na travessa - Chã de Bebedouro · Compl. Na travessa · Bairro Chã de Bebedouro | iFood (1) | 1 | 1 | 2026-12-13 19:52:44-03:00 |

#### Grupo 58 · #9688, #9060

Nomes distintos e complemento 8A em apenas um registro. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 9688 | Ane Rose | T055 (final 5952) | Rua Jequitibá, 10 - Fica perto da mercearia da nega - chã da jaqueira · Compl. Fica perto da mercearia da nega · Bairro chã da jaqueira | WhatsApp (1) | 1 | 1 | 2026-12-13 19:07:34-03:00 |
| 9060 | Kaline | — | R. Jequitibá, 10 - 8A - Chã da Jaqueira · Compl. 8A · Bairro Chã da Jaqueira | iFood (1) | 1 | 0 | 2026-12-05 04:03:53-03:00 |

#### Grupo 59 · #1658, #9713

Primeiros nomes e complementos distintos. O sobrenome Macena é compartilhado e ambos estão sem telefone.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1658 | Polyana Macena | — | R. Nossa Sra. da Conceição, 108 - ACACB - Chã de Bebedouro · Compl. ACACB · Bairro Chã de Bebedouro | iFood (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |
| 9713 | Gabriela Macena | — | R. Nossa Sra. da Conceição, 108 - Muro Vermelho - Chã de Bebedouro · Compl. Muro Vermelho · Bairro Chã de Bebedouro | iFood (1) | 1 | 1 | 2026-12-13 21:31:09-03:00 |

#### Grupo 60 · #6030, #9683

Primeiros nomes e telefones distintos, com bairros e referências diferentes apesar do número coincidente.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 6030 | Hestelane Paula Cavalcante Buarque Azevedo | T032 (final 4812) | Rua Sao Francisco, 25 - Centro, Maceió - AL, Após a Panificação Pão Nato, terceira ru | 99Food (2) | 2 | 0 | 2026-12-05 02:15:47-03:00 |
| 9683 | Paulo Buarque | T015 (final 0754) | Rua são francisco, 25 - Avenida nações unidas - Santa Lúcia · Compl. Avenida nações unidas · Bairro Santa Lúcia | Catálogo (1) | 1 | 0 | 2026-12-13 18:51:16-03:00 |

#### Grupo 61 · #3631, #5270

Nomes distintos no bloco 14, apto 402. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 3631 | Victor Marcos | — | R. São Luiz, 314 - Residencial Mata Dos Sábias - BL 14 - AP 402 - Petropolis · Compl. Residencial Mata Dos Sábias - BL 14 - AP 402 · Bairro Petropolis | iFood (2) | 2 | 0 | 2026-12-05 01:09:29-03:00 |
| 5270 | Emilly Gisely | T106 (final 8670) | Rua São Luiz, 314 - Petrópolis, Maceió - AL, BL 14, Apt 402 | 99Food (1) | 1 | 0 | 2026-12-05 01:52:02-03:00 |

#### Grupo 62 · #3839, #4219

Telefones distintos e sobrenomes diferentes no bloco 2, apto 103. Emily e Emely, isoladamente, são insuficientes para confirmar identidade.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 3839 | Milena Emily Rodrigues de Melo Dias | T025 (final 6485) | Rua São Luiz, 314 - Petrópolis, Maceió - AL, bloco 2 apartamento 103 | 99Food (1), Portal (1) | 2 | 0 | 2026-12-05 01:15:18-03:00 |
| 4219 | Emely Juliana | T004 (final 3913, Emely Juliana) | R. São Luiz, 314 - Residencial mata dos sábias, Bloco 2 apartamento 103 - Petropolis · Compl. Residencial mata dos sábias, Bloco 2 apartamento 103 · Bairro Petropolis | Catálogo (1), iFood (1) | 2 | 0 | 2026-12-05 01:25:09-03:00 |

#### Grupo 63 · #267, #4188

Nomes distintos no bloco 5, apto 302. Há telefone cadastrado em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 267 | Clemerson Ferreira | — | R. São Luiz, 314 - Apto 302 Bloco 5 - Petrópolis · Compl. Apto 302 Bloco 5 · Bairro Petrópolis | iFood (30) | 30 | 1 | 2026-11-23 12:17:22-03:00 |
| 4188 | Emilly Silva | T080 (final 7919) | Rua São Luiz, 314 - Petrópolis, Maceió - AL, bloco 5 apt 302 | 99Food (3) | 3 | 0 | 2026-12-05 01:24:36-03:00 |

#### Grupo 64 · #1614, #7547

Primeiros nomes distintos no bloco 9, apto 201. O sobrenome Santos é compartilhado.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1614 | Hemerson Santos | — | R. São Luiz, 400 - Bloco 9 Apt 201 - Petrópolis · Compl. Bloco 9 Apt 201 · Bairro Petrópolis | iFood (2) | 2 | 0 | 2026-11-23 12:17:22-03:00 |
| 7547 | José Santos | T056 (final 4337) | Rua São Luiz, N° 400 - Petropolis, Maceió - AL, bl9 apt 201 | 99Food (1) | 1 | 0 | 2026-12-05 03:02:33-03:00 |

#### Grupo 65 · #1772, #9685

Nomes e telefones distintos no mesmo número, sem identificação de unidade.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1772 | Cátia Regis | T071 (final 3299) | R. Srg. José Rodrigues da Silva, 25 - Chã da Jaqueira · Bairro Chã da Jaqueira | Catálogo (6) | 6 | 0 | 2026-11-23 12:17:22-03:00 |
| 9685 | Beatriz | T094 (final 6256) | R. Srg. José Rodrigues da Silva, 25 - Chã da Jaqueira · Bairro Chã da Jaqueira | Catálogo (1) | 1 | 1 | 2026-12-13 18:56:05-03:00 |

#### Grupo 66 · #4872, #6237

Nomes e telefones distintos. Quadra e número em comum, sem confirmação de porta individual.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4872 | Stefhanie iris | T076 (final 4178) | R . Telma Leão, 7 - Santa Lúcia, Maceió - AL, quadra 44 | 99Food (1) | 1 | 0 | 2026-12-05 01:40:17-03:00 |
| 6237 | jessica nogueira | T072 (final 5242) | R . Telma Leão, 7 - Santa Lúcia, Maceió - AL, quadra 44, enfrente a wa eletricidade | 99Food (1) | 1 | 0 | 2026-12-05 02:20:41-03:00 |

#### Grupo 67 · #4133, #9714

Nomes e telefones distintos. Um complemento aponta para outra rua.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 4133 | João Victor | T086 (final 7072) | Tv. Florestal, 50 - Chã da Jaqueira · Bairro Chã da Jaqueira | Catálogo (1) | 1 | 0 | 2026-12-05 01:22:57-03:00 |
| 9714 | JAQUELINE SILVA | T104 (final 1277) | Tv. Florestal, 50 - Rua dr Gabriel de freitas soares - Chã da Jaqueira · Compl. Rua dr Gabriel de freitas soares · Bairro Chã da Jaqueira | Catálogo (1) | 1 | 0 | 2026-12-13 21:33:01-03:00 |

#### Grupo 68 · #1439, #4132

Nomes, telefones, referências e bairros distintos apesar da rua e do número coincidentes.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 1439 | Weslley Firmino | T028 (final 8374) | Via Secundária C I, 19 - Petropolis · Compl. Ao lado da comunidade evangélica somos um · Bairro Petropolis<br>Via Secundária, 19 - Ao lado da comunidade evangélica somos um - Petropolis · Compl. Ao lado da comunidade evangélica somos um · Bairro Petropolis | Catálogo (4), 99Food (3), iFood (1) | 8 | 0 | 2026-11-23 12:17:22-03:00 |
| 4132 | Viviane Soares | T050 (final 1974, Viviane Soares) | Via Secundária C I, 19 - Quadra C12 - Chã da Jaqueira · Compl. Quadra C12 · Bairro Chã da Jaqueira | 99Food (2), iFood (3) | 5 | 0 | 2026-12-05 01:22:57-03:00 |

#### Grupo 69 · #9582, #9707

Nomes e complementos distintos e nenhum telefone cadastrado. A descrição de primeiro andar aparece em apenas um perfil.

| ID | Nome | Telefones | Endereço do cadastro e endereços ativos adicionais | Canais com pedidos | Pedidos | Avaliações | Criado em |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| 9582 | DANYELLE LETICIA SILVA DE LIMA | — | Via Secundária C I, 30 - Quadra c12 pista nova - Chã da Jaqueira · Compl. Quadra c12 pista nova · Bairro Chã da Jaqueira | iFood (2) | 2 | 0 | 2026-12-06 21:12:45-03:00 |
| 9707 | Gilvan Gonsalves | — | Via Secundária C I, 30 - Um primeiro andar na curva, branco - Chã da Jaqueira · Compl. Um primeiro andar na curva, branco · Bairro Chã da Jaqueira | iFood (1) | 1 | 1 | 2026-12-13 20:58:46-03:00 |
