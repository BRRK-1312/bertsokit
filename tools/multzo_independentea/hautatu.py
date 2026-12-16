"""Geruzetatik 500 bikote: familia lexikalak garapen / ebaluazio artean bereizita, hitz bakoitza ≤ 2 aldiz."""
import json, random, sys
from collections import Counter
sys.path.insert(0, "/home/claude/bertsokit/src")
from dataclasses import asdict
from bertsokit import Lexikoa, morfologia, ahaidetasuna
from bertsokit.errima import aberastasun_doitua

R = random.Random(1312)
L = Lexikoa.kargatu("/tmp/ode/lexikoa.json")
G = json.load(open("/home/claude/anotazioa/geruzak.json"))
UD = {}
UPOS = {}
for z in ("train", "dev", "test"):
    for l in open(f"/tmp/ud/eu_bdt-ud-{z}.conllu", encoding="utf-8"):
        p = l.split("\t")
        if len(p) == 10 and p[0].isdigit():
            f = p[1].lower(); UD.setdefault(f, set()).add(p[2].lower()); UPOS.setdefault(f, set()).add(p[3])

KUOTA = {"1_lema_bera": (48, 32), "2_aditzak": (48, 32), "3_elkartu_hautagaia": (48, 32), "4_kate_kointzidentzia": (48, 32),
         "5_atzizki_eratorleak": (36, 24), "6_homografoak": (36, 24), "7_dialektal": (36, 24)}

def hitzak(k):
    return [w for x in (k["a"], k["b"]) for w in x.split()]

def tokenak(k):
    t = set()
    for w in hitzak(k):
        if w in {"da", "du", "naiz", "dira", "zen", "dut", "dute", "gara", "zuen", "dago", "ditu"}:
            continue  # laguntzaileak: ez dira familia
        t.add("w:" + w)
        t |= {"l:" + a.lema for a in morfologia(w, L).analisiak} | {"l:" + l for l in UD.get(w, ())}
    a, b = k["a"], k["b"]
    if " " not in a + b and (a.endswith(b) or b.endswith(a)):
        t.add("w:" + min(a, b, key=len))
    return t

# Hub lemak (familia gisa ez): hautagai askotan agertzen direnak
kont = Counter(t for v in G.values() for k in v for t in tokenak(k) if t.startswith("l:"))
FUNTZIOA = {"izan", "ukan", "edun", "egin", "egon", "esan", "jakin", "bat", "bera", "ber", "dena", "ze", "zer", "ba", "_"}
HUB = {t for t, n in kont.items() if n > 25 and (t[2:] in FUNTZIOA or len(t[2:]) <= 3)}
print("hub lemak:", sorted(h[2:] for h in HUB), file=sys.stderr)

def baliozkoa(k):
    ws = hitzak(k)
    if any(UPOS.get(w) == {"PROPN"} for w in ws):
        return False
    return all(w.isalpha() and len(w) >= 2 for w in ws)

zatia = {}  # tokena -> "D" / "E"
erabilia = Counter()
aukeratuak = {"D": [], "E": []}
for g, (nd, ne) in KUOTA.items():
    v = [k for k in G[g] if baliozkoa(k)]
    R.shuffle(v)
    v.sort(key=lambda k: k["iturria"] == "bdb", reverse=True)  # BDB lehenik (testuinguru erreala)
    if g == "2_aditzak":  # erdia forma jokatuak (AUX) edo laguntzaile-bukaerak
        jok = [k for k in v if k["iturria"] != "bdb" and any("AUX" in UPOS.get(w, ()) for w in hitzak(k))]
        bes = [k for k in v if k not in jok]
        v = [x for p in zip(jok, bes) for x in p] + jok[len(bes):] + bes[len(jok):]
        v = sorted(v, key=lambda k: k["iturria"] == "bdb", reverse=True)
    if g in ("1_lema_bera", "3_elkartu_hautagaia", "5_atzizki_eratorleak"):  # BDB eta hiztegia nahastu
        bdb = [k for k in v if k["iturria"] == "bdb"]; fw = [k for k in v if k["iturria"] != "bdb"]
        v = bdb[: (nd + ne) // 2] + fw + bdb[(nd + ne) // 2:]
    beharra = {"D": nd, "E": ne}
    for k in v:
        if not any(beharra.values()):
            break
        t = tokenak(k) - HUB
        if any(erabilia[w] >= 2 for w in hitzak(k) if len(w) > 3):
            continue
        zs = {zatia[x] for x in t if x in zatia}
        if len(zs) > 1:
            continue
        z = zs.pop() if zs else ("D" if beharra["D"] / max(nd, 1) >= beharra["E"] / max(ne, 1) else "E")
        if beharra[z] == 0:
            continue
        for x in t:
            zatia[x] = z
        for w in hitzak(k):
            erabilia[w] += 1
        beharra[z] -= 1
        aukeratuak[z].append(dict(k, geruza=g, familia=sorted(t)))
    print(g, "falta:", beharra, file=sys.stderr)

# Egiaztapena: familia-tokenik ez bi zatietan
D = {x for k in aukeratuak["D"] for x in k["familia"]}; E = {x for k in aukeratuak["E"] for x in k["familia"]}
print("gainjartzea:", sorted(D & E), file=sys.stderr)

# Iragarpenak (gakoan bakarrik) eta ausazko ordena
gakoa = []
for z, n in (("D", "G"), ("E", "E")):
    R.shuffle(aukeratuak[z])
    for i, k in enumerate(aukeratuak[z], 1):
        ah = ahaidetasuna(k["a"], k["b"], L)
        gakoa.append(dict(id=f"{n}{i:03d}", zatia="garapena" if z == "D" else "ebaluazioa", **k,
                          iragarpena=asdict(ah), aberastasun_doitua=asdict(aberastasun_doitua(k["a"], k["b"], L))))
json.dump(gakoa, open("/home/claude/anotazioa/gakoa.json", "w"), ensure_ascii=False, indent=1)
print(Counter((k["zatia"], k["geruza"]) for k in gakoa), file=sys.stderr)
print(Counter(k["iturria"] for k in gakoa), file=sys.stderr)
