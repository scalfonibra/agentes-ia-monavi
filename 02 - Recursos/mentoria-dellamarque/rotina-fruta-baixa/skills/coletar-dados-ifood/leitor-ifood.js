// leitor-ifood.js - le o Portal do Parceiro do iFood. SOMENTE LEITURA.
// Le a resposta que a propria pagina ja guardou na memoria, com LISTA FECHADA de consultas
// e de campos. Nunca devolve cabecalho, credencial, nome de pessoa, contato, endereco,
// coordenada nem comentario de cliente. Os unicos cliques sao em menu, aba, paginacao, filtro de
// periodo, "Aplicar", lupa, seta de detalhe do item, "Fechar" e o cartao de uma loja ja cadastrada. A unica leitura refeita por fora
// da tela e a do relatorio de anuncios, quando ele volta com dia repetido (a pagina pede de novo).
// Uso: colar no executor de JavaScript da aba do portal cada PARTE, na ordem (recarregou a
// pagina, cole de novo). Depois chamar cada passo do plano, por exemplo:
//   await RFB.fazer('vendas', 30)  -> responde PRONTO, RODANDO, FALHOU ou LOGIN em ate 35 s;
//   se responder RODANDO, chamar await RFB.esperar(). Ler o bloco com o leitor de texto da pagina.
// === PARTE 1: base
(() => {
const R = window.RFB = window.RFB || {};
R.id = R.id || 'c' + Date.now();
const espera = R.espera = ms => new Promise(r => setTimeout(r, ms));
const arred = (v, c = 2) => v == null ? v : Math.round(v * 10 ** c) / 10 ** c;
const pct = v => v == null ? null : arred(v * 100);
const num = s => { if (typeof s === 'number') return s; if (s == null) return null;
  const t = String(s).replace(/[^\d,.-]/g, '').replace(/\./g, '').replace(',', '.'); return t === '' || isNaN(+t) ? null : +t; };
const el = (sel = 'button,label,a,[role=tab]') => [...document.querySelectorAll(sel)].filter(e => e.id !== 'rfb-saida');
const visivel = e => e.getClientRects().length > 0;
const corpo = () => { const a = document.getElementById('rfb-saida'); if (a) a.textContent = ''; return document.body.innerText; };
const linhas = de => { const t = corpo(); const i = de ? t.indexOf(de) : 0; if (i < 0) throw new Error('RECUSADO: nao achei "' + de + '" na tela');
  return t.slice(i).split('\n').map(s => s.trim()).filter(Boolean); };
const depois = (l, rotulo, k = 1) => { const i = l.indexOf(rotulo); return i < 0 ? null : l[i + k]; };

// datas no fuso de Brasilia
const dia = n => new Date(Date.now() - 3 * 3600e3 - n * 864e5).toISOString().slice(0, 10);
// periodo p: 3, 7, 14, 30, 90 (dias ate ontem), 'ontem', 'mes' (ultimo mes fechado) ou 'mes:AAAA-MM'
R.janela = p => { if (p === 'ontem') return [dia(1), dia(1)];
  if (String(p).startsWith('mes')) { let [a, m] = (String(p).split(':')[1] || dia(0).slice(0, 7)).split('-').map(Number); if (!String(p).includes(':') && --m === 0) { m = 12; a--; }
    const d = (y, mm, dd) => new Date(Date.UTC(y, mm, dd)).toISOString().slice(0, 10); return [d(a, m - 1, 1), d(a, m, 0)]; }
  return [dia(p), dia(1)]; };
R.rotulo = p => p === 'ontem' ? 'ontem' : String(p).startsWith('mes') ? 'mes_' + R.janela(p)[0].slice(0, 7) : p + 'd';
// a chave de uma consulta e do periodo p? 7 e 30 usam o botao pronto; os outros vao com as datas na chave
const doPeriodo = p => q => { const s = JSON.stringify(q.queryKey); if (/"platform":"(?!IFOOD")/.test(s)) return false;
  if (p === 7 || p === 30) return s.includes('LAST_' + p + '_DAYS'); const [i, f] = R.janela(p); return !/LAST_\d+_DAYS/.test(s) && s.includes(i) && s.includes(f); };
const comDatas = d => d.periods ? [d.periods.currentStartAtDate, d.periods.currentFinishAtDate] : d.dateRange ? [d.dateRange.current.start, d.dateRange.current.end] : null;

// consultas guardadas na memoria da pagina
const consultas = () => {
  const todos = [...document.querySelectorAll('body *')], passo = Math.max(1, Math.floor(todos.length / 200));
  const alvo = todos.filter((_, i) => i % passo === 0).concat(todos.slice(-60)), cl = new Set(), vistos = new Set();
  for (const e of alvo) { const k = Object.keys(e).find(k => k.startsWith('__reactFiber')); let f = k && e[k];
    while (f && !vistos.has(f)) { vistos.add(f); const m = f.memoizedProps;
      if (m) for (const n of ['client', 'value', 'queryClient']) { const v = m[n]; if (v && typeof v.getQueryCache === 'function') cl.add(v); }
      f = f.return; } }
  return [...cl].flatMap(c => c.getQueryCache().getAll());
};
// todas as respostas cuja chave contem TODOS os trechos pedidos, da mais velha para a mais nova
const achar = (...t) => consultas().filter(q => q.state.data !== undefined && t.every(x => JSON.stringify(q.queryKey).includes(x)))
  .sort((a, b) => a.state.dataUpdatedAt - b.state.dataUpdatedAt);
const ler = (...t) => achar(...t).pop()?.state.data;
const ate = async (fn, o_que, seg = 25) => { for (let i = 0; i < seg * 2; i++) { const v = fn(); if (v) return v; await espera(500); }
  throw new Error('RECUSADO: nao carregou ' + o_que); };
const rola = R.rola = async (v = 8) => { for (let i = 0; i < v; i++) {
  const cx = [document.scrollingElement, ...el('*').filter(e => e.scrollHeight > e.clientHeight + 100 && /auto|scroll/.test(getComputedStyle(e).overflowY))];
  cx.forEach(e => e && (e.scrollTop += 700)); await espera(450); } };
R.ir = async u => { history.pushState({}, '', u); dispatchEvent(new PopStateEvent('popstate')); await espera(3500); await rola(8); await espera(1000); };
// ---- UNICA porta de clique. Nada no leitor toca na tela sem passar por R.recusa.
const limpo = s => String(s ?? '').replace(/\s+/g, ' ').trim();
const PROIBIDO = /\b(cri(ar|e|a)\b|ativ(ar|e|a)\b|ativar|reativ|desativ|paus|despaus|encerr|particip|ader|aceit|recus|inscrev|cadastr|remov|exclu|apag|publi(car|que)|envi|edit(ar|e|a)\b|export|baix|download|salv|confirm|sair\b|compr|contrat|cancel|finaliz|solicit|concord|ligar|deslig|adicion|gerar|pagar|pague|investir|aument|diminu|reabrir|fechar loja|abrir loja)/i;
const MESES_RE = '(Janeiro|Fevereiro|Março|Abril|Maio|Junho|Julho|Agosto|Setembro|Outubro|Novembro|Dezembro)(\\s*(de |/)?\\s*\\d{4})?';
// lista fechada dos textos que o leitor pode tocar
const PERMITIDO = [/^(Trocar loja|Geral|Seleção de itens|Pedidos|Vendas|Investimento|Por hora|Diário|Semanal|Mensal|Operação atual|Conferir detalhes)$/, /^(Visão geral|Promoções|Histórico|Dúvidas e suporte|Itens|Final da semana|Durante a semana|Recuperados|Únicos|Fechar|Atividades|Desempenho|Resumo|Funil de vendas|Turnos do dia|Clientes|Visibilidade|Consumo de orçamento|Logística|Alterar filtros|Todos os filtros|Aplicar|Período corrente|Mês fechado|Personalizado|App e Site iFood|Hoje|Ontem|Último dia|Entrega Parceira|Sob Demanda On|Sob Demanda Off|Entrega Flex)$/,
  /^Itens com promoção\b/, /^Próximo\b/, /^\d{1,3}$/, /^(Últ\.|Últimos) \d+ dias$/, /^\d+ (últimos )?dias$/i, /^\d\d\/\d\d(\/\d{4})?(\s*(-|–|—|a|à|até)?\s*\d\d\/\d\d(\/\d{4})?)?$/, new RegExp('^' + MESES_RE + '$', 'i'), /^(Selecione|Escolha)\b/];
const CLICAVEL = 'button,a,label,summary,[role=button],[role=tab],[role=option],[role=menuitem],[role=radio]';
// tipo: 'texto' (menu, aba, filtro, pagina), 'campo' (campo de filtro), 'radio', 'lupa', 'seta' (detalhe do item), 'pergunta' (duvida frequente)
// devolve o motivo da recusa, ou null quando o toque e permitido
// texto sem acento e sem diferenca de maiuscula, para comparar nome de loja
const chato = R.chato = s => limpo(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
R.telaDeEscolha = () => /(escolh\w*|selecion\w*)\s+(a |uma |sua )?loja/i.test(corpo());
const CARTAO = 'button,a,li,[role=button],[role=option],[tabindex]';
R.nomeProibido = s => PROIBIDO.test(limpo(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase());
// texto de botao ou de situacao da loja: nao vale como nome de loja, venha de onde vier
const NOME_DE_BOTAO = /^((fechar|abrir|reabrir|pausar|despausar|ativar|reativar|desativar|encerrar|sair|voltar|continuar|aplicar|salvar|confirmar|cancelar|participar|entendi|ok|x|×|close|ajuda|perfil|inicio|trocar loja)( (a )?(loja|agora|janela))?|(loja )?(aberta|fechada|pausada)( agora)?)$/;
// o cartao de loja so e tocado na tela de escolha, quando o texto e exatamente o nome de uma loja cadastrada (quem)
const recusaDeLoja = (e, nome) => {
  const nao = porque => 'RECUSADO: o programa nao clica no cartao da loja (' + porque + ')';
  if (!R.telaDeEscolha() && !(e.getBoundingClientRect?.().top < 130)) return nao('nao e a tela de escolher loja nem o nome no topo');
  if (!chato(nome) || chato(e.innerText ?? e.textContent) !== chato(nome)) return nao('o texto nao e o nome da loja cadastrada');
  if (NOME_DE_BOTAO.test(chato(nome))) return nao('o texto e de botao que fecha, abre ou muda estado, nao de loja');
  const resto = [e, e.closest?.(CARTAO)].filter(Boolean).flatMap(x => [x.getAttribute?.('aria-label'), x.title, x.innerText ?? x.textContent]).map(t => chato(t).split(chato(nome)).join(' '));
  return resto.some(t => PROIBIDO.test(t)) ? nao('o cartao traz botao que muda a conta') : null;
};
// janela ou pesquisa por cima da tela
const SOBRE = '[role=dialog],[role=alertdialog],[aria-modal="true"],dialog,[class*="modal" i],[class*="popup" i],[class*="overlay" i],[class*="survey" i]';
const PESQUISA = /pesquisa (mensal|r[áa]pida|de )|de melhorias|sua opini[ãa]o|de 0 a 10|recomendaria|avalie (sua|a) experi|responder (a )?pesquisa/i;
const emPesquisa = e => { for (let p = e, n = 0; p && n < 8; p = p.parentElement, n++) { const t = p.textContent || ''; if (t.length > 1500) break; if (PESQUISA.test(t)) return true; } return false; };
// numero e "Proximo" so valem numa barra de paginas: marca de paginacao, ou "Proximo"/"Anterior" ao lado, em um trecho curto
const barraDePaginas = e => { for (let p = e, n = 0; p && n < 5; p = p.parentElement, n++) {
  if ((p.textContent || '').length > 200) break;
  if (/pagina|pagination/i.test([p.getAttribute?.('aria-label'), p.getAttribute?.('class'), p.getAttribute?.('data-testid')].join(' '))) return true;
  if (/Próximo|Anterior/.test(p.textContent || '') || p.querySelector?.('[aria-label*="róxim" i],[aria-label*="nterior" i],[class*="pagination" i]')) return true; }
  return false; };
const aparece = R.aparece = e => visivel(e) && (!e.checkVisibility || e.checkVisibility({ checkVisibilityCSS: true, checkOpacity: true }));
const ehFechar = e => { const t = limpo(e.innerText ?? e.textContent); if (t && !/^(fechar|×|x)$/i.test(t)) return false;
  return !!t || /fechar|close|dismiss/i.test([e.getAttribute?.('aria-label'), e.title, e.getAttribute?.('class'), e.getAttribute?.('data-testid'), String(e.outerHTML || '').slice(0, 600)].join(' ')); };
R.ehFechar = ehFechar;
R.xDaJanela = janela => [...(janela?.querySelectorAll?.('button,[role=button]') || [])].find(b => aparece(b) && ehFechar(b));
// aviso do portal sobre seguranca ou dados da conta: so o dono mexe, nem no X
const SEGURANCA = R.SEGURANCA = /seguran[çc]a (dos|de) (seus |os )?dados|acesso n[ãa]o autorizado|vazamento de dados/i;
const noAviso = e => { for (let p = e, n = 0; p && n < 8; p = p.parentElement, n++) { const t = p.textContent || ''; if (t.length > 1500) break; if (SEGURANCA.test(t)) return true; } return false; };
const AVISO_SOLTO = '[role=status],[role=alert],[class*="toast" i],[class*="snackbar" i]';
// ---- a trava nega por padrao: controle que liga, marca ou apaga nunca e tocado
const NUNCA_TOCAR = 'input[type=checkbox],[role=switch],[role=checkbox],[role=menuitemcheckbox]';
const MARCAVEL = 'input[type=radio],[role=radio],[role=menuitemradio],[aria-checked],[aria-pressed]';
const EM_TABELA = 'table,tr,[role=table],[role=row],[role=grid]';
const APAGA_OU_LIGA = /switch|checkbox|trash|lixeira|delete|remove|excluir/i;
const marcasDe = x => [x.getAttribute?.('class'), x.getAttribute?.('data-testid'), x.getAttribute?.('aria-label'), x.title, x.getAttribute?.('id'), x.getAttribute?.('name')].filter(Boolean).join(' ');
const ehMarcavel = x => (String(x.tagName).toUpperCase() === 'INPUT' && x.type === 'radio') || ['radio', 'menuitemradio'].includes(x.getAttribute?.('role')) || x.hasAttribute?.('aria-checked') || x.hasAttribute?.('aria-pressed');
// vistas na tela: as secoes e periodos dos Anuncios sao <label> com caixa de marcar; o canal fica no filtro do Desempenho
const PILULA_ADS = /^(Resumo|Funil de vendas|Turnos do dia|Clientes|Visibilidade|Consumo de orçamento|Hoje|\d{1,2} dias|Últimos \d{1,2} dias)$/;
const opcaoConhecida = (e, nome) => String(e.tagName || '').toUpperCase() === 'LABEL' && !e.closest?.(EM_TABELA) && !APAGA_OU_LIGA.test(marcasDe(e)) && e.getAttribute?.('role') !== 'switch' && !e.querySelector?.('[role=switch]')
  && ((/^\/ads(\/|$)/.test(location.pathname) && PILULA_ADS.test(nome)) || (/^\/performance-v2\//.test(location.pathname) && nome === 'App e Site iFood'));
const RADIO_EM_PROMOCAO = 'input[type=radio],[role=radio],[role=menuitemradio],[aria-checked]';
const controleProibido = alvos => alvos.some(x => {
  // radio dentro de promocao muda a promocao ("Cupons por dia"): nunca
  if (/^\/promotions\//.test(location.pathname) && ((String(x.tagName).toUpperCase() === 'INPUT' && x.type === 'radio') || ['radio', 'menuitemradio'].includes(x.getAttribute?.('role'))
    || x.hasAttribute?.('aria-checked') || x.control?.type === 'radio' || x.querySelector?.(RADIO_EM_PROMOCAO))) return true;
  const tag = String(x.tagName || '').toUpperCase(), ligado = x.control || null;
  if ((tag === 'INPUT' && ['checkbox', 'button', 'submit', 'reset', 'image', 'file'].includes(x.type)) || ['switch', 'checkbox', 'menuitemcheckbox'].includes(x.getAttribute?.('role'))) return true;
  if ((ligado && ligado.type === 'checkbox') || x.querySelector?.(NUNCA_TOCAR) || APAGA_OU_LIGA.test(marcasDe(x))) return true;
  // radio e botao de ligado: nunca dentro de tabela
  return (ehMarcavel(x) || (ligado && ligado.type === 'radio') || x.querySelector?.(MARCAVEL)) && !!x.closest?.(EM_TABELA);
});
// os radios que o leitor marca: so os do painel de filtros, pelo rotulo exato
const RADIO_DE_FILTRO = /^(Período corrente|Mês fechado|Personalizado)$/;
// duvida frequente: so no bloco de duvidas da Campanha Inteligente, e nunca com verbo de acao
const ACAO = /(^|[^\p{L}])(particip\p{L}*|ativ(ar|e|a|ando|o|ou)|reativ\p{L}*|desativ\p{L}*|paus\p{L}*|sair|saia|saindo|encerr\p{L}*|cancel\p{L}*|exclu\p{L}*|remov\p{L}*|apag\p{L}*|cri(ar|e|a|ando)|ader\p{L}*|ades\p{L}*|aceit\p{L}*|recus\p{L}*|public\p{L}*|envi\p{L}*|edit(ar|e|a|ando)|inscrev\p{L}*|cadastr\p{L}*|contrat\p{L}*|compr(ar|e|ando)|pag(ar|ue|ando)|invest(ir|a|indo)|confirm\p{L}*|salv\p{L}*|lig(ar|ue)|deslig\p{L}*|adicion\p{L}*|aument\p{L}*|diminu\p{L}*|mud(ar|e|ando)|alter(ar|e|ando)|solicit\p{L}*|escolh\p{L}*|come[çc]ar|comece|desist\p{L}*|interromp\p{L}*|suspend\p{L}*|suspens\p{L}*|parar|pare|parando|paro|parem|entr(ar|o|ando|amos)|abandon\p{L}*|retir\p{L}*|delet\p{L}*|renov\p{L}*|aplic\p{L}*|habilit\p{L}*|desabilit\p{L}*|assin\p{L}*|liber\p{L}*|finaliz\p{L}*|reabr\p{L}*|abr(ir|a|o|indo)|saio|sai|saímos|topa|topar|fech(ar|e|o|ando)|bloque\p{L}*|desbloque\p{L}*|zerar|zere|transfer\p{L}*|resgat\p{L}*|garant(ir|a|o))(?![\p{L}])/iu;
// a lista de perguntas frequentes se reconhece pelo recipiente, nunca por proximidade: o menor trecho em volta do botao
// com 3 ou mais botoes, em que TODOS os botoes sao perguntas e nao ha nenhuma aba da tela
const ABAS_DA_CAMPANHA = /^(Visão geral|Promoções|Histórico|Dúvidas e suporte|Itens)$/;
const noBlocoDeDuvidas = e => { if (!/\/promotions\/campanha-inteligente(?!-ner)/.test(location.pathname) || e.closest?.(SOBRE)) return false;
  for (let p = e.parentElement, n = 0; p && p !== document.body && n < 6; p = p.parentElement, n++) {
    const tudo = [...(p.querySelectorAll?.('button,[role=button],summary,[role=tab],a,label') || [])];
    if (tudo.some(b => ABAS_DA_CAMPANHA.test(limpo(b.textContent)) || b.getAttribute?.('role') === 'tab')) return false;
    const botoes = [...(p.querySelectorAll?.('button,[role=button],summary') || [])];
    if (botoes.some(b => !limpo(b.textContent).endsWith('?'))) return false;
    if (botoes.length >= 3) return botoes.includes(e); }
  return false; };
// comeca como pergunta de duvida
const COMO_PERGUNTA = /^(como|o que|o meu|quando|onde|por que|quanto|quantos|quantas|qual|quais|posso)(?![\p{L}])/iu;
// a ultima celula da linha do Hits: so um desenho, sem texto e sem nenhum controle dentro
const COM_CONTROLE = 'button,a,input,select,textarea,label,[role=button],[role=link],[role=switch],[role=checkbox],[role=radio],[role=menuitem],[tabindex],[aria-checked],[aria-pressed],[onclick]';
const celulaDoHits = e => { const celula = String(e.tagName || '').toUpperCase() === 'TD' || e.getAttribute?.('role') === 'cell';
  const irmas = [...(e.parentElement?.querySelectorAll?.('td,[role=cell]') || [])];
  return /\/promotions\/hits/.test(location.pathname) && celula && irmas.length >= 2 && irmas.at(-1) === e && !limpo(e.innerText ?? e.textContent) && !!e.querySelector?.('[data-testid="hits-row-chevron"]')
    && !e.querySelector(COM_CONTROLE) && !['onclick', 'aria-checked', 'aria-pressed'].some(x => e.hasAttribute?.(x))
    && !/switch|toggle|checkbox|trash|lixeira|delete|remov|exclu/i.test(marcasDe(e) + ' ' + String(e.outerHTML || '').slice(0, 4000)); };
const recusa = R.recusa = (e, tipo = 'texto', quem = e) => {
  if (noAviso(e)) return 'RECUSADO: o programa nao clica em aviso de seguranca ou de dados: avisar o dono';
  const tocados = [...new Set([e, tipo === 'xis-janela' ? null : quem, e.closest?.(CLICAVEL)].filter(Boolean))];
  if (!(tipo === 'texto' && opcaoConhecida(e, limpo(quem.innerText ?? quem.textContent))) && controleProibido(tocados)) return 'RECUSADO: o programa nao clica em liga-desliga, caixa de marcar, radio de tabela ou lixeira';
  if (tipo === 'linha-hits') return celulaDoHits(e) ? null : 'RECUSADO: o programa nao clica nesta celula (so a ultima da linha do Hits, com o desenho da seta e sem controle)';
  if (tipo === 'loja') return recusaDeLoja(e, quem);
  if (tipo === 'linha-cupom') { // a celula do nome de um cupom, so na tabela "Minhas promocoes", sem controle dentro
    const t = limpo(e.innerText ?? e.textContent), celula = String(e.tagName || '').toUpperCase() === 'TD' || e.getAttribute?.('role') === 'cell';
    return /\/promotions\/my-promotions/.test(location.pathname) && celula && /^cupo(m|ns)\b/i.test(t) && t.length <= 160 && !e.querySelector?.('button,input,select,[role=switch],[role=checkbox],[role=button]')
      && !PROIBIDO.test([e.getAttribute?.('aria-label'), e.title].join(' ')) ? null : 'RECUSADO: o programa nao clica em "' + (t || 'celula sem nome') + '" (nao e a celula do nome de um cupom)'; }
  if (tipo === 'xis-janela') { // quem = a janela. So o primeiro X que aparece nela, qualquer que seja o rotulo dele
    const nome = limpo([e.getAttribute?.('aria-label'), e.title, e.innerText ?? e.textContent].join(' '));
    const solto = e.closest?.(AVISO_SOLTO) || quem === document.body || quem === document.documentElement;
    return !solto && R.xDaJanela(quem) === e && !PROIBIDO.test(nome) ? null : 'RECUSADO: o programa nao clica em "' + (nome || 'botao sem nome') + '" (nao e o X desta janela)'; }
  const nomes = x => x ? [x.getAttribute?.('aria-label'), x.title, x.innerText ?? x.textContent].map(limpo).filter(Boolean) : [];
  const alvos = [...new Set([e, quem, e.closest?.(CLICAVEL)].filter(Boolean))], todos = alvos.flatMap(nomes), nome = limpo(quem.innerText ?? quem.textContent) || nomes(quem)[0] || '';
  const nao = porque => 'RECUSADO: o programa nao clica em "' + (nome || todos[0] || 'botao sem nome') + '" (' + porque + ')';
  const tag = String(e.tagName || '').toUpperCase(), papel = e.getAttribute?.('role');
  // duvida frequente: frase que termina em "?", fora de formulario, e que nao e convite nem confirmacao de uma acao.
  // <button> sem "type" conta como "submit" no navegador; so envia algo quando esta dentro de um formulario
  if (tipo === 'pergunta' && emPesquisa(e)) return nao('janela de pesquisa: so se fecha pelo X');
  if (tipo === 'pergunta') return nome.length >= 8 && nome.endsWith('?') && String(e.closest?.('form')?.tagName || '').toUpperCase() !== 'FORM' && noBlocoDeDuvidas(e)
    && COMO_PERGUNTA.test(nome) && !todos.some(n => ACAO.test(n)) ? null : nao('nao e uma pergunta sem verbo de acao dentro da lista de perguntas frequentes');
  if (todos.some(n => n.length < 90 && PROIBIDO.test(n))) return nao('botao que muda a conta');
  // o X: unico toque permitido numa pesquisa por cima da tela
  if (tipo === 'xis' && todos.some(n => /notifica/i.test(n))) return nao('e o X de uma notificacao, nao da janela');
  if (tipo === 'xis') return /^(fechar|close|×|x)$/i.test(nome) || (!limpo(e.innerText ?? e.textContent) && alvos.some(x => /close|fechar|dismiss/i.test([x.getAttribute?.('aria-label'), x.title, x.getAttribute?.('class'), x.getAttribute?.('data-testid'), String(x.outerHTML || '').slice(0, 600)].join(' ')))) ? null : nao('nao e o X de fechar');
  if (emPesquisa(e)) return nao('janela de pesquisa: so se fecha pelo X');
  if (tipo === 'pagina-loja') { if (!(/^(\d{1,2}|Próxim[oa]( página)?|Anterior|›|‹|>|<)$/i.test(nome) || alvos.some(x => /pr[óo]xim|anterior|next|prev/i.test(x.getAttribute?.('aria-label') || '')))) return nao('nao e botao de pagina');
    for (let p = e.parentElement, n = 0; p && n < 8; p = p.parentElement, n++) { const t = p.textContent || ''; if (t.length > 4000) break; if (/ID\s?\d{5,10}/.test(t)) return null; }
    return nao('nao esta na janela de lojas'); }
  if (/^(\d{1,3}$|Próximo)/.test(nome) && (e.closest?.(SOBRE) || !barraDePaginas(e))) return nao('numero fora da barra de paginas');
  if (tipo === 'proxima-pagina') { const t = limpo(e.innerText ?? e.textContent), marca = alvos.map(x => [x.getAttribute?.('aria-label'), x.getAttribute?.('class')].join(' ')).join(' ');
    const exata = alvos.some(x => [x.getAttribute?.('data-testid'), x.getAttribute?.('aria-label'), ...String(x.getAttribute?.('class') || '').split(/\s+/)].some(m => /^(page-next|pagination-next|pr[óo]xima p[áa]gina|next page)$/i.test(m || '')));
    return /\/promotions\/|\/performance-v2\/marketing/.test(location.pathname) && !e.closest?.(SOBRE) && (/^Próxim[oa]( página)?$/i.test(t) || (!t && exata)) ? null : nao('nao e o botao de proxima pagina'); }
  if (tipo === 'lupa') return !e.closest?.(EM_TABELA) && alvos.some(x => /search|busca|pesquis|lupa|magnif/i.test([x.getAttribute?.('aria-label'), x.title, x.getAttribute?.('class'), x.getAttribute?.('data-testid'), String(x.outerHTML || '').slice(0, 2000)].join(' '))) ? null : nao('nao esta marcado como busca');
  if (tipo === 'seta') return (tag === 'BUTTON' || papel === 'button') && todos.length && todos.every(n => /^abrir item$/i.test(n)) ? null : nao('nao e o botao "Abrir item"');
  if (tipo === 'campo' && !e.closest?.(EM_TABELA) && ((tag === 'INPUT' && [undefined, '', 'text', 'search', 'date', 'month'].includes(e.type)) || tag === 'SELECT' || papel === 'combobox')) return null;
  if (tipo === 'radio' && ((tag === 'INPUT' && e.type === 'radio') || papel === 'radio')) {
    const rotulos = [...[...(e.labels || [])].map(x => x.textContent), e.getAttribute?.('aria-label'), e.parentElement?.textContent].map(limpo);
    return !e.closest?.(EM_TABELA) && rotulos.some(r => RADIO_DE_FILTRO.test(r)) ? null : nao('nao e um radio do painel de filtros'); }
  return PERMITIDO.some(r => r.test(nome)) ? null : nao('fora da lista de botoes permitidos');
};
const mouse = e => ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click'].forEach(t => e.dispatchEvent(new (t.startsWith('pointer') && window.PointerEvent ? PointerEvent : MouseEvent)(t, { bubbles: true, cancelable: true, button: 0 })));
// jeito: 'clique' (padrao) ou 'mouse' (sequencia de eventos, para campo que so abre assim)
const toque = R.toque = (e, tipo, quem, jeito) => {
  if (R.parado || R.verificacao?.()) { R.parado = true; throw new Error('VERIFICACAO: o portal pediu verificacao contra robo'); }
  const m = recusa(e, tipo, quem); if (m) throw new Error(m); if (jeito === 'mouse') mouse(e); else e.click(); };

const clicar = async (texto, ms = 3500, comeca = false) => {
  const c = el().filter(e => { const t = (e.innerText || '').trim(); return visivel(e) && (comeca ? t.startsWith(texto) : t === texto); });
  if (!c.length) throw new Error('RECUSADO: nao achei o botao "' + texto + '"');
  const bons = c.filter(e => !recusa(e)); toque(bons.length ? bons[bons.length - 1] : c[c.length - 1]); await espera(ms); };

// corta o bloco em partes que o leitor de texto aguenta; recusa campo proibido
// e-mail, CPF, CNPJ, telefone e endereco viram "[removido]" em qualquer texto (mesmos padroes do juntar.py)
const PESSOAL = [/[\w.+-]+@[\w-]+(?:\.\w+)+/g, /(?<![\d.])\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)/g, /(?<!\d)\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}(?!\d)/g,
  /(?<![\d-])(?:\+?55[\s.-]?)?(?:\(\d{2}\)\s?|\d{2}[\s.-])9?\d{4}[\s.-]?\d{4}(?![\d-])/g, /(?<![\d-])\d{2}9\d{8}(?![\d-])/g, /(?<![\d-])9\d{4}-\d{4}(?![\d-])/g,
  /(?<![\p{L}])(?:rua|avenida|av\.|travessa|alameda|rodovia|estrada|praça)\s+[^,;|]{2,60},\s*(?:n[º°o.]?\s*)?\d+/giu];
const CODIGO_DE_LOJA = /([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/i; // os numeros dele parecem telefone: passa inteiro
const semPessoa = v => typeof v === 'string' ? v.split(CODIGO_DE_LOJA).map((p, i) => (i % 2 ? p : PESSOAL.reduce((s, r) => s.replace(r, '[removido]'), p))).join('') : Array.isArray(v) ? v.map(semPessoa)
  : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [semPessoa(k), semPessoa(x)])) : v;
const partesDe = R.partesDe = (chave, obj) => {
  const j = JSON.stringify(semPessoa(obj)).replace(/\s+/g, ' ');
  if (/[\w.+-]+@[\w-]+\.\w|"(latitude|longitude|coordinates|token|authorization|config|headers)"/i.test(j)) throw new Error('RECUSADO: saida com campo proibido em ' + chave);
  const TAM = 45000, n = Math.ceil(j.length / TAM);
  return Array.from({ length: n }, (_, i) => 'RFB-INI|' + R.id + '|' + chave + '|' + (i + 1) + '/' + n + '|' + j.slice(i * TAM, (i + 1) * TAM) + '|RFB-FIM');
};
// grava o bloco num <article> fora da vista, para o leitor de texto da pagina
R.out = (chave, obj) => {
  R.partes = partesDe(chave, obj);
  R.mostrar(R.partes[0]);
  return chave + ' pronto: ' + R.partes.join('').length + ' caracteres em ' + R.partes.length + ' parte(s). Ler o texto da pagina; parte seguinte: RFB.parte(2)';
};
// o leitor de texto escolhe o maior <article>: se a tela tiver outro, completa com pontos
R.mostrar = t => { if (!document.getElementById('rfb-saida')) { const a = document.createElement('article'); a.id = 'rfb-saida'; a.style.cssText = 'position:absolute;left:-99999px;top:0;width:600px'; document.body.prepend(a); }
  const outro = Math.max(0, ...[...document.querySelectorAll('article:not(#rfb-saida)')].map(e => e.textContent.length));
  document.getElementById('rfb-saida').textContent = t + (outro >= t.length ? ' ' + '.'.repeat(outro - t.length + 200) : ''); };
R.parte = i => { R.mostrar(R.partes[i - 1]); return i + '/' + R.partes.length; };

// abre a aba do Desempenho no periodo pedido. 7 e 30 vao pelo endereco; os outros sao aplicados antes
// por RFB.trocarFiltro (a troca de aba mantem o filtro). Quem confere o periodo e o dado, em noPeriodo.
const desempenho = async (aba, p) => {
  const pronto = p === 7 || p === 30;
  const abrir = () => R.ir('/performance-v2/' + aba + (pronto ? '?period=LAST_' + p + '_DAYS' : /period=/.test(location.search) ? location.search : ''));
  const problema = () => { const t = corpo(), rodape = t.slice(t.lastIndexOf('Filtros aplicados'));
    if (pronto && !t.includes('Últ. ' + p + ' dias')) return 'RECUSADO: a tela nao mostra "Últ. ' + p + ' dias"';
    if (rodape.startsWith('Filtros aplicados') && rodape.includes('Cardápio Digital')) return 'RECUSADO: canal "Cardápio Digital" na tela';
    return null; };
  await abrir(); let m = problema();
  if (m && R.trocarFiltro) { if (pronto) await R.trocarFiltro(p); await abrir(); m = problema(); }
  if (m) throw new Error(m);
};
// a resposta tem de ser do periodo (pelas datas dentro dela, ou pela chave) e do canal App e Site iFood
const noPeriodo = async (p, ...t) => {
  const [i, f] = R.janela(p), canal = q => !/"platform":"(?!IFOOD")/.test(JSON.stringify(q.queryKey));
  const vale = q => { const d = comDatas(q.state.data || {}); return d ? canal(q) && String(d[0]).slice(0, 10) === i && String(d[1]).slice(0, 10) === f : doPeriodo(p)(q); };
  return ate(() => achar(...t).filter(vale).pop()?.state.data, t.join() + ' de ' + i + ' a ' + f + ' no canal App e Site iFood (confira o periodo em "Alterar filtros")');
};

R.h = { espera, arred, pct, num, el, visivel, corpo, linhas, depois, dia, consultas, achar, ler, ate, rola, clicar, desempenho, noPeriodo, doPeriodo, toque, recusa, limpo };
return 'leitor carregado, coleta ' + R.id;
})();

