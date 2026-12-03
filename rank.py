"""Que noticias importan mas.

1. Junta las noticias que hablan del mismo tema aunque el titular sea distinto.
2. Suma el peso de los medios que lo cuentan (Reuters o la BBC pesan mas que un blog).
3. Sube lo que afecta a mucha gente y baja lo menor (notas de prensa, rumores, apps...).
4. Elige las 15 esenciales: it["pick"] = 1..15.

Solo libreria estandar.
"""
import math
import re
from collections import Counter
from datetime import datetime

PICKS = 15
PER_SECTION = 4
MAX_PAPERS = 1
MAX_RELEASES = 1
MAX_COMPANY = 2        # una empresa con mal dia no llena la lista
SAME_TOPIC = 0.24      # parecido minimo para contar dos titulares como la misma noticia
NEAR_TOPIC = 0.16      # parecido desde el que dos esenciales serian repetitivas

# Nombres distintos del mismo medio.
ALIAS = {"Bloomberg.com": "Bloomberg", "CNBC Tech": "CNBC", "WSJ": "The Wall Street Journal", "WIRED": "Wired",
         "ZDNet": "ZDNET", "BBC Technology": "BBC", "BBC News": "BBC", "AP": "AP News",
         "MIT Tech Review IA": "MIT Technology Review", "Show HN": "Hacker News"}

# Peso editorial 1-5: alcance del medio y redaccion propia. Es una decision, no un dato; se publica en la web.
WEIGHT = {
    5: ["Reuters", "AP News", "BBC", "Bloomberg", "The New York Times", "Financial Times", "The Wall Street Journal",
        "The Guardian", "The Washington Post", "The Economist"],
    4: ["CNBC", "NPR", "Nikkei Asia", "Axios", "Wired", "Fortune", "The Information", "MIT Technology Review", "ABC News", "CBS News",
        "NBC News", "CNN", "Politico", "The Atlantic"],
    3: ["The Verge", "Ars Technica", "TechCrunch", "The Register", "Forbes", "Business Insider", "VentureBeat",
        "South China Morning Post", "404 Media", "Rest of World", "New Scientist", "IEEE Spectrum",
        "CyberScoop", "Schneier on Security", "Google DeepMind", "Platformer", "BleepingComputer", "Krebs on Security", "The Record", "OpenAI News",
        "Google AI Blog", "Cloudflare Blog"],
    1: ["Hacker News", "Lobsters", "HF Daily Papers", "arXiv cs.AI", "arXiv cs.CR", "Hackaday", "HotHardware",
        "Notebookcheck", "Android Authority", "9to5Mac", "9to5Google", "PC Gamer", "Import AI", "Latent Space", "MacRumors", "Rust Blog", "Kubernetes Blog", "Pragmatic Engineer"],
}
_WEIGHT = {name: w for w, names in WEIGHT.items() for name in names}

MINOR = re.compile(
    r"^\(pr\)|\bshow hn\b|\b(hands-on|review|wrapped|wallpapers?|calculator|app icon|emoji|beta \d|pixel fixes|watch faces?|"
    r"playstation|xbox|nintendo|slay the spire|gta|game engine|guitar|usb dac|unit conversions?|best \w+ (of|for)|"
    r"podcast|newsletter|central bank|school phone|wall street|stock market|ai trade|beta|\[ainews\]|yikes|surprise appearance|jokes|buffett|bank of america|what you need to know|affair|girlfriend|boyfriend|divorce|outfit|weekly roundup|week in review|here's how|how i|my favou?rite|val kilmer|tv show|movie|film)\b", re.I)
COMPANY = re.compile(r"\b(nvidia|apple|google|microsoft|amazon|meta|openai|anthropic|tesla|intel|amd|samsung)\b", re.I)
RUMOUR = re.compile(r"\b(tipster|leak(s|ed)?|rumou?r(s|ed)?|allegedly|could get|might get|may get|watered-down)\b", re.I)
# movimientos de bolsa y columnas: cuentan, pero menos que el hecho que los causa
STOCK = re.compile(r"\b(stock|shares|rally|etf|nasdaq|s&p|bearish|bullish|analysts?|selloff|buybacks?)\b", re.I)
IMPACT = re.compile(
    r"\b(urgent|emergency|zero-day|actively exploited|breach(es|ed)?|outage|ransomware|encryption|post-quantum|"
    r"antitrust|ban(s|ned)?|fine[sd]?|lawsuit|subpoenas?|senate|congress|regulators?|export controls?|"
    r"acquir(e|es|ed)|acquisition|lays? off|layoffs|ipo|critical (flaw|vulnerability)|warn(s|ed|ing)?)\b", re.I)

