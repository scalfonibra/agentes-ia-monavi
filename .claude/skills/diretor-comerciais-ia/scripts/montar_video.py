#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
montar_video.py — Montagem final de comerciais e filmes feitos com IA (qualquer gerador).

Faz parte do pacote "Diretor de Comerciais IA" (Pizzaria Monavi). Lê o arquivo de estado
do projeto (storyboard_estado.json), pega só as cenas APROVADAS, na ordem, e entrega um MP4
pronto para Reels / Status do WhatsApp / TikTok (9:16), YouTube/TV (16:9), Feed (1:1) ou 4:5.

O que ele faz, em ordem:
  1. Confere o estado: cenas aprovadas, arquivos existentes, ordem.
  2. Corta o "início morto" e o "fim morto" de cada cena:
       - corte manual por cena (montagem.corte_inicio_s / corte_fim_s), ou
       - corte automático por movimento (método ThreatMind melhorado): mede a diferença
         entre frames e tira o arranque lento e o final quase parado.
  3. Ajusta todas as cenas para o mesmo formato (preenche a tela sem distorcer), mesmo fps.
  4. Liga as cenas com CORTE SECO ou FUSÃO curta (xfade), cena a cena.
  5. Som: cada cena no tempo exato da sua imagem (adelay + amix, sem atraso acumulado),
     fusões de som nas passagens, trilha opcional com "ducking" (abaixa quando há voz)
     e locução opcional.
  6. Normaliza o volume final em DUAS PASSADAS com loudnorm (EBU R128):
     padrão -14 LUFS integrado e pico máximo -1,5 dBTP (padrão de redes sociais).
  7. Exporta H.264 + AAC, yuv420p, +faststart (abre em qualquer celular).
  8. Verifica: duração do som = duração da imagem (< 0,1 s), volume medido, resolução.

Uso:
  python3 montar_video.py --estado storyboard_estado.json
  python3 montar_video.py --estado estado.json --formato 16:9 --saida final/tv.mp4
  python3 montar_video.py --estado estado.json --simular        (só mostra o plano, não renderiza)
  python3 montar_video.py --estado estado.json --atualizar-estado (grava o resultado no JSON)
  python3 montar_video.py --autoteste                           (teste sintético em pasta temporária)

Requisitos: Python 3.8+ e ffmpeg/ffprobe no PATH (ffmpeg 5 ou mais recente).
Licença: MIT.
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime

FORMATOS = {
    "9:16": (1080, 1920),   # Reels, Stories, Status do WhatsApp, TikTok, Shorts
    "16:9": (1920, 1080),   # YouTube, TV, telão
    "1:1": (1080, 1080),    # Feed quadrado
    "4:5": (1080, 1350),    # Feed vertical do Instagram/Facebook
}

PADRAO = {
    "fps": 30,
    "transicao_padrao": "corte",
    "duracao_fusao_s": 0.2,
    "auto_aparar": False,
    "loudnorm_alvo_lufs": -14.0,
    "pico_maximo_dbtp": -1.5,
    "lra": 11.0,
    "trilha_volume_db": -18.0,
    "locucao_volume_db": 0.0,
}

# Limites do corte automático (herdados do método ThreatMind v3, deixados configuráveis)
AUTO = {
    "inicio_fracao_mediana": 0.70,  # início: frames com movimento < 70% da mediana (1s–3s)
    "inicio_max_s": 1.5,
    "fim_fracao_mediana": 0.50,     # fim: frames com movimento < 50% da mediana dos últimos 3s
    "fim_max_s": 1.2,
}


class ErroMontagem(Exception):
    pass


# ----------------------------------------------------------------------------- utilidades
def rodar(cmd, capturar=True):
    """Roda um comando e devolve (codigo, stdout, stderr)."""
    p = subprocess.run(cmd, capture_output=capturar, text=True)
    return p.returncode, p.stdout or "", p.stderr or ""


def exigir_ffmpeg():
    for prog in ("ffmpeg", "ffprobe"):
        if shutil.which(prog) is None:
            raise ErroMontagem(
                f"Não encontrei o '{prog}'. Instale o FFmpeg (Windows: winget install Gyan.FFmpeg; "
                "Mac: brew install ffmpeg; Linux: apt install ffmpeg) e abra o terminal de novo."
            )


