"""Aplica uma traducao sobre a SUA copia ORIGINAL do jogo, sem altera-la.

uso: python montar.py "C:/.../The Warlock of Firetop Mountain" ../traducao/pt-BR [pasta_saida]

Os arquivos traduzidos saem em pasta_saida/, na mesma estrutura do jogo.
"""
import difflib, os, subprocess, sys
from comum import *

aqui = os.path.dirname(os.path.abspath(__file__))
jogo, trad = Jogo(sys.argv[1]), sys.argv[2]
saida = sys.argv[3] if len(sys.argv) > 3 else "saida"
L = {n: ler(os.path.join(trad, n + ".txt")) for n in ("livro", "meta", "config", "interface", "nomes")}
NM, UI = L["nomes"], L["interface"]
os.makedirs(os.path.join(saida, "Documents"), exist_ok=True)
os.makedirs(os.path.join(saida, DADOS, "Managed"), exist_ok=True)

# ---- livro
original = open(os.path.join(jogo.pasta, LIVRO), encoding="utf-8-sig").read()
b = ler_json(original)
assert gravar_json(b) == original, "livro em formato inesperado (ja traduzido por outra ferramenta?)"
T, faltam, n = {}, [], 0
vistos = set()
for _, r, k in textos_do_livro(b):
    s = r[k]
    if visivel(s) and s not in vistos:
        vistos.add(s)
        v = L["livro"].get(str(n))
        n += 1
        if v:
            T[s] = s[:len(s) - len(s.lstrip())] + v.strip() + s[len(s.rstrip()):]
        else:
            faltam.append(s)
print(f"livro: {len(T)} de {n} trechos traduzidos")


def aplicar(b, extra=None, meta=None):
    for _, r, k in textos_do_livro(b):
        s = r[k]
        r[k] = T.get(s) or (extra or {}).get(s) or s
    for k, v in b.items():
        if k.startswith("section"):
            for e in v:
                val = e.get("value")
                if isinstance(val, dict) and isinstance(val.get("enemies"), list):
                    for en in val["enemies"]:
                        if en.get("name") in NM:
                            en["name"] = NM[en["name"]]
    for k, v in L["config"].items():
        if k in b["engineConfig"]:
            b["engineConfig"][k] = v
    M = {} if meta is None else meta
    for i, x in enumerate(b["meta"]):
        if meta is not None and x.get("type") in ("hidden", "persistent"):
            continue
        for f in CAMPOS_META:
            if meta is None:
                v = L["meta"].get(f"{i}.{f}")
                if v:
                    M[(f, x[f])] = v
                    x[f] = v
            elif (f, x.get(f)) in M:
                x[f] = M[(f, x[f])]
        if "monologues" in x:
            for j, s in enumerate(x["monologues"]):
                v = L["meta"].get(f"{i}.m{j}") if meta is None else M.get(("m", s))
                if v:
                    M[("m", s)] = v
                    x["monologues"][j] = v
    return M


meta = aplicar(b)
with open(os.path.join(saida, LIVRO), "w", encoding="utf-8", newline="") as f:
    f.write(gravar_json(b))


def livro_interno(texto):
    """Copia mais antiga do livro, dentro do jogo; usada se Documents nao existir."""
    c = ler_json(texto)
    extra, chaves = {}, list(T)
    for _, r, k in textos_do_livro(c):
        s = r[k]
        if visivel(s) and s not in T and s not in extra and len(s) > 30:
            p = difflib.get_close_matches(s, chaves, 1, 0.9)
            if p:
                extra[s] = T[p[0]]
    aplicar(c, extra, meta)
    return gravar_json(c)


# ---- assets
AJUSTE = {k: set(v) for k, v in json.load(open(os.path.join(aqui, "ajuste_letra.json"))).items()}
for arq in ARQUIVOS:
    env = UnityPy.load(os.path.join(jogo.dados, arq))
    af, mudou = env.objects[0].assets_file, 0
    for o, c, nos in jogo.objetos(env):
        if c == "TextAsset":
            d = o.read()
            if d.m_Name == LIVRO_INTERNO:
                d.m_Script = livro_interno(d.m_Script)
                d.save()
                mudou += 1
            continue
        if c == "TextMesh":
            t = o.read_typetree()
            if t["m_Text"] in UI:
                t["m_Text"] = UI[t["m_Text"]]
                o.save_typetree(t)
                mudou += 1
            continue
        bruto = o.get_raw_data()
        t = o.read_typetree(nodes=nos, check_read=True)
        n = 0
        if c == "GBChallengeData":
            alvos = [(t, k) for k in ("header", "can_escape_message", "description")]
            alvos += [(e, k) for e in t["enemies"] for k in ("name", "appear_message", "no_vulnerability_message")]
            alvos += [(e, "pickup_message") for e in t["pickup_objects"]]
        else:
            alvos = [(t, k) for k in CLASSES[c]]
        D = UI if c == "UnityEngine.UI.Text" else NM
        for r, k in alvos:
            if D.get(r.get(k)):
                r[k] = D[r[k]]
                n += 1
        if c == "UnityEngine.UI.Text" and o.path_id in AJUSTE.get(arq, ()) and not t["m_FontData"]["m_BestFit"]:
            fd = t["m_FontData"]  # reduz a letra se o texto nao couber
            fd["m_BestFit"], fd["m_MinSize"], fd["m_MaxSize"] = True, min(8, fd["m_FontSize"]), fd["m_FontSize"]
            n += 1
        if n:
            o.save_typetree(o.read_typetree(nodes=nos), nodes=nos)
            assert o.get_raw_data() == bruto, f"{arq}: objeto {o.path_id} nao regrava igual"
            o.save_typetree(t, nodes=nos)
            mudou += 1
    with open(os.path.join(saida, DADOS, arq), "wb") as f:
        f.write(af.save())
    print(f"{arq}: {mudou} objetos alterados")

# ---- codigo
subprocess.check_call(["dotnet", "run", "--project", os.path.join(aqui, "dll"), "--",
                       os.path.join(jogo.dados, "Managed", "Assembly-CSharp.dll"),
                       os.path.join(saida, DADOS, "Managed", "Assembly-CSharp.dll"),
                       os.path.join(jogo.dados, "Managed"),
                       os.path.join(trad, "codigo.txt"), os.path.join(trad, "palavras.txt")])
print("Pronto:", saida)