_STOP = set("""the a an of to in on for and or with is are at by from as its it this that new how why what who after over
into your you our will can could may more most about says said say not but has have had be been their they his her
than just up out off now first amid via use uses using get gets make makes inside against""".split())
_SAME = {"cryptography": "encrypt", "cryptographic": "encrypt", "crypto-graphy": "encrypt", "encryption": "encrypt",
         "pqc": "quantum", "quantum-safe": "quantum", "quantum-resistant": "quantum", "post-quantum": "quantum",
         "postquantum": "quantum", "agencies": "agency", "executive": "ceo", "chief": "ceo"}


def canon(name):
    return ALIAS.get(name, name)


def weight(name):
    return _WEIGHT.get(canon(name), 1 if name.startswith("GitHub") else 2)


def _words(text):
    out = []
    for w in re.findall(r"[a-z0-9][a-z0-9-]*", text.lower().replace("’", "'").replace("'s", "")):
        for part in ([w] if w in _SAME else w.split("-")):
            part = _SAME.get(part, part)
            if part in _STOP or len(part) < 2:
                continue
            if len(part) > 4 and part.endswith("s") and not part.endswith("ss"):
                part = part[:-1]
            out.append(part)
    return out


def _age_h(it, now):
    return max((now - datetime.fromisoformat(it["date"])).total_seconds() / 3600, 0)


def clusters(items, window_h=40):
    """Como topics(), sin los vectores."""
    return [members for members, _ in topics(items, window_h)]


def similar(a, b):
    dot = sum(x * b.get(w, 0) for w, x in a.items())
    return dot / ((math.sqrt(sum(x * x for x in a.values())) * math.sqrt(sum(x * x for x in b.values()))) or 1)


def topics(items, window_h=40):
    """Pares (noticias, vector). Listas de noticias del mismo tema. Papers y versiones nuevas van siempre solas."""
    docs = []
    df = Counter()
    for it in items:
        c = Counter(_words(it["title"]))
        vec = {w: 2.0 for w in c}
        for w in set(_words(it.get("summary") or "")):
            vec[w] = vec.get(w, 0) + 0.6
        docs.append(vec)
        df.update(set(vec))
    n = max(len(items), 1)
    vecs = []
    for v in docs:
        v = {w: x * math.log((n + 1) / df[w]) for w, x in v.items()}
        size = math.sqrt(sum(x * x for x in v.values())) or 1
        vecs.append({w: x / size for w, x in v.items()})
    order = sorted(range(len(items)), key=lambda i: (-max(weight(s["name"]) for s in items[i]["sources"]), items[i]["date"]))
    groups, index = [], {}
    for i in order:
        it, v = items[i], vecs[i]
        best, best_sim = None, 0.0
        if it.get("kind") not in ("paper", "release"):
            when = datetime.fromisoformat(it["date"])
            # solo grupos que comparten alguna palabra
            near = {g for w in v for g in index.get(w, ())}
            for g in near:
                grp = groups[g]
                if abs((when - grp["when"]).total_seconds()) > window_h * 3600:
                    continue
                dot = sum(x * grp["sum"].get(w, 0) for w, x in v.items())
                size = math.sqrt(sum(x * x for x in grp["sum"].values())) or 1
                if dot / size > best_sim:
                    best, best_sim = g, dot / size
        if best is None or best_sim < SAME_TOPIC:
            groups.append({"sum": dict(v), "when": datetime.fromisoformat(it["date"]), "ids": [i]})
            best = len(groups) - 1
            if it.get("kind") in ("paper", "release"):
                continue
        else:
            grp = groups[best]
            grp["ids"].append(i)
            for w, x in v.items():
                grp["sum"][w] = grp["sum"].get(w, 0) + x
        for w in v:
            index.setdefault(w, set()).add(best)
    return [([items[i] for i in g["ids"]], g["sum"]) for g in groups]


