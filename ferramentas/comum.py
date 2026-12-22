"""Funcoes usadas por extrair.py e montar.py."""
import json, os, re, struct, sys, glob
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

DADOS = "The Warlock of Firetop Mountain_Data"
LIVRO = "Documents/paxau.warlockoffiretopmountain03_external.txt"
LIVRO_INTERNO = "paxau.warlockoffiretopmountain"
ARQUIVOS = ["level1", "level2", "level3", "level4", "level5", "level6", "level8", "level27",
            "resources.assets", "sharedassets2.assets", "sharedassets3.assets"]
CAMPOS_META = ("name", "desc", "description", "positiveHeader", "negativeHeader")
# classe -> campos de texto que aparecem na tela
CLASSES = {
    "UnityEngine.UI.Text": ("m_Text",), "GBAction": ("display_name",),
    "OrianaRewriteOwnSkill": ("display_name",), "MiniatureLocation": ("mmMap_locName",),
    "SelectMiniatureGroup": ("group_name",), "BestiaryGroup": ("group_name",),
    "MapMiniature": ("miniature_name", "hero_name"), "GBChallengeData": (),
}
esc = lambda s: s.replace("\r", "\\r").replace("\n", "\\n")
unesc = lambda s: s.replace("\\n", "\n").replace("\\r", "\r")


def ler(caminho):
    """Le um arquivo 'chave|texto' por linha."""
    d = {}
    for n, l in enumerate(open(caminho, encoding="utf-8"), 1):
        l = l.rstrip("\n")
        if not l or l.startswith("##"):
            continue
        if "|" not in l:
            sys.exit(f"{caminho}:{n}: linha sem '|': {l[:60]}")
        k, v = l.split("|", 1)
        d[unesc(k)] = unesc(v)
    return d


def ler_json(texto):
    return json.loads(texto, strict=False)


def gravar_json(b):
    return json.dumps(b, ensure_ascii=False, separators=(",", ":"))


def textos_do_livro(b):
    """Percorre (recipiente, chave) de cada texto visivel do livro, em ordem."""
    for k, v in b.items():
        if not k.startswith("section"):
            continue
        for e in v:
            t, val = e.get("type"), e.get("value")
            if t in ("text", "mapText", "mapLinkText"):
                yield k, e, "value"
            elif isinstance(val, dict):
                for f in ("link", "description", "title"):
                    if isinstance(val.get(f), str) and "gogogo" not in val[f].lower():
                        yield k, val, f


def visivel(s):
    return isinstance(s, str) and re.search("[A-Za-z]", s) is not None


class Jogo:
    def __init__(self, pasta):
        self.pasta = pasta
        self.dados = os.path.join(pasta, DADOS)
        if not os.path.isdir(self.dados):
            sys.exit("Pasta do jogo invalida: " + pasta)
        self._scripts = {}
        self._ger = None

    @property
    def gerador(self):
        if self._ger is None:
            self._ger = TypeTreeGenerator("5.5.2f1", "AssetStudio")
            nome = os.path.basename
            dlls = sorted(glob.glob(os.path.join(self.dados, "Managed", "*.dll")),
                          key=lambda p: (nome(p) != "mscorlib.dll", not nome(p).startswith("System"),
                                         not nome(p).startswith("Unity"), p))
            for d in dlls:
                self._ger.load_dll(open(d, "rb").read())
        return self._ger

    def _mapa(self, nome):
        nome = os.path.basename(nome)
        if nome not in self._scripts:
            m, p = {}, os.path.join(self.dados, nome)
            if os.path.exists(p):
                for o in UnityPy.load(p).objects:
                    if o.type.name == "MonoScript":
                        d = o.read()
                        m[o.path_id] = (d.m_AssemblyName,
                                        (d.m_Namespace + "." if d.m_Namespace else "") + d.m_ClassName)
            self._scripts[nome] = m
        return self._scripts[nome]

    def classe(self, o):
        fid, pid = struct.unpack_from("<iq", o.get_raw_data(), 16)
        f = o.assets_file
        return self._mapa(f.name if fid == 0 else f.externals[fid - 1].path).get(pid)

    def objetos(self, env):
        """(objeto, classe, nos) de cada componente que guarda texto."""
        for o in list(env.objects):
            if o.type.name == "MonoBehaviour":
                s = self.classe(o)
                if s and s[1] in CLASSES:
                    yield o, s[1], self.gerador.get_nodes_up(*s)
            elif o.type.name in ("TextMesh", "TextAsset"):
                yield o, o.type.name, None
