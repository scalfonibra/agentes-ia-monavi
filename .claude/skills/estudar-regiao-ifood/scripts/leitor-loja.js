// Leitor da pagina de loja e da busca do iFood de cliente. SOMENTE LEITURA: le a tela e o dado estruturado
// publico da pagina. Nao clica, nao abre item, nao le a memoria da pagina nem o armazenamento do navegador.
// Uso: carregar este arquivo na pagina pelo campo de arquivo (rodada.py leitor mostra como) e chamar
//   await RFBR.loja('RODADA')    na pagina de uma loja      |   await RFBR.busca('RODADA', ['palavra', 'palavra'])
//   await RFBR.topo('LOTE', 'nome da loja do dono')  na busca pelo nome dela: marca do endereco, cidade e distancia
//   (estudo sem loja propria: nome vazio, na busca por um termo do segmento)
// Quem grava e o scripts/rodada.py, que le os blocos RFB-INI do registro da sessao.
window.RFBR = (() => {
  const q = (s, r = document) => [...r.querySelectorAll(s)];
  const tx = e => (e ? e.textContent || '' : '').replace(/\s+/g, ' ').trim();
  const espera = ms => new Promise(ok => setTimeout(ok, ms));
  const PESSOAL = [/[\w.+-]+@[\w-]+(?:\.\w+)+/g, /(?<![\d.])\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)/g, /(?<!\d)\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}(?!\d)/g,
    /(?<![\d-])(?:\+?55[\s.-]?)?(?:\(\d{2}\)\s?|\d{2}[\s.-])9?\d{4}[\s.-]?\d{4}(?![\d-])/g, /(?<![\d-])\d{2}9\d{8}(?![\d-])/g, /(?<![\d-])9\d{4}-\d{4}(?![\d-])/g,
    /(?<![\p{L}])(?:rua|avenida|av\.|travessa|alameda|rodovia|estrada|praça)\s+[^,;|]{2,60},\s*(?:n[º°o.]?\s*)?\d+/giu];
  const limpo = s => PESSOAL.reduce((t, r) => t.replace(r, '[removido]'), String(s || '').replace(/\s+/g, ' ').trim()).replace(/RFB-(INI|FIM)/g, 'RFB');
  const reais = s => { const m = /R\$\s*([\d.]+,\d{2})/.exec(s || ''); return m ? Number(m[1].replace(/\./g, '').replace(',', '.')) : null; };
  const robo = () => !!document.querySelector('#px-captcha, [id^="px-captcha"]') || /Antes de continuarmos|pressione e segure|confirmar que voc[eê] [eé] um humano|n[aã]o [eé] um rob[oô]/i.test(document.body.innerText);
  const PARAR = 'VERIFICACAO: o site pediu prova de que e uma pessoa. Nao resolver, nao recarregar, fechar a aba e avisar o dono.';

  const partes = [];
  const mostrar = t => {
    let a = document.getElementById('rfb-saida');
    if (!a) { a = document.createElement('article'); a.id = 'rfb-saida'; a.style.cssText = 'position:absolute;left:-99999px;top:0;width:600px'; document.body.prepend(a); }
    // o leitor de texto escolhe o maior <article>: tira os outros da copia local da pagina, ja lida (nada vai ao site)
    q('article:not(#rfb-saida)').forEach(e => e.remove());
    a.textContent = t;
  };
  const blocos = (rodada, chave, obj) => {
    const j = JSON.stringify(obj), TAM = 40000, n = Math.ceil(j.length / TAM);
    return Array.from({ length: n }, (_, i) => 'RFB-INI|' + rodada + '|' + chave + '|' + (i + 1) + '/' + n + '|' + j.slice(i * TAM, (i + 1) * TAM) + '|RFB-FIM');
  };
  const parte = i => { mostrar(partes[i - 1]); return 'parte ' + i + '/' + partes.length + ' na pagina'; };

  const semAcento = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const marca = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(semAcento(String(s)).replace(/\s+/g, ' ').trim())))]
    .map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 16);
  // o endereco do topo sai so como marca (nunca o texto), para o programa conferir se e o mesmo
  // a cidade nao aparece no topo: na busca, sai dos links das lojas listadas (as 5 cidades com mais lojas)
  const cidades = () => {
    if (!location.pathname.startsWith('/busca')) return null;
    const n = new Map(), vistos = new Set();
    for (const a of q('a[href*="/delivery/"]')) {
      const p = new URL(a.href, location.origin).pathname, m = /^\/delivery\/([^/]+-[a-z]{2})\/[^/]+\/[0-9a-f-]{36}/i.exec(p);
      if (!m || vistos.has(p)) continue;
      vistos.add(p); n.set(m[1].toLowerCase(), (n.get(m[1].toLowerCase()) || 0) + 1);
    }
    return [...n].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 5);
  };
  const endereco = async () => {
    const e = document.querySelector('.delivery-input__address'), n = document.querySelector('.delivery-input__address-number');
    if (!tx(e)) return null;
    const r = { marca: await marca(tx(e)), numero: await marca(tx(n).replace(/[^0-9a-z]/gi, '')) }, c = cidades();
    if (c) r.cidades = c;
    return r;
  };

  // do dado estruturado so se usam nome, nota e quantidade: ele tambem traz endereco, telefone e comentarios, que nao saem daqui
  const estruturado = () => {
    for (const s of q('script[type="application/ld+json"]')) {
      try { const j = JSON.parse(s.textContent); if (j['@type'] === 'Restaurant') return j; } catch (e) { /* outro bloco */ }
    }
    return null;
  };
  const cartoes = () => q('.restaurant-menu-group .dish-card').length;

  // um cartao vira [nome, descricao inteira, preco cobrado, preco riscado ou null, "a partir de" 0/1, selo, tem foto 0/1]
  const cartao = (c, faltas) => {
    const caixa = c.querySelector('.dish-card__price'), riscado = c.querySelector('.dish-card__price--original');
    let agora = tx(caixa); const antes = tx(riscado);
    if (antes) agora = agora.replace(antes, '');
    const nome = limpo(tx(c.querySelector('.dish-card__description')));
    if (!nome) faltas.push('item sem nome na tela');
    if (reais(agora) === null) faltas.push('item sem preco na tela: ' + nome);
    const selos = [...new Set(q('.dish-info-serves, .merchandise-tag__text', c).map(tx).filter(Boolean))];
    return [nome, limpo(tx(c.querySelector('.dish-card__details'))), reais(agora), reais(antes),
      /a partir de/i.test(agora) ? 1 : 0, limpo(selos.join('; ')), c.querySelector('img.dish-card__image, .dish-card__container-image img') ? 1 : 0];
  };

  const loja = async rodada => {
    if (!rodada) return 'RECUSADO: informar o codigo da rodada';
    const id = (/\/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/i.exec(location.pathname) || [])[1];
    if (location.hostname !== 'www.ifood.com.br' || !id) return 'RECUSADO: a aba nao esta numa pagina de loja do iFood';
    // sinal de carregamento: dado estruturado com a quantidade de avaliacoes, itens na tela e contagem parada
    let antes = -1, pronto = false;
    for (let i = 0; i < 20 && !pronto; i++) {
      if (robo()) return PARAR;
      const r = estruturado(), n = cartoes();
      if (r && r.aggregateRating && r.aggregateRating.ratingCount !== undefined && n > 0 && n === antes) {
        window.scrollTo(0, document.body.scrollHeight); await espera(1500);
        pronto = cartoes() === n; antes = cartoes();
        window.scrollTo(0, 0);
      } else { antes = n; await espera(1500); }
    }
    if (robo()) return PARAR;
    const r = estruturado(), faltas = [];
    if (!cartoes()) return 'AINDA SEM CARDAPIO: nenhum item na tela. Conferir a tela (login, loja fora do ar) e chamar de novo uma vez.';
    if (!pronto) faltas.push('carregamento nao confirmado em 40 segundos');
    const nota = r && r.aggregateRating;
    const qtd = nota && nota.ratingCount !== undefined && nota.ratingCount !== '' ? Number(nota.ratingCount) : null;
    if (qtd === null) faltas.push('quantidade de avaliacoes nao veio na pagina');
    const cats = [], itens = [], destaques = [];
    for (const g of q('.restaurant-menu-group')) {
      const titulo = limpo(tx(g.querySelector('h2'))), linhas = q('[data-test-id="restaurant-menu-group-item"] .dish-card', g);
      if (!linhas.length) {
        if (/^destaques$/i.test(titulo)) q('.dish-card', g).forEach(c => destaques.push(cartao(c, faltas)));
        else if (q('.dish-card', g).length) faltas.unshift('bloco com cartoes fora do padrao: ' + titulo);
        continue;
      }
      if (!titulo) faltas.push('categoria sem titulo');
      cats.push(titulo);
      linhas.forEach(c => itens.push([cats.length - 1].concat(cartao(c, faltas))));
    }
    const lidos = itens.length + destaques.length;
    // avisos de corte vao na frente: a lista tem limite e eles decidem se a rodada fecha completa
    if (lidos !== cartoes()) faltas.unshift('lidos ' + lidos + ' cartoes de ' + cartoes() + ' na tela');
    if (!itens.length) faltas.unshift('cardapio sem itens no padrao da tela');
    const minimo = reais(tx(document.querySelector('[data-test-id="merchant-info-minimum-order"]')));
    if (minimo === null) faltas.push('pedido minimo nao aparece na tela');
    const entrega = tx(document.querySelector('.restaurant-scheduling-button__subtitle'));
    const tempo = (/(\d+\s*(?:-\s*\d+\s*)?min)/i.exec(entrega) || [])[1] || null;
    const taxa = /gr[aá]tis/i.test(entrega) ? 0 : reais(entrega);
    const aviso = tx(document.querySelector('[data-test-id="merchant-banner-status-description"]'));
    const fechada = /fechad|abre (em|[aà]s) /i.test(aviso + ' ');
    const semEntrega = [tempo ? '' : 'tempo', taxa === null ? 'taxa' : ''].filter(Boolean);
    if (semEntrega.length) faltas.push(semEntrega.join(' e ') + ' de entrega: ' + (fechada ? 'a loja esta fechada e a tela nao mostra'
      : 'loja aberta e a tela nao mostrou'));
    const dado = {
      loja: limpo(tx(document.querySelector('h1.merchant-info__title')) || (r && r.name)), link: location.origin + location.pathname,
      endereco: await endereco(),
      avaliacoes: qtd, nota: qtd ? Number(nota.ratingValue) : null, fechada,
      pedido_minimo: minimo, taxa, tempo, entrega_na_tela: limpo(entrega).slice(0, 80),
      categorias: cats, destaques, itens, faltas: [...new Set(faltas)].slice(0, 40)
    };
    if (!dado.loja) return 'RECUSADO: a tela nao mostra o nome da loja';
    partes.length = 0; partes.push(...blocos(rodada, 'loja.' + id, dado)); mostrar(partes[0]);
    // resumo curto (cabe na resposta do navegador): serve para classificar o nicho sem ler o cardapio
    const resumo = { endereco: dado.endereco, loja: dado.loja, link: dado.link, avaliacoes: qtd, nota: dado.nota, fechada: dado.fechada, itens: itens.length,
      categorias: cats.map((c, i) => [c.slice(0, 28), itens.filter(x => x[0] === i).length]) };
    while (JSON.stringify(resumo).length > 700 && resumo.categorias.length > 1) resumo.categorias.pop();
    return 'LIDA: ' + itens.length + ' itens, ' + destaques.length + ' destaques, ' + dado.faltas.length + ' faltas, ' + partes.length +
      ' parte(s)\n' + blocos(rodada, 'resumo.' + id, resumo)[0];
  };

  // pagina de busca. Aba "Lojas": lojas cujo nome traz uma das palavras do segmento. Aba "Itens" (&tab=1):
  // tambem a loja que mostra um item com o termo buscado, mesmo sem a palavra no nome
  const busca = async (rodada, palavras) => {
    if (!rodada || !palavras || !palavras.length) return 'RECUSADO: informar a rodada e as palavras do nome';
    if (location.hostname !== 'www.ifood.com.br' || !location.pathname.startsWith('/busca')) return 'RECUSADO: a aba nao esta na busca do iFood';
    const parametros = new URLSearchParams(location.search), termo = (parametros.get('q') || '').trim(), itens = parametros.get('tab') === '1';
    const cartoesDaBusca = () => q(itens ? 'article.merchant-list-carousel' : 'a[href*="/delivery/"]');
    let antes = -1;
    for (let i = 0; i < 12; i++) {
      if (robo()) return PARAR;
      const n = cartoesDaBusca().length; if (n && n === antes) break;
      antes = n; window.scrollTo(0, document.body.scrollHeight); await espera(2000);
    }
    window.scrollTo(0, 0);
    if (robo()) return PARAR;
    const achadas = new Map(), vistas = new Set();
    for (const c of cartoesDaBusca()) {
      const a = itens ? c.querySelector('a[href*="/delivery/"]') : c;
      if (!a) continue;
      const u = new URL(a.href, location.origin);
      if (!/\/delivery\/[^/]+\/[^/]+\/[0-9a-f-]{36}\/?$/i.test(u.pathname)) continue;
      vistas.add(u.pathname);
      const titulo = c.querySelector(itens ? '.merchant-list-carousel__merchant-title' : '.merchant-v2__name');
      const selo = titulo && titulo.querySelector('.marmita-badge'); // o selo da loja traz um texto junto do nome
      const lido = selo ? tx(titulo).replace(tx(selo), '') : tx(titulo);
      const nome = limpo(lido || u.pathname.split('/')[3].replace(/-+/g, ' ')).slice(0, 80);
      const peloNome = palavras.some(p => semAcento(nome).includes(semAcento(p)));
      const peloItem = itens && q('.merchant-list-carousel__item-title', c).some(t => semAcento(tx(t)).includes(semAcento(termo)));
      if (peloNome || peloItem) achadas.set(u.pathname, [nome, u.origin + u.pathname]);
    }
    if (!vistas.size) return 'SEM LOJAS: a busca nao mostrou loja. Conferir a tela (login ou "Ops!") e chamar de novo uma vez.';
    const chave = 'busca.' + semAcento(termo).replace(/\W+/g, '-') + (itens ? '.itens' : '');
    partes.length = 0;
    partes.push(...blocos(rodada, chave, { endereco: await endereco(), lojas: [...achadas.values()], vistas: vistas.size }));
    mostrar(partes[0]);
    return 'BUSCA' + (itens ? ' (aba Itens)' : '') + ': ' + achadas.size + ' lojas separadas, de ' + vistas.size + ' na pagina, ' +
      partes.length + ' parte(s). Ler o texto da pagina.';
  };
  // topo: marca do endereco e a distancia ate a loja do dono (na busca pelo nome dela). A resposta ja e o bloco
  const topo = async (codigo, nomeDaLoja) => {
    if (!codigo) return 'RECUSADO: informar o codigo';
    if (location.hostname !== 'www.ifood.com.br') return 'RECUSADO: a aba nao esta no iFood';
    const alvo = semAcento(String(nomeDaLoja || '')).replace(/\s+/g, ' ').trim();
    // todas as lojas da busca com exatamente este nome: com duas, o programa para
    const procurar = () => {
      const iguais = new Map();
      for (const c of q('a[href*="/delivery/"]')) {
        const titulo = c.querySelector('.merchant-v2__name');
        const selo = titulo && titulo.querySelector('.marmita-badge');
        const nome = selo ? tx(titulo).replace(tx(selo), '').trim() : tx(titulo);
        if (!alvo || semAcento(nome) !== alvo) continue;
        const u = new URL(c.href, location.origin), km = /(\d+(?:[.,]\d+)?)\s*km/i.exec(tx(c));
        iguais.set(u.pathname, { nome: limpo(nome), link: u.origin + u.pathname, km: km ? Number(km[1].replace(',', '.')) : null });
      }
      return [...iguais.values()];
    };
    if (alvo && !location.pathname.startsWith('/busca')) return 'RECUSADO: com nome de loja, a aba precisa estar na busca por ele';
    let achadas = [], antes = -1, vistos = -1;
    const naBusca = location.pathname.startsWith('/busca');
    for (let i = 0; i < 10; i++) {
      if (robo()) return PARAR;
      achadas = procurar();
      const n = q('a[href*="/delivery/"]').length; // sem nome de loja, na busca: espera a lista parar (dela sai a cidade)
      if (document.querySelector('.delivery-input__address') &&
        (alvo ? achadas.length && achadas.length === antes : !naBusca || (n && n === vistos))) break;
      antes = achadas.length; vistos = n;
      await espera(1500);
    }
    const e = await endereco();
    if (!e) return 'SEM ENDERECO NO TOPO: conferir a tela (login) e chamar de novo uma vez.';
    e.numero_texto = tx(document.querySelector('.delivery-input__address-number')).replace(/[^0-9a-z]/gi, '').slice(0, 8);
    const termo = naBusca ? limpo(new URLSearchParams(location.search).get('q')).slice(0, 80) : '';
    return blocos(codigo, 'topo', { endereco: e, termo, nome_pedido: limpo(nomeDaLoja), iguais: achadas.length, loja: achadas.length === 1 ? achadas[0] : null })[0];
  };
  return { loja, busca, topo, parte };
})();
'LEITOR PRONTO';