// === PARTE 2: vendas e cardapio
(() => {
const R = window.RFB, { espera, arred, pct, num, el, visivel, corpo, linhas, depois, dia, achar, ler, ate, rola, clicar, desempenho, noPeriodo, doPeriodo, toque } = R.h;
R.vendas = async n => {
  await desempenho('sales', n);
  const curto = n !== 7 && n !== 30, talvez = p => curto ? p.catch(() => null) : p; // um dia ou sem fim de semana: nem tudo existe
  const s = await noPeriodo(n, 'fetch-performance-sales'), w = await talvez(noPeriodo(n, 'fetch-sales-by-weekday')),
    pg = await noPeriodo(n, 'fetch-sales-by-payment-method'), rel = await noPeriodo(n, 'fetch-sales-report', 'TOTAL_SALES');
  const hs = await talvez(noPeriodo(n, 'fetch-sales-by-time', '"WEEK"'));
  const hf = await talvez((async () => { await clicar('Final da semana'); const d = await noPeriodo(n, 'fetch-sales-by-time', '"WEEKEND"'); await clicar('Durante a semana', 800); return d; })());
  const faixas = d => d && d.times.map(x => ({ faixa: x.key, vendas: x.value }));
  const maior = a => a && a.length ? a.reduce((m, x) => x.vendas > m.vendas ? x : m) : null;
  const dias = w && w.days.map(x => ({ dia: x.key, vendas: x.value }));
  return R.out('periodos.' + R.rotulo(n) + '.vendas', {
    inicio: s.periods.currentStartAtDate.slice(0, 10), fim: s.periods.currentFinishAtDate.slice(0, 10),
    vendas: s.totalSales.value, vendas_var_pct: pct(s.totalSales.comparativePercentage),
    valor_total: arred(s.totalAmount.value), valor_var_pct: pct(s.totalAmount.comparativePercentage),
    ticket_medio: arred(s.averageTicket.value), ticket_var_pct: pct(s.averageTicket.comparativePercentage),
    clientes_novos: s.newClients.value, clientes_novos_var_pct: pct(s.newClients.comparativePercentage),
    melhor_horario_seg_a_qui: maior(faixas(hs)), melhor_horario_sex_a_dom: maior(faixas(hf)),
    horarios_seg_a_qui: faixas(hs), horarios_sex_a_dom: faixas(hf),
    melhor_dia: maior(dias), dias,
    formas_de_pagamento: pg.paymentMethods.map(x => ({ forma: x.key, vendas: x.value })),
    serie_de_vendas: rel.report.map(x => [String(x.currentStartAtDate).slice(0, 10), x.currentValue, x.previousValue]),
    serie_agrupada_por_semana: rel.groupedByWeek });
};

// junta todas as paginas de uma lista do Cardapio, clicando em "Próximo"
const paginas = async (n, nome, indice) => {
  const todas = () => { const m = new Map(); achar(nome, 'BEST_SELLERS').filter(doPeriodo(n)).forEach(q => m.set(q.state.data.number, q.state.data)); return m; };
  const p0 = await ate(() => todas().get(0), nome);
  for (let tent = 0; todas().size < p0.totalPages && tent < p0.totalPages * 2 + 4; tent++) {
    const b = el('a,button,[role=button],li,span').filter(e => visivel(e) && /^Próximo/.test(e.innerText?.trim()) && e.children.length <= 2);
    const grupos = b.filter(e => !b.some(o => o !== e && o.contains(e)));
    if (!grupos[indice]) throw new Error('RECUSADO: sem botao Próximo da lista ' + indice);
    const antes = todas().size; toque(grupos[indice].querySelector('a,button') || grupos[indice], 'texto', grupos[indice]);
    for (let i = 0; i < 16 && todas().size === antes; i++) await espera(500);
  }
  const m = todas(), linhas = [...m.keys()].sort((a, b) => a - b).flatMap(k => m.get(k).content);
  if (linhas.length !== p0.totalElements) throw new Error('RECUSADO: ' + nome + ' leu ' + linhas.length + ' de ' + p0.totalElements);
  return linhas;
};
R.cardapio = async (n, op = {}) => {
  await desempenho('catalog', n);
  const f = await noPeriodo(n, 'fetch-catalog-funnel');
  const etapas = { visitas: 'visit', visualizacoes: 'view', sacola: 'shoppingCart', revisao: 'checkout', concluidos: 'concludedOrder' };
  const loja = { variacao_conversao_pct: pct(f.ownMerchant.comparativePercentage) }, conc = { diferenca_conversao_pct: pct(f.competitorsMerchant.comparativePercentage) };
  for (const [pt, en] of Object.entries(etapas)) {
    const a = f.ownMerchant[en], c = f.competitorsMerchant[en];
    loja[pt] = { qtd: a.value, pct_das_visitas: pct(a.funnel.current), var_pct: pct(a.comparativePercentage) };
    conc[pt] = { qtd: c.comparativeValue, pct_das_visitas: pct(c.funnel.previous), diferenca_da_loja_pct: pct(c.comparativePercentage) };
  }
  if (op.soFunil) return R.out('periodos.' + R.rotulo(n) + '.cardapio', { funil: { sua_loja: loja, concorrencia: conc } });
  const itens = await paginas(n, 'fetch-catalog-item-ranking', 0);
  const comp = await paginas(n, 'fetch-catalog-item-optional-ranking', 1);
  return R.out('periodos.' + R.rotulo(n) + '.cardapio', { funil: { sua_loja: loja, concorrencia: conc },
    itens_colunas: ['posicao', 'categoria', 'nome', 'visitas', 'pct_pediram_calculado', 'vendas', 'total_reais'],
    itens: itens.map(x => [x.rank, x.category, x.name, x.totalViews, x.totalViews ? Math.min(100, Math.round(100 * x.totalSales / x.totalViews)) : 0, x.totalSales, arred(x.totalAmount)]),
    complementos_colunas: ['posicao', 'nome', 'tipo', 'vendas', 'total_reais'],
    complementos: comp.map(x => [x.rank, x.name, x.isOptional ? 'Opcional' : 'Obrigatório', x.totalSales, arred(x.totalAmount)]) });
};

return 'parte carregada';
})();

