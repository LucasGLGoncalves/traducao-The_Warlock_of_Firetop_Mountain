"""Extrai os textos em ingles da SUA copia do jogo.

uso: python extrair.py "C:/.../The Warlock of Firetop Mountain" [pasta_saida]

Gera pasta_saida/ com livro, meta, config, interface e nomes. Nao publique esses
arquivos: eles contem o texto original do jogo.
"""
import os, sys
from comum import *

jogo = Jogo(sys.argv[1])
saida = sys.argv[2] if len(sys.argv) > 2 else "original"
os.makedirs(saida, exist_ok=True)


def gravar(nome, linhas):
    with open(os.path.join(saida, nome), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas) + "\n")
    print(f"{nome}: {len(linhas)} linhas")


b = ler_json(open(os.path.join(jogo.pasta, LIVRO), encoding="utf-8-sig").read())
vistos, linhas = {}, []
for secao, r, k in textos_do_livro(b):
    s = r[k]
    if visivel(s) and s not in vistos:
        vistos[s] = len(vistos)
        linhas.append(f"{vistos[s]}|{esc(s)}")
gravar("livro.txt", linhas)

linhas = []
for i, x in enumerate(b["meta"]):
    if x["type"] in ("hidden", "persistent") and "negativeHeader" not in x:
        continue
    for f in CAMPOS_META:
        if visivel(x.get(f)):
            linhas.append(f"{i}.{f}|{esc(x[f])}")
    for j, s in enumerate(x.get("monologues", [])):
        linhas.append(f"{i}.m{j}|{esc(s)}")
gravar("meta.txt", linhas)
gravar("config.txt", [f"{k}|{esc(v)}" for k, v in b["engineConfig"].items() if visivel(v)])

ui, nomes = {}, {}
for arq in ARQUIVOS:
    env = UnityPy.load(os.path.join(jogo.dados, arq))
    for o, c, nos in jogo.objetos(env):
        if c == "TextAsset":
            continue
        if c == "TextMesh":
            ui[o.read_typetree()["m_Text"]] = 1
            continue
        t = o.read_typetree(nodes=nos)
        if c == "UnityEngine.UI.Text":
            ui[t["m_Text"]] = 1
        elif c == "GBChallengeData":
            for k in ("header", "can_escape_message", "description"):
                nomes[t.get(k)] = 1
            for e in t["enemies"]:
                for k in ("name", "appear_message", "no_vulnerability_message"):
                    nomes[e.get(k)] = 1
            for e in t["pickup_objects"]:
                nomes[e.get("pickup_message")] = 1
        else:
            for k in CLASSES[c]:
                nomes[t.get(k)] = 1
gravar("interface.txt", [f"{esc(s)}|" for s in ui if visivel(s)])
gravar("nomes.txt", [f"{esc(s)}|" for s in nomes if visivel(s)])
