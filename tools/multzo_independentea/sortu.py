"""500 bikoteko multzo independentea (0.4.2 aurretik). Biltegitik kanpo: BDBko testuingurua dauka.

Irteerak: hautagaiak.json (gakoa: geruza, zatiketa, familia, iturria, iragarpena) eta orria.json (berrikusteko,
iragarpenik eta geruzarik gabe, ausazko ordenan).
"""
import json, random, sys, itertools
from collections import defaultdict
sys.path.insert(0, "/home/claude/bertsokit/src"); sys.path.insert(0, "/home/claude/bertsokit/tools")
from bertsokit import Lexikoa, morfologia, ahaidetasuna
from bertsokit.errima import oina, errimatzen_dute, _potoa, errimak
from bertsokit.silabak import _garbitu
from ebaluatu import ahapaldi_zerrenda

R = random.Random(20261215)
L = Lexikoa.kargatu("/tmp/ode/lexikoa.json")

# --- Aurreko berrikuspena (baztertu) ---
aurre = json.load(open("/home/claude/bertsokit/docs/datuak/morfologia-berrikuspena-2026-12-15.json"))["bikoteak"]
BAZTER = {frozenset((k["a"].lower(), k["b"].lower())) for k in aurre}

# --- UD lemak (hautaketa-seinale bakarrik; CC BY-NC-SA, ebaluaziorako) ---
UD = defaultdict(set); UPOS = defaultdict(set)
for z in ("train", "dev", "test"):
    for l in open(f"/tmp/ud/eu_bdt-ud-{z}.conllu", encoding="utf-8"):
        p = l.split("\t")
        if len(p) == 10 and p[0].isdigit():
            f = p[1].lower()
            if f.isalpha():
                UD[f].add(p[2].lower()); UPOS[f].add(p[3])

FW = [l.split()[0] for l in open("/tmp/fw/eu_50k.txt", encoding="utf-8") if l.split() and l.split()[0].isalpha()][:30000]
FWS = set(FW)

def lemak(w):
    return {a.lema for a in morfologia(w, L).analisiak} | UD.get(w, set())

# --- BDB errima-bikoteak, testuinguruarekin ---
BDB = {}  # frozenset((a,b)) -> (a, b, lerroa_a, lerroa_b, bukaera_a, bukaera_b)
for fitx in ("corpus/lagina.jsonl", "corpus/independentea.jsonl"):
    for izena, ah in ahapaldi_zerrenda("/home/claude/bertsokit/" + fitx):
        lerroak = ah.splitlines()[1::2]
        e = errimak(lerroak)
        for i, j in itertools.combinations(range(len(e.oinak)), 2):
            oa, ob = e.oinak[i], e.oinak[j]
            if not oa.hitza or not ob.hitza or _potoa(oa, ob) or not errimatzen_dute(lerroak[i], lerroak[j]):
                continue
            ba = f"{oa.aurrekoa} {oa.hitza}" if oa.aurrekoa else oa.hitza
            bb = f"{ob.aurrekoa} {ob.hitza}" if ob.aurrekoa else ob.hitza
            if ba == bb:
                continue
            k = frozenset((ba, bb))
            BDB.setdefault(k, (ba, bb, lerroak[i].strip(), lerroak[j].strip()))
print("BDB bikoteak:", len(BDB), file=sys.stderr)

def rima(a, b):
    return a != b and errimatzen_dute(a, b)

# --- Geruzak ---
G = defaultdict(dict)  # geruza -> gakoa -> hautagaia

def gehitu(geruza, a, b, iturria, tA="", tB=""):
    k = frozenset((a, b))
    if a == b or k in BAZTER or any(k in G[g] for g in G):
        return
    G[geruza][k] = dict(a=a, b=b, iturria=iturria, ta=tA, tb=tB)

DERIB = ["tasun", "keta", "kizun", "keria", "garri", "tzaile", "kuntza", "tsu", "dun", "kide", "gile", "tegi", "dura", "men", "pen", "ezin"]

def deribatua(w):
    for s in DERIB:
        for buk in ("", "a", "ak", "ari", "aren", "an", "ak", "ek", "z", "ko", "rekin"):
            if w.endswith(s + buk) and len(w) - len(s + buk) >= 3:
                return s
    return None

