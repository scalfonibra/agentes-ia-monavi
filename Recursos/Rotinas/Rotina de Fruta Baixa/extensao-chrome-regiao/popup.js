const STORAGE_SERVER_KEY = 'fb_server_origin';
const TERMOS_SEGMENTO = ['pizza', 'pizzaria', 'pizz'];
const CANDIDATE_ORIGINS = [
  'http://127.0.0.1:8770',
  'http://localhost:8770',
  'https://app.gestaocerta.io'
];

const $ = (id) => document.getElementById(id);

function setStatus(msg, tone = '') {
  const el = $('status');
  el.textContent = msg || '';
  el.className = tone ? tone : '';
}

function setProgress(atual, total) {
  const wrap = $('progressWrap');
  const bar = $('progressBar');
  if (!total || total <= 0) {
    wrap.classList.remove('visible');
    bar.style.width = '0%';
    return;
  }
  wrap.classList.add('visible');
  const pct = Math.max(4, Math.min(100, Math.round((atual / total) * 100)));
  bar.style.width = `${pct}%`;
}

function renderResumo(lojasArr, buscasArr, errosArr) {
  const box = $('lista');
  const items = [];
  if (lojasArr.length || buscasArr.length) {
    items.push(`<div class="resumo-item"><strong>Lojas lidas:</strong> ${lojasArr.length} · <strong>Buscas:</strong> ${buscasArr.length}</div>`);
  }
  for (const l of lojasArr.slice(0, 12)) {
    const nm = (l.dado && l.dado.loja) || l.titulo || l.link;
    const itensQtd = l.dado && Array.isArray(l.dado.itens) ? l.dado.itens.length : 0;
    items.push(`<div class="resumo-item">✓ ${escapeHtml(nm)} (${itensQtd} itens)</div>`);
  }
  if (lojasArr.length > 12) {
    items.push(`<div class="resumo-item">… e mais ${lojasArr.length - 12} loja(s).</div>`);
  }
  for (const er of errosArr) {
    items.push(`<div class="resumo-item" style="color:#b91c1c">✕ ${escapeHtml(er)}</div>`);
  }
  if (!items.length) {
    box.classList.remove('visible');
    box.innerHTML = '';
    return;
  }
  box.innerHTML = items.join('');
  box.classList.add('visible');
}

function escapeHtml(s) {
  return String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function limparOrigin(raw) {
  const txt = String(raw || '').trim();
  if (!txt) return '';
  try {
    const u = new URL(txt);
    if (u.protocol === 'http:' || u.protocol === 'https:') {
      return u.origin;
    }
  } catch (_) {}
  return '';
}

async function testarHealth(origin, timeoutMs = 1800) {
  if (!origin) return false;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const resp = await fetch(`${origin}/api/v1/health`, {
      method: 'GET',
      credentials: 'include',
      signal: ctrl.signal
    });
    return resp.ok;
  } catch (_) {
    return false;
  } finally {
    clearTimeout(timer);
  }
}

async function listarOrigensCandidatas(preferida) {
  const candidates = [];
  if (preferida) candidates.push(preferida);
  try {
    const openAppTabs = await chrome.tabs.query({
      url: ['http://127.0.0.1/*', 'http://localhost/*', 'https://app.gestaocerta.io/*']
    });
    for (const t of openAppTabs) {
      const o = limparOrigin(t.url);
      if (o && !candidates.includes(o)) candidates.push(o);
    }
  } catch (_) {}
  try {
    const saved = await chrome.storage.local.get(STORAGE_SERVER_KEY);
    const savedOrigin = limparOrigin(saved[STORAGE_SERVER_KEY]);
    if (savedOrigin && !candidates.includes(savedOrigin)) candidates.push(savedOrigin);
  } catch (_) {}
  for (const c of CANDIDATE_ORIGINS) {
    if (!candidates.includes(c)) candidates.push(c);
  }
  return candidates;
}

async function resolverServidorOrigin() {
  const candidates = await listarOrigensCandidatas();
  for (const origin of candidates) {
    if (await testarHealth(origin)) {
      return origin;
    }
  }
  return null;
}

