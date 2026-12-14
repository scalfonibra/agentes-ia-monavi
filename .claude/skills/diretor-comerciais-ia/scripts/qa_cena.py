#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qa_cena.py — Controle de qualidade automático de UMA cena gerada por IA (qualquer gerador).

Mede o que dá para medir com ffmpeg e prepara o material para o olhar do diretor:
  - resolução, duração e fps (reprova se a largura vier menor que 600 px = miniatura);
  - nota SSIM do 1º frame contra a imagem de partida (reprova abaixo do limiar, padrão 0,85);
  - partes paradas (freezedetect) e trechos pretos (blackdetect);
  - folha com 3 frames (início, meio, fim) para conferir identidade, produto, luz, texto e física;
  - último frame em PNG, pronto para a próxima cena (cadeia ou corte).

A nota automática NÃO substitui o olhar: o erro costuma aparecer no meio ou no fim da cena.

Uso:
  python3 qa_cena.py --video tentativas/c03_t1.mp4 --partida frames/c03_partida.png --saida qa/
  python3 qa_cena.py --video cena.mp4 --limiar 0.5      (ação muito rápida)
Sai com código 0 se passou nas checagens automáticas, 2 se reprovou, 1 em erro.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys


def rodar(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def sondar(video):
    cod, out, err = rodar(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                           "stream=width,height,r_frame_rate:format=duration", "-of", "json", video])
    if cod != 0:
        raise RuntimeError(err.strip())
    j = json.loads(out)
    s = j["streams"][0]
    n, d = s.get("r_frame_rate", "30/1").split("/")
    return {"largura": int(s["width"]), "altura": int(s["height"]),
            "fps": round(float(n) / float(d), 2) if float(d) else 0,
            "duracao": float(j["format"]["duration"])}


def ssim_primeiro_frame(video, imagem):
    cod, out, err = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-i", imagem, "-lavfi",
                           "[0]trim=end_frame=1,scale=256:256,format=gray[a];"
                           "[1]scale=256:256,format=gray[b];[a][b]ssim", "-f", "null", "-"])
    m = re.search(r"All:([0-9.]+)", err)
    return float(m.group(1)) if m else None


def paradas_e_pretos(video):
    cod, out, err = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vf",
                           "scale=320:-2,freezedetect=n=0.003:d=0.8,blackdetect=d=0.3:pix_th=0.08",
                           "-an", "-f", "null", "-"])
    paradas, inicio = [], None
    for tipo, t in re.findall(r"freeze_(start|end): ([0-9.]+)", err):
        if tipo == "start":
            inicio = float(t)
        elif inicio is not None:
            paradas.append([round(inicio, 2), round(float(t), 2)])
            inicio = None
    if inicio is not None:
        paradas.append([round(inicio, 2), None])
    pretos = [[float(a), float(b)] for a, b in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", err)]
    return paradas, pretos


def main(argv=None):
    ap = argparse.ArgumentParser(description="QA automático de uma cena.")
    ap.add_argument("--video", required=True)
    ap.add_argument("--partida", help="imagem de partida enviada ao gerador (para a nota SSIM)")
    ap.add_argument("--saida", default="qa", help="pasta para a folha de frames e o relatório")
    ap.add_argument("--limiar", type=float, default=0.85, help="SSIM mínimo (0,5 em ação muito rápida)")
    ap.add_argument("--largura-minima", type=int, default=600)
    a = ap.parse_args(argv)
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ERRO: instale o ffmpeg (Windows: winget install Gyan.FFmpeg; Mac: brew install ffmpeg).", file=sys.stderr)
        return 1
    if not os.path.isfile(a.video):
        print(f"ERRO: vídeo não encontrado: {a.video}", file=sys.stderr)
        return 1
    os.makedirs(a.saida, exist_ok=True)
    nome = os.path.splitext(os.path.basename(a.video))[0]
    info = sondar(a.video)
    rel = {"video": a.video, **info, "problemas": []}

    if info["largura"] < a.largura_minima and info["altura"] < a.largura_minima:
        rel["problemas"].append(f"resolução baixa ({info['largura']}x{info['altura']}): baixe o arquivo em resolução máxima")
    if a.partida:
        s = ssim_primeiro_frame(a.video, a.partida)
        rel["ssim_primeiro_frame"] = s
        if s is None:
            rel["problemas"].append("não consegui calcular o SSIM")
        elif s < a.limiar:
            rel["problemas"].append(f"1º frame diferente da imagem de partida (SSIM {s:.3f} < {a.limiar})")
    paradas, pretos = paradas_e_pretos(a.video)
    rel["partes_paradas_s"], rel["trechos_pretos_s"] = paradas, pretos
    meio = [p for p in paradas if p[0] > 0.5 and (p[1] is None or p[1] < info["duracao"] - 0.5)]
    if meio:
        rel["problemas"].append(f"imagem parada no meio da cena: {meio}")
    if pretos:
        rel["problemas"].append(f"trechos pretos: {pretos}")

    # 3 frames + último frame
    tempos = {"inicio": 0.0, "meio": info["duracao"] / 2, "fim": max(0.0, info["duracao"] - 0.15)}
    frames = []
    for rot, t in tempos.items():
        f = os.path.join(a.saida, f"{nome}_{rot}.png")
        rodar(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", f])
        frames.append(f)
    folha = os.path.join(a.saida, f"{nome}_folha.jpg")
    cod, _, err = rodar(["ffmpeg", "-v", "error", "-y", *sum([["-i", f] for f in frames], []),
                         "-filter_complex", "[0]scale=-2:480[a];[1]scale=-2:480[b];[2]scale=-2:480[c];[a][b][c]hstack=3",
                         "-frames:v", "1", folha])
    rel["folha_para_olhar"] = folha if cod == 0 else None
    ultimo = os.path.join(a.saida, f"{nome}_ultimo.png")
    rodar(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", a.video, "-frames:v", "1", ultimo])
    rel["ultimo_frame"] = ultimo if os.path.isfile(ultimo) else None
    for f in frames:
        os.remove(f)

    rel["aprovado_automatico"] = not rel["problemas"]
    rel["proximo_passo"] = ("Olhe a folha e dê nota 0–10 em identidade, produto, luz/cor, texto indevido, "
                            "gente nova, física e apetite. Qualquer nota < 7 = reprovar." if rel["aprovado_automatico"]
                            else "Reprovada no automático: registre o motivo no estado e gere de novo (máx. 3 tentativas).")
    with open(os.path.join(a.saida, f"{nome}_qa.json"), "w", encoding="utf-8") as fh:
        json.dump(rel, fh, ensure_ascii=False, indent=2)
    print(json.dumps(rel, ensure_ascii=False, indent=2))
    return 0 if rel["aprovado_automatico"] else 2


if __name__ == "__main__":
    sys.exit(main())