// === PARTE 3: operacao, negociacoes, marketing, clientes, logistica
(() => {
const R = window.RFB, { espera, arred, pct, num, el, visivel, corpo, linhas, depois, dia, achar, ler, ate, rola, clicar, desempenho, noPeriodo, doPeriodo } = R.h;
R.operacao = async n => {
  await desempenho('operation', n);
  const c = await noPeriodo(n, 'fetch-operation-cancellation'), e = await noPeriodo(n, 'fetch-operation-order-error'),
    a = await noPeriodo(n, 'fetch-operation-availability'), d = await noPeriodo(n, 'fetch-operation-dispatched');
  const mot = x => x.byReason.map(r => ({ motivo: r.reason, grupo: r.group, qtd: r.total, pesa_no_super: r.isMerchantResponsibility }));
  const serie = x => x.report.map(r => [String(r.currentStartAtDate).slice(0, 10), r.currentValue]);
  return R.out('periodos.' + R.rotulo(n) + '.operacao', { cancelamentos_pct: pct(c.percentage), cancelamentos_var_pct: pct(c.comparativePercentage),
    motivos_cancelamento: mot(c), serie_cancelamentos: serie(c), chamados_pct: pct(e.percentage), chamados_var_pct: pct(e.comparativePercentage),
    motivos_chamado: mot(e), serie_chamados: serie(e),
    acordos_de_atraso: e.byReason.filter(r => r.group === 'DELAY').reduce((s, r) => s + r.total, 0),
    tempo_aberto: a.openTime.hours + 'h' + String(a.openTime.minutes).padStart(2, '0'), tempo_aberto_pct: pct(a.openTimePercentage),
    horas_recomendadas_semana: a.recommendedTimePerWeek, dia_mais_despachos: { data: d.range, pedidos: d.totalOrders } });
};

R.negociacoes = async n => {
  await desempenho('handshake', n);
  const s = await noPeriodo(n, 'FETCH_HANDSHAKE_SUMMARY_DETAIL');
  // As duas listas nao trazem datas dentro, e em mes fechado a chave delas nao traz o 1o e o ultimo dia.
  // Ordem para achar: mesmos parametros do resumo ja conferido; consulta que a tela esta usando; datas na chave.
  const ancora = achar('FETCH_HANDSHAKE_SUMMARY_DETAIL').filter(q => q.state.data === s).pop();
  const semNome = q => JSON.stringify(q.queryKey).replace(/"[^"]*FETCH_HANDSHAKE_[^"]*"/g, '"#"');
  const outroCanal = q => /"platform":"(?!IFOOD")/.test(JSON.stringify(q.queryKey));
  const emUso = q => (q.getObserversCount ? q.getObserversCount() : (q.observers || []).length) > 0;
  // O quadro das listas carrega depois do resto: com problema no periodo, so vale lista preenchida; rola e espera de novo.
  const comProblema = s.data.total.comparativeValue.currentValue > 0;
  const achada = nome => { const l = achar(nome).filter(q => !outroCanal(q) && Array.isArray(q.state.data) && (q.state.data.length || !comProblema));
    // datas na chave so valem como ultimo recurso quando o periodo tem duas datas diferentes: a de ontem aparece em chave de outro periodo
    const q = (ancora && l.filter(q => semNome(q) === semNome(ancora)).pop()) || l.filter(emUso).pop() || (n === 'ontem' ? null : l.filter(doPeriodo(n)).pop());
    return q && q.state.data; };
  // o quadro "Problemas informados por clientes" so carrega quando aparece na janela: levar ate o meio da tela
  const mostrarQuadro = async () => { const alvo = el('h1,h2,h3,h4,h5,p,span,div,strong').filter(e => /^Problemas informados por clientes/i.test((e.textContent || '').trim()) && (e.textContent || '').length < 120).pop();
    if (alvo) { alvo.scrollIntoView({ block: 'center' }); await espera(1500); } else await rola(4); };
  await mostrarQuadro();
  const lista = nome => ate(() => achada(nome), nome, comProblema ? 15 : 8).catch(async () => { await rola(8); await mostrarQuadro(); return ate(() => achada(nome), nome, comProblema ? 20 : 2).catch(() => null); });
  const st = await lista('"FETCH_HANDSHAKE_NEGOTIATION_STATUS"'), mot = await lista('FETCH_HANDSHAKE_REASON');
  const d = s.data, inv = d.investments;
  // sem problema no periodo, lista vazia e certa. Com problema, lista vazia ou nao achada e falha e fica escrita no bloco
  const naoLidas = [['motivos', mot], ['por_resposta', st]].filter(([, x]) => comProblema && !(x && x.length)).map(([k]) => k);
  return R.out('periodos.' + R.rotulo(n) + '.negociacoes', { inicio: s.dateRange.current.start, fim: s.dateRange.current.end,
    pedidos_com_problema: d.total.comparativeValue.currentValue, pct_pedidos: pct(d.total.percentage), valor: d.total.gmv, valor_salvo: d.total.gmvSaved,
    pedidos_recebidos: d.total.totalOrders, taxa_resposta_pct: pct(d.merchantResponseRate.comparativeValue.currentValue),
    respostas: d.merchantResponseRate.breakdownByResponse, taxa_aceite_cliente_pct: pct(d.customerResponseRate.currentValue),
    cancelados: d.cancellation.comparativeValue.currentValue, valor_cancelado: d.cancellation.gmv, enviados_para_analise: d.cancellation.sentToArbitration,
    cupons: inv.voucher, reembolsos: inv.refund, motivos: (mot || []).map(m => ({ motivo: m.reason, qtd: m.value, pct: pct(m.percentage) })),
    por_resposta: (st || []).map(x => ({ resposta: x.id, qtd: x.header.value, pct: pct(x.header.percentage), detalhe: x.footer.map(f => [f.id, f.value]) })),
    listas_nao_lidas: naoLidas.length ? naoLidas : undefined });
};

R.marketing = async (n, op = {}) => {
  await desempenho('marketing', n);
  const [i0, fim] = R.janela(n), vespera = new Date(Date.parse(i0) - 864e5).toISOString().slice(0, 10), inicios = [i0, vespera];
  const doPeriodo = nome => { for (const i of inicios) { const d = ler(nome, i, fim); if (d) return [d, i]; } };
  const [r, ini] = await ate(() => doPeriodo('PERFORMANCE_RESULTS_SUMMARY_QUERY'), 'resumo de marketing');
  const br = d => d.slice(8) + '/' + d.slice(5, 7);
  const cab = linhas().find(l => l.includes('Dados do período')) || '';
  if (cab && !(cab.includes(br(ini)) && cab.includes(br(fim)))) throw new Error('RECUSADO: cabecalho "' + cab + '" difere de ' + ini + ' a ' + fim);
  const resumo = r.cards.flatMap(c => c.items.map(i => ({ bloco: c.title, dado: i.title, valor: arred(i.totalValue), variacao_pct: num(i.percentage) })));
  if (op.soResumo) return R.out('periodos.' + R.rotulo(n) + '.marketing', { inicio: ini, fim, resumo });
  const p = await ate(() => ler('PERFORMANCE_RESULTS_PROMOTIONS_QUERY', ini, fim), 'resultado por promocao');
  await ate(() => ['ORDERS', 'UNIQUE'].every(t => ler('PERFORMANCE_RESULTS_GRAPH_QUERY', 'CLIENTS', t, ini, fim)), 'grafico de clientes com promocao', 15).catch(async () => { await rola(8); await espera(2000); });
  const graf = tipo => ler('PERFORMANCE_RESULTS_GRAPH_QUERY', 'CLIENTS', tipo, ini, fim)?.items.map(x => [x.date, x.totalValue, x.promotionsValue, x.withoutPromotionsValue]);
  const recuperados = async () => { await clicar('Recuperados', 3000); await ate(() => ler('PERFORMANCE_RESULTS_GRAPH_QUERY', 'CLIENTS', 'CHURN', ini, fim), 'clientes recuperados', 12);
    const r = graf('CHURN'); await clicar('Únicos', 800); return r; };
  // a tabela mostra poucas promocoes por pagina: passar por todas
  const total = p.pageInfo?.totalPages || 1, paginas = new Map();
  const guardaPaginas = () => achar('PERFORMANCE_RESULTS_PROMOTIONS_QUERY', ini, fim).forEach(q => { const d = q.state.data; paginas.set(d.pageInfo?.currentPage ?? JSON.stringify(d.items), d); });
  paginas.set(p.pageInfo?.currentPage ?? JSON.stringify(p.items), p); guardaPaginas();
  for (let k = 2; k <= Math.min(total, 20) && paginas.size < total; k++) {
    const antes = paginas.size;
    await clicar(String(k), 2500).catch(async () => { const b = el('button,[role=button],a,li').find(e => visivel(e) && !e.disabled && !R.recusa(e, 'proxima-pagina')); if (b) { R.toque(b, 'proxima-pagina'); await espera(2500); } });
    await ate(() => { guardaPaginas(); return paginas.size > antes; }, 'pagina ' + k + ' das promocoes', 8).catch(() => {});
    if (paginas.size === antes) break;
  }
  const promocoes = [...paginas.values()].sort((x, y) => (x.pageInfo?.currentPage ?? 0) - (y.pageInfo?.currentPage ?? 0)).flatMap(d => d.items);
  const linha = x => ({ nome: x.promotions.map(q => q.name).join(' + '), pedidos: num(x.orders), vendas: num(x.sales),
    investimento: num(x.sponsorship?.value), investimento_texto: x.sponsorship?.infoText || undefined,
    investimento_ifood: /R\$/.test(x.sponsorship?.infoText || '') ? num(x.sponsorship.infoText) : undefined, retorno: num(x.roi) });
  return R.out('periodos.' + R.rotulo(n) + '.marketing', { inicio: ini, fim, cabecalho_da_tela: cab,
    resumo: r.cards.flatMap(c => c.items.map(i => ({ bloco: c.title, dado: i.title, valor: arred(i.totalValue), texto: i.totalValueDisplay, variacao_pct: num(i.percentage), detalhe: i.infoText || undefined }))),
    por_promocao: promocoes.map(x => ({ ...linha(x), combinacoes: (x.childrenItems || []).map(linha) })),
    paginas_de_promocao: total, paginas_lidas: Math.min(paginas.size, total),
    // os nomes antigos continuam (o historico anterior usa eles); a legenda diz o que cada um e
    legenda: { investimento: 'investimento da loja', investimento_ifood: 'investimento do iFood (segunda linha da tela, sem rotulo); investimento_texto e o mesmo valor escrito',
      clientes_por_pedido: 'grafico "Resultado no periodo" de PEDIDOS, nao de clientes', clientes_unicos_e_recuperados: 'a tela so mostra com_promocao; total e sem_promocao nao aparecem e o zero nao e fato' },
    clientes_colunas: ['data', 'total', 'com_promocao', 'sem_promocao'],
    clientes_por_pedido: graf('ORDERS'), clientes_unicos: graf('UNIQUE'), clientes_recuperados: await recuperados() });
};

R.clientes = async n => {
  await desempenho('clients', n);
  const d = await noPeriodo(n, 'fetch-clients-delivery-areas-distribution');
  const o = { por_raio: d.distribution.map(x => ({ km: x.label, clientes: x.currentValue, variacao_pct: pct(x.comparativePercentage) })) };
  const p = await ate(() => ler('fetch-performance-client-profile'), 'perfil de clientes');
  const par = x => [x.previousValue, x.currentValue];
  o.perfil = { comparando: [p.periods.previousStartAtDate, p.periods.currentStartAtDate].map(s => String(s).slice(0, 10)),
    novos: par(p.new), frequentes: par(p.recurrent), em_alerta: par(p.alert), sumidos: par(p.churn), recuperados: par(p.reactivated) };
  const area = ler('fetch_performance_delivery_areas');
  if (area) o.area_de_entrega = { entregue_por: area.merchant?.area?.deliveryBy, tem_area_ifood: !!area.ifood };
  return R.out('periodos.' + R.rotulo(n) + '.clientes', o);
};

// periodo extra (3, 14, 90, 'ontem', 'mes:AAAA-MM'): aplica o filtro, le as seis abas na forma curta
// (sem as listas de itens e de combinacoes) e devolve o filtro. "quais" limita as abas: ['negociacoes'].
R.periodoExtra = async (p, quais) => {
  const abas = [['vendas'], ['cardapio', { soFunil: true }], ['operacao'], ['negociacoes'], ['marketing', { soResumo: true }], ['clientes']].filter(([n]) => !quais || quais.includes(n));
  const rot = R.rotulo(p), juntos = [], falhas = [];
  const falhou = (nome, e) => { if (R.semLogin()) throw e; falhas.push(nome + ': ' + e.message); juntos.push(...R.partesDaFalha('periodos.' + rot + '.' + nome, e)); };
  try {
    let erro = null;
    for (let t = 0; t < 2; t++) { try { await R.trocarFiltro(p); erro = null; break; } catch (e) { erro = e; if (e.codigo === 'nao_oferecido') break; } }
    if (erro) abas.forEach(([nome]) => falhou(nome, erro));
    else for (const [nome, op] of abas) { let er = null;
      for (let t = 0; t < 2; t++) { try { await R[nome](p, op); juntos.push(...R.partes); er = null; break; } catch (e) { er = e; } }
      if (er) falhou(nome, er); }
  } finally { await R.filtroNormal(false).catch(() => {}); }
  R.partes = [juntos.join(' ')]; R.mostrar(R.partes[0]);
  return rot + ' pronto: ' + (abas.length - falhas.length) + ' blocos lidos; falhas: ' + (falhas.join(' ; ') || 'nenhuma') + '. Ler o texto da pagina.'; };

// Logistica: abre a aba, aplica o periodo no filtro da propria tela (campo + lupa) quando o dado nao esta la
R.logistica = async (n, servico = 'IFOOD_DELIVERY') => {
  const [i, f] = R.janela(n);
  const doIntervalo = () => achar('summary-and-chart-data', '"startDate":"' + i + '"', '"endDate":"' + f + '"');
  const certa = () => doIntervalo().filter(q => q.queryKey[1]?.logisticModel === servico).pop();
  await R.abrirLogistica();
  let q = await ate(certa, 'logistica', 6).catch(() => null);
  if (!q) { await R.filtroLogistica(n); q = await ate(certa, 'logistica', 15).catch(() => null); }
  if (!q) { const o = doIntervalo().pop();
    throw new Error(o ? 'RECUSADO: servico logistico na tela e ' + o.queryKey[1]?.logisticModel + ', pedido ' + servico : 'RECUSADO: nao carregou logistica de ' + i + ' a ' + f); }
  const d = q.state.data;
  const campos = ['avgDeliveryTime', 'avgPreparationTime', 'totalDelayedCancelledOrders', 'avgDriverAllocationTime', 'avgDriverToOriginTime', 'avgDriverNreTime', 'avgDriverNreGlobalTime', 'avgDriverToDestinationTime'];
  const outros = await R.outrosServicos(n, q.queryKey[1].logisticModel, doIntervalo).catch(e => ({ lidos: [], nao_lidos: [String(e.message || e)] }));
  return R.out('periodos.' + R.rotulo(n) + '.logistica', { inicio: i, fim: f, servico: q.queryKey[1].logisticModel, ...Object.fromEntries(campos.map(c => [c, d[c]])),
    outros_servicos: outros.lidos, servicos_nao_lidos: outros.nao_lidos });
};

return 'parte carregada';
})();

// === PARTE 4: inicio, super, avaliacoes, base de clientes
(() => {
const R = window.RFB, { espera, arred, pct, num, el, visivel, corpo, linhas, depois, dia, achar, ler, ate, rola, clicar, desempenho, noPeriodo, doPeriodo } = R.h;
// devolve {solicitacoes, aceitos, recusados, sem_resposta} ou null. Nenhum texto da tela entra.
// Formato visto na tela: o titulo vem na mesma linha da explicacao; cada grupo e rotulo, numero na linha seguinte,
// percentual, explicacao, "Concluidos" e "Cancelados"; o quadro termina em "Os dados ainda podem estar passando por atualizacoes".
// Sem o rodape (tela carregando) ou sem os quatro rotulos com numero, e rejeitado.
const ROTULOS = [['solicitacoes', /^Total de solicitações$/i], ['aceitos', /^Aceitos por clientes$/i], ['recusados', /^Recusados por clientes$/i], ['sem_resposta', /^Sem resposta da loja$/i]];
R.lerAcordos = linhas => {
  for (let i = 0; i < linhas.length; i++) {
    if (!/^Acordos de atraso(\s|•|$)/i.test(linhas[i])) continue;
    const resto = linhas.slice(i + 1, i + 80), fim = resto.findIndex(s => /^Os dados ainda podem estar passando por atualiza/i.test(s));
    if (fim < 0) continue;
    const bloco = resto.slice(0, fim), valores = ROTULOS.map(([, r]) => { const k = bloco.map((s, n) => (r.test(s) ? n : -1)).filter(n => n >= 0);
      return k.length === 1 && /^\d{1,3}(\.\d{3})*$/.test(bloco[k[0] + 1] || '') ? +bloco[k[0] + 1].replace(/\./g, '') : null; });
    if (valores.some(v => v === null) || valores[1] + valores[2] + valores[3] > valores[0]) continue;
    return Object.fromEntries(valores.map((v, n) => [ROTULOS[n][0], v]));
  }
  return null;
};
R.inicio = async () => {
  await R.ir('/home');
  const d = await ate(() => ler('fetch_performance_home_panel_sales'), 'painel do inicio');
  const r = ler('fetch_reputation_summary');
  // o quadro "Acordos de atraso" nao vem na consulta do painel: do texto da tela saem SO os quatro numeros
  const quadro = () => R.lerAcordos(corpo().split('\n').map(s => s.trim()).filter(Boolean));
  const atraso = await ate(quadro, 'acordos de atraso', 10).catch(async () => { await rola(8); return ate(quadro, 'acordos de atraso', 4).catch(() => null); });
  return R.out('janela_fixa.inicio', { inicio: d.periods.currentStartAtDate, fim: d.periods.currentFinishAtDate,
    painel: d.attrs.map(a => ({ dado: a.id, valor: arred(a.value), var_pct: pct(a.comparativePercentage), detalhe: a.details?.attrs?.length ? a.details.attrs.map(x => [x.id, x.value]) : undefined })),
    nivel_super: r?.eligible?.current?.level, acordos_de_atraso: atraso });
};

// so valor ja visto na tela de uma loja real. Outro texto fica vazio e vira alerta
const NIVEIS_DO_SUPER = ['Super'];
R.super = async () => {
  await R.ir('/reputation');
  const a = await ate(() => ler('"fetch-reputation"', 'CURRENT'), 'super'), p = ler('"fetch-reputation"', 'NEXT');
  const ind = x => x && Object.fromEntries(x.experienceIndicators.map(i => [i.identifier, num(i.value)]));
  const m = a.merchantPerformance, l = linhas('Super');
  const frase = r => { const i = l.indexOf(r); return i < 0 ? null : l[i + 1]; };
  // a tela mostra a previsao (NEXT) em "Indicadores do Super"; CURRENT e a ultima avaliacao fechada
  // o nivel pode vir na mesma linha da frase, e a palavra "Super" dele cortaria o trecho acima: procura na tela inteira
  const nivel = () => { const t = linhas(), i = t.findIndex(s => /^Sua loja é(?=\s|:|$)/i.test(s)); if (i < 0) return null;
    const mesma = t[i].replace(/^Sua loja é:?\s*/i, ''), v = mesma || t[i + 1]; return NIVEIS_DO_SUPER.includes(v) ? v : null; };
  return R.out('janela_fixa.super', { nivel_atual: nivel(), indicadores_na_tela: ind(p), ultima_avaliacao_fechada: ind(a), pedidos_concluidos_no_ciclo: m.concludedOrdersLastCycle,
    avaliacao_inicio: m.evaluationStartedAt, avaliacao_fim: m.evaluationFinishedAt, atualizado: m.updatedAt,
    avaliacoes_no_ciclo: m.totalReviewsLastCycle, pct_avaliacoes: num(m.pctReviewsLastCycle), meses_na_tela: l.find(s => s.startsWith('Acompanhe a experiência')), atualizacao_na_tela: l.find(s => s.startsWith('Última atualização')) });
};

R.avaliacoes = async () => {
  await R.ir('/reviews/performance');
  const d = await ate(() => ler('fetch-review-performance'), 'avaliacoes');
  await ate(() => corpo().includes('O que pode melhorar'), 'marcacoes', 8).catch(() => {});
  const tela = corpo().split('\n').map(s => s.trim()).filter(Boolean);
  // a loja vem sem o titulo das marcacoes: vale o cabecalho cujo trecho da tela tem mais opcoes daquela pergunta (nunca a ordem)
  const CABECALHOS = [[/^(Do que você gostou|O que você gostou)\??$/i, 'Do que você gostou?'], [/^O que pode melhorar\??$/i, 'O que pode melhorar?'], [/^Teve algo especial\??$/i, 'Teve algo especial?']];
  const divisa = tela.findIndex(s => /^Sobre a entrega/i.test(s));
  // a tela separa as perguntas em grupos ("itens entregues" e "retirados", "pela loja" e "pelo iFood") com titulos repetidos
  const GRUPO = /^(Sobre .{3,80}|.{0,80}(pela loja|pelo iFood))$/i;
  const trechos = tela.map((s, i) => [CABECALHOS.find(([r]) => r.test(s))?.[1], i]).filter(([t]) => t).map(([t, i], k, todos) => {
    const bruto = tela.slice(i + 1, todos[k + 1]?.[1] ?? i + 30), corte = bruto.findIndex(l => GRUPO.test(l));
    return { titulo: t, i, grupo: tela.slice(0, i).filter(l => GRUPO.test(l)).pop() || '', linhas: corte < 0 ? bruto : bruto.slice(0, corte) }; });
  // pontos do trecho: opcao presente vale 1; com a mesma quantidade ao lado ou na linha seguinte, mais 1
  const pontos = (q, t) => q.options.reduce((s, o) => { const k = t.linhas.findIndex(l => l === o.title || l.startsWith(o.title + ' ')); if (k < 0) return s;
    const perto = t.linhas[k].slice(o.title.length) + ' ' + (/^[\d().% ]+$/.test(t.linhas[k + 1] || '') ? t.linhas[k + 1] : '');
    return s + 1 + (o.count != null && new RegExp('(^|[^\\d])' + o.count + '([^\\d%]|$)').test(perto) ? 1 : 0); }, 0);
  const unico = l => (new Set(l).size === 1 ? l[0] : '');
  const noTrecho = (q, loja) => { const notas = trechos.filter(t => divisa < 0 || (loja ? t.i < divisa : t.i > divisa)).map(t => [t, pontos(q, t)]).filter(([, n]) => n > 0);
    const certos = notas.filter(([t]) => !q.title || t.titulo.replace('?', '') === String(q.title).replace('?', ''));
    const maior = Math.max(0, ...certos.map(([, n]) => n)), melhores = certos.filter(([, n]) => n === maior).map(([t]) => t);
    return { titulo: unico(melhores.map(t => t.titulo)), grupo: unico(melhores.map(t => t.grupo)) }; };
  return R.out('janela_fixa.avaliacoes', Object.fromEntries(d.sections.map(s => { const loja = s.reviewType[0] === 'ORDER';
    const lidas = s.questions.map(q => ({ q, achado: noTrecho(q, loja) }));
    const daSecao = i => (divisa < 0 || (loja ? i < divisa : i > divisa));
    for (const x of lidas) { if (x.achado.grupo || !x.q.title) continue;
      const titulo_ = String(x.q.title).replace('?', ''), vagas = tela.map((l, i) => [l.replace('?', ''), i]).filter(([l, i]) => l === titulo_ && daSecao(i)).map(([, i]) => tela.slice(0, i).filter(g => GRUPO.test(g)).pop() || '');
      const irmas = lidas.filter(y => String(y.q.title || y.achado.titulo).replace('?', '') === titulo_);
      // so quando ha tantos lugares na tela quantas perguntas com o titulo, e sobra uma pergunta para um lugar
      const livres = vagas.slice(); irmas.filter(y => y !== x && y.achado.grupo).forEach(y => { const k = livres.indexOf(y.achado.grupo); if (k >= 0) livres.splice(k, 1); });
      if (vagas.length === irmas.length && livres.length === 1 && livres[0] && irmas.filter(y => !y.achado.grupo).length === 1) x.achado.grupo = livres[0]; }
    return [loja ? 'loja' : 'entrega', { inicio: s.summary.startDate, fim: s.summary.endDate, nota: s.summary.score, quantidade: s.summary.totalRatings,
      grupos_na_tela: [...new Set(trechos.filter(t => divisa < 0 || (loja ? t.i < divisa : t.i > divisa)).map(t => t.grupo).filter(Boolean))],
      perguntas: lidas.map(({ q, achado }) => { const lido = q.title ? '' : achado.titulo;
        return { pergunta: q.title || lido, titulo_lido_na_tela: lido ? true : undefined, grupo: achado.grupo, tipo: q.type, contagem: Object.fromEntries(q.options.map(o => [o.title, o.count])) }; }) }]; })));
};

R.baseDeClientes = async () => {
  await R.ir('/crm');
  const u = (await ate(() => ler('kpi/unique-accounts-total'), 'base de clientes')).data, b = ler('kpi/accounts-behaviour')?.data, f = ler('kpi/frequent-accounts-total')?.data;
  const l = linhas('Seus clientes');
  const antes = r => { const i = l.indexOf(r); return i > 0 ? num(l[i - 1]) : null; };
  const o = { clientes_90d: num(depois(l, 'Clientes nos últimos 90 dias')), novos_30d: u.newQuantity, ticket_medio: arred(b?.averageTicket), dia_preferido: b?.weekday, item_mais_pedido: b?.itemDescription,
    favoritaram: antes('pessoas favoritaram sua loja'), pediram_2x_no_mes: f?.quantity, serie_do_grafico_de_clientes: [u.quantity90, u.quantity60, u.quantity30, u.quantity1],
    cupons_enviados: num(depois(l, 'Cupons enviados')), cupons_usados: num(depois(l, 'Cupons usados')) };
  await R.ir('/crm/customers');
  const g = async c => (await ate(() => ler('performance/customers/' + c), c)).data;
  const d = await g('weekday'), h = await g('hour'), pr = await g('dishes'), t = await g('average-ticket'), av = await g('reviews');
  await ate(() => corpo().includes('Preferências de clientes'), 'tela de preferencias');
  const c = linhas('Segmentação de clientes');
  const acima = r => c[c.indexOf(r) - 1] ?? null;
  const semana = {}; c.forEach((s, i) => { if (/^(Seg|Ter|Qua|Qui|Sex|Sáb|Dom)$/.test(s)) semana[s] = num(c[i - 1]); });
  o.compraram_com_frequencia_60d = num(acima('compraram frequentemente nos últimos 60 dias'));
  o.preferencias = { janela: 'ultimos 30 dias', datas_da_consulta: [d.period.start, d.period.end].sort(),
    dia_preferido_na_tela: acima('Seus clientes preferem comprar neste dia'), horario_preferido_na_tela: acima('Seus clientes preferem comprar neste horário'), pct_por_dia_na_tela: semana,
    por_dia: d.total.daily.map(x => [x.dayOfWeek, x.quantity, x.percentage]),
    por_hora: [].concat(h.total).map(x => [x.hour, x.quantity, x.percentage]),
    por_hora_por_canal: h.items.map(x => [x.salesChannel, x.hour, x.quantity, x.percentage]),
    itens: pr.items.map(x => [x.itemDescription, x.quantity, x.percentage]),
    ticket_medio: arred(t.total.averageTicket), nota_media: av.averageRating, avaliacoes: av.quantityOfReviews };
  return R.out('janela_fixa.base_de_clientes', o);
};

return 'parte carregada';
})();