async function listarAbasPortalIfood() {
  const todas = await chrome.tabs.query({ url: ['https://portal.ifood.com.br/*'] });
  return todas.filter((t) => {
    try {
      const u = new URL(t.url || '');
      return !u.pathname.includes('/login') && !u.hostname.includes('sso');
    } catch (_) {
      return false;
    }
  });
}

async function capturarPortalIfoodTabs(portalTabs) {
  const paginas = [];
  for (const tab of portalTabs) {
    try {
      const pronta = await garantirAbaPronta(tab);
      const res = await chrome.scripting.executeScript({
        target: { tabId: pronta.id },
        func: () => ({
          url: location.href,
          titulo: document.title,
          texto: (document.body ? document.body.innerText : '').slice(0, 12000),
        }),
      });
      if (res && res[0] && res[0].result && res[0].result.texto) {
        paginas.push(res[0].result);
      }
    } catch (_) {}
  }
  return paginas.length ? { capturado_em: new Date().toISOString(), paginas } : null;
}

async function listarAbasIfood() {
  const todas = await chrome.tabs.query({ url: ['https://www.ifood.com.br/*'] });
  return todas.filter((t) => {
    try {
      const u = new URL(t.url || '');
      return u.pathname.startsWith('/delivery/') || u.pathname.startsWith('/busca');
    } catch (_) {
      return false;
    }
  });
}

async function garantirAbaPronta(tab) {
  if (!tab || !tab.id) return tab;
  if (!tab.discarded && tab.status === 'complete') return tab;

  try {
    await chrome.tabs.reload(tab.id);
  } catch (_) {
    return tab;
  }

  const deadline = Date.now() + 15000;
  while (Date.now() < deadline) {
    await new Promise((r) => setTimeout(r, 400));
    try {
      const t = await chrome.tabs.get(tab.id);
      if (t && !t.discarded && t.status === 'complete') {
        return t;
      }
    } catch (_) {
      break;
    }
  }
  return tab;
}

async function capturarTab(tab, rodadaId) {
  const abaPronta = await garantirAbaPronta(tab);
  await chrome.scripting.executeScript({
    target: { tabId: abaPronta.id },
    files: ['leitor-loja.js']
  });

  const execRes = await chrome.scripting.executeScript({
    target: { tabId: abaPronta.id },
    func: async (rid, termos) => {
      if (!window.RFBR) return { ok: false, motivo: 'Leitor nao carregou na pagina' };
      const u = new URL(location.href);
      let tipo = '';
      let msg = '';
      if (u.pathname.startsWith('/delivery/')) {
        tipo = 'loja';
        msg = await window.RFBR.loja(rid);
      } else if (u.pathname.startsWith('/busca')) {
        tipo = 'busca';
        msg = await window.RFBR.busca(rid, termos);
      } else {
        return { ok: false, motivo: 'Abra uma loja ou busca no iFood' };
      }

      const msgStr = String(msg || '');
      if (msgStr.startsWith('VERIFICACAO')) {
        return { ok: false, stopAll: true, motivo: msgStr };
      }
      if (
        msgStr.startsWith('RECUSADO') ||
        msgStr.startsWith('AINDA SEM CARDAPIO') ||
        msgStr.startsWith('SEM ')
      ) {
        return { ok: false, motivo: msgStr };
      }

      const pm = /(\d+)\s+parte\(s\)/i.exec(msgStr);
      const totalPartes = pm ? Math.max(1, Number(pm[1])) : 1;
      const blocos = [];
      const elOut1 = document.getElementById('rfb-saida');
      if (elOut1 && elOut1.textContent) {
        blocos.push(elOut1.textContent);
      }
      for (let k = 2; k <= totalPartes; k += 1) {
        window.RFBR.parte(k);
        const elOutK = document.getElementById('rfb-saida');
        if (elOutK && elOutK.textContent) {
          blocos.push(elOutK.textContent);
        }
      }

      let dado = null;
      try {
        const reBloco = /RFB-INI\|([^|]+)\|([^|]+)\|(\d+)\/(\d+)\|([\s\S]*?)\|RFB-FIM/g;
        const partesMapa = new Map();
        let m;
        while ((m = reBloco.exec(blocos.join('\n'))) !== null) {
          partesMapa.set(Number(m[3]), m[5]);
        }
        if (partesMapa.size > 0) {
          const ordered = [];
          for (let i = 1; i <= partesMapa.size; i += 1) {
            if (partesMapa.has(i)) ordered.push(partesMapa.get(i));
          }
          dado = JSON.parse(ordered.join(''));
        }
      } catch (_) {
        dado = null;
      }

      return {
        ok: true,
        tipo,
        url: u.origin + u.pathname,
        titulo: document.title || u.pathname,
        msg: msgStr.split('\n')[0],
        dado,
        blocos
      };
    },
    args: [rodadaId, TERMOS_SEGMENTO]
  });

  const result = execRes && execRes[0] ? execRes[0].result : null;
  return result || { ok: false, motivo: 'Sem retorno da pagina' };
}

