# Modelo de E-mail — Solicitar cadastro de integradora (X-PARTNER-KEY)

> Preencha os campos `[entre colchetes]` com os seus dados e envie para **integracao@cardapioweb.com**.
>
> A `X-PARTNER-KEY` é necessária para **criar pedidos** e **gerenciar o cardápio** via API. Para apenas **consultar** dados, basta a `X-API-KEY` do estabelecimento (não precisa deste e-mail).
>
> 🤖 Se um agente estiver preenchendo: pegue os dados do usuário (nome, empresa, CNPJ, lojas) e gere o texto abaixo já completo, deixando só o que faltar marcado.

---

**Para:** integracao@cardapioweb.com
**Assunto:** Solicitação de cadastro como integradora — [Nome da sua empresa]

Olá, equipe do Cardápio Web,

Meu nome é **[seu nome]**, de **[nome da empresa]**. Desenvolvemos uma integração com a API do Cardápio Web e gostaríamos de nos cadastrar como **integradora**, para obter a chave **`X-PARTNER-KEY`**.

**Dados da integradora:**
- Razão social / Nome: [...]
- CNPJ: [...]
- Responsável técnico: [nome] — [e-mail] — [telefone]

**Uso pretendido da API:**
- Criar pedidos (`POST /api/partner/v1/orders`)
- Gerenciar catálogo — itens, categorias, complementos (`/api/partner/v1/catalog/...`)
- [outros usos, se houver]

**Estabelecimento(s) que vamos integrar:**
- [Nome da loja] — [cidade/UF]
- [adicionar outros, se houver]
- *(cada estabelecimento nos fornecerá sua própria `X-API-KEY` pelo Portal dele)*

Poderiam, por favor, nos informar o procedimento de cadastro e fornecer a **`X-PARTNER-KEY`** para os ambientes de **sandbox** e **produção**?

Ficamos à disposição para qualquer informação adicional.

Atenciosamente,
**[seu nome]**
[empresa] · [telefone] · [e-mail]

---

> 💡 Quando a chave chegar, rode `python configurar.py` (na skill) e cole a `X-PARTNER-KEY` no campo correspondente. Pronto — criar pedido e catálogo passam a funcionar.