// === PARTE 5: promocoes e campanha inteligente
(() => {
const R = window.RFB, { espera, arred, pct, num, el, visivel, corpo, linhas, depois, dia, achar, ler, ate, rola, clicar, desempenho, noPeriodo, doPeriodo } = R.h;
R.promocoes = async () => {
  await R.ir('/promotions');
  const res = await ate(() => ler('HOME_SUMMARY_QUERY'), 'resumo de promocoes'), g = ler('homePromotionGroups'), ban = ler('HOME_BANNER_QUERY'), sz = ler('sazonal-bundles'), hit = ler('promotionPage', 'hits');
  const cards = d => d?.cards.flatMap(c => c.items.map(i => ({ bloco: c.title, dado: i.title, valor: arred(i.totalValue), texto: i.totalValueDisplay, variacao_pct: num(i.percentage) })));
  const tela = linhas(); // texto de "Todas as promocoes": cartoes do catalogo
  const o = { texto_da_tela_todas_as_promocoes: tela.slice(tela.indexOf('Perfil') + 1).filter(s => !/@/.test(s)).slice(0, 80), resumo: { periodo: achar('HOME_SUMMARY_QUERY').pop().queryKey.slice(-2), dados: cards(res) },
    participa_campanha_inteligente: ler('HOME_MAIN_PROMOTIONS_QUERY')?.participating, participa_hits: hit?.participating,
    catalogo: [].concat((ban || []).map(b => b.title.text), g?.items.map(i => i.title.text) || []),
    sazonais: sz?.bundles?.map(b => ({ nome: b.name, selo: b.tag, status: b.status })),
    orcamento_semanal: ['campanha-inteligente', 'hits'].map(s => { const p = ler('weekly-budget', s)?.data?.products?.[0]; return p && { promocao: s, valor: p.amount, status: p.status }; }).filter(Boolean) };
  await R.ir('/promotions/my-promotions');
  const tabela = new Map();
  const guarda = () => achar('GetMerchantParticipationsAndResults').forEach(q => { const s = q.state.data.sections.find(s => s.category === 'PROMOTIONS'); if (s) tabela.set(s.page, s); });
  await ate(() => { guarda(); return tabela.get(0); }, 'tabela de promocoes');
  for (let p = 1; p < tabela.get(0).pages; p++) { if (!tabela.has(p)) await clicar(String(p + 1)); await ate(() => { guarda(); return tabela.get(p); }, 'pagina ' + (p + 1)); }
  const s0 = tabela.get(0), todas = [...tabela.keys()].sort().flatMap(k => tabela.get(k).promotions);
  const dest = ler('GetMerchantParticipationsAndResults').sections.find(s => s.category === 'PROMOTIONS_DETAILS');
  // o portal ja declarou total menor que as linhas que ele mesmo entregou: o total fica com o maior dos dois e o declarado fica anotado
  const declarado = Math.max(...[...tabela.values()].map(s => +s.total || 0)), total = declarado ? Math.max(declarado, todas.length) : s0.total;
  const porPagina = [...tabela.keys()].sort().map(k => tabela.get(k).total);
  o.minhas_promocoes = { total, total_declarado_pelo_portal: total !== declarado ? declarado : undefined, totais_por_pagina: new Set(porPagina).size > 1 ? porPagina : undefined, lidas: todas.length, destaques: dest?.items.map(i => [i.title, i.subtitle, i.label?.title]),
    colunas: ['nome', 'status', 'objetivo', 'tipo', 'pedidos', 'valor_bruto'], linhas: todas.map(x => [x.title, x.status, x.objective, x.promotionType, x.ordersCount, x.salesTotal]) };
  const sm = achar('"SUMMARY_RESULTS_QUERY"').pop();
  if (sm) o.minhas_promocoes.resumo = { periodo: sm.queryKey.slice(-2), dados: cards(sm.state.data) };
  await clicar('Itens com promoção', 4000, true);
  const itens = new Map();
  const g2 = () => achar('use_get_promotion_items_list').forEach(q => itens.set(q.state.data.pageInfo.currentPage, q.state.data));
  await ate(() => { g2(); return itens.size; }, 'itens com promocao');
  const info = [...itens.values()][0].pageInfo, base = Math.min(...itens.keys());
  for (let k = 1; k < info.totalPages; k++) { if (!itens.has(base + k)) await clicar(String(k + 1)); await ate(() => { g2(); return itens.has(base + k); }, 'itens pagina ' + (k + 1)); }
  const li = [...itens.keys()].sort((a, b) => a - b).flatMap(k => itens.get(k).items);
  if (li.length !== info.totalResults) throw new Error('RECUSADO: itens com promocao ' + li.length + ' de ' + info.totalResults);
  o.itens_com_promocao = { total: info.totalResults, colunas: ['nome', 'promocoes_ativas'], linhas: li.map(x => [x.title, x.activePromotions?.text]) };
  return R.out('janela_fixa.promocoes', o);
};

// procura uma lista guardada nos componentes da tela pelo nome da propriedade
const lista = (nome) => { let achada = null; const vistos = new Set();
  for (const e of el('body *')) { const k = Object.keys(e).find(k => k.startsWith('__reactFiber')); let f = k && e[k];
    while (f && !vistos.has(f)) { vistos.add(f); const v = f.memoizedProps?.[nome]; if (Array.isArray(v) && (!achada || v.length > achada.length)) achada = v; f = f.return; } }
  return achada; };

// sai da tela e volta, para a Campanha Inteligente nao abrir na ultima sub-aba usada
const abrirCampanha = R.abrirCampanha = async () => { await R.ir('/home'); await R.ir('/promotions/campanha-inteligente'); await clicar('Visão geral', 3000).catch(() => {}); };

// so o endereco decide: o texto da oferta poderia aparecer enquanto a tela de quem participa ainda carrega
const semCampanha = () => /\/campanha-inteligente-ner(\/|$)/.test(location.pathname);
const FORA_DA_CAMPANHA = 'o portal abriu a tela de oferta da Campanha Inteligente (endereco terminado em -ner)';
R.semCampanha = semCampanha;
R.campanha = async () => {
  await abrirCampanha();
  const paginasDe = () => ler('promotional-catalog-items', '"all"')?.pages;
  // loja fora da campanha: o portal leva para a tela de oferta (leva alguns segundos)
  await ate(() => semCampanha() || paginasDe(), 'itens da campanha');
  if (!semCampanha()) await ate(() => semCampanha() || linhas().some(s => /^(Participando|Não participando|Pausad[ao])$/.test(s)), 'situacao', 12).catch(() => {});
  if (semCampanha()) return R.out('janela_fixa.campanha_inteligente', { participando: false, status: 'Nao participando', tela: location.pathname, prova: FORA_DA_CAMPANHA });
  // a situacao vale a escrita no topo da tela (a consulta "product-page" ja disse o contrario)
  const status = await ate(() => linhas('Campanha Inteligente').find(s => /^(Participando|Não participando|Pausad[ao])$/.test(s)), 'situacao da campanha');
  let pg = paginasDe();
  for (let i = 0; i < 20 && pg[pg.length - 1].pagination?.nextCursor; i++) { await rola(6); await espera(1200); pg = paginasDe(); }
  const itens = pg.flatMap(p => p.items), cont = pg[0].filterCounts;
  if (itens.length !== cont.all) throw new Error('RECUSADO: itens da campanha ' + itens.length + ' de ' + cont.all);
  const sm = await ate(() => achar('"SUMMARY_RESULTS_QUERY"').filter(q => Array.isArray(q.queryKey[2]) && q.queryKey[2].length).pop(), 'resumo da campanha');
  const w = ler('weekly-budget', 'campanha-inteligente')?.data?.products?.[0];
  await clicar('Promoções', 4500);
  const P = await ate(() => lista('promotions'), 'promocoes da campanha');
  const campo = (p, t) => p.pitches.find(x => x.title === t)?.label;
  const grupos = new Map(), cont2 = {};
  for (const p of P) {
    const ch = [p.title, campo(p, 'Investimento do parceiro'), campo(p, 'Subsídio do iFood'), campo(p, 'Objetivo'), campo(p, 'Período de participação'), campo(p, 'Tipo de promoção')];
    const k = JSON.stringify(ch), g = grupos.get(k) || [...ch, 0, 0]; g[p.participating ? 6 : 7]++; grupos.set(k, g);
    for (const c of [['status', p.participating ? 'Participando' : 'Nao participando'], ['objetivo', ch[3]], ['tipo', ch[5]]]) { cont2[c[0]] = cont2[c[0]] || {}; cont2[c[0]][c[1]] = (cont2[c[0]][c[1]] || 0) + 1; }
  }
  const nomes = [...new Set(P.map(p => p.title))];
  const dic = i => [...new Set([...grupos.values()].map(g => g[i]))];
  const d = [1, 2, 3, 4, 5].map(dic), linhasG = [...grupos.values()].map(g => [nomes.indexOf(g[0]), ...[1, 2, 3, 4, 5].map(i => d[i - 1].indexOf(g[i])), g[6], g[7]]);
  await clicar('Histórico'); const h = linhas('Últimas atualizações').slice(0, 40);
  await clicar('Dúvidas e suporte');
  const perguntas = el('button,[role=button],summary').filter(e => visivel(e) && /\?$/.test(e.innerText?.trim()));
  let recusadas = 0;
  for (const b of perguntas) { if (R.h.recusa(b, 'pergunta')) { recusadas++; continue; } R.h.toque(b, 'pergunta'); await espera(500); }
  const t = linhas('Dúvidas e suporte'); const ini = t.findIndex(l => /\?$/.test(l));
  await clicar('Visão geral', 1500).catch(() => {});
  return R.out('janela_fixa.campanha_inteligente', {
    participando: status === 'Participando', status, orcamento: w && { valor: w.amount, status: w.status },
    resumo: { periodo_usado_na_consulta: sm.queryKey.slice(-2), dados: sm.state.data.cards.flatMap(c => c.items.map(i => ({ bloco: c.title, dado: i.title, valor: arred(i.totalValue), texto: i.totalValueDisplay, variacao_pct: num(i.percentage) }))) },
    itens: { contagem: cont, colunas: ['nome', 'categoria', 'estado', 'mais_vendido', 'status'], linhas: itens.map(x => [x.name, x.categoryName, x.state, x.isTopItem, x.status]) },
    promocoes: { total: P.length, nomes_diferentes: nomes.length, contagens: cont2, nomes, investimento_parceiro: d[0], subsidio_ifood: d[1], objetivos: d[2], periodos: d[3], tipos: d[4],
      colunas: ['i_nome', 'i_invest', 'i_subsidio', 'i_objetivo', 'i_periodo', 'i_tipo', 'participando', 'nao_participando'], linhas: linhasG },
    historico: h, perguntas_frequentes: perguntas.length, perguntas_recusadas: recusadas, perguntas_e_respostas: ini < 0 ? [] : t.slice(ini, ini + 80) });
};

return 'parte carregada';
})();

// === PARTE 6: anuncios e acoes preventivas
(() => {
const R = window.RFB, { espera, arred, pct, num, el, visivel, corpo, linhas, depois, dia, achar, ler, ate, rola, clicar, desempenho, noPeriodo, doPeriodo } = R.h;
// Anuncios: a tela mostra o e-mail de quem criou; por isso so se le do painel para baixo
const painel = () => linhas('Última atualização').map(s => s.replace(/\S+@\S+/g, '[removido]'));
const periodoAds = async n => {
  const alvo = 'Últimos ' + n + ' dias';
  if (painel().slice(0, 4).includes(alvo)) return;
  const sel = el('button').find(b => visivel(b) && /^(Hoje|Últimos \d+ dias|\d\d\/\d\d.*\d\d\/\d\d.*)$/.test(b.innerText.trim()));
  if (!sel) throw new Error('RECUSADO: sem o seletor de periodo dos anuncios');
  R.h.toque(sel); await espera(1200); await clicar(n + ' dias', 600); await clicar('Aplicar', 6000);
  if (!painel().slice(0, 4).includes(alvo)) throw new Error('RECUSADO: anuncios nao mostram "' + alvo + '"');
};
// cada secao tem o proprio periodo: abrir, aplicar o periodo ali, esperar 5 segundos e so entao ler
// cada sub-aba guarda o proprio periodo: o leitor anota o que estava antes de mexer, para devolver no fim
const ROTULO_ADS = /^(Hoje|Últimos \d+ dias|\d\d\/\d\d.*\d\d\/\d\d.*)$/;
const rotuloAds = () => painel().slice(0, 4).find(s => ROTULO_ADS.test(s)) || null;
R.adsAntes = R.adsAntes || {};
const secao = async (t, n) => { const l = el('label').find(b => b.innerText.trim() === t); if (!l) throw new Error('RECUSADO: sem a secao ' + t);
  R.h.toque(l); await espera(5000); if (n) { if (!(t in R.adsAntes)) R.adsAntes[t] = rotuloAds(); await periodoAds(n); await espera(5000); } await rola(5); };
const voltarPara = async antes => { const m = antes.match(/^Últimos (\d+) dias$/); if (m) return periodoAds(+m[1]);
  if (antes !== 'Hoje') throw new Error('o periodo anterior era "' + antes + '", escolhido por datas');
  const sel = el('button').find(b => visivel(b) && ROTULO_ADS.test(b.innerText.trim())); if (!sel) throw new Error('sem o seletor de periodo');
  R.h.toque(sel); await espera(1200); await clicar('Hoje', 600); await clicar('Aplicar', 6000); };
R.filtroAnuncios = async () => {
  const guardados = Object.entries(R.adsAntes);
  if (!guardados.length) return { conferido: false, mexido: false, estado: 'o leitor nao mexeu no periodo dos anuncios nesta pagina' };
  const falhas = [];
  try { await R.ir('/ads'); if (!corpo().includes('Última atualização')) await clicar('Desempenho', 2000).catch(() => {});
    await ate(() => corpo().includes('Última atualização'), 'painel de anuncios'); } catch (e) { return { conferido: false, mexido: true, estado: e.message }; }
  for (const [t, antes] of guardados) {
    try { if (!antes) throw new Error('o periodo que estava nao foi lido'); await secao(t); if (rotuloAds() !== antes) await voltarPara(antes);
      if (rotuloAds() !== antes) throw new Error('a tela mostra "' + rotuloAds() + '" e antes era "' + antes + '"'); }
    catch (e) { falhas.push(t + ': ' + e.message); }
  }
  await secao('Resumo').catch(() => {});
  return { conferido: !falhas.length, mexido: true, estado: falhas.join('; ') || guardados.map(([t, a]) => t + ' em ' + a).join(', ') };
};
const grupo = (l, rotulo) => { let i = l.indexOf(rotulo); if (i < 0) return null; const nomes = [], vals = []; i++;
  while (i < l.length && num(l[i]) === null) nomes.push(l[i++]); while (i < l.length && /^[\d.,]+$/.test(l[i]) && vals.length < nomes.length) vals.push(num(l[i++])); return { nomes, vals }; };
// o portal ja devolveu a serie com um dia repetido no lugar de outro: tirar a repeticao e dizer qual dia faltou
const porDia = (q, ini, n) => {
  const m = new Map(); let repetidos = [];
  for (const x of q.details) { if (m.has(x.day)) repetidos.push(x.day); m.set(x.day, [x.day, x.totalSpent, x.totalClicks, x.totalImpressions, x.revenue, x.conversions]); }
  const serie = [...m.values()], faltam = Array.from({ length: n }, (_, i) => new Date(Date.parse(ini) + i * 864e5).toISOString().slice(0, 10)).filter(d => !m.has(d));
  if (!repetidos.length && !faltam.length) return { por_dia: serie };
  const tot = [q.merchantSpent, q.clicks, q.impressions, q.revenue, q.conversions];
  return { por_dia: serie, por_dia_falha: { causa: 'a resposta do portal trouxe dia repetido ou sem linha', dias_repetidos: repetidos, dias_sem_linha: faltam,
    total_do_periodo_menos_soma_das_linhas: Object.fromEntries(['gasto', 'cliques', 'impressoes', 'vendas', 'pedidos'].map((c, k) => [c, tot[k] == null ? null : arred(tot[k] - serie.reduce((s, l) => s + l[k + 1], 0))])) } };
};
// a serie voltou errada: pedir de novo uma vez (a consulta da propria pagina; se nao der, reaplicar o periodo)
const pedirDeNovo = async (n, ...t) => {
  const ultima = () => achar(...t).pop(), antes = ultima().state.dataUpdatedAt;
  try { await Promise.race([ultima().fetch(), espera(15000)]); } catch (e) {}
  if (!(ultima().state.dataUpdatedAt > antes)) { await periodoAds(n === 7 ? 30 : 7); await periodoAds(n); await espera(5000); }
  return { pediu: ultima().state.dataUpdatedAt > antes, dado: ultima().state.data.data };
};
// cada sub-aba guarda o proprio filtro e ja mostrou o rotulo de um periodo com o dado de outro: trocar e voltar
const reaplicar = async n => { await periodoAds(n === 7 ? 30 : 7); await periodoAds(n); await espera(5000); };
const conferindo = async (n, lerTela, confere) => { for (let t = 0; ; t++) { const v = lerTela(); if (confere(v)) return v;
  if (t === 2) return { ...v, nao_confere_com_o_relatorio: true }; await reaplicar(n).catch(() => {}); await rola(5); } };
// loja sem anuncio ativo: a tela Anuncios mostra so a oferta
const abrirAnuncios = async () => { await R.ir('/ads');
  return ate(() => { const t = corpo(); if (/\/ads\/(ocp|lp)(\/|$)/.test(location.pathname)) return 'sem';
    if (t.includes('Última atualização') || t.includes('Visão geral')) return 'com';
    return t.includes('Ativar anúncio agora') ? 'sem' : null; }, 'tela de anuncios'); };
const OFERTA = 'a tela Anuncios mostrou a oferta de anuncio, sem painel de desempenho';
// nesta tela o percentual vem com ponto decimal ("1.2%"), que num() leria como milhar
const pctTela = s => { const v = parseFloat(String(s ?? '').replace(',', '.')); return isNaN(v) ? null : v; };
R.anuncios = async n => {
  if (await abrirAnuncios() === 'sem') return R.out('periodos.' + R.rotulo(n) + '.anuncios', { sem_anuncio_ativo: true, tela: location.pathname, prova: OFERTA });
  await ate(() => corpo().includes('Última atualização'), 'painel de anuncios');
  const hoje = dia(0), ini = dia(n);
  await secao('Resumo', n); let l;
  const chave = ['"use_get_plan_report"', '"start":"' + ini + '"', '"end":"' + hoje + '"'];
  let q = (await ate(() => ler(...chave), 'relatorio do anuncio')).data, novaTentativa;
  const primeira = porDia(q, ini, n).por_dia_falha;
  if (primeira) { const r = await pedirDeNovo(n, ...chave).catch(() => null); if (r && r.dado) q = r.dado;
    novaTentativa = { feita: true, a_pagina_pediu_de_novo: !!(r && r.pediu), primeira_resposta: primeira, resultado: porDia(q, ini, n).por_dia_falha ? 'repetiu' : 'corrigiu' }; }
  // o rotulo do periodo pode trocar sem os numeros trocarem: conferir com o dado e, se diferir, reaplicar
  for (let t = 0; ; t++) { l = painel();
    if (num(depois(l, 'Total investido')) === arred(q.merchantSpent) && num(depois(l, 'Pedidos via Anúncios')) === q.conversions) break;
    if (t === 2) throw new Error('RECUSADO: o Resumo dos anuncios mostra numeros de outro periodo');
    await periodoAds(n === 7 ? 30 : 7); await periodoAds(n); await espera(5000); }
  const v = r => num(depois(l, r)), apos = p => { const x = l.find(s => s.startsWith(p)); return x ? num(x.slice(p.length)) : null; };
  const resumo = { atualizado: l[0], retorno_por_real: v('Retorno por real investido'), roas_na_tela: depois(l, 'ROAS'), roas: arred(q.rates?.roas),
    vendas: v('Vendas via Anúncios'), ticket_medio: apos('Ticket médio:') ?? v('Ticket médio:'), pedidos: v('Pedidos via Anúncios'), novos_clientes: v('Novos clientes'),
    custo_aquisicao: apos('Custo de aquisição:') ?? v('Custo de aquisição:'), visitas: v('Visitas via Anúncios'), visibilidade_media: depois(l, 'Visibilidade média'),
    posicoes_acima_texto: l.find(s => s.includes('acima da orgânica')), investido: v('Total investido'), custo_por_visita: v('Custo médio por visita'),
    texto: l.slice(0, 60),
    impressoes: q.impressions, cliques: q.clicks, subsidio: q.subsidy, investido_pela_loja: q.merchantSpent, posicao: q.ranking,
    origem_das_visitas: q.visits, por_dia_colunas: ['dia', 'gasto', 'cliques', 'impressoes', 'vendas', 'pedidos'],
    ...porDia(q, ini, n), nova_tentativa: novaTentativa, nao_usar_na_analise: ['origem_das_visitas'] };
  await secao('Funil de vendas', n);
  const funil = await conferindo(n, () => { const l = painel(); return { impressoes: num(depois(l, 'Impressões', 2)), cliques_pct: pctTela(depois(l, 'Taxa de cliques', 2)), visitas: num(depois(l, 'Visitas', 2)), pedidos: num(depois(l, 'Pedidos', 2)),
    conversao_pct: pctTela(depois(l, 'Taxa de conversão')), pedidos_por_area: grupo(l, 'Áreas do App'), pedidos_por_dia: grupo(l, 'Turnos do dia') }; },
    f => f.impressoes === q.impressions && f.visitas === q.clicks && f.pedidos === q.conversions);
  await secao('Turnos do dia').catch(() => {}); l = painel(); funil.pedidos_por_turno_texto = l.slice(l.indexOf('Dias da semana e turnos'));
  await secao('Clientes', n);
  const doRelatorio = () => ler('get-reports-plan-customers-summary', ini, hoje)?.data;
  const cli = await conferindo(n, () => { const l = painel(), su = doRelatorio();
    return { novos: num(depois(l, 'Novos clientes')), frequentes: num(depois(l, 'Clientes frequentes')), recuperados: num(depois(l, 'Clientes recuperados')), cac: num(depois(l, 'CAC')),
      por_data: su ? Object.fromEntries(Object.entries(su.summary).map(([k, a]) => [k, a.map(x => [x.ref_date, x.total_customers])])) : undefined }; },
    c => !!c.por_data && [['novos', 'new'], ['frequentes', 'active'], ['recuperados', 'churn']].every(([campo, k]) => c[campo] === (c.por_data[k] || []).reduce((t, x) => t + x[1], 0)));
  await secao('Visibilidade', n);
  const reaplicado = await reaplicar(n).then(() => true, () => false); await rola(5); l = painel();
  const barras = l.find(s => /^[\d.]+%[\d.]+%$/.test(s))?.match(/[\d.]+/g).map(Number);
  const vis = { periodo_reaplicado: reaplicado, acima_da_concorrencia: depois(l, 'Posicionamento geral'), posicao_media: depois(l, 'Posição média da loja'), nota_da_posicao: depois(l, 'Posição média da loja', 2),
    visitas_sem_e_com_anuncio_pct: barras, texto_impressoes_por_area: l.slice(l.indexOf('Impressões da loja por área do App')) };
  await secao('Consumo de orçamento'); l = painel();
  const cons = { periodo_na_tela: l[1], texto: l.slice(0, 30), saldo_de_hoje: num(depois(l, 'Saldo disponível de hoje')), consumo_da_semana: num(depois(l, 'Consumo da semana atual')) };
  await secao('Resumo');
  return R.out('periodos.' + R.rotulo(n) + '.anuncios', { inicio: ini, fim: hoje, resumo, funil, clientes: cli, visibilidade: vis, consumo_de_orcamento_hoje: cons });
};

// historico de planos: existe com ou sem anuncio ativo
const historicoDeAnuncios = async () => {
  await R.ir('/ads/plans/history');
  const q = await ate(() => achar('get-plans-aggregator', '"ACTIVE"').filter(q => q.queryKey[5]).pop(), 'historico de anuncios');
  const d = q.state.data.data;
  return { inicio: q.queryKey[5], fim: q.queryKey[6], total: d.paging.totalItems, lidos: d.data.length,
    planos: d.data.map(p => ({ tipo: p.type, status: p.status, criado_em: String(p.created_at).slice(0, 10), visitas: p.total_clicks, vendas: p.revenue, investido: p.spent, roas: p.rates?.roas, retorno: p.rates?.roi, conversao_pct: p.rates?.conversions })) };
};
R.anunciosFixos = async () => {
  if (await abrirAnuncios() === 'sem') return R.out('janela_fixa.anuncios', { sem_anuncio_ativo: true, prova: OFERTA, historico: await historicoDeAnuncios() });
  await ate(() => corpo().includes('Visão geral'), 'abas do anuncio');
  await clicar('Visão geral', 4000); let l = linhas('Sobre o anúncio');
  const o = { visao_geral: Object.fromEntries(['Tipo de anúncio', 'Visitas', 'Estratégia de custo', 'Orçamento diário médio', 'Turnos'].map(r => [r, depois(l, r)])) };
  await clicar('Atividades', 4000);
  // a lista carrega aos poucos: rolar ate parar de crescer
  for (let i = 0, antes = 0; i < 12; i++) { await rola(8); await espera(1200); const agora = corpo().length; if (agora === antes) break; antes = agora; }
  l = linhas('Filtrar por data:');
  const at = []; for (let i = 0; i < l.length - 1; i++) if (/^\d\d\/\d\d\/\d{4} às/.test(l[i + 1]) && !/@/.test(l[i])) at.push([l[i + 1], l[i]]);
  if (l[1] !== 'Tudo') throw new Error('RECUSADO: filtro de data das Atividades em "' + l[1] + '"; escolha "Tudo"');
  o.atividades = { filtro_de_data_na_tela: l[1], linhas: at };
  await clicar('Desempenho', 2000).catch(() => {});
  o.historico = await historicoDeAnuncios();
  return R.out('janela_fixa.anuncios', o);
};

R.acoesPreventivas = async () => {
  R.mexeuAcoes = true;
  await R.ir('/preventive-actions');
  const r = await ate(() => ler('fetch-merchant-reports'), 'acoes preventivas');
  const o = { total_alertas: r.total,
    alertas: r.interventions.map(x => ({ titulo: x.title, detalhe: x.subtitle, motivo: x.reason, gravidade: x.variant, criado_em: x.startedAt, acao: x.optionTitle })) };
  await R.ir('/preventive-actions?status=&dateRange=90');
  // o campo do filtro pode continuar escrito "7 ultimos dias" com a tabela ja em 90: vale a data da consulta e a contagem na tela
  const de90 = () => achar('fetch-merchant-interventions').filter(q => { const d = String(q.queryKey[2]?.startedAt).slice(0, 10); return d <= dia(88) && d >= dia(92); }).pop();
  let q = await ate(de90, 'intervencoes de 90 dias', 12).catch(() => null);
  if (!q) { await R.filtroIntervencoes(); q = await ate(de90, 'intervencoes de 90 dias'); }
  const total = q.state.data.pagination.totalItems;
  const l = await ate(() => { const t = linhas('Intervenções'); const c = t.find(s => /^\d+ interven\S+ encontradas?/i.test(s)); return (total === 0 ? true : c && parseInt(c, 10) === total) && t; }, 'contagem de intervencoes na tela igual a da consulta');
  o.intervencoes_90d = { desde: q.queryKey[2]?.startedAt, total,
    texto_da_tela: l.slice(0, l.indexOf('Como funciona')).filter(s => !/@/.test(s) && !/últimos dias$/.test(s)) };
  return R.out('janela_fixa.acoes_preventivas', o);
};

R.vendasDoDia = async () => {
  await R.ir('/performance-v2/sales');
  const d = await ate(() => ler('fetch-performance-nrt'), 'vendas do dia');
  return R.out('janela_fixa.vendas_do_dia', { janela_na_tela: linhas('Vendas do dia')[1], vendas: d.totalSales, valor: arred(d.totalAmount), ticket_medio: arred(d.averageTicket), atualizado: d.updatedAt });
};

// so os nomes dos relatorios: o conteudo so sai exportando arquivo, e isso a coleta nao faz
R.relatorios = async () => {
  await R.ir('/reports-for-merchant');
  const l = await ate(() => { const t = linhas(); return t.includes('Exportações') && t; }, 'relatorios');
  return R.out('janela_fixa.relatorios', { cartoes_na_tela: l.slice(l.indexOf('Perfil') + 1).filter(s => !/@/.test(s)).slice(0, 60) });
};

// Campanha Inteligente, detalhe de cada item: abre pela seta da linha, le e fecha. NUNCA toca nas
// opcoes "Sempre participar" / "Nunca participar" nem em "Confirmar". Chamar com RFB.fazer('detalhesDosItens').
R.detalhesDosItens = async () => {
  await R.abrirCampanha();
  const rotulados = () => el('button,[role=button]').filter(b => visivel(b) && b.getAttribute?.('aria-label') === 'Abrir item');
  const linhasDeItem = rotulados; // botao sem rotulo perto de "Sempre/Nunca participar" nao e tocado
  if (R.semCampanha?.()) throw Object.assign(new Error('RECUSADO: a loja nao participa da Campanha Inteligente; nao ha detalhe de item'), { codigo: 'nao_existe' });
  const total = await ate(() => ler('promotional-catalog-items', '"all"')?.pages?.[0]?.filterCounts?.all, 'itens da campanha');
  if (!linhasDeItem().length) await clicar('Itens', 2500).catch(() => {});
  for (let i = 0; i < 20 && linhasDeItem().length < total; i++) { await rola(6); await espera(1000); }
  const botoes = linhasDeItem(); if (botoes.length !== total) throw new Error('RECUSADO: achei ' + botoes.length + ' setas de ' + total + ' itens');
  const saida = [];
  for (let i = 0; i < total; i++) {
    const b = linhasDeItem()[i]; b.scrollIntoView({ block: 'center' }); R.h.toque(b, 'seta');
    const t = await ate(() => { const c = corpo(), j = c.lastIndexOf('Detalhe do item'); if (j < 0) return null; const l = c.slice(j).split('\n').map(s => s.trim()).filter(Boolean); const h = l.indexOf('Histórico'), f = l.indexOf('Fechar', h); return h > 0 && f > h + 1 && l.slice(0, f + 1); }, 'detalhe do item ' + (i + 1), 12);
    const marcada = [...document.querySelectorAll('input[type=radio]:checked')].map(r => { let p = r; while (p && !/participar/i.test(p.innerText || '')) p = p.parentElement; return (p?.innerText || '').split('\n')[0]; }).filter(s => /^(Sempre|Nunca) participar/.test(s));
    const h = t.slice(t.indexOf('Histórico') + 1, t.indexOf('Fechar'));
    saida.push([i + 1, t[1], t[2], marcada[0] || null, h.filter(s => !/@/.test(s))]);
    await clicar('Fechar', 900);
  }
  return R.out('janela_fixa.campanha_inteligente.detalhes_dos_itens', { total, lidos: saida.length, colunas: ['ordem', 'nome', 'situacao', 'opcao_marcada', 'historico'], linhas: saida });
};
return 'parte carregada';
})();