async function baixarFallbackJson(payload) {
  const jsonStr = JSON.stringify(payload, null, 2);
  const blobUrl = 'data:application/json;charset=utf-8,' + encodeURIComponent(jsonStr);
  await chrome.downloads.download({
    url: blobUrl,
    filename: 'captura_regiao_ifood.json',
    saveAs: false
  });
}

async function prepararAbaPainelFrutaBaixa(origin) {
  const alvoUrl = `${origin}/?fb=${Date.now()}#fruta_baixa`;
  try {
    const abas = await chrome.tabs.query({ url: [`${origin}/*`] });
    if (abas && abas.length) {
      const target = abas[0];
      await chrome.tabs.update(target.id, { url: alvoUrl, active: false });
      return { id: target.id, windowId: target.windowId };
    }
  } catch (_) {}
  try {
    const criada = await chrome.tabs.create({ url: alvoUrl, active: false });
    return { id: criada.id, windowId: criada.windowId };
  } catch (_) {
    return null;
  }
}

async function ativarAbaPainel(targetTab) {
  if (!targetTab || !targetTab.id) return;
  try {
    await chrome.tabs.update(targetTab.id, { active: true });
    if (targetTab.windowId) {
      await chrome.windows.update(targetTab.windowId, { focused: true }).catch(() => {});
    }
  } catch (_) {}
}

let detectedOrigin = null;
let cachedTabs = [];

async function initPopup() {
  try {
    const saved = await chrome.storage.local.get(STORAGE_SERVER_KEY);
    if (saved[STORAGE_SERVER_KEY]) {
      $('inpServidor').value = saved[STORAGE_SERVER_KEY];
    }
  } catch (_) {}

  const [tabs, origin] = await Promise.all([listarAbasIfood(), resolverServidorOrigin()]);
  cachedTabs = tabs;
  detectedOrigin = origin;

  $('tabCountBadge').textContent = `${tabs.length} aba(s)`;
  const btn = $('btnColetarEnviar');
  if (tabs.length > 0) {
    btn.disabled = false;
    btn.textContent = `Coletar ${tabs.length} aba(s) iFood e Enviar`;
  } else {
    btn.disabled = true;
    btn.textContent = 'Nenhuma loja/busca do iFood aberta';
  }

  if (origin) {
    $('serverDetected').textContent = `Conectado em ${origin}`;
    if (!$('inpServidor').value) $('inpServidor').value = origin;
  } else {
    $('serverDetected').textContent = 'Site local/online não detectado (usará Download JSON)';
    $('serverDetected').style.color = '#b45309';
  }
}