for k, (a, b, la, lb) in BDB.items():
    if " " in a or " " in b:
        hA, hB = a.split()[-1], b.split()[-1]
        if hA == hB:
            gehitu("2_aditzak", a, b, "bdb_laguntzailea", la, lb)
        continue
    la_, lb_ = lemak(a), lemak(b)
    ma, mb = morfologia(a, L), morfologia(b, L)
    ah = ahaidetasuna(a, b, L)
    ups = UPOS[a] | UPOS[b]
    if la_ & lb_ and (ups & {"VERB", "AUX"} or any(x.mota != "izena" for x in ma.analisiak[:1] + mb.analisiak[:1])):
        gehitu("2_aditzak", a, b, "bdb", la, lb)
    elif la_ & lb_:
        gehitu("1_lema_bera", a, b, "bdb", la, lb)
    elif ah.erlazioa in ("elkartu_ondorioztatua", "elkartu_egiaztatua", "osagai_komuna"):
        gehitu("3_elkartu_hautagaia", a, b, "bdb", la, lb)
    elif (a.endswith(b) or b.endswith(a)) and min(len(a), len(b)) >= 3:
        gehitu("4_kate_kointzidentzia", a, b, "bdb", la, lb)
    elif deribatua(a) and deribatua(a) == deribatua(b):
        gehitu("5_atzizki_eratorleak", a, b, "bdb", la, lb)
    elif len(UD.get(a, ())) >= 2 or len(UD.get(b, ())) >= 2 or len({x.lema for x in ma.analisiak}) >= 3 or len({x.lema for x in mb.analisiak}) >= 3:
        gehitu("6_homografoak", a, b, "bdb", la, lb)
    elif (not ma.ezaguna and a not in UD and a not in FWS) or (not mb.ezaguna and b not in UD and b not in FWS):
        gehitu("7_dialektal", a, b, "bdb", la, lb)

# Hiztegitik osatu (testuingururik gabe)
by_lema = defaultdict(list)
for w in set(FW[:20000]) | {w for w in UD if len(w) > 3}:
    for l in UD.get(w, ()):
        by_lema[l].append(w)
for l, ws in by_lema.items():
    ws = sorted(set(ws)); R.shuffle(ws)
    for a, b in itertools.combinations(ws[:12], 2):
        if rima(a, b):
            ups = UPOS[a] | UPOS[b]
            g = "2_aditzak" if ups & {"VERB", "AUX"} else "1_lema_bera" if ups & {"NOUN", "ADJ", "PROPN"} else None
            if g and len(G[g]) < 400:
                gehitu(g, a, b, "ud+fw")
ends = defaultdict(list)
lexw = [w for w in FW[:25000] if len(w) >= 3]
for w in lexw:
    ends[w[-3:]].append(w)
for b in lexw:
    for n in range(3, len(b) - 2):
        a = b[-n:]
        if a in FWS and a != b and rima(a, b):
            ah = ahaidetasuna(a, b, L)
            g = "3_elkartu_hautagaia" if ah.erlazioa in ("elkartu_ondorioztatua", "elkartu_egiaztatua", "osagai_komuna") else "4_kate_kointzidentzia"
            if len(G[g]) < 400:
                gehitu(g, a, b, "fw")
dw = defaultdict(list)
for w in FW[:30000]:
    s = deribatua(w)
    if s: dw[s].append(w)
for s, ws in dw.items():
    R.shuffle(ws)
    for a, b in itertools.combinations(ws[:40], 2):
        if rima(a, b) and len(G["5_atzizki_eratorleak"]) < 400 and not (lemak(a) & lemak(b)):
            gehitu("5_atzizki_eratorleak", a, b, "fw")
homo = [w for w in FW[:20000] if len({x.lema for x in morfologia(w, L).analisiak} | UD.get(w, set())) >= 2]
R.shuffle(homo)
for a in homo[:600]:
    bs = [b for b in ends.get(a[-3:], []) if rima(a, b) and not (lemak(a) & lemak(b))]
    if bs and len(G["6_homografoak"]) < 300:
        gehitu("6_homografoak", a, R.choice(bs), "fw")
for g in sorted(G):
    c = defaultdict(int)
    for v in G[g].values(): c[v["iturria"]] += 1
    print(g, len(G[g]), dict(c), file=sys.stderr)
json.dump({g: list(v.values()) for g, v in G.items()}, open("/home/claude/anotazioa/geruzak.json", "w"), ensure_ascii=False)