// === PARTE 7: filtros pelo programa, identidade da loja, conferencia com a tela e aviso de termino
(() => {
const R = window.RFB, { espera, el, visivel, corpo, consultas, achar, ler, ate, rola, clicar, desempenho, toque, recusa } = R.h;
// ---- achar e tocar elementos pelo texto, nunca por posicao na tela
const norm = s => String(s ?? '').replace(/\s+/g, ' ').trim();
const porTexto = (alvo, raiz = document.body) => {
  const bate = s => typeof alvo === 'function' ? alvo(s) : alvo instanceof RegExp ? alvo.test(s) : s === alvo;
  const l = [...raiz.querySelectorAll('*')].filter(e => !['SCRIPT', 'STYLE', 'OPTION'].includes(e.tagName) && !e.closest('#rfb-saida') && e.textContent.length < 90 && bate(norm(e.textContent)) && visivel(e) && (!e.checkVisibility || e.checkVisibility({ checkVisibilityCSS: true })));
  return l.filter(e => !l.some(o => o !== e && e.contains(o)));
};
R.porTexto = porTexto; // a parte 8 usa
const tocar = async (e, ms = 700, tipo) => { toque(e, tipo); await espera(ms); };
const br = d => d.slice(8, 10) + '/' + d.slice(5, 7) + '/' + d.slice(0, 4);

// ---- filtro do Desempenho (painel "Todos os filtros")
const rodape = () => { const t = corpo(), i = t.lastIndexOf('Filtros aplicados'); return i < 0 ? '' : t.slice(i); };
const painel = () => { let p = porTexto('Todos os filtros')[0]; while (p && p !== document.body && !porTexto('Aplicar', p).length) p = p.parentElement; return p; };
const abrirPainel = async () => {
  if (porTexto('Todos os filtros').length) return;
  const botao = () => porTexto('Alterar filtros').pop();
  // o rodape pode demorar; se a aba aberta nao tem o botao, vai para Vendas, que tem
  let b = await ate(botao, 'o botao', 6).catch(() => null);
  if (!b) { await R.ir('/performance-v2/sales?period=LAST_7_DAYS'); b = await ate(botao, 'o botao', 10).catch(() => null); }
  if (!b) throw new Error('RECUSADO: nao achei o botao "Alterar filtros"');
  await tocar(b, 1500); await ate(painel, 'painel "Todos os filtros"', 8);
};
const marcar = async (rotulo, deuCerto) => {
  if (deuCerto()) return;
  const e = porTexto(rotulo, painel()).pop(); if (!e) throw new Error('RECUSADO: nao achei "' + rotulo + '" no filtro');
  const dono = e.closest('label'); let radio = dono && (dono.control || dono.querySelector('input'));
  for (let p = e, n = 0; !radio && p && n < 4; p = p.parentElement, n++) { const r = p.querySelectorAll('input[type=radio],[role=radio]'); if (r.length === 1) radio = r[0]; }
  for (const alvo of [e, radio, radio && radio.parentElement].filter(Boolean)) for (const jeito of ['clique', 'mouse']) {
    if (recusa(alvo, 'radio')) continue; toque(alvo, 'radio', alvo, jeito); await espera(900); if (deuCerto()) return; }
  throw new Error('RECUSADO: nao consegui marcar "' + rotulo + '" no filtro');
};
const camposDeData = () => {
  const l = [...(painel() || document.body).querySelectorAll('input')].filter(i => visivel(i) && !['radio', 'checkbox', 'hidden'].includes(i.type));
  const dica = i => norm([i.placeholder, i.name, i.id, i.getAttribute('aria-label'), ...[...(i.labels || [])].map(x => x.textContent)].join(' ')).toLowerCase();
  const a = l.find(i => /inicial|in[ií]cio|start/.test(dica(i))), b = l.find(i => i !== a && /final|\bfim\b|\bend\b|end_?date/.test(dica(i)));
  if (a && b) return [a, b];
  const d = l.filter(i => i.type === 'date' || /dd|data|\d\d\/\d\d/.test(dica(i) + ' ' + i.value));
  return d.length === 2 ? d : l.length === 2 ? l : null;
};
// escreve a data como uma pessoa: esvazia o campo (selecionar tudo nao substitui) e digita; confere o que ficou
const escrever = async (k, iso) => {
  const campo = () => camposDeData()[k], valor = campo().type === 'date' ? iso : br(iso);
  const nativo = v => { Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(campo(), v); campo().dispatchEvent(new Event('input', { bubbles: true })); };
  campo().focus();
  for (let n = 0; campo().value && n < 14; n++) { try { campo().setSelectionRange(campo().value.length, campo().value.length); } catch (e) {} if (!document.execCommand('delete')) break; }
  if (campo().value) nativo('');
  for (const c of valor) if (!document.execCommand('insertText', false, c)) break;
  await espera(300);
  if (campo().value !== valor) nativo(valor);
  campo().dispatchEvent(new Event('change', { bubbles: true })); await espera(400);
  if (campo().value !== valor) throw new Error('RECUSADO: o campo de data ficou "' + campo().value + '", pedido "' + valor + '"');
};
const MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];
const QUALQUER_MES = new RegExp('^(' + MESES.join('|') + ')(\\s*(de |/)?\\s*\\d{4})?$', 'i');
const escolherMes = async iso => {
  const [ano, m] = iso.split('-').map(Number), nome = MESES[m - 1];
  const alvo = new RegExp('^' + nome + '(\\s*(de |/)?\\s*' + ano + ')?$', 'i');
  const sel = painel().querySelector('select');
  if (sel) { const op = [...sel.options].filter(o => QUALQUER_MES.test(norm(o.textContent))), o = op.find(o => alvo.test(norm(o.textContent)));
    if (o) { Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set.call(sel, o.value); sel.dispatchEvent(new Event('change', { bubbles: true })); await espera(700); return; }
    if (op.length >= 2) throw naoOferecido(nome, ano, op.map(o => norm(o.textContent))); }
  const antes = new Set(porTexto(QUALQUER_MES)); // o que ja aparecia (campo fechado, rodape) nao conta como lista
  const naLista = () => [...new Set(porTexto(QUALQUER_MES, painel()).concat(porTexto(QUALQUER_MES).filter(e => !antes.has(e))))];
  const nomes = () => [...new Set(naLista().map(e => norm(e.textContent)))];
  if (nomes().length < 2) {
    const abridores = [...painel().querySelectorAll('[role=combobox],[aria-haspopup],input:not([type=radio]):not([type=checkbox])')].filter(visivel)
      .concat(porTexto(QUALQUER_MES, painel()), porTexto(/^(Selecione|Escolha)/, painel()));
    for (const a of abridores) { for (const jeito of ['clique', 'mouse']) { if (recusa(a, 'campo')) break; toque(a, 'campo', a, jeito); await espera(900); if (nomes().length >= 2) break; } if (nomes().length >= 2) break; }
  }
  const e = naLista().filter(e => alvo.test(norm(e.textContent))).pop();
  if (e) return tocar(e);
  if (nomes().length >= 2) throw naoOferecido(nome, ano, nomes());
  throw new Error('RECUSADO: nao achei a lista de meses em "Mês fechado"');
};
// so vale "nao oferecido" quando a lista de meses apareceu e o mes pedido nao esta nela
const naoOferecido = (nome, ano, vistos) => Object.assign(new Error('RECUSADO: o portal nao ofereceu ' + nome + ' de ' + ano + ' em "Mes fechado". Meses na tela: ' + vistos.join(', ')), { codigo: 'nao_oferecido' });
const aplicar = async () => {
  const e = porTexto('Aplicar', painel()).pop(); if (!e) throw new Error('RECUSADO: nao achei "Aplicar" no filtro');
  const b = e.closest('button') || e;
  if (b.disabled || b.getAttribute('aria-disabled') === 'true') throw new Error('RECUSADO: o botao "Aplicar" esta desativado: ' + norm(porTexto(/não deve|não é possível|obrigat/i, painel())[0]?.textContent || 'sem aviso na tela'));
  toque(e); await espera(4000);
};
// periodo p: 7, 30, 'ontem', 'mes:AAAA-MM' ou numero de dias (personalizado). As datas saem de RFB.janela.
R.trocarFiltro = async p => {
  const [i, f] = R.janela(p);
  if (!/\/performance-v2\//.test(location.pathname) || /logistic|competition/.test(location.pathname)) await R.ir('/performance-v2/sales?period=LAST_7_DAYS');
  const canalErrado = rodape().includes('Cardápio Digital');
  await abrirPainel();
  if (canalErrado) { const c = porTexto('App e Site iFood', painel()).pop(); if (c) await tocar(c); }
  if (p === 7 || p === 30 || p === 'ontem') {
    await marcar('Período corrente', () => porTexto('Últ. 7 dias', painel()).length > 0);
    const rotulo = p === 'ontem' ? br(i) : 'Últ. ' + p + ' dias', o = porTexto(rotulo, painel()).pop();
    if (!o) throw new Error('RECUSADO: nao achei o botao "' + rotulo + '" no filtro');
    await tocar(o);
  } else if (String(p).startsWith('mes')) {
    await marcar('Mês fechado', () => !porTexto('Últ. 7 dias', painel()).length);
    await escolherMes(i);
  } else {
    await marcar('Personalizado', () => !!camposDeData());
    await escrever(0, i); await escrever(1, f);
    await tocar(porTexto('Todos os filtros')[0], 600); // fecha o calendario
  }
  await aplicar();
};
// devolve o Desempenho ao padrao. Recarregar a pagina nao basta: o endereco guarda o periodo
const desempenhoEm7 = async () => {
  const certo = () => { const t = rodape() || corpo(); return t.includes('Últ. 7 dias') && !t.includes('Cardápio Digital'); };
  await R.ir('/performance-v2/sales?period=LAST_7_DAYS');
  if (!certo()) await R.trocarFiltro(7);
  await ate(certo, 'filtro de volta em "Últ. 7 dias" no canal App e Site iFood', 10);
};
// devolve TODOS os filtros que a coleta mexe e diz, um por um, o que foi conferido. Chamado no fim e depois de refazer
R.filtroNormal = async (completo = true) => {
  if (!completo) { await desempenhoEm7(); return 'filtro do Desempenho devolvido'; }
  const provar = async (fazer, estado) => { try { await fazer(); return { conferido: true, mexido: true, estado }; } catch (e) { return { conferido: false, mexido: true, estado: String(e.message || e) }; } };
  const desempenho = await provar(desempenhoEm7, 'Últ. 7 dias, App e Site iFood');
  const logistica = await provar(R.logisticaPadrao, 'Últ. 7 dias, com o dado de 7 dias na tela');
  const anuncios = await R.filtroAnuncios().catch(e => ({ conferido: false, mexido: true, estado: String(e.message || e) }));
  const acoes = R.mexeuAcoes ? await provar(R.acoesPadrao, '7 dias, com a consulta de 7 dias na tela') : { conferido: false, mexido: false, estado: 'o leitor nao abriu as acoes preventivas nesta pagina' };
  return R.out('filtro_devolvido', { desempenho, logistica, anuncios, acoes_preventivas: acoes, quando: Date.now() });
};

// ---- filtros proprios das telas Logistica e Acoes preventivas (campo + lupa)
const RE_PERIODO = /^(Ontem|Últ\. \d+ dias|Últimos \d+ dias|\d+ últimos dias|Último dia|Personalizado|\d\d\/\d\d(\/\d{4})? ?(-|–|—|a|à|até) ?\d\d\/\d\d(\/\d{4})?)$/i;
const SERVICOS = /^(Entrega Parceira|Sob Demanda On|Sob Demanda Off|Entrega Flex)$/;
const valorDe = c => norm(c.tagName === 'SELECT' ? c.selectedOptions[0]?.textContent : c.tagName === 'INPUT' ? c.value : c.textContent);
const campoPorValor = re => [...document.querySelectorAll('input,select')].find(c => visivel(c) && re.test(valorDe(c))) || porTexto(re)[0] || null;
const escolher = async (campo, alvo) => {
  if (campo.tagName === 'SELECT') { const o = [...campo.options].find(o => norm(o.textContent) === alvo); if (!o) throw new Error('RECUSADO: nao achei a opcao "' + alvo + '" no filtro');
    Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set.call(campo, o.value); campo.dispatchEvent(new Event('change', { bubbles: true })); await espera(900); return; }
  if (valorDe(campo) === alvo) return;
  const antes = new Set(porTexto(alvo));
  for (const jeito of ['clique', 'mouse']) { toque(campo, 'campo', campo, jeito); await espera(900);
    const novas = porTexto(alvo).filter(e => !antes.has(e));
    const o = (novas.length ? novas : [...antes]).filter(e => e !== campo && !campo.contains(e)).pop();
    if (o) return tocar(o, 900); }
  throw new Error('RECUSADO: nao achei a opcao "' + alvo + '" no filtro');
};
// a lupa: SO botao marcado como busca, dentro da barra de filtros, e aprovado pela porta de clique. Sem marca, nao clica.
const lupa = campo => {
  for (let p = campo.parentElement, n = 0; p && n < 8; p = p.parentElement, n++) {
    const certo = [...p.querySelectorAll('button,[role=button],input[type=submit]')].find(b => visivel(b) && !b.contains(campo) && !recusa(b, 'lupa'));
    if (certo) return certo;
    if (/per[ií]odo|dias/i.test(p.textContent) && /servi[çc]o|raio|status/i.test(p.textContent)) break; // ja e a barra inteira: nao subir mais
  }
  return null;
};
const buscarNaTela = async () => { const campo = campoPorValor(RE_PERIODO), b = campo && lupa(campo);
  if (!b) throw new Error('RECUSADO: nao identifiquei a lupa do filtro'); toque(b, 'lupa'); await espera(4000); };
R.abrirLogistica = async () => {
  const naAba = () => /Serviço logístico|Resumo logístico/i.test(corpo());
  if (!/\/performance-v2\/logistic/.test(location.pathname) || !naAba()) await R.ir('/performance-v2/logistic');
  if (!naAba()) { const aba = porTexto('Logística').pop(); if (aba) await tocar(aba, 3500); }
  await ate(naAba, 'aba Logistica', 10);
};
// o servico que a tela mostrava antes da coleta sobrevive a recarga (guardado na aba, por coleta)
const chaveServico = () => 'rfb-servico-' + R.id;
const guardado = () => { try { return sessionStorage.getItem(chaveServico()); } catch (e) { return null; } };
const anotarServico = v => { R.servicoAntes = R.servicoAntes || guardado() || v; try { sessionStorage.setItem(chaveServico(), R.servicoAntes); } catch (e) {} };
R.filtroLogistica = async (n, anotar = true) => {
  await R.abrirLogistica();
  const servico = campoPorValor(SERVICOS); if (servico && valorDe(servico) !== 'Entrega Parceira') { if (anotar) anotarServico(valorDe(servico)); await escolher(servico, 'Entrega Parceira'); }
  const campo = campoPorValor(RE_PERIODO); if (!campo) throw new Error('RECUSADO: nao achei o campo "Periodo" da Logistica');
  await escolher(campo, 'Últ. ' + n + ' dias');
  await buscarNaTela();
};
// a prova e a consulta que a tela esta usando, nao o que o campo escreve
const emUso = q => (q.getObserversCount ? q.getObserversCount() : (q.observers || []).length) > 0;
// os outros tres servicos: troca o filtro, le a consulta que a tela passou a usar (todos os numeros dela, para
// nao perder campo novo, como a etapa de solicitacao do Sob Demanda) e volta para "Entrega Parceira"
R.outrosServicos = async (n, jaLido, doIntervalo) => {
  const lidos = [], nao_lidos = [], vistos = new Set([jaLido]); let trocou = false;
  if (!campoPorValor(SERVICOS)) return { lidos, nao_lidos: ['a tela nao mostrou o filtro "Servico logistico"'] };
  for (const nome of ['Sob Demanda On', 'Sob Demanda Off', 'Entrega Flex']) {
    if (R.verificacao()) { R.parado = true; break; }
    try {
      const campo = campoPorValor(SERVICOS); anotarServico(valorDe(campo));
      await escolher(campo, nome); trocou = true;
      if (valorDe(campoPorValor(SERVICOS)) !== nome) throw new Error('o filtro nao aceitou a opcao');
      await buscarNaTela();
      const q = await ate(() => doIntervalo().filter(emUso).filter(q => !vistos.has(q.queryKey[1]?.logisticModel)).pop(), 'consulta do servico', 8);
      vistos.add(q.queryKey[1].logisticModel);
      lidos.push({ nome_na_tela: nome, servico: q.queryKey[1].logisticModel, dados: R.soNumeros(q.state.data) });
    } catch (e) { nao_lidos.push(nome + ': ' + String(e.message || e).slice(0, 120)); }
  }
  if (trocou) await (async () => { await escolher(campoPorValor(SERVICOS), 'Entrega Parceira'); await buscarNaTela(); })().catch(() => nao_lidos.push('nao voltou para "Entrega Parceira"'));
  return { lidos, nao_lidos };
};
R.logisticaPadrao = async () => {
  await R.abrirLogistica();
  const [i, f] = R.janela(7);
  const certo = () => { const campo = campoPorValor(RE_PERIODO), tela = achar('summary-and-chart-data').filter(emUso);
    return !!campo && valorDe(campo) === 'Últ. 7 dias' && tela.length > 0 && tela.every(q => { const k = JSON.stringify(q.queryKey); return k.includes('"startDate":"' + i + '"') && k.includes('"endDate":"' + f + '"'); }); };
  // o servico volta ao que estava antes de o leitor mexer; sem registro, "Entrega Parceira", o padrao da tela
  R.servicoAntes = R.servicoAntes || guardado() || undefined;
  const alvo = R.servicoAntes || 'Entrega Parceira', noServico = () => { const c = campoPorValor(SERVICOS); return c ? valorDe(c) === alvo : !R.servicoAntes; };
  if (certo() && noServico()) return;
  if (!certo()) await R.filtroLogistica(7, false);
  const servico = campoPorValor(SERVICOS);
  if (servico && valorDe(servico) !== alvo) { await escolher(servico, alvo); await buscarNaTela(); }
  await ate(() => certo() && noServico(), 'Logistica em "Últ. 7 dias" no servico "' + alvo + '"', 10);
};
R.acoesPadrao = async () => {
  await R.ir('/home'); await R.ir('/preventive-actions');
  await ate(() => { const tela = achar('fetch-merchant-interventions').filter(emUso);
    return tela.length > 0 && tela.every(q => { const d = String(q.queryKey[2]?.startedAt).slice(0, 10); return d <= R.h.dia(5) && d >= R.h.dia(9); }); }, 'acoes preventivas em 7 dias com a consulta na tela', 10);
};
R.filtroIntervencoes = async () => {
  const campo = campoPorValor(RE_PERIODO); if (!campo) throw new Error('RECUSADO: nao achei o filtro de periodo das intervencoes');
  await escolher(campo, '90 últimos dias');
  await buscarNaTela();
};

// ---- codigo e cidade da loja: so aparecem na janela "Escolher loja" (nome no topo, depois "Trocar loja")
const NO_TOPO = 130;
const doTopo = nome => porTexto(t => R.chato(t) === R.chato(nome)).filter(e => e.getBoundingClientRect && e.getBoundingClientRect().top < NO_TOPO);
// cartao: nome; endereco terminado em "CIDADE, UF, BR"; selo; "ID 1234567". Do endereco sai SO a cidade
R.lerCartoes = linhas => { const saida = [];
  linhas.forEach((s, i) => { const id = s.match(/^ID\s+(\d{5,10})$/); if (!id) return;
    for (let k = i - 1; k > 0 && k >= i - 4; k--) { const partes = linhas[k].split(',').map(x => x.trim());
      if (partes.length >= 3 && partes.at(-1) === 'BR' && /^[A-Z]{2}$/.test(partes.at(-2))) { saida.push({ nome: linhas[k - 1], cidade: partes.at(-3), id: id[1] }); break; } } });
  return saida; };
const linhasDaTela = () => corpo().split('\n').map(s => s.trim()).filter(Boolean);
const temCartao = () => porTexto(/^ID\s+\d{5,10}$/);
// a janela de lojas mostra 5 por pagina: botao de pagina so vale dentro dela
const botaoDePagina = qual => el('button,[role=button],a,li').filter(b => { if (!visivel(b) || b.disabled || b.getAttribute?.('aria-disabled') === 'true' || recusa(b, 'pagina-loja')) return false;
  const t = norm(b.innerText ?? b.textContent), r = b.getAttribute?.('aria-label') || '';
  if (typeof qual === 'number') return t === String(qual);
  return qual === 'anterior' ? /^(Anterior|‹|<)$/i.test(t) || /anterior|prev/i.test(r) : /^(Próxim[oa]( página)?|›|>)$/i.test(t) || /pr[óo]xim|next/i.test(r); })[0];
const mudarPagina = async qual => { if (R.parado || R.verificacao()) { R.parado = true; return false; } const antes = temCartao().map(e => e.textContent).join(); const b = botaoDePagina(qual); if (!b) return false;
  toque(b, 'pagina-loja'); for (let i = 0; i < 12; i++) { await espera(500); const agora = temCartao().map(e => e.textContent).join(); if (agora && agora !== antes) return true; } return false; };
// a janela pode reabrir no meio e ter so "Anterior" e "Proximo": volta ate a primeira pagina
const voltarAoInicio = async () => { if (await mudarPagina(1)) return; for (let i = 0; i < 20 && await mudarPagina('anterior'); i++); };
// anda para tras e depois para a frente ate a condicao valer
const andarAte = async achou => { if (achou()) return true;
  for (const lado of ['anterior', 'proxima']) for (let i = 0; i < 20 && await mudarPagina(lado); i++) if (achou()) return true; return false; };
// le os cartoes de todas as paginas; cada cartao sai com o numero da pagina
const todosOsCartoes = async () => { await voltarAoInicio(); const vistos = new Map();
  for (let p = 1; p <= 20; p++) { R.lerCartoes(linhasDaTela()).forEach(c => vistos.has(c.id) || vistos.set(c.id, { ...c, pagina: p }));
    if (!(await mudarPagina(p + 1)) && !(await mudarPagina('proxima'))) break; }
  return [...vistos.values()]; };
// o X da janela de lojas: o primeiro X do trecho da tela que contem os cartoes. Diz se a janela fechou de verdade
const janelaDeLojasAberta = () => !!(temCartao().length || R.lerCartoes(linhasDaTela()).length);
const fecharJanelaDeLojas = async () => { if (!janelaDeLojasAberta()) return true; if (R.parado) return false; const c = temCartao()[0]; if (!c) return false;
  for (let p = c.parentElement, n = 0; p && p !== document.body && n < 10; p = p.parentElement, n++) { const x = R.xDaJanela(p); if (x) { toque(x, 'xis-janela', p); await espera(1500); break; } }
  return !janelaDeLojasAberta(); };
R.identidade = async nome => {
  let abri = false;
  if (!R.lerCartoes(linhasDaTela()).length) {
    const topo = nome && doTopo(nome)[0];
    if (!topo) throw new Error('RECUSADO: nao achei o nome da loja no topo para abrir a janela "Escolher loja"');
    toque(topo, 'loja', nome); await espera(1500);
    await clicar('Trocar loja', 2000); abri = true;
    await ate(() => R.lerCartoes(linhasDaTela()).length, 'cartoes da janela "Escolher loja"', 10).catch(() => {});
  }
  const cartoes = await todosOsCartoes();
  const fechou = abri ? await fecharJanelaDeLojas() : true;
  const certos = cartoes.filter(c => !nome || R.chato(c.nome) === R.chato(nome));
  const um = certos.length === 1 ? certos[0] : null;
  return R.out('identidade_da_loja', { id_no_portal: um ? um.id : null, cidade: um ? um.cidade : null, janela_fechada: fechou,
    cartoes_com_esse_nome: nome ? certos.length : null, cidades_com_esse_nome: nome && certos.length > 1 ? certos.map(c => c.cidade) : [],
    como: um ? 'cartao da janela "Escolher loja"' : cartoes.length ? certos.length + ' cartoes com esse nome' : 'a janela nao mostrou cartoes' });
};
// anota a loja da coleta; cada passo confere o nome no topo antes e depois
R.fixarLoja = nome => { if (!doTopo(nome).length) return 'NAO CONFERIVEL: nao achei "' + nome + '" no topo. Conferir o topo com os olhos antes de cada passo.';
  R.lojaFixa = nome; return 'PRONTO loja conferida no topo: ' + nome; };
R.lojaTrocou = async () => !!R.lojaFixa && !(await ate(() => doTopo(R.lojaFixa).length, 'topo', 5).then(() => true, () => false));
// pagina de verificacao contra robo: parar tudo
R.verificacao = () => /n[ãa]o sou um rob[ôo]|voc[êe] [ée] (um )?humano|verifica[çc][ãa]o de seguran[çc]a|\bcaptcha\b/i.test(corpo())
  || el('iframe').some(f => /captcha|challenge/i.test((f.getAttribute?.('src') || '') + ' ' + (f.title || '')) && (f.getBoundingClientRect?.().height || 0) > 60);

// ---- dois numeros contra o texto da tela (a comparacao e feita pelo juntar.py)
R.conferirTela = async () => {
  const reais = () => [...new Set((corpo().match(/R\$\s?[\d.]+,\d{2}/g) || []).map(s => s.replace(/\s/g, '')))];
  await desempenho('sales', 30);
  const vendas = await ate(() => { const r = reais(); return r.length && r; }, 'valores na tela de vendas');
  await desempenho('marketing', 30);
  const marketing = await ate(() => { const r = reais(); return corpo().includes('Dados do período') && r.length && r; }, 'valores na tela de marketing');
  return R.out('conferencia_tela', { periodo: '30d', vendas_reais_na_tela: vendas.slice(0, 60), marketing_reais_na_tela: marketing.slice(0, 60) });
};

// ---- escolha da loja: com UMA loja cadastrada na tela o leitor escolhe; com mais de uma, ou nenhuma, o dono escolhe.
// lojas = [{nome, cidade: [..]}], montado pelo comando "lojas" do juntar.py
// opcoes.topo = o nome que o topo mostra, quando a tela nao pede a escolha mas a loja certa e outra: o leitor abre
// a janela "Escolher loja" pelo nome do topo e "Trocar loja". A regra continua: so escolhe com um unico cartao
const abrirTrocaDeLoja = async (lojas, topo) => {
  if (!lojas.length || lojas.some(l => R.chato(l.nome) === R.chato(topo))) return null;
  if (R.nomeProibido(topo)) return 'DONO: o texto do topo parece botao que muda a conta. Pedir ao dono que escolha a loja na tela, esperar e seguir.';
  try {
    const e = await ate(() => doTopo(topo)[0], 'o nome no topo', 8);
    toque(e, 'loja', topo); await espera(1500);
    await clicar('Trocar loja', 2000);
    await ate(R.telaDeEscolha, 'janela "Escolher loja"', 10);
    await ate(() => temCartao().length, 'cartoes da janela', 8).catch(() => {});
    return null;
  } catch (e) { if (R.parado || R.verificacao()) throw e;
    return 'DONO: nao consegui abrir a janela "Escolher loja" pelo topo. Pedir ao dono que escolha a loja na tela, esperar e seguir.'; }
};
R.escolherLoja = async (lojas = [], opcoes = {}) => { try { const r = await escolher_(lojas, opcoes); return R.parado ? VERIFICACAO : r; }
  catch (e) { if (R.parado || R.verificacao()) { R.parado = true; return VERIFICACAO; } throw e; } };
const escolher_ = async (lojas, opcoes) => {
  const dono = porque => 'DONO: ' + porque + '. Pedir ao dono que escolha a loja na tela, esperar e seguir.';
  if (lojas.some(l => l.dita && R.nomeProibido(l.nome))) return dono('o nome dito, sem ficha, parece texto de botao que muda a conta');
  if (R.semLogin()) return 'LOGIN: pedir ao dono que entre e chamar de novo.';
  if (R.parado || R.verificacao()) { R.parado = true; return VERIFICACAO; }
  if (opcoes.topo && !R.telaDeEscolha()) { const nao = await abrirTrocaDeLoja(lojas, opcoes.topo); if (nao) return nao; }
  await ate(R.telaDeEscolha, 'tela de escolha', 8).catch(() => {});
  if (!R.telaDeEscolha()) return 'SEM ESCOLHA: a tela nao pede para escolher a loja. Seguir.';
  const daPagina = () => { const cartoes = new Map();
    for (const l of lojas) for (const e of porTexto(t => R.chato(t) === R.chato(l.nome))) {
      let c = e.closest?.('button,a,li,[role=button],[role=option],[tabindex]');
      for (let p = e.parentElement, n = 0; !c && p && n < 4; p = p.parentElement, n++) if (/ID\s?\d{5,10}/.test(p.textContent || '')) c = p;
      c = c || e;
      // o texto do cartao e o menor trecho em volta do nome que traz um (e so um) codigo
      let bloco = c; for (let p = e.parentElement, n = 0; p && n < 6; p = p.parentElement, n++) if ((String(p.textContent || '').match(/ID\s?\d{5,10}/g) || []).length === 1) { bloco = p; break; }
      cartoes.set(c, { e, nome: l.nome, id: l.id, cidades: l.cidade || [], texto: R.chato(bloco.innerText ?? bloco.textContent) }); }
    // quando a janela mostra o codigo nos cartoes, so conta o que e cartao: o nome no topo da pagina nao e loja da lista.
    // nome sem ficha, ou janela que o leitor abriu pelo topo: sem cartao com codigo, nada conta
    const todos = [...cartoes.values()], comCodigo = !!opcoes.topo || lojas.some(l => l.dita);
    return comCodigo || temCartao().length ? todos.filter(x => /id\s?\d{5,10}/.test(x.texto)) : todos; };
  const filtrar = achados => { const peloCodigo = achados.filter(x => x.id && new RegExp('id ' + x.id + '(?!\\d)').test(x.texto)); if (peloCodigo.length) return peloCodigo;
    if (achados.length > 1) { const pelaCidade = achados.filter(x => x.cidades.some(n => x.texto.includes(R.chato(n)))); if (pelaCidade.length) return pelaCidade; }
    return achados; };
  await voltarAoInicio();
  const todos = [];
  for (let p = 1; p <= 20; p++) { daPagina().forEach(x => todos.push({ ...x, pagina: p })); if (!(await mudarPagina(p + 1)) && !(await mudarPagina('proxima'))) break; }
  const finais = filtrar(todos);
  if (finais.length !== 1) return dono(finais.length ? finais.length + ' lojas cadastradas aparecem na janela' : 'nenhuma loja cadastrada aparece na janela');
  const { nome, pagina, texto } = finais[0];
  const naTela = () => daPagina().some(x => x.texto === texto);
  if (!naTela() && !(await mudarPagina(pagina) && naTela())) await andarAte(naTela);
  const alvo = daPagina().find(x => x.texto === texto);
  if (!alvo) return dono('nao consegui voltar a pagina da loja ' + nome);
  const motivo = recusa(alvo.e, 'loja', nome);
  if (motivo) return dono(motivo);
  toque(alvo.e, 'loja', nome); await espera(4000);
  return R.telaDeEscolha() ? dono('o toque no cartao nao saiu da tela de escolha') : 'PRONTO loja escolhida: ' + nome + '. O portal troca sem recarregar: RECARREGAR a pagina e carregar o leitor de novo.';
};

// ---- aviso de termino: RFB.fazer responde assim que o passo acaba, ou em 35 s com "RODANDO"
const FIXAS = { vendasDoDia: 'vendas_do_dia', inicio: 'inicio', super: 'super', avaliacoes: 'avaliacoes', baseDeClientes: 'base_de_clientes', promocoes: 'promocoes',
  campanha: 'campanha_inteligente', detalhesDosItens: 'campanha_inteligente.detalhes_dos_itens', anunciosFixos: 'anuncios', acoesPreventivas: 'acoes_preventivas', relatorios: 'relatorios',
  entrega: 'entrega', pedidoMinimo: 'pedido_minimo', paineisDePromocao: 'paineis_de_promocao', superSemanal: 'super_semanal', concorrencia: 'concorrencia' };
const POR_PERIODO = ['vendas', 'cardapio', 'operacao', 'negociacoes', 'marketing', 'clientes', 'logistica', 'anuncios'];
R.chaves = (nome, args) => {
  if (Object.hasOwn(FIXAS, nome)) return ['janela_fixa.' + FIXAS[nome]];
  if (nome === 'graficosMarketing') return args.length ? ['periodos.' + R.rotulo(args[0]) + '.marketing_graficos'] : [];
  if (POR_PERIODO.includes(nome)) return args.length ? ['periodos.' + R.rotulo(args[0]) + '.' + nome] : [];
  if (nome === 'periodoExtra') return args.length ? (args[1] || POR_PERIODO.slice(0, 6)).map(b => 'periodos.' + R.rotulo(args[0]) + '.' + b) : [];
  return { identidade: ['identidade_da_loja'], conferirTela: ['conferencia_tela'], filtroNormal: ['filtro_devolvido'] }[nome] || [];
};
R.semLogin = () => /\/(login|logout)(\/|$)/.test(location.pathname);
R.partesDaFalha = (chave, e) => R.partesDe(chave, { __falha__: { codigo: e?.codigo || 'recusado', texto: String(e?.message || e).replace(/\S+@\S+/g, '[removido]').slice(0, 300), tentativas: 2 } });
const LOGIN = 'LOGIN: o portal pede entrada. Pedir ao dono que entre (e escolha a loja, se pedir) e chamar este mesmo passo de novo.';
const VERIFICACAO = 'VERIFICACAO: o portal pediu verificacao contra robo. PARAR: nao repetir passo nenhum e avisar o dono.';
const TROCOU = () => 'LOJA: o topo nao mostra "' + R.lojaFixa + '". Nada foi gravado neste passo. Seguir "Encerrar antes do fim".';
const avisoNaTela = () => R.SEGURANCA.test(corpo()) ? ' | AVISO DE SEGURANCA NA TELA: nao clicar nele; contar ao dono no resumo' : '';
const executar = async (nome, args) => {
  if (R.semLogin()) return LOGIN;
  if (R.parado || R.verificacao()) { R.parado = true; return VERIFICACAO; }
  if (nome !== 'identidade' && await R.lojaTrocou()) return TROCOU();
  const chaves = R.chaves(nome, args);
  if (typeof R[nome] !== 'function' || !chaves.length) return 'ERRO: passo desconhecido: ' + nome + '. Usar as chamadas do plano.';
  let erro;
  const inicio = Date.now();
  for (let t = 1; t <= 2 && (t === 1 || Date.now() - inicio < 240000); t++) {
    try { const r = await R[nome](...args); if (R.semLogin()) return LOGIN;
      if (R.parado || R.verificacao()) { R.parado = true; if (R.partes) R.mostrar(R.partes[0]); return VERIFICACAO; }
      if (nome !== 'identidade' && await R.lojaTrocou()) { R.mostrar(''); return TROCOU(); }
      const aviso = avisoNaTela(); // ler a tela limpa o bloco: ler antes de mostrar
      if (R.partes) R.mostrar(R.partes[0]); return 'PRONTO ' + r + aviso; }
    catch (e) { erro = e; if (R.semLogin()) return LOGIN; if (R.parado || R.verificacao()) { R.parado = true; return VERIFICACAO; }
      if (e.codigo === 'nao_oferecido' || e.codigo === 'nao_existe') break; }
  }
  R.partes = [chaves.flatMap(c => R.partesDaFalha(c, erro)).join(' ')]; R.mostrar(R.partes[0]);
  return 'FALHOU ' + nome + ': ' + String(erro?.message || erro) + ' | A falta ficou escrita na pagina: ler o texto, gravar como nos outros passos e seguir.';
};
R.esperar = async () => {
  const t = R.tarefa; if (!t) return 'NADA RODANDO: chamar o proximo passo do plano.';
  if (!t.resposta) await Promise.race([t.fim, espera(35000)]);
  return t.resposta || 'RODANDO ' + t.rotulo + ' ha ' + Math.round((Date.now() - t.inicio) / 1000) + ' s. Chamar await RFB.esperar()';
};
R.fazer = async (nome, ...args) => {
  if (R.tarefa && !R.tarefa.resposta) return 'RODANDO ' + R.tarefa.rotulo + ' ainda nao terminou. Chamar await RFB.esperar() antes do proximo passo.';
  const t = R.tarefa = { rotulo: nome + '(' + args.map(a => JSON.stringify(a)).join(', ') + ')', inicio: Date.now(), resposta: null };
  t.fim = executar(nome, args).then(r => { t.resposta = r; }, e => { t.resposta = 'ERRO ' + (e?.message || e); });
  return R.esperar();
};

return 'parte carregada';
})();