$('btnSalvarServidor').addEventListener('click', async () => {
  const o = limparOrigin($('inpServidor').value);
  if (!o) {
    setStatus('URL inválida. Ex.: http://127.0.0.1:8770', 'err');
    return;
  }
  await chrome.storage.local.set({ [STORAGE_SERVER_KEY]: o });
  detectedOrigin = (await testarHealth(o)) ? o : await resolverServidorOrigin();
  $('serverDetected').textContent = detectedOrigin
    ? `Conectado em ${detectedOrigin}`
    : `Salvo (${o}) — offline no momento`;
  setStatus('URL do servidor salva.', 'ok');
});

$('btnColetarEnviar').addEventListener('click', async () => {
  const btn = $('btnColetarEnviar');
  const fecharAbas = Boolean($('chkFecharAbas').checked);
  const tabs = await listarAbasIfood();
  const portalTabs = await listarAbasPortalIfood();
  if (!tabs.length && !portalTabs.length) {
    setStatus('Nenhuma aba do iFood ou Portal iFood aberta.', 'err');
    return;
  }

  btn.disabled = true;
  const rodadaId = `EXT-${new Date().toISOString().slice(0, 19).replace(/[-:T]/g, '')}`;
  const buscas = [];
  const lojas = {};
  const capturedTabIds = [];
  const erros = [];
  let concluidas = 0;
  let abortedVerify = false;

  setProgress(0, tabs.length);
  setStatus(`Iniciando varredura de ${tabs.length} aba(s)…`);

  const CONCURRENCY = 2;
  let nextIdx = 0;

  async function worker() {
    while (!abortedVerify) {
      const idx = nextIdx;
      nextIdx += 1;
      if (idx >= tabs.length) return;
      const tab = tabs[idx];
      const nomeCurto = String(tab.title || tab.url || `Aba ${idx + 1}`).replace(/\s*-\s*iFood.*$/i, '').slice(0, 38);
      setStatus(`Passando pente fino: ${concluidas + 1}/${tabs.length} — ${nomeCurto}`);
      try {
        const res = await capturarTab(tab, rodadaId);
        if (res.stopAll) {
          abortedVerify = true;
          erros.push(`Verificação anti-robô na aba "${nomeCurto}". Pare e confirme no navegador.`);
          return;
        }
        if (res.ok) {
          capturedTabIds.push(tab.id);
          if (res.tipo === 'busca') {
            buscas.push({ url: res.url, titulo: res.titulo, dado: res.dado, blocos: res.blocos });
          } else {
            lojas[res.url] = { link: res.url, titulo: res.titulo, dado: res.dado, blocos: res.blocos };
          }
        } else {
          erros.push(`${nomeCurto}: ${res.motivo || 'não lida'}`);
        }
      } catch (e) {
        erros.push(`${nomeCurto}: ${e && e.message ? e.message : 'erro inesperado'}`);
      } finally {
        concluidas += 1;
        setProgress(concluidas, tabs.length);
      }
    }
  }

  await Promise.all(Array.from({ length: Math.min(CONCURRENCY, tabs.length) }, () => worker()));
  const portalIfoodData = portalTabs.length ? await capturarPortalIfoodTabs(portalTabs) : null;

  const lojasArr = Object.values(lojas);
  renderResumo(lojasArr, buscas, erros);

  if (abortedVerify && !lojasArr.length && !buscas.length && !portalIfoodData) {
    setStatus('iFood pediu verificação humana. Resolva manualmente ou aguarde antes de tentar.', 'err');
    btn.disabled = false;
    return;
  }

  if (!lojasArr.length && !buscas.length && !portalIfoodData) {
    setStatus('Nenhuma loja ou dado do Portal iFood pôde ser lido.', 'err');
    btn.disabled = false;
    return;
  }

  const payload = {
    rodada_id: rodadaId,
    capturado_em: new Date().toISOString(),
    origem: 'extensao_chrome',
    total_abas: tabs.length + portalTabs.length,
    buscas,
    lojas,
    portal_ifood: portalIfoodData,
    erros
  };

  const origensEnvio = await listarOrigensCandidatas(detectedOrigin);
  let origin = null;
  let enviadoOk = false;
  let motivoFalhaEnvio = '';

  if (origensEnvio.length) {
    setStatus('Enviando para o Gestão Certa e calculando Fruta Baixa…');
    for (const cand of origensEnvio) {
      if (!(await testarHealth(cand, 1200))) continue;
      try {
        let respOk = false;
        let resJson = {};
        let statusCode = 0;

        // Se existir aba aberta dessa origem, envia por dentro da aba (mesmo domínio = envia cookie SameSite=Lax)
        const matchingTabs = await chrome.tabs.query({ url: [`${cand}/*`] }).catch(() => []);
        if (matchingTabs.length && matchingTabs[0].id) {
          try {
            const execEnvio = await chrome.scripting.executeScript({
              target: { tabId: matchingTabs[0].id },
              func: async (bodyStr) => {
                const r = await fetch('/api/v1/fruta-baixa/captura', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  credentials: 'include',
                  body: bodyStr,
                });
                const data = await r.json().catch(() => ({}));
                return { ok: r.ok, status: r.status, data };
              },
              args: [JSON.stringify(payload)],
            });
            const out = execEnvio && execEnvio[0] && execEnvio[0].result;
            if (out) {
              respOk = Boolean(out.ok);
              statusCode = out.status || 0;
              resJson = out.data || {};
            }
          } catch (_) {}
        }

        // Fallback via fetch direto da extensão
        if (!respOk && statusCode === 0) {
          const resp = await fetch(`${cand}/api/v1/fruta-baixa/captura`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify(payload)
          });
          respOk = resp.ok;
          statusCode = resp.status;
          resJson = await resp.json().catch(() => ({}));
        }

        if (respOk) {
          origin = cand;
          enviadoOk = true;
          try { await chrome.storage.local.set({ [STORAGE_SERVER_KEY]: cand }); } catch (_) {}
          const qtdNicho = resJson.qtd_lojas_nicho ?? lojasArr.length;
          setStatus(`Concluído! ${qtdNicho} pizzaria(s) analisadas no Gestão Certa.`, 'ok');
          break;
        } else {
          motivoFalhaEnvio = resJson.erro || `HTTP ${statusCode}`;
        }
      } catch (e) {
        motivoFalhaEnvio = e && e.message ? e.message : 'falha de rede';
      }
    }
  }
  if (!enviadoOk && !motivoFalhaEnvio) {
    motivoFalhaEnvio = 'site offline';
  }

  if (enviadoOk) {
    const targetTab = origin ? await prepararAbaPainelFrutaBaixa(origin) : null;
    if (fecharAbas && capturedTabIds.length) {
      let curId = null;
      try {
        const [curTab] = await chrome.tabs.query({ active: true, currentWindow: true });
        curId = curTab ? curTab.id : null;
      } catch (_) {}
      const targetId = targetTab ? targetTab.id : null;
      const paraRemover = capturedTabIds.filter((id) => id !== targetId);
      const outrasIds = paraRemover.filter((id) => id !== curId);
      if (outrasIds.length) {
        try {
          await chrome.tabs.remove(outrasIds);
        } catch (_) {}
      }
      const opsFinais = [];
      if (targetTab) opsFinais.push(ativarAbaPainel(targetTab));
      if (curId && paraRemover.includes(curId)) {
        opsFinais.push(chrome.tabs.remove(curId).catch(() => {}));
      }
      if (opsFinais.length) await Promise.allSettled(opsFinais);
    } else if (targetTab) {
      await ativarAbaPainel(targetTab);
    }
    setTimeout(() => window.close(), 1500);
    return;
  }

  // Fallback automático: baixa JSON em Downloads se o site estiver offline/deslogado
  try {
    await baixarFallbackJson(payload);
    setStatus(
      `Site offline/deslogado (${motivoFalhaEnvio}): arquivo captura_regiao_ifood.json salvo em Downloads. Importe na aba Fruta Baixa.`,
      'err'
    );
  } catch (dlErr) {
    setStatus(`Falha no envio (${motivoFalhaEnvio}) e no download: ${dlErr.message}`, 'err');
  }
  btn.disabled = false;
});

initPopup();