def sondar(arquivo):
    """Duração, resolução, fps e se tem áudio."""
    cod, out, err = rodar([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate,duration",
        "-of", "json", arquivo,
    ])
    if cod != 0:
        raise ErroMontagem(f"ffprobe falhou em {arquivo}: {err.strip()}")
    info = json.loads(out)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    if v is None:
        raise ErroMontagem(f"{arquivo} não tem trilha de vídeo.")
    num, den = (v.get("r_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den) if float(den) else 30.0
    return {"duracao": dur, "largura": int(v["width"]), "altura": int(v["height"]),
            "fps": fps, "tem_audio": a is not None}


def medir_movimento(arquivo):
    """Lista com a diferença média entre frames consecutivos (YAVG do tblend)."""
    cod, out, err = rodar([
        "ffmpeg", "-v", "error", "-i", arquivo, "-vf",
        "scale=320:-2,format=gray,tblend=all_mode=difference,signalstats,"
        "metadata=print:key=lavfi.signalstats.YAVG:file=-",
        "-f", "null", "-",
    ])
    return [float(x) for x in re.findall(r"YAVG=([0-9.]+)", out)]


def aparar_automatico(arquivo, fps, duracao, cortar_inicio, cortar_fim):
    """Calcula quantos segundos cortar no início e no fim por falta de movimento."""
    m = medir_movimento(arquivo)
    if len(m) < int(fps * 2):
        return 0.0, 0.0
    ini = fim = 0.0
    if cortar_inicio:
        janela = m[int(fps * 1): int(fps * 3)] or m
        ref = statistics.median(janela) * AUTO["inicio_fracao_mediana"]
        h = 0
        while h < len(m) and m[h] < ref and h / fps < AUTO["inicio_max_s"]:
            h += 1
        ini = h / fps
    if cortar_fim:
        janela = m[-int(fps * 3):] or m
        ref = statistics.median(janela) * AUTO["fim_fracao_mediana"]
        t = 0
        while t < len(m) and m[-1 - t] < ref and t / fps < AUTO["fim_max_s"]:
            t += 1
        fim = t / fps
    # nunca deixar a cena com menos de 1 segundo
    if duracao - ini - fim < 1.0:
        return 0.0, 0.0
    return ini, fim


def medir_lufs(arquivo):
    cod, out, err = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", arquivo, "-map", "0:a",
                           "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumo = err[err.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[0-9.]+) LUFS", resumo)
    p = re.search(r"Peak:\s+(-?[0-9.]+) dBFS", resumo)
    return (float(i.group(1)) if i else None, float(p.group(1)) if p else None)


def duracao_stream(arquivo, tipo):
    cod, out, err = rodar(["ffprobe", "-v", "error", "-select_streams", tipo,
                           "-show_entries", "stream=duration", "-of", "csv=p=0", arquivo])
    try:
        return float(out.strip().splitlines()[0])
    except (ValueError, IndexError):
        return None


# ----------------------------------------------------------------------------- leitura do estado
def carregar_estado(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


def resolver(base, caminho):
    if not caminho:
        return None
    return caminho if os.path.isabs(caminho) else os.path.normpath(os.path.join(base, caminho))


def preparar_plano(estado, base, formato=None, saida=None):
    """Transforma o estado do projeto num plano de montagem concreto."""
    proj = estado.get("projeto", {})
    mont = estado.get("montagem", {}) or {}
    audio = mont.get("audio", {}) or {}
    formato = formato or proj.get("formato", "9:16")
    if formato not in FORMATOS:
        raise ErroMontagem(f"Formato '{formato}' inválido. Use um destes: {', '.join(FORMATOS)}")
    fps = int(proj.get("fps") or PADRAO["fps"])
    trans_padrao = mont.get("transicao_padrao", PADRAO["transicao_padrao"])
    fusao = float(mont.get("duracao_fusao_s", PADRAO["duracao_fusao_s"]))
    auto_geral = bool(mont.get("auto_aparar", PADRAO["auto_aparar"]))

    todas = sorted(estado.get("cenas", []), key=lambda c: c.get("ordem", 0))
    aprovadas = [c for c in todas if c.get("status") == "aprovada"]
    puladas = [c.get("id") for c in todas if c.get("status") != "aprovada"]
    if not aprovadas:
        raise ErroMontagem("Nenhuma cena com status 'aprovada'. Aprove as cenas no QA antes de montar.")

    cenas = []
    n = len(aprovadas)
    for i, c in enumerate(aprovadas):
        arq = resolver(base, c.get("arquivo_video"))
        if not arq or not os.path.isfile(arq):
            raise ErroMontagem(f"Cena {c.get('id')}: arquivo de vídeo não encontrado ({arq}).")
        info = sondar(arq)
        cm = c.get("montagem", {}) or {}
        ci = float(cm.get("corte_inicio_s", 0) or 0)
        cf = float(cm.get("corte_fim_s", 0) or 0)
        auto = cm.get("auto_aparar", auto_geral)
        origem = "manual" if (ci or cf) else "nenhum"
        if auto:
            # primeira cena guarda o início; última guarda o fim (regra ThreatMind)
            ai, af = aparar_automatico(arq, info["fps"], info["duracao"],
                                       cortar_inicio=(i > 0 and ci == 0),
                                       cortar_fim=(i < n - 1 and cf == 0))
            if ci == 0:
                ci = ai
            if cf == 0:
                cf = af
            origem = "automático" if (ai or af) else origem
        ini, fim = ci, info["duracao"] - cf
        if fim - ini < 0.5:
            raise ErroMontagem(f"Cena {c.get('id')}: cortes deixam a cena com menos de 0,5 s.")
        trans = (cm.get("transicao_entrada") or trans_padrao) if i > 0 else "inicio"
        if trans not in ("corte", "fusao", "inicio"):
            raise ErroMontagem(f"Cena {c.get('id')}: transicao_entrada deve ser 'corte' ou 'fusao'.")
        cenas.append({
            "id": c.get("id"), "arquivo": arq, "info": info, "ini": ini, "fim": fim,
            "dur": fim - ini, "transicao": trans, "origem_corte": origem,
            "usar_audio": bool(cm.get("usar_audio_da_cena", True)) and info["tem_audio"],
            "volume_db": float(cm.get("volume_db", 0) or 0),
        })

    # linha do tempo
    t = 0.0
    for i, c in enumerate(cenas):
        if i == 0:
            c["inicio_na_linha"] = 0.0
        elif c["transicao"] == "fusao":
            f = min(fusao, c["dur"] / 2, cenas[i - 1]["dur"] / 2)
            c["fusao"] = f
            c["inicio_na_linha"] = t - f
        else:
            c["inicio_na_linha"] = t
        t = c["inicio_na_linha"] + c["dur"]
    total = t

    trilha = audio.get("trilha") or {}
    locucao = audio.get("locucao") or {}
    plano = {
        "formato": formato, "largura": FORMATOS[formato][0], "altura": FORMATOS[formato][1],
        "fps": fps, "cenas": cenas, "total": total, "puladas": puladas,
        "enquadramento": mont.get("enquadramento", "preencher"),
        "alvo_lufs": float(audio.get("loudnorm_alvo_lufs", PADRAO["loudnorm_alvo_lufs"])),
        "pico": float(audio.get("pico_maximo_dbtp", PADRAO["pico_maximo_dbtp"])),
        "lra": float(audio.get("lra", PADRAO["lra"])),
        "trilha": resolver(base, trilha.get("arquivo")),
        "trilha_volume_db": float(trilha.get("volume_db", PADRAO["trilha_volume_db"])),
        "trilha_ducking": bool(trilha.get("ducking", True)),
        "locucao": resolver(base, locucao.get("arquivo")),
        "locucao_inicio_s": float(locucao.get("inicio_s", 0) or 0),
        "locucao_volume_db": float(locucao.get("volume_db", PADRAO["locucao_volume_db"])),
        "saida": resolver(base, saida or mont.get("saida") or f"final/comercial_{formato.replace(':', 'x')}.mp4"),
    }
    for chave in ("trilha", "locucao"):
        if plano[chave] and not os.path.isfile(plano[chave]):
            raise ErroMontagem(f"Arquivo de {chave} não encontrado: {plano[chave]}")
    return plano


# ----------------------------------------------------------------------------- filtergraph
def montar_comando(plano, loudnorm_filtro, so_medir=False):
    W, H, fps = plano["largura"], plano["altura"], plano["fps"]
    entradas, fc = [], []
    idx = 0
    for c in plano["cenas"]:
        entradas += ["-i", c["arquivo"]]
        c["idx_v"] = idx
        idx += 1
        if not c["usar_audio"]:
            # cena sem som: silêncio do mesmo tamanho, para a sincronia continuar exata
            entradas += ["-f", "lavfi", "-t", f"{c['info']['duracao']:.3f}",
                         "-i", "anullsrc=r=48000:cl=stereo"]
            c["idx_a"] = idx
            idx += 1
        else:
            c["idx_a"] = c["idx_v"]
    idx_trilha = idx_loc = None
    if plano["trilha"]:
        entradas += ["-stream_loop", "-1", "-i", plano["trilha"]]
        idx_trilha = idx
        idx += 1
    if plano["locucao"]:
        entradas += ["-i", plano["locucao"]]
        idx_loc = idx
        idx += 1

    if plano["enquadramento"] == "caber":
        ajuste = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
                  f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black")
    else:  # "preencher": ocupa a tela toda sem distorcer (corta as sobras)
        ajuste = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"

    # --- imagem
    for i, c in enumerate(plano["cenas"]):
        fc.append(f"[{c['idx_v']}:v]trim=start={c['ini']:.3f}:end={c['fim']:.3f},setpts=PTS-STARTPTS,"
                  f"{ajuste},setsar=1,fps={fps},format=yuv420p,settb=AVTB[v{i}]")
    atual, dur_acum = "v0", plano["cenas"][0]["dur"]
    for i in range(1, len(plano["cenas"])):
        c = plano["cenas"][i]
        saida = f"vx{i}"
        if c["transicao"] == "fusao":
            fc.append(f"[{atual}][v{i}]xfade=transition=fade:duration={c['fusao']:.3f}:"
                      f"offset={dur_acum - c['fusao']:.3f}[{saida}]")
            dur_acum += c["dur"] - c["fusao"]
        else:
            fc.append(f"[{atual}][v{i}]concat=n=2:v=1:a=0[{saida}]")
            dur_acum += c["dur"]
        atual = saida
    fc.append(f"[{atual}]trim=end={plano['total']:.3f},setpts=PTS-STARTPTS[vout]")

    # --- som das cenas (cada pedaço no seu tempo exato; sem acrossfade em cadeia)
    n = len(plano["cenas"])
    rotulos = []
    for i, c in enumerate(plano["cenas"]):
        d = c["dur"]
        filtros = [f"atrim=start={c['ini']:.3f}:end={c['fim']:.3f}", "asetpts=PTS-STARTPTS",
                   "aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo",
                   f"apad=whole_dur={d:.3f}", f"atrim=end={d:.3f}"]
        if c["volume_db"]:
            filtros.append(f"volume={c['volume_db']:.2f}dB")
        if i > 0:
            fi = c.get("fusao", 0.01) if c["transicao"] == "fusao" else 0.01
            filtros.append(f"afade=t=in:st=0:d={fi:.3f}")
        if i < n - 1:
            prox = plano["cenas"][i + 1]
            fo = prox.get("fusao", 0.01) if prox["transicao"] == "fusao" else 0.01
            filtros.append(f"afade=t=out:st={max(0.0, d - fo):.3f}:d={fo:.3f}")
        ms = int(round(c["inicio_na_linha"] * 1000))
        filtros.append(f"adelay={ms}:all=1")
        fc.append(f"[{c['idx_a']}:a]" + ",".join(filtros) + f"[a{i}]")
        rotulos.append(f"[a{i}]")
    total = plano["total"]
    voz = rotulos[:]
    if idx_loc is not None:
        ms = int(round(plano["locucao_inicio_s"] * 1000))
        fc.append(f"[{idx_loc}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                  f"volume={plano['locucao_volume_db']:.2f}dB,adelay={ms}:all=1[loc]")
        voz.append("[loc]")
    fc.append("".join(voz) + f"amix=inputs={len(voz)}:normalize=0:duration=longest,"
              f"apad=whole_dur={total:.3f},atrim=end={total:.3f}[vozbus]")

    if idx_trilha is not None:
        fim_fade = max(0.0, total - 1.5)
        fc.append(f"[{idx_trilha}:a]atrim=end={total:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
                  f"aformat=sample_fmts=fltp:channel_layouts=stereo,volume={plano['trilha_volume_db']:.2f}dB,"
                  f"afade=t=in:d=0.3,afade=t=out:st={fim_fade:.3f}:d=1.5[trilha]")
        if plano["trilha_ducking"]:
            fc.append("[vozbus]asplit=2[vozmix][vozsc]")
            fc.append("[trilha][vozsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[trilhad]")
            fc.append("[vozmix][trilhad]amix=inputs=2:normalize=0:duration=first[premix]")
        else:
            fc.append("[vozbus][trilha]amix=inputs=2:normalize=0:duration=first[premix]")
    else:
        fc.append("[vozbus]anull[premix]")
    fc.append(f"[premix]{loudnorm_filtro},aresample=48000,atrim=end={total:.3f}[aout]")
    if so_medir:
        fc.append("[vout]nullsink")  # na medição do som a imagem é descartada
    return entradas, ";".join(fc)


def normalizar_duas_passadas(plano):
    """1ª passada: mede o som final; 2ª: aplica o loudnorm linear com as medidas."""
    alvo, pico, lra = plano["alvo_lufs"], plano["pico"], plano["lra"]
    medir = f"loudnorm=I={alvo}:TP={pico}:LRA={lra}:print_format=json"
    entradas, fc = montar_comando(plano, medir, so_medir=True)
    cod, out, err = rodar(["ffmpeg", "-hide_banner", "-nostats", "-y", *entradas,
                           "-filter_complex", fc, "-map", "[aout]", "-f", "null", "-"])
    if cod != 0:
        raise ErroMontagem("Falha ao medir o volume (1ª passada):\n" + err[-2500:])
    m = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", err, flags=re.S)
    if not m:
        return f"loudnorm=I={alvo}:TP={pico}:LRA={lra}"  # cai para passada única
    d = json.loads(m[-1])
    if float(d.get("input_i", -70)) <= -70:  # vídeo mudo: não há o que normalizar
        return "anull"
    return (f"loudnorm=I={alvo}:TP={pico}:LRA={lra}:measured_I={d['input_i']}:"
            f"measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:"
            f"measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")


def renderizar(plano):
    os.makedirs(os.path.dirname(plano["saida"]) or ".", exist_ok=True)
    filtro_ln = normalizar_duas_passadas(plano)
    entradas, fc = montar_comando(plano, filtro_ln)
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", *entradas, "-filter_complex", fc,
           "-map", "[vout]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-r", str(plano["fps"]), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", plano["saida"]]
    cod, out, err = rodar(cmd)
    if cod != 0:
        raise ErroMontagem("O ffmpeg falhou na montagem:\n" + err[-3000:])
    return verificar(plano)


def verificar(plano):
    arq = plano["saida"]
    info = sondar(arq)
    dv, da = duracao_stream(arq, "v:0"), duracao_stream(arq, "a:0")
    lufs, pico = medir_lufs(arq)
    dif = abs((dv or 0) - (da or 0))
    rel = {
        "arquivo": arq, "formato": plano["formato"],
        "resolucao": f"{info['largura']}x{info['altura']}", "fps": round(info["fps"], 2),
        "duracao_esperada_s": round(plano["total"], 2),
        "duracao_video_s": round(dv or 0, 2), "duracao_audio_s": round(da or 0, 2),
        "diferenca_audio_video_s": round(dif, 3),
        "volume_lufs": lufs, "pico_dbfs": pico,
        "cenas": [{"id": c["id"], "corte_inicio_s": round(c["ini"], 2),
                   "corte_fim_s": round(c["info"]["duracao"] - c["fim"], 2),
                   "origem_corte": c["origem_corte"], "transicao": c["transicao"]}
                  for c in plano["cenas"]],
        "cenas_puladas_nao_aprovadas": plano["puladas"],
    }
    problemas = []
    if dif >= 0.1:
        problemas.append(f"som e imagem diferem {dif:.2f} s (limite 0,1 s)")
    if abs((dv or 0) - plano["total"]) > 0.15:
        problemas.append(f"duração {dv:.2f} s diferente da esperada {plano['total']:.2f} s")
    if (info["largura"], info["altura"]) != (plano["largura"], plano["altura"]):
        problemas.append("resolução diferente da pedida")
    if lufs is not None and lufs > -60 and abs(lufs - plano["alvo_lufs"]) > 1.5:
        problemas.append(f"volume {lufs} LUFS fora do alvo {plano['alvo_lufs']} ± 1,5")
    rel["aprovado"] = not problemas
    rel["problemas"] = problemas
    return rel


def descrever(plano):
    linhas = [f"Formato {plano['formato']} ({plano['largura']}x{plano['altura']}), {plano['fps']} fps, "
              f"duração final prevista {plano['total']:.2f} s"]
    for c in plano["cenas"]:
        linhas.append(f"  - {c['id']}: {c['ini']:.2f}s → {c['fim']:.2f}s (corte {c['origem_corte']}), "
                      f"entra com {c['transicao']} em {c['inicio_na_linha']:.2f}s, "
                      f"som {'da cena' if c['usar_audio'] else 'silêncio'}")
    if plano["puladas"]:
        linhas.append(f"  (cenas não aprovadas, fora da montagem: {', '.join(map(str, plano['puladas']))})")
    linhas.append(f"  trilha: {plano['trilha'] or '—'} | locução: {plano['locucao'] or '—'} | "
                  f"volume alvo {plano['alvo_lufs']} LUFS, pico {plano['pico']} dBTP")
    linhas.append(f"  saída: {plano['saida']}")
    return "\n".join(linhas)


def atualizar_estado(caminho, estado, relatorio):
    estado.setdefault("montagem", {})["resultado"] = {**relatorio, "montado_em": datetime.now().isoformat(timespec="seconds")}
    cp = estado.setdefault("checkpoint", {})
    cp["fase_atual"] = "6-montagem"
    cp["proxima_acao"] = ("Mostrar o vídeo final ao dono para aprovação." if relatorio["aprovado"]
                          else "Corrigir os problemas da verificação e montar de novo.")
    cp["atualizado_em"] = datetime.now().isoformat(timespec="seconds")
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)
    os.replace(tmp, caminho)  # gravação atômica: nunca corrompe o checkpoint


# ----------------------------------------------------------------------------- autoteste
def autoteste():
    """Gera 3 clipes sintéticos (um sem som, um com início parado, tamanhos diferentes),
    monta em 9:16 com corte + fusão + trilha + locução e confere o resultado."""
    exigir_ffmpeg()
    pasta = tempfile.mkdtemp(prefix="autoteste_montagem_")
    try:
        def gerar(args):
            p = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], cwd=pasta,
                               capture_output=True, text=True)
            if p.returncode != 0:
                raise ErroMontagem(p.stderr)
        os.makedirs(os.path.join(pasta, "cenas"))
        # c01: 16:9 com som, 4 s
        gerar(["-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=24:duration=4",
               "-f", "lavfi", "-i", "sine=frequency=440:duration=4:sample_rate=44100",
               "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "cenas/c01.mp4"])
        # c02: começa 0,8 s parado (para testar o corte automático) e SEM som
        gerar(["-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=24:duration=3.2",
               "-vf", "tpad=start_duration=0.8:start_mode=clone", "-an",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "cenas/c02.mp4"])
        # c03: 4:3 a 30 fps, com som mais baixo
        gerar(["-f", "lavfi", "-i", "smptehdbars=size=960x720:rate=30:duration=4",
               "-f", "lavfi", "-i", "sine=frequency=660:duration=4:sample_rate=48000",
               "-af", "volume=-12dB", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "cenas/c03.mp4"])
        gerar(["-f", "lavfi", "-i", "anoisesrc=d=3:c=pink:a=0.2", "trilha.wav"])
        gerar(["-f", "lavfi", "-i", "sine=frequency=220:duration=2", "locucao.wav"])
        estado = {
            "versao_schema": "1.0",
            "projeto": {"nome": "autoteste", "formato": "9:16", "fps": 30},
            "cenas": [
                {"id": "c01", "ordem": 1, "status": "aprovada", "arquivo_video": "cenas/c01.mp4",
                 "montagem": {"corte_fim_s": 0.3}},
                {"id": "c02", "ordem": 2, "status": "aprovada", "arquivo_video": "cenas/c02.mp4",
                 "montagem": {"transicao_entrada": "fusao", "auto_aparar": True}},
                {"id": "c03", "ordem": 3, "status": "aprovada", "arquivo_video": "cenas/c03.mp4",
                 "montagem": {"transicao_entrada": "corte"}},
                {"id": "c04", "ordem": 4, "status": "reprovada", "arquivo_video": "cenas/nao_existe.mp4"},
            ],
            "montagem": {"transicao_padrao": "corte", "duracao_fusao_s": 0.25,
                         "audio": {"loudnorm_alvo_lufs": -14, "pico_maximo_dbtp": -1.5,
                                   "trilha": {"arquivo": "trilha.wav", "volume_db": -16, "ducking": True},
                                   "locucao": {"arquivo": "locucao.wav", "inicio_s": 1.0}},
                         "saida": "final/teste_9x16.mp4"},
            "checkpoint": {},
        }
        caminho = os.path.join(pasta, "storyboard_estado.json")
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)
        plano = preparar_plano(estado, pasta)
        print(descrever(plano))
        rel = renderizar(plano)
        atualizar_estado(caminho, estado, rel)
        print(json.dumps(rel, ensure_ascii=False, indent=2))
        c2 = next(c for c in rel["cenas"] if c["id"] == "c02")
        checagens = {
            "vídeo final existe": os.path.isfile(rel["arquivo"]),
            "resolução 1080x1920": rel["resolucao"] == "1080x1920",
            "som = imagem (< 0,1 s)": rel["diferenca_audio_video_s"] < 0.1,
            "volume perto de -14 LUFS": rel["volume_lufs"] is not None and abs(rel["volume_lufs"] + 14) <= 1.5,
            "corte automático tirou o início parado da c02": c2["corte_inicio_s"] >= 0.5,
            "cena reprovada ficou de fora": rel["cenas_puladas_nao_aprovadas"] == ["c04"],
            "checkpoint gravado": carregar_estado(caminho)["checkpoint"].get("fase_atual") == "6-montagem",
            "verificação aprovada": rel["aprovado"],
        }
        print("\nAUTOTESTE:")
        for nome, ok in checagens.items():
            print(f"  [{'OK' if ok else 'FALHA'}] {nome}")
        return 0 if all(checagens.values()) else 1
    finally:
        shutil.rmtree(pasta, ignore_errors=True)


# ----------------------------------------------------------------------------- principal
def main(argv=None):
    ap = argparse.ArgumentParser(description="Monta o vídeo final a partir do storyboard_estado.json.")
    ap.add_argument("--estado", help="caminho do storyboard_estado.json")
    ap.add_argument("--formato", choices=list(FORMATOS), help="força o formato (padrão: o do projeto)")
    ap.add_argument("--saida", help="caminho do MP4 final (padrão: montagem.saida)")
    ap.add_argument("--simular", action="store_true", help="só mostra o plano, sem renderizar")
    ap.add_argument("--atualizar-estado", action="store_true", help="grava o resultado e o checkpoint no JSON")
    ap.add_argument("--autoteste", action="store_true", help="roda um teste sintético numa pasta temporária")
    a = ap.parse_args(argv)
    try:
        if a.autoteste:
            return autoteste()
        if not a.estado:
            ap.error("informe --estado storyboard_estado.json (ou use --autoteste)")
        exigir_ffmpeg()
        caminho = os.path.abspath(a.estado)
        estado = carregar_estado(caminho)
        plano = preparar_plano(estado, os.path.dirname(caminho), a.formato, a.saida)
        print(descrever(plano))
        if a.simular:
            return 0
        rel = renderizar(plano)
        print(json.dumps(rel, ensure_ascii=False, indent=2))
        if a.atualizar_estado:
            atualizar_estado(caminho, estado, rel)
        print("PRONTO:" if rel["aprovado"] else "ATENÇÃO, revise:", rel["arquivo"])
        for p in rel["problemas"]:
            print("  -", p)
        return 0 if rel["aprovado"] else 2
    except ErroMontagem as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