// === PARTE 8: buscas novas (so leitura): entrega, pedido minimo, paineis de promocao, Super por semana, concorrencia, graficos
(() => {
const R = window.RFB, { espera, el, visivel, corpo, consultas, achar, ler, ate, rola, clicar, desempenho, noPeriodo, toque, recusa } = R.h;
const norm = s => String(s ?? '').replace(/\s+/g, ' ').trim();
const naoExiste = porque => Object.assign(new Error('RECUSADO: ' + porque), { codigo: 'nao_existe' });
const dinheiro = s => +String(s).replace(/[^\d,]/g, '').replace(',', '.');
const linhasDe = no => String(no?.innerText ?? '').split('\n').map(norm).filter(Boolean);
const VALOR = '(?:Até )?R\\$\\s?[\\d.]+(?:,\\d\\d)?(?: por item)?';

// ---- 7: frete e tempo prometido por distancia. Os campos sao editaveis: o leitor so le o valor, sem tocar neles
R.lerFaixas = campos => {
  const linhas = new Map();
  for (const c of campos) for (let p = c.parentElement, n = 0; p && n < 5; p = p.parentElement, n++) {
    if (/\d\s*km/i.test(p.textContent || '') && p.querySelectorAll('input').length <= 3) { linhas.set(p, [...(linhas.get(p) || []), String(c.value ?? '').trim()]); break; } }
  // "7 a 10 km" ou "7 km -> 10 km" (a seta pode ser so um desenho)
  const raioDe = t => { const a = t.match(/(\d+(?:[.,]\d+)?)\s*a\s*(\d+(?:[.,]\d+)?)\s*km/i); if (a) return a;
    const k = [...t.matchAll(/(\d+(?:[.,]\d+)?)\s*km/gi)].map(m => m[1]); return k.length ? [t, k[0], k[1]] : null; };
  const saida = [...linhas].map(([p, v]) => { const r = raioDe(p.textContent || '');
    const tempo = v.filter(x => /^\d{1,3}(\s*min)?$/i.test(x)), taxa = v.filter(x => /^(R\$\s?)?\d{1,3}[.,]\d\d$/.test(x));
    return r && tempo.length === 1 && taxa.length === 1 ? { raio_km: r[2] ? r[1] + ' a ' + r[2] : r[1], tempo_min: parseInt(tempo[0], 10), taxa: dinheiro(taxa[0].replace('.', ',')) } : null; }).filter(Boolean);
  if (saida.length) R.faixasIncompletas = linhas.size - saida.length;
  return saida;
};
// Entrega Parceira: quem define e o iFood e a tabela e so texto (raio, tempo, taxa), sem campos
R.lerFaixasTexto = texto => { const t = String(texto).split(/[\n\t]+/).map(norm).filter(Boolean), saida = [];
  const RAIO = /^(\d+(?:[.,]\d+)?(?:\s*(?:km)?\s*(?:a|→|->|–)\s*\d+(?:[.,]\d+)?)?)\s*km$/i, TEMPO = /^(\d{1,3})(?:\s*(?:a|-|–)\s*(\d{1,3}))?(?:\s*min(?:utos)?)?$/i, TAXA = /^(R\$\s?\d{1,3}[.,]\d\d|Grátis)$/i;
  t.forEach((s, i) => { const r = s.match(RAIO); if (!r) return; const resto = t.slice(i + 1, i + 5), fim = resto.findIndex(x => RAIO.test(x)), trecho = fim < 0 ? resto : resto.slice(0, fim);
    const tempo = trecho.map(x => x.match(TEMPO)).find(Boolean), taxa = trecho.find(x => TAXA.test(x));
    if (!!tempo !== !!taxa) R.faixasIncompletas = (R.faixasIncompletas || 0) + 1;
    if (tempo && taxa) saida.push({ raio_km: r[1].replace(/\s*(?:km)?\s*(?:→|->|–)\s*/i, ' a '), tempo_min: +tempo[1], tempo_max: tempo[2] ? +tempo[2] : undefined, taxa: /gr/i.test(taxa) ? 0 : dinheiro(taxa.replace('.', ',')) }); });
  return saida; };
R.entrega = async () => {
  await R.ir('/merchant-delivery-core-portal-experience');
  await ate(() => corpo().includes('Tempo e taxa'), 'quadro', 10).catch(async () => { await clicar('Operação atual', 2500).catch(() => {});
    await ate(() => corpo().includes('Tempo e taxa'), 'quadro', 8).catch(() => { throw naoExiste('Configuracoes > Entrega nao mostrou o quadro "Tempo e taxa"'); }); });
  const lido = await ate(() => { R.faixasIncompletas = 0; const f = R.lerFaixas(el('input').filter(c => visivel(c) && !['hidden', 'checkbox', 'radio'].includes(c.type)));
    if (f.length) return { faixas: f, lido_de: 'campos da tela' };
    const t = R.lerFaixasTexto(corpo()); return t.length && { faixas: t, lido_de: 'texto da tela' }; }, 'faixas de entrega com raio, tempo e taxa nos campos ou no texto', 10);
  // loja com os dois metodos: o leitor le so o que a tela abre; nao toca no seletor (nao se sabe se so muda a visao)
  const metodos = ['Entrega própria', 'Entrega parceira'].filter(m => new RegExp(m, 'i').test(corpo()));
  return R.out('janela_fixa.entrega', { ...lido, ...(R.faixasIncompletas ? { linhas_incompletas: R.faixasIncompletas } : {}), ...(metodos.length === 2 ? { metodos_na_tela: metodos, so_o_metodo_aberto: true } : {}), definida_pelo_ifood: /taxa de entrega s[ãa]o feitas pelo iFood/i.test(corpo()) });
};

// ---- 8: pedido minimo. A tela tem telefone: so o campo de rotulo "Pedido minimo" e lido
const MINIMO = /pedido m[ií]nimo/i, E_VALOR = /^(R\$\s?)?\d{1,5}([.,]\d\d)?$/;
R.lerMinimo = (campos, texto) => {
  const doRotulo = c => { if ([...(c.labels || [])].some(l => MINIMO.test(l.textContent)) || MINIMO.test([c.getAttribute?.('aria-label'), c.placeholder, c.name].join(' '))) return true;
    for (let p = c.parentElement, n = 0; p && n < 3; p = p.parentElement, n++) { if (p.querySelectorAll('input').length > 1) return false; if (MINIMO.test(p.textContent || '')) return true; } return false; };
  const v = campos.filter(doRotulo).map(c => String(c.value ?? '').trim()).filter(x => E_VALOR.test(x));
  if (v.length === 1) return { pedido_minimo: dinheiro(v[0].replace('.', ',')), lido_de: 'campo "Pedido minimo"' };
  const m = String(texto).match(/Mínimo\s*R\$\s?(\d{1,5}(?:,\d\d)?)(?!\d)/i);
  return m ? { pedido_minimo: dinheiro(m[1]), lido_de: 'previa da loja' } : null;
};
R.pedidoMinimo = async () => {
  await R.ir('/merchant/profile');
  await ate(() => /pedido m[ií]nimo|Mínimo R\$/i.test(corpo()), 'perfil', 10).catch(() => { throw naoExiste('Configuracoes > Perfil da loja nao mostrou "Pedido minimo"'); });
  const v = await ate(() => R.lerMinimo(el('input').filter(visivel), corpo()), 'o valor do pedido minimo', 8);
  return R.out('janela_fixa.pedido_minimo', v);
};

// ---- 9, 10 e 11: paineis das promocoes ATIVAS do Hits, com teto e pausa. O painel tem "Sair" e "Salvar": nunca tocados
const pares = (linhas, campos) => Object.fromEntries(campos.map(([nome, rotulo, valor]) => { const i = linhas.findIndex(l => rotulo.test(l)); return i >= 0 && valor.test(linhas[i + 1] || '') ? [nome, linhas[i + 1]] : null; }).filter(Boolean));
R.lerGeral = l => { const o = pares(l, [['investimento_do_parceiro', /^Investimento do parceiro$/i, new RegExp('^' + VALOR + '$', 'i')], ['subsidio_ifood', /^Subs[ií]dio do iFood$/i, new RegExp('^(' + VALOR + '|Restante do valor)$', 'i')],
    ['pedido_minimo', /^Pedido m[ií]nimo$/i, new RegExp('^' + VALOR + '$', 'i')], ['inicio', /^Início$/i, /^\d\d\/\d\d\/\d{4}$/], ['termino', /^Término$/i, /^(\d\d\/\d\d\/\d{4}|Sem (data de )?término)$/i], ['raio_de_entrega', /^Raio de entrega$/i, /^Até \d+([.,]\d+)?\s?km$/i]]);
  const limite = l.map(s => s.match(/até (\d+) itens/i)).find(Boolean); if (limite) o.limite_de_itens = +limite[1]; return o; };
R.lerItens = linhas => { const l = []; for (let i = 0; i < linhas.length; i++) { if (/^(De|Por):?$/i.test(linhas[i])) { l.push(linhas[i].replace(':', '') + ' ' + (linhas[i + 1] || '')); i++; } else l.push(linhas[i]); }
  const n = l.map(s => s.match(/^(\d+) ite(m|ns) selecionados?/i)).find(Boolean), itens = [];
  l.forEach((s, i) => { const de = s.match(/^De:? (R\$\s?[\d.]+,\d\d)$/i); if (!de || i === 0 || /R\$/.test(l[i - 1])) return;
    const por = l.slice(i + 1, i + 4).map(x => x.match(/^Por:? (R\$\s?[\d.]+,\d\d)$/i)).find(Boolean); itens.push({ nome: l[i - 1].slice(0, 90), de: dinheiro(de[1]), por: por ? dinheiro(por[1]) : null }); });
  return { selecionados: n ? +n[1] : null, itens }; };
// no painel o numero vem ANTES do rotulo. So le quando o primeiro rotulo tem um numero na linha de cima; senao nao le nada
R.lerDesempenho = l => { if (!l.some(s => /últimos 30 dias/i.test(s))) return null;
  const campos = [['pedidos_concluidos', /^Pedidos concluídos$/i, /^[\d.]+$/], ['total_de_vendas', /^Total de vendas$/i, /^R\$\s?[\d.]+(,\d\d)?$/], ['investido_pela_loja', /^Investido pela loja$/i, /^R\$\s?[\d.]+(,\d\d)?$/], ['investido_pelo_ifood', /^Investido pelo iFood$/i, /^R\$\s?[\d.]+(,\d\d)?$/], ['novos_clientes', /^Novos clientes$/i, /^[\d.]+$/]];
  const achados = campos.map(([nome, rotulo, valor]) => ({ nome, valor, i: l.findIndex(s => rotulo.test(s)) })).filter(c => c.i >= 0).sort((a, b) => a.i - b.i);
  if (!achados.length || !achados.every(c => c.valor.test(l[c.i - 1] || ''))) return null;
  return Object.fromEntries(achados.map(c => { const v = l[c.i - 1]; return [c.nome, /^R\$/.test(v) ? dinheiro(v) : +v.replace(/\./g, '')]; })); };
// so os tres eventos conhecidos, com data e hora; nome de quem fez nunca entra
const EVENTOS = [['entrou', /^Começou a participar da promoção/i], ['saiu', /^Saiu da promoção/i], ['atualizou', /^Atualizou a promoção/i]];
R.lerHistorico = l => l.flatMap((s, i) => { const e = EVENTOS.find(([, r]) => r.test(s)); if (!e) return [];
  const fim = l.findIndex((x, k) => k > i && EVENTOS.some(([, r]) => r.test(x))), trecho = l.slice(i, fim < 0 ? i + 4 : Math.min(fim, i + 4)).join(' ');
  const d = trecho.match(/(\d\d\/\d\d\/\d{4}) às (\d\d[:h]\d\d)/); return d ? [{ evento: e[0], quando: d[1] + ' ' + d[2].replace('h', ':'), pelo_ifood: /pelo iFood|ação automática/i.test(trecho) }] : []; });
R.TETO_PAINEIS = 10; R.PAUSA_PAINEIS = 5000;
// a tabela do Hits nao escreve a situacao: entram as linhas de dados, menos as que dizem que nao estao ativas
const celulas = r => [...(r.querySelectorAll?.('td,[role=cell]') || [])];
const ativas = () => el('tr,[role=row]').filter(r => visivel(r) && celulas(r).length >= 2 && !/Inativ|Encerrad|Pausad|Finalizad|Agendad|Não participando/i.test(r.innerText || ''));
// a linha so se abre pela ultima celula (o desenho da seta): nenhum botao da linha e tocado
const setaDa = r => { const ultima = celulas(r).at(-1); return ultima && !recusa(ultima, 'linha-hits') ? ultima : null; };
const proximaPagina = async () => { const b = el('button,[role=button],a,li').find(e => visivel(e) && !e.disabled && e.getAttribute?.('aria-disabled') !== 'true' && !recusa(e, 'proxima-pagina'));
  if (!b) return false; toque(b, 'proxima-pagina'); await espera(2500); return true; };
const painelAberto = () => { for (const [marca, precisa] of [['Geral', /(Seleção de itens|Desempenho)[\s\S]*Histórico|Histórico[\s\S]*(Seleção de itens|Desempenho)/], [/^(Cupons por dia|Investimento semanal)$/, /Cupons por dia|Investimento semanal/]]) {
    let p = R.porTexto(marca).pop(); for (let n = 0; p && p !== document.body && n < 25; p = p.parentElement, n++) if (precisa.test(p.textContent || '') && R.xDaJanela(p)) return p; }
  return null; };
// cupom proprio: turnos e dias, cupons por dia (so a opcao marcada), investimento semanal, previsao e tipo
const DIA_OU_TURNO = /segunda|ter[çc]a|quarta|quinta|sexta|s[áa]bado|domingo|todos os dias|almo[çc]o|jantar|manh[ãa]|tarde|noite|madrugada|caf[ée]|lanche|dia (todo|inteiro)|\d\d?h/i;
R.lerCupom = (l, marcadas = []) => { const o = pares(l, [['previsao_de_pedidos', /^Previsão de pedidos$/i, /^(Até )?[\d.]+( (a|-) [\d.]+)?( pedidos.{0,20})?$/i], ['tipo', /^Tipo d[ae] promoção$/i, /^.{2,60}$/]]);
  // o valor vem depois de uma frase explicativa
  const s = l.findIndex(x => /^Investimento semanal/i.test(x)), valor = s >= 0 && l.slice(s, s + 5).join(' ').match(new RegExp(VALOR, 'i')); if (valor) o.investimento_semanal = valor[0];
  const frase = l.join(' ').match(/previsão (?:para|de) (?:até )?[\d.]+(?: (?:a|e|-) [\d.]+)? pedidos/i); if (frase && !o.previsao_de_pedidos) o.previsao_de_pedidos = frase[0];
  const i = l.findIndex(s => /^Turnos e dias da semana$/i.test(s));
  if (i >= 0) { const t = []; for (const s of l.slice(i + 1, i + 7)) { if (s.length > 60 || !DIA_OU_TURNO.test(s)) break; t.push(s); } if (t.length) o.turnos_e_dias = t; }
  // a opcao marcada vem como "10 CuponsPor dia", sem espaco
  const cupons = marcadas.map(norm).filter(s => /^(\d{1,4}(\s*cupo(m|ns)(\s*por\s*dia)?)?|ilimitados?|sem limite)$/i.test(s)); if (cupons.length === 1) o.cupons_por_dia = cupons[0].replace(/(cupo(?:m|ns))\s*(?=por)/i, '$1 ');
  return o; };
// opcoes marcadas, lidas sem tocar
const marcadasEm = p => [...p.querySelectorAll('input,[role=radio],[role=checkbox],[aria-checked]')].filter(c => c.checked || c.getAttribute?.('aria-checked') === 'true')
  .map(c => c.labels?.[0]?.textContent || c.getAttribute?.('aria-label') || c.textContent || c.parentElement?.textContent || '');
R.TETO_CUPONS = 3;
const ENCERRADA = /Inativ|Encerrad|Pausad|Finalizad|Agendad|Expirad|Não participando/i;
const lerCupons = async () => {
  await R.ir('/promotions/my-promotions');
  const linhasDeCupom = () => el('tr,[role=row]').filter(r => visivel(r) && /^cupo(m|ns)\b/i.test(norm(celulas(r)[0]?.innerText)) && !ENCERRADA.test(r.innerText || ''));
  await ate(() => linhasDeCupom().length, 'cupons', 8).catch(() => {});
  const cupons = [], vistos = new Set(); let interrompido;
  for (let pagina = 0; pagina < 4 && cupons.length < R.TETO_CUPONS && !interrompido; pagina++) {
    for (let i = 0; cupons.length < R.TETO_CUPONS; i++) {
      if (R.verificacao()) { R.parado = true; interrompido = 'verificacao contra robo'; break; }
      const linha = linhasDeCupom().filter(r => !vistos.has(r.innerText))[0]; if (!linha) break; vistos.add(linha.innerText);
      const celula = celulas(linha)[0], nome = linhasDe(celula)[0]?.slice(0, 90), nao = recusa(celula, 'linha-cupom');
      if (nao) { cupons.push({ nome, falta: nao }); continue; }
      toque(celula, 'linha-cupom'); await ate(painelAberto, 'painel', 8).catch(() => {});
      if (!painelAberto()) { cupons.push({ nome, falta: 'o painel nao abriu' }); continue; }
      const geral = await aba('Geral') || linhasDe(painelAberto()), marcadas = marcadasEm(painelAberto());
      const des = await aba('Desempenho'), hist = await aba('Histórico');
      cupons.push({ nome, geral: { ...R.lerGeral(geral), ...R.lerCupom(geral, marcadas) }, desempenho_30d: des && R.lerDesempenho(des), historico: hist && R.lerHistorico(hist) });
      await fecharPainel(); await espera(R.PAUSA_PAINEIS);
    }
    const tabela = () => el('tr,[role=row]').filter(visivel).map(r => r.innerText).join(), antes = tabela();
    if (interrompido || cupons.length >= R.TETO_CUPONS || !(await proximaPagina()) || tabela() === antes) break;
  }
  return { cupons, interrompido };
};
const fecharPainel = async () => { const p = painelAberto(); if (!p) return; const x = R.xDaJanela(p);
  if (x) { toque(x, 'xis-janela', p); await espera(1200); } if (painelAberto()) throw new Error('RECUSADO: o painel da promocao nao fechou no X'); };
const aba = async nome => { const alvo = painelAberto() && R.porTexto(nome, painelAberto()).pop(); if (!alvo) return null; toque(alvo); await espera(1800); return linhasDe(painelAberto()); };
R.paineisDePromocao = async () => {
  await R.ir('/promotions/hits');
  const temHits = await ate(() => /Sobre a promoção|Promoções/.test(corpo()) && /\/promotions\/hits/.test(location.pathname) && corpo().includes('Hits'), 'pagina', 12).then(() => true, () => false);
  await fecharPainel(); // painel que sobrou de uma tentativa anterior
  let sobre = {}, historico = [];
  const paineis = []; let vistas = 0, interrompido;
  if (temHits) {
    sobre = pares(linhasDe(document.body), [['tipo', /^Tipo de promoção$/i, /^.{2,60}$/], ['publico', /^Público-alvo$/i, /^.{2,60}$/], ['desconto', /^Valor do desconto$/i, /^.{2,60}$/], ['quem_paga', /^Investimento$/i, /^.{2,60}$/], ['periodo', /^Período$/i, /^.{2,60}$/], ['valor_do_investimento', /^Valor do investimento$/i, /^.{2,60}$/]]);
    if (await clicar('Histórico', 2500).then(() => true, () => false)) { historico = R.lerHistorico(linhasDe(document.body)); await clicar('Visão geral', 2500).catch(() => {}); }
    await ate(() => ativas().length, 'linhas', 10).catch(() => {});
    for (let pagina = 0; pagina < 6; pagina++) {
      const quantas = ativas().length; vistas += quantas;
      for (let i = 0; i < quantas && paineis.length < R.TETO_PAINEIS && !interrompido; i++) {
        if (R.verificacao()) { R.parado = true; interrompido = 'verificacao contra robo'; break; }
        const linha = ativas()[i]; if (!linha) break;
        const nome = linhasDe(celulas(linha)[0] || linha)[0]?.slice(0, 90), seta = setaDa(linha);
        if (!seta) { paineis.push({ nome, falta: 'a linha nao tem seta que o leitor possa tocar' }); continue; }
        toque(seta, 'linha-hits'); await ate(painelAberto, 'painel', 8).catch(() => {});
        if (!painelAberto()) { paineis.push({ nome, falta: 'o painel nao abriu' }); continue; }
        const geral = await aba('Geral'), itens = await aba('Seleção de itens'), des = await aba('Desempenho'), hist = await aba('Histórico');
        paineis.push({ nome, geral: geral && R.lerGeral(geral), itens: itens && R.lerItens(itens), desempenho_30d: des && R.lerDesempenho(des), historico: hist && R.lerHistorico(hist) });
        await fecharPainel(); await espera(R.PAUSA_PAINEIS);
      }
      if (interrompido || paineis.length >= R.TETO_PAINEIS) break;
      const antes = ativas().map(r => r.innerText).join(); if (!(await proximaPagina()) || !ativas().length || ativas().map(r => r.innerText).join() === antes) break;
    }
  }
  const c = interrompido ? { cupons: [] } : await lerCupons();
  interrompido = interrompido || c.interrompido;
  if (!temHits && !c.cupons.length) throw naoExiste('a pagina do Hits nao abriu nesta loja e nao ha cupom em "Minhas promocoes"');
  if (temHits && !vistas && !historico.length && !Object.keys(sobre).length && !c.cupons.length) throw new Error('RECUSADO: nao achei promocao ativa, historico nem o quadro "Sobre a promocao" no Hits');
  return R.out('janela_fixa.paineis_de_promocao', { origem: 'Hits', tem_hits: temHits, situacao_na_tabela: 'a tabela nao escreve a situacao', teto: R.TETO_PAINEIS, ativas_vistas: vistas, lidas: paineis.filter(p => !p.falta).length, interrompido, sobre, historico_da_pagina: historico, paineis, cupons: c.cupons });
};

// ---- 12: Super por semana. O grafico e desenhado: os numeros saem da consulta que a janela de detalhes pede
const DATA = /^(\d{4}-\d\d-\d\d([T ][\d:.]+(Z|[+-]\d\d:?\d\d)?)?|\d\d\/\d\d(\/\d{4})?)$/;
const CHAVE_DE_CODIGO = /type|status|kind|category|metric|reason|level|code|unit|period|day|platform|tipo/i;
R.lerSemanal = dado => { const series = [], vistos = new Set();
  // chave de identificador ou de pessoa derruba a linha; chave com "order" ou "pedido" so passa quando e contagem
  const IDENTIFICA = /customer|client|name|nome|uuid|phone|mail|address|(^|_)ids?$|(order|pedido)s?[_]?(number|num|code|codigo|numero|id)s?$|^(order|pedido)$/i;
  const CONTAGEM = /count|total|quantity|qtd|amount|rate|percent|ratio|cancel|orders|pedidos/i;
  const valorOk = (v, n, k) => v === null || typeof v === 'number' || typeof v === 'boolean' || (typeof v === 'string' && (DATA.test(v) || (CHAVE_DE_CODIGO.test(k) && /^(?=.*[A-Z])[A-Z0-9_]{1,30}$/.test(v))))
    || (n < 2 && Array.isArray(v) && v.length <= 12 && v.every(x => limpo(x, n + 1))) || (n < 2 && v && typeof v === 'object' && !Array.isArray(v) && limpo(v, n + 1));
  const limpo = (o, n = 0) => !!o && typeof o === 'object' && !Array.isArray(o) && Object.entries(o).every(([k, v]) => !IDENTIFICA.test(k) && !/[a-z]Ids?$/.test(k)
    && (!/order|pedido/i.test(k) || (CONTAGEM.test(k) && typeof v !== 'string')) && valorOk(v, n, k));
  const andar = (v, nome, n) => { if (!v || typeof v !== 'object' || n > 6 || vistos.has(v)) return; vistos.add(v);
    if (Array.isArray(v) && v.length >= 4 && v.length <= 20 && v.every(o => limpo(o) && Object.values(o).some(x => typeof x === 'string' && DATA.test(x)) && Object.values(o).some(x => typeof x === 'number' || (x && typeof x === 'object')))) series.push({ serie: nome, linhas: v });
    else Object.entries(v).forEach(([k, x]) => andar(x, Array.isArray(v) ? nome : k, n + 1)); };
  andar(dado, 'serie', 0); return series; };
const botoesDeFechar = () => el('button,[role=button]').filter(b => R.aparece(b) && R.ehFechar(b));
// fecha so o X que apareceu depois do toque (o painel lateral rotula o X como "Fechar notificacao")
const fecharOQueAbriu = async antes => { for (let n = 0; n < 3; n++) { const x = botoesDeFechar().filter(b => !antes.has(b)).pop(); if (!x) return true;
    toque(x, 'xis-janela', x.parentElement || x); await espera(1200); } return !botoesDeFechar().some(b => !antes.has(b)); };
const DIA_NO_COMECO = /^(?:(\d{4})-(\d\d)-(\d\d)|(\d\d)\/(\d\d)\/(\d{4}))/;
const segunda = s => { const m = String(s).match(DIA_NO_COMECO); if (!m) return null; const d = new Date(Date.UTC(+(m[1] || m[6]), +(m[2] || m[5]) - 1, +(m[3] || m[4])));
  d.setUTCDate(d.getUTCDate() - ((d.getUTCDay() + 6) % 7)); return d.toISOString().slice(0, 10); };
const listasDe = dado => { const l = [], vistos = new Set(); const andar = (v, n) => { if (!v || typeof v !== 'object' || n > 6 || vistos.has(v)) return; vistos.add(v);
    if (Array.isArray(v) && v.length && v.every(o => o && typeof o === 'object' && !Array.isArray(o))) l.push(v); Object.values(v).forEach(x => andar(x, n + 1)); };
  andar(dado, 0); return l.sort((a, b) => b.length - a.length); };
// tipo do cancelamento so por lista fechada e so em chave de tipo: campo de quem cancelou nunca entra
const CHAVE_DE_TIPO = /type|tipo|categor/i, CHAVE_DE_QUEM = /by|actor|author|user|responsib|origin|origem|quem|name|nome|id$/i;
const TIPOS_DE_CANCELAMENTO = ['STORE', 'MERCHANT', 'RESTAURANT', 'LOJA', 'CUSTOMER', 'CONSUMER', 'CLIENT', 'CLIENTE', 'IFOOD', 'PLATFORM', 'LOGISTICS', 'DELIVERY', 'DRIVER', 'SYSTEM', 'AUTOMATIC', 'PARTIAL', 'TOTAL', 'OTHER', 'UNKNOWN'];
const CHAVE_DE_REGISTRO = /(^id$|[_]id$|[a-z]Id$|uuid|(order|pedido|short)[a-z_]*(id|number|numero|code|codigo)$|^(number|numero|code|codigo)$)/i;
// a consulta diz que ha mais do que a lista recebida?
const temMaisPaginas = (dado, recebidos) => { let sim = false; const andar = (v, n) => { if (!v || typeof v !== 'object' || n > 5 || sim) return;
    Object.entries(v).forEach(([k, x]) => { if (/^(pageParams)$/.test(k) || (/^total_?pages$/i.test(k) && x > 1) || (/^has_?(next|more)/i.test(k) && x === true) || (/^next_?(cursor|page|token)$/i.test(k) && x)
        || (/^(total|total_?(elements|count|items|results|records))$/i.test(k) && typeof x === 'number' && x > recebidos)) sim = true; else if (!Array.isArray(x) || n < 2) andar(x, n + 1); }); };
  andar(dado, 0); return sim; };
// prova positiva: um total igual ao que veio, uma so pagina declarada, ou "nao ha proxima"
const provaDeInteira = (dado, recebidos) => { let prova = false; const andar = (v, n) => { if (!v || typeof v !== 'object' || n > 4 || prova || Array.isArray(v)) return;
    Object.entries(v).forEach(([k, x]) => { if ((/^(total|total_?(elements|count|items|results|records))$/i.test(k) && x === recebidos) || (/^total_?pages$/i.test(k) && x === 1) || (/^has_?(next|more)/i.test(k) && x === false)) prova = true; else andar(x, n + 1); }); };
  andar(dado, 0); return prova; };
// totais e paginas que uma parte declara (fora das listas)
const declarado = parte => { const d = { total: [], paginas: [] }; const andar = (v, n) => { if (!v || typeof v !== 'object' || n > 4 || Array.isArray(v)) return;
    Object.entries(v).forEach(([k, x]) => { if (/^(total|total_?(elements|count|items|results|records))$/i.test(k) && typeof x === 'number') d.total.push(x); else if (/^total_?pages$/i.test(k) && typeof x === 'number') d.paginas.push(x); else andar(x, n + 1); }); };
  andar(parte, 0); return d; };
// so conta quando a lista e de um registro por cancelamento (identificador proprio, sem numero de soma) e esta inteira.
// dados = uma consulta ou varias (paginas soltas, ou uma consulta com "pages"): os registros sao somados sem repetir
R.contarPorSemana = dados => {
  const partes = [].concat(dados).flatMap(d => (Array.isArray(d?.pages) ? d.pages : [d])).map(d => ({ d, lista: listasDe(d)[0] })).filter(p => p.lista);
  const forma = l => Object.keys(l[0]).sort().join();
  const grupos = new Map(); partes.forEach(p => { const k = forma(p.lista); grupos.set(k, [...(grupos.get(k) || []), p]); });
  let recusa_ = null;
  for (const grupo of [...grupos.values()].sort((a, b) => b.reduce((s, p) => s + p.lista.length, 0) - a.reduce((s, p) => s + p.lista.length, 0))) {
    const soltos = grupo.flatMap(p => p.lista), chaves = [...new Set(soltos.flatMap(Object.keys))];
    const quando = chaves.find(k => soltos.every(o => typeof o[k] === 'string' && segunda(o[k]))); if (!quando) continue;
    const registro = chaves.find(k => k !== quando && CHAVE_DE_REGISTRO.test(k) && grupo.every(p => p.lista.every(o => (typeof o[k] === 'string' && o[k]) || typeof o[k] === 'number') && new Set(p.lista.map(o => o[k])).size === p.lista.length));
    const somas = chaves.some(k => k !== registro && soltos.some(o => typeof o[k] === 'number'));
    if (!registro || somas) { recusa_ = recusa_ || 'a lista nao tem o formato de um registro por cancelamento'; continue; }
    const lista = [...new Map(soltos.map(o => [o[registro], o])).values()], totais = grupo.flatMap(p => declarado(p.d).total), paginas = grupo.flatMap(p => declarado(p.d).paginas);
    const inteira = totais.length ? Math.max(...totais) === lista.length
      : grupo.length === 1 ? provaDeInteira(grupo[0].d, lista.length) && !temMaisPaginas(grupo[0].d, lista.length)
      : paginas.length > 0 && new Set(grupo.map(p => p.lista.map(o => o[registro]).join())).size === Math.max(...paginas);
    if (!inteira) { recusa_ = 'a lista veio em paginas ou sem prova de estar inteira: ' + lista.length + ' registros recebidos' + (totais.length ? ' de ' + Math.max(...totais) : ''); continue; }
    const tipo = chaves.find(k => CHAVE_DE_TIPO.test(k) && !CHAVE_DE_QUEM.test(k) && lista.every(o => TIPOS_DE_CANCELAMENTO.includes(o[k])));
    const soma = new Map(); lista.forEach(o => { const k = JSON.stringify([segunda(o[quando]), tipo ? o[tipo] : null]); soma.set(k, (soma.get(k) || 0) + 1); });
    return { serie: 'contado_da_lista', registros: lista.length, linhas: [...soma].map(([k, q]) => { const [s, t] = JSON.parse(k); return { semana: s, tipo: t, quantidade: q }; }).sort((a, b) => a.semana.localeCompare(b.semana)) }; }
  return recusa_ ? { recusada: recusa_ } : null; };
// a consulta que ja vem somada por semana: lista fechada de campos, so numero que o portal mandou (a grafia e a dele)
const SEMANA_PRONTA = [['total', 'totalCancellations'], ['da_loja', 'merchantResponsabilityCancelattions'], ['outros', 'otherResponsabilityCancelattions'],
  ['pct_da_loja', 'pctMerchantResponsabilityCancelattions'], ['pct_outros', 'pctOtherResponsabilityCancelattions']];
// e a lista certa quando as datas andam de 7 em 7 dias e a ultima semana e das ultimas duas
const semanaDoPeriodo = lista => { const d = lista.map(o => Date.parse(String(o.date).slice(0, 10))).sort((a, b) => a - b);
  return lista.length >= 4 && d.every((x, i) => !i || x - d[i - 1] === 7 * 864e5) && d.at(-1) >= Date.parse(R.h.dia(14)) && d.at(-1) <= Date.parse(R.h.dia(0)); };
// devolve a serie so quando ha UMA lista que serve; duas diferentes = duvida, e nada sai
R.cancelamentosPorSemana = dados => { const achadas = new Map();
  for (const d of dados) for (const lista of listasDe(d)) {
    if (!lista.every(o => typeof o.date === 'string' && DATA.test(o.date) && typeof o.totalCancellations === 'number' && 'merchantResponsabilityCancelattions' in o) || !semanaDoPeriodo(lista)) continue;
    const valor = v => typeof v === 'number' ? v : typeof v === 'string' && /^\d{1,3}([.,]\d+)?$/.test(v) ? +v.replace(',', '.') : null;
    const linhas = lista.map(o => ({ date: o.date, ...Object.fromEntries(SEMANA_PRONTA.map(([nome, k]) => [nome, valor(o[k])])) }));
    achadas.set(JSON.stringify(linhas), { serie: 'cancelamentos_por_semana', linhas }); }
  return achadas.size === 1 ? [...achadas.values()][0] : null; };
// sem data reconhecida: so o desenho dos campos (letra vira "a", numero vira "9"), para o conserto; nenhum valor sai
R.desenhoDaLista = dado => { const lista = listasDe(dado)[0]; if (!lista) return null;
  const em_volta = []; const andar = (v, nome, n) => { if (!v || typeof v !== 'object' || n > 3 || Array.isArray(v)) return; Object.entries(v).forEach(([k, x]) => { const c = (nome ? nome + '.' : '') + String(k).slice(0, 30);
      if (x && typeof x === 'object') andar(x, c, n + 1); else if (em_volta.length < 20) em_volta.push(c + ': ' + (typeof x === 'number' ? 'numero' : typeof x)); }); };
  andar(dado, '', 0);
  return { registros: lista.length, em_volta, campos: Object.fromEntries(Object.entries(lista[0]).slice(0, 12).map(([k, v]) => [String(k).slice(0, 40),
    typeof v === 'string' ? v.slice(0, 40).replace(/\p{L}/gu, 'a').replace(/\d/g, '9') : v === null ? 'vazio' : typeof v])) }; };
R.superSemanal = async () => {
  await R.ir('/reputation');
  await ate(() => corpo().includes('Super'), 'Super', 10);
  const preso = 'RECUSADO: a janela de detalhes nao fechou no X';
  if (R.preso && R.aparece(R.preso)) throw new Error(preso);
  const saida = {}, naoLidas = []; let desenho;
  for (const [chave, rotulo, naChave] of [['avaliacoes', /Avalia/i, /rating|review|evaluat|avalia/i], ['cancelamentos', /Cancelamento/i, /cancel/i]]) {
    const botoes = R.porTexto('Conferir detalhes'), b = botoes.find(x => { for (let p = x.parentElement, n = 0; p && n < 4; p = p.parentElement, n++) { if (rotulo.test(p.textContent || '')) return (p.textContent.match(/Conferir detalhes/g) || []).length === 1; } return false; });
    if (!b) { saida[chave] = []; naoLidas.push(chave + ': sem o botao "Conferir detalhes"'); continue; }
    const antes = new Set(consultas().filter(q => q.state.data !== undefined).map(q => JSON.stringify(q.queryKey))), xs = new Set(botoesDeFechar());
    toque(b);
    const novas = () => consultas().filter(q => q.state.data !== undefined && !antes.has(JSON.stringify(q.queryKey)));
    await espera(2500); await ate(() => novas().flatMap(q => R.lerSemanal(q.state.data)).length, 'serie semanal', 8).catch(() => {});
    let series = novas().flatMap(q => R.lerSemanal(q.state.data));
    let recusada;
    if (chave === 'cancelamentos') { // a lista que o toque trouxe vale primeiro; a ja guardada so quando o toque nao trouxe nenhuma
      const dasNovas = novas().map(q => q.state.data), guardadas = consultas().filter(q => q.state.data !== undefined && /cancel|reputation/i.test(JSON.stringify(q.queryKey))).map(q => q.state.data);
      const temDessas = l => l.some(d => listasDe(d).some(x => 'merchantResponsabilityCancelattions' in x[0]));
      const pronta = R.cancelamentosPorSemana(temDessas(dasNovas) ? dasNovas : guardadas);
      // lista com esses campos so entra pela regra acima, nunca pela leitura geral
      series = pronta ? [pronta] : series.filter(s => !s.linhas.some(o => 'merchantResponsabilityCancelattions' in o)); }
    if (!series.length && chave === 'cancelamentos') {
      // as consultas novas e as ja guardadas da MESMA familia (outra tela com "cancel" no nome nunca entra)
      const familias = new Set(novas().map(q => JSON.stringify(q.queryKey?.[0])));
      const todas = consultas().filter(q => q.state.data !== undefined && familias.has(JSON.stringify(q.queryKey?.[0])));
      const contada = todas.length ? R.contarPorSemana(todas.map(q => q.state.data)) : null;
      if (contada?.linhas) series = [contada]; else { recusada = contada?.recusada; desenho = todas.map(q => R.desenhoDaLista(q.state.data)).filter(Boolean); } }
    // ja estava guardada: so vale a consulta semanal do mesmo assunto
    if (!series.length && !recusada) series = consultas().filter(q => { const k = JSON.stringify(q.queryKey); return q.state.data !== undefined && /week|semana/i.test(k) && naChave.test(k); }).flatMap(q => R.lerSemanal(q.state.data))
      .filter(s => !s.linhas.some(o => 'merchantResponsabilityCancelattions' in o));
    saida[chave] = series; if (!series.length) naoLidas.push(chave + ': ' + (recusada || 'a consulta nao trouxe serie semanal'));
    if (!(await fecharOQueAbriu(xs))) { R.preso = botoesDeFechar().filter(b => !xs.has(b)).pop(); throw new Error(preso + ' (' + chave + ')'); }
    await R.ir('/reputation');
  }
  if (!saida.avaliacoes.length && !saida.cancelamentos.length && !desenho?.length) throw new Error('RECUSADO: nao achei serie semanal na consulta das janelas "Conferir detalhes"');
  return R.out('janela_fixa.super_semanal', { ...saida, nao_lidas: naoLidas, ...(desenho && desenho.length ? { formato_nao_reconhecido: desenho } : {}), lido_de: 'consulta da pagina' });
};

// ---- 13: aba Concorrencia, so em algumas lojas. Dela saem numeros, datas e codigos curtos
// ficam de fora: nome, contato, endereco, posicao no mapa, identificador e o que a saida recusa
const FORA = /name|nome|phone|mail|address|endere|latitude|longitude|coordinate|^(lat|lng|lon|x|y)$|geo|polygon|location|position|center|token|authorization|config|headers|merchant|uuid|(^|_)ids?$/i;
R.soNumeros = (v, n = 0, k = '') => { if (v === null || typeof v === 'number' || typeof v === 'boolean') return v; if (typeof v === 'string') return DATA.test(v) || (CHAVE_DE_CODIGO.test(k) && /^(?=.*[A-Z])[A-Z0-9_]{1,40}$/.test(v)) ? v : undefined;
  if (n > 6 || typeof v !== 'object') return undefined; if (Array.isArray(v)) return v.slice(0, 100).map(x => R.soNumeros(x, n + 1, k));
  return Object.fromEntries(Object.entries(v).filter(([k]) => !FORA.test(k) && !/[a-z]Ids?$/.test(k)).map(([k, x]) => [k, R.soNumeros(x, n + 1, k)])); };
R.concorrencia = async () => {
  await desempenho('sales', 7);
  const temLink = () => el('a').some(a => /\/performance-v2\/competition/.test(a.getAttribute?.('href') || ''));
  await ate(temLink, 'link', 6).catch(() => { throw naoExiste('nao ha o link da aba Concorrencia nesta loja'); });
  await R.ir('/performance-v2/competition');
  const dados = await ate(() => { const q = consultas().filter(q => q.state.data !== undefined && /compet|concorr/i.test(JSON.stringify(q.queryKey))); return q.length && q; }, 'consulta da aba Concorrencia', 12).catch(() => []);
  const t = linhasDe(document.body), i = t.findIndex(l => /^Concorrência$/i.test(l)), tela = t.slice(i + 1).filter(l => l.length <= 80 && /\d|ticket|potenci|concorr/i.test(l)).slice(0, 60);
  if (!dados.length && !tela.length) throw new Error('RECUSADO: a aba Concorrencia nao mostrou dado');
  return R.out('janela_fixa.concorrencia', { existe: true, consultas: dados.map(q => R.soNumeros(q.state.data)), texto_da_tela: tela });
};

// ---- 14: graficos diarios de vendas e investimento, e as visoes por hora, semana e mes
const tocarNaSecao = async (titulo, opcao) => { let p = R.porTexto(titulo)[0];
  for (let n = 0; p && n < 4; p = p.parentElement, n++) { const alvo = R.porTexto(opcao, p).pop(); if (alvo) { toque(alvo); await espera(2500); return true; } } return false; };
const doGrafico = fim => achar('PERFORMANCE_RESULTS_GRAPH_QUERY', fim);
const itensDe = d => (d?.items || []).map(x => [x.date ?? x.hour ?? x.label, x.totalValue, x.promotionsValue, x.withoutPromotionsValue]);
// "Por hora": o portal repete o mesmo bloco de faixas, e cada copia ja e o total do periodo. So tira a repeticao
// quando TODAS as copias de cada faixa sao iguais; com qualquer diferenca, fica tudo como veio. Nada e somado
const semCopias = (consulta, itens) => { if (!consulta.includes('HOURLY')) return { itens };
  const porFaixa = new Map(); itens.forEach(i => porFaixa.set(i[0], (porFaixa.get(i[0]) || new Set()).add(JSON.stringify(i))));
  const vezes = itens.length / porFaixa.size;
  if (!(vezes > 1) || !Number.isInteger(vezes) || [...porFaixa].some(([f, v]) => v.size !== 1 || itens.filter(i => i[0] === f).length !== vezes)) return { itens };
  return { itens: [...porFaixa.values()].map(v => JSON.parse([...v][0])), copias_iguais_no_portal: vezes }; };
const grafico = (secao, opcao, q) => { const consulta = q.queryKey.filter(k => typeof k === 'string' && /^[A-Z_]{2,40}$/.test(k));
  return { secao, opcao, consulta, ...semCopias(consulta, itensDe(q.state.data)) }; };
R.graficosMarketing = async n => {
  await desempenho('marketing', n);
  const [, fim] = R.janela(n);
  await ate(() => ler('PERFORMANCE_RESULTS_SUMMARY_QUERY', fim), 'marketing', 15);
  const graficos = [], naoLidos = [];
  await ate(() => doGrafico(fim).length, 'grafico', 6).catch(() => {});
  const abertura = doGrafico(fim);
  abertura.forEach(q => graficos.push(grafico('abertura', 'como a tela abriu', q)));
  for (const [secao, opcoes, voltar, antesDisso] of [[/^Resultado no período$/i, ['Vendas', 'Investimento', 'Pedidos', 'Por hora', 'Semanal', 'Mensal'], ['Pedidos', 'Diário']], [/^Clientes com promoção$/i, ['Por hora', 'Semanal', 'Mensal'], ['Diário']], [/^Clientes com promoção$/i, ['Por hora', 'Semanal', 'Mensal'], ['Diário', 'Únicos'], 'Recuperados']]) {
    // a segunda passada pelos clientes liga "Recuperados": so vale consulta desse tipo
    const nome = antesDisso ? 'clientes recuperados' : String(secao).includes('Resultado') ? 'resultado' : 'clientes';
    const doTipo = q => !antesDisso || JSON.stringify(q.queryKey).includes('CHURN');
    if (antesDisso && !(await tocarNaSecao(secao, antesDisso))) { opcoes.forEach(o => naoLidos.push(nome + ': ' + o)); continue; }
    for (const opcao of opcoes) {
      const antes = new Map(doGrafico(fim).map(q => [JSON.stringify(q.queryKey), q.state.dataUpdatedAt]));
      if (!(await tocarNaSecao(secao, opcao))) { naoLidos.push(nome + ': ' + opcao); continue; }
      const vindas = () => doGrafico(fim).filter(q => !antes.has(JSON.stringify(q.queryKey)) && doTipo(q));
      if (!vindas().length && opcao !== 'Pedidos') { await ate(() => vindas().length, 'grafico', 4).catch(async () => { await tocarNaSecao(secao, opcao); await ate(() => vindas().length, 'grafico', 4).catch(() => {}); }); }
      const novas = vindas();
      if (!novas.length) { if (!(opcao === 'Pedidos' && abertura.length)) naoLidos.push(nome + ': ' + opcao); continue; }
      novas.forEach(q => graficos.push(grafico(nome, opcao, q)));
    }
    for (const v of voltar) await tocarNaSecao(secao, v).catch(() => {});
  }
  if (!graficos.length) throw new Error('RECUSADO: nenhum grafico do marketing trouxe consulta nova (' + naoLidos.join(', ') + ')');
  return R.out('periodos.' + R.rotulo(n) + '.marketing_graficos', { colunas: ['quando', 'total', 'com_promocao', 'sem_promocao'], graficos, nao_lidos: naoLidos });
};

return 'parte carregada';
})();