def coverage(members):
    """Medios distintos que cuentan el tema, los de mas peso primero."""
    seen = {}
    for it in members:
        for s in it.get("coverage") or it["sources"]:
            seen.setdefault(canon(s["name"]), {"name": canon(s["name"]), "url": s.get("url", "")})
    return sorted(seen.values(), key=lambda s: -weight(s["name"]))


def story_score(lead, cover, points=0):
    """Peso de los medios (cada uno suma algo menos que el anterior) por el tipo de noticia."""
    s = sum(weight(c["name"]) * 0.92 ** i for i, c in enumerate(cover))
    if lead.get("kind") == "paper":
        return s + min(points / 250, 2)
    s += min(points / 150, 4)
    title = lead["title"]
    if MINOR.search(title):
        s *= 0.35
    if RUMOUR.search(title):
        s *= 0.6
    if STOCK.search(title):
        s *= 0.6
    if IMPACT.search(title):
        s *= 1.3
    return s


def headline_fit(m, v):
    """Cuanto representa este titular a su tema: medio de peso, explicacion y palabras comunes al grupo."""
    title = m["title"]
    return (max(weight(s["name"]) for s in m["sources"]) + (1 if m.get("summary") else 0)
            + 6 * similar(dict.fromkeys(_words(title), 1.0), v)
            - (2 if title[:1] in "'\"‘“" else 0) - (4 if MINOR.search(title) else 0)
            - (2 if STOCK.search(title) else 0) - (2 if m.get("categories") == ["otros"] else 0))


def rank(items, now):
    """Escribe en cada noticia: score, coverage (medios del tema) y pick (1..15 si es esencial)."""
    for it in items:
        for k in ("score", "coverage", "pick", "lead"):
            it.pop(k, None)
    leads, vec = [], {}
    for members, v in topics(items):
        recent = [m for m in members if _age_h(m, now) <= 24]
        # titular que representa al tema: de hoy, de un medio de peso y con explicacion
        lead = max(recent or members, key=lambda m: (headline_fit(m, v), m["date"]))
        active = [m for m in members if _age_h(m, now) <= 36]
        cover = coverage([lead] + [m for m in active if m is not lead])
        points = max((m.get("points") or 0) for m in members)
        for m in members:
            m["score"] = round(story_score(m, coverage([m]), m.get("points") or 0) * 0.5 ** (_age_h(m, now) / 36), 2)
        if lead.get("categories") == ["otros"]:
            votes = Counter(c for m in members for c in m["categories"][:1] if c != "otros")
            if votes:
                lead["categories"] = [votes.most_common(1)[0][0]]
        lead["score"] = round(story_score(lead, cover, points) * 0.5 ** (_age_h(lead, now) / 36), 2)
        lead["lead"] = True
        if len(cover) > 1:
            lead["coverage"] = cover
        leads.append(lead)
        vec[id(lead)] = v
    picks = essentials([it for it in leads if _age_h(it, now) <= 24],
                       repeats=lambda a, b: similar(vec[id(a)], vec[id(b)]) >= NEAR_TOPIC)
    for i, it in enumerate(picks, 1):
        it["pick"] = i
    return picks


def essentials(leads, top=PICKS, per_section=PER_SECTION, repeats=None):
    """Las mas importantes, con variedad: tope por seccion, un paper y una version nueva como mucho."""
    per, kinds, out = Counter(), Counter(), []
    for it in sorted(leads, key=lambda x: (x["score"], x["date"]), reverse=True):
        c, k = it["categories"][0], it.get("kind")
        if c == "otros" or per[c] >= per_section:
            continue
        if (k == "paper" and kinds[k] >= MAX_PAPERS) or (k == "release" and kinds[k] >= MAX_RELEASES):
            continue
        if repeats and any(repeats(it, other) for other in out):
            continue
        firms = {x.lower() for x in COMPANY.findall(it["title"])}
        if any(kinds[f] >= MAX_COMPANY for f in firms):
            continue
        kinds.update(firms)
        per[c] += 1
        kinds[k] += 1
        out.append(it)
        if len(out) == top:
            break
    return out
