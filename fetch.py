"""Descarga noticias de todas las fuentes, las clasifica, agrupa duplicados
y escribe site/data.json. Solo usa la libreria estandar de Python.

Uso:  python fetch.py
"""
import gzip
import html
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.request import Request, urlopen

from context import add_context, define_terms
from glossary import lookup
from rank import rank, weight
from weekly import update_store
from sources import SOURCES, CATEGORIES, KEYWORDS, BLOCKLIST, GNEWS_ALLOW, NEGATIVE, NEGATIVE_ALL, TIER_INFO, HOME

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

OUT = Path(__file__).parent / "site" / "data.json"
KEEP_HOURS = 72          # historial que se guarda
MAX_PER_SOURCE = 60
UA = "Mozilla/5.0 (compatible; TechPulseBot/1.0; +https://github.com)"

# ---------------------------------------------------------------- descarga

def get(url, timeout=20):
    req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urlopen(req, timeout=timeout) as r:
        raw = r.read()
    return gzip.decompress(raw) if raw[:2] == bytes([0x1F, 0x8B]) else raw   # algunos feeds llegan comprimidos


def strip_html(text, limit=280):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    return text[:limit].rsplit(" ", 1)[0] + "…" if len(text) > limit else text


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child_text(el, *names):
    for c in el:
        if local(c.tag) in names and (c.text or "").strip():
            return c.text.strip()
    return ""


def parse_feed(raw):
    root = ET.fromstring(raw)
    items = []
    for el in root.iter():
        kind = local(el.tag)
        if kind not in ("item", "entry"):
            continue
        title = child_text(el, "title")
        link = ""
        for c in el:
            if local(c.tag) == "link":
                href = c.get("href")
                if href and c.get("rel", "alternate") == "alternate":
                    link = href
                    break
                if (c.text or "").strip():
                    link = c.text.strip()
                    break
        summary = child_text(el, "description", "summary", "content", "encoded")
        date = parse_date(child_text(el, "pubDate", "published", "updated", "date"))
        if title and link:
            items.append({"title": html.unescape(title), "url": link, "summary": strip_html(summary), "date": date})
    return items


def parse_hn(raw):
    items = []
    for h in json.loads(raw).get("hits", []):
        url = h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}"
        items.append({
            "title": h.get("title", ""),
            "url": url,
            "summary": "",
            "date": parse_date(h.get("created_at")),
            "discuss": f"https://news.ycombinator.com/item?id={h['objectID']}",
            "points": h.get("points", 0),
        })
    return items


def first_sentence(text, limit=220):
    text = (text or "").strip()
    if text.lower() in ("comments", "comment", "article url", "read more"):
        return ""  # Lobsters / agregadores: el "resumen" es solo un enlace
    m = re.match(r"(.{20,}?[.!?])(\s|$)", text)
    text = m.group(1) if m else text
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def parse_hf_papers(raw):
    """Hugging Face Daily Papers: papers del dia votados por la comunidad, con resumen IA incluido."""
    items = []
    for d in json.loads(raw):
        p = d.get("paper", {})
        items.append({
            "title": p.get("title") or d.get("title", ""),
            "url": f"https://huggingface.co/papers/{p.get('id')}",
            "summary": first_sentence(p.get("ai_summary") or p.get("summary") or d.get("summary")),
            "date": parse_date(p.get("submittedOnDailyAt") or d.get("publishedAt")),
            "points": p.get("upvotes", 0) * 5,
        })
    return sorted(items, key=lambda x: -x["points"])


PRERELEASE = re.compile(r"(nightly|alpha|beta|preview|prerelease|\brc\d*\b|-rc|\bdev\d*\b|-dev|canary|viable)", re.I)
VERSION = re.compile(r"\bv?\d+\.\d+")


def parse_releases(raw, repo):
    """Releases de GitHub: solo la ultima version estable de cada repo."""
    for it in parse_feed(raw):
        if PRERELEASE.search(it["title"]) or not VERSION.search(it["title"]):
            continue
        name = repo.split("/")[-1]
        title = it["title"].strip()
        it["title"] = title if name.lower() in title.lower() else f"{name} {title}"
        notes = re.sub(r"^(what'?s changed|changelog|release notes|highlights)\s*:?\s*", "", it["summary"], flags=re.I)
        it["summary"] = first_sentence(notes) if notes else f"Nueva versión estable de {repo}."
        return [it]
    return []


def fetch_source(src):
    t0 = time.time()
    try:
        raw = get(src["url"])
        if src["type"] == "hn":
            items = parse_hn(raw)
        elif src["type"] == "hfpapers":
            items = parse_hf_papers(raw)
        elif src["type"] == "release":
            items = parse_releases(raw, src["repo"])
        else:
            items = parse_feed(raw)
            for it in items:
                it["summary"] = first_sentence(it["summary"], 260)
        items = items[: src.get("limit", MAX_PER_SOURCE)]
        for it in items:
            it["source"] = src["name"]
            it["via"] = src["name"]
            it["hint"] = src.get("hint")
            # Google News pone " - Medio" al final del titulo
            if src["url"].startswith("https://news.google.com"):
                if " - " in it["title"]:
                    it["title"], medio = it["title"].rsplit(" - ", 1)
                    it["source"] = medio.strip()
                it["summary"] = ""
        if src["url"].startswith("https://news.google.com"):
            items = [it for it in items if it["source"] in GNEWS_ALLOW]
        print(f"  ok   {src['name']:<32} {len(items):>3} items  {time.time()-t0:.1f}s")
        return items
    except Exception as e:  # una fuente caida no debe romper el resto
        print(f"  FAIL {src['name']:<32} {type(e).__name__}: {e}", file=sys.stderr)
        return None

# ---------------------------------------------------------------- idioma

# Palabras muy frecuentes en español/portugués que casi nunca salen en un titular en inglés.
_NOT_EN = set("""
el la los las del que con para por una unos unas pero como más está están este esta estos sus muy sin sobre
cuando también porque hasta desde según puede nuevo nueva ahora años qué cómo dónde así ya hay ser sido
não uma com para os das dos pelo pela também mais está são você isso seu sua de em um falta falha quando cada escolher ainda então aqui agora seus suas pode novo nova melhor fazer usar
""".split())


def is_english(title):
    """Heuristica sin dependencias: descarta titulares en español o portugués."""
    t = title.lower()
    if re.search(r"[¿¡ñãõç]", t):
        return False
    words = re.findall(r"[a-záéíóúü]+", t)
    hits = sum(1 for w in words if w in _NOT_EN)
    return hits < 2 and not (hits == 1 and len(words) <= 4)


# ---------------------------------------------------------------- clasificar

def _word(w):
    # palabra completa; "ai-powered" cuenta como "ai", pero "e-mail" no cuenta como "mail"
    return re.compile(r"(?<![\w-])" + re.escape(w) + r"(?!\w)")


_PATTERNS = {cat: [_word(w) for w in words] for cat, words in KEYWORDS.items()}
_NEG = {cat: [_word(w) for w in words] for cat, words in NEGATIVE.items()}
_NEG_ALL = [_word(w) for w in NEGATIVE_ALL]


BLOCKED = re.compile("|".join((r"(?<!\w)" if w[0].isalnum() else "") + re.escape(w) + (r"(?!\w)" if w[-1].isalnum() else "")
                             for w in BLOCKLIST))
SRC_BY_NAME = {s["name"]: s for s in SOURCES}


def classify(item):
    title = item["title"].lower()
    body = item.get("summary", "").lower()
    scores = {}
    for cat, pats in _PATTERNS.items():
        s = sum(3 for p in pats if p.search(title)) + sum(1 for p in pats if p.search(body))
        if s:
            scores[cat] = s
    if item.get("hint"):
        scores[item["hint"]] = scores.get(item["hint"], 0) + item.get("hint_w", 2)
    # palabras que delatan que NO es de esa seccion ("word processor" no es un chip;
    # un trailer de videojuego no es software ni hardware)
    penalty_all = 4 if any(p.search(title) for p in _NEG_ALL) else 0
    for cat in list(scores):
        scores[cat] -= penalty_all + sum(4 for p in _NEG.get(cat, []) if p.search(title))
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    # confianza baja (solo la pista de la fuente, ninguna palabra clave): sin etiqueta
    if not ranked or ranked[0][1] < 3:
        return ["otros"]
    top = ranked[0][1]
    cats = [c for c, s in ranked[:3] if s >= 3 and s >= top * 0.25] or [ranked[0][0]]
    return cats

LAUNCH = re.compile(r"\b(launch(es|ed)?|unveil(s|ed)?|introduc(es|ed|ing)|announc(es|ed)|releas(es|ed)|debuts?|"
                    r"now available|open[- ]sources?|lanza|presenta|anuncia|estrena|show hn)\b", re.I)


def kind_of(g, cfgs):
    """paper | release | lanzamiento | noticia"""
    for k in ("paper", "release", "lanzamiento"):
        if any(c.get("kind") == k for c in cfgs):
            return k
    if "mercados" not in g["categories"][:1] and LAUNCH.search(g["title"]):
        return "lanzamiento"
    return "noticia"

# ---------------------------------------------------------------- duplicados

STOP = set("the a an of to in on for and or with is are at by from as its it this that new de la el en y los las un una para con por del al se que su".split())


def tokens(title):
    return {w for w in re.findall(r"[a-z0-9áéíóúñ]+", title.lower()) if w not in STOP and len(w) > 2}


def proper(title):
    """Nombres propios y cifras del titulo (Nvidia, RTX 5090, $2B...): ancla del agrupado."""
    words = re.findall(r"[\w$€.%-]+", title)
    out = {w.lower().strip(".") for i, w in enumerate(words)
           if (i > 0 and w[:1].isupper()) or any(ch.isdigit() for ch in w)}
    return {w for w in out if w.lower() not in STOP and len(w) > 1}


def norm_url(u):
    return re.sub(r"^https?://(www\.)?|[?#].*$|/$", "", u)


def merge(items):
    """Agrupa noticias iguales (misma URL o titulos muy parecidos)."""
    groups = []
    by_url = {}
    for it in sorted(items, key=lambda x: x["date"] or datetime.min.replace(tzinfo=timezone.utc)):
        key = norm_url(it["url"])
        tk = tokens(it["title"])
        target = by_url.get(key)
        pn = proper(it["title"])
        if target is None and len(tk) >= 3:
            for g in groups[-400:]:
                shared = tk & g["_tk"]
                if (len(shared) >= 3 and len(shared) / min(len(tk), len(g["_tk"])) >= 0.5
                        and pn & g["_pn"]):
                    target = g
                    break
        if target is None:
            g = dict(it, sources=[{"name": it["source"], "url": it["url"], "via": it.get("via", it["source"])}], _tk=tk, _pn=pn)
            groups.append(g)
            by_url[key] = g
        else:
            if it["source"] not in {s["name"] for s in target["sources"]}:
                target["sources"].append({"name": it["source"], "url": it["url"], "via": it.get("via", it["source"])})
            if not target.get("summary") and it.get("summary"):
                target["summary"] = it["summary"]
            if it.get("discuss"):
                target["discuss"] = it["discuss"]
                target["points"] = it.get("points", 0)
            by_url[key] = target
    return groups

# ---------------------------------------------------------------- main

def load_previous_glossary():
    try:
        return json.loads(OUT.read_text(encoding="utf-8")).get("glossary", {})
    except Exception:
        return {}


def build_glossary(trends, previous):
    """Que es cada nombre en tendencia: glosario fijo, si no definicion IA guardada, si no se pide a la IA."""
    out, missing = {}, []
    for t in trends:
        key = t["term"].lower()
        fixed = lookup(key)
        if fixed:
            out[key] = {"text": fixed, "ai": False}
        elif previous.get(key, {}).get("text"):
            out[key] = previous[key]
        else:
            missing.append(key)
    for key, text in define_terms(missing).items():
        out[key] = {"text": text, "ai": True}
    return out


def load_previous():
    if not OUT.exists():
        return []
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))["items"]
        for it in prev:
            it["date"] = parse_date(it["date"])
            it.setdefault("source", it["sources"][0]["name"])
        return prev
    except Exception:
        return []


# ---------------------------------------------------------------- tendencias

WORD = re.compile(r"\S+")
GENERIC = set("""
the a an and or but for nor so yet to of in on at by with from as into over after before about up down out off
this that these those it its is are was were be been has have had do does did will would can could should may might
new how why what when where who which here there now just more most less than then not no yes all any some every
your you we our my his her their they he she i me us them one two three first last next best top big get gets got
says said say make makes made use uses using way ways world year years day days week weeks time report reports
review hands-on video watch live update updates news today tomorrow yesterday official finally still again also
el la los las un una y o de del en con por para que se su sus es son al lo como más ya hoy así pero sin sobre este esta
ai ia ceo us u.s uk eu inc co ltd show hn ask
3d fe elite pc rgb buy sell sells sold fell falls fall rise rises rose jump jumps jumped drop drops soar soars plunge plunges
price prices stock stocks shares share market markets investors billion million prediction should
could really every never only want need know think better worse free cheap launch launches released release
""".split())

def entities(title):
    """Nombres propios del titulo. Palabras seguidas se juntan: "Jensen Huang", "Radeon RX 9060"."""
    found, run = set(), []
    for m in WORD.finditer(title + " ."):
        w = re.sub(r"['’]s$", "", m.group(0).strip(".,:;!?'’\"()“”‘")).strip(".,:;!?'’\"()“”‘")
        is_ent = bool(w) and w.lower() not in GENERIC and (w[0].isupper() or any(c.isupper() for c in w[1:]) or (run and w.isdigit()))
        if is_ent:
            run.append(w)
            continue
        if run and len(run) <= 2 and not run[0].isdigit():
            found.add(" ".join(run))
        elif run:  # titulo en Title Case: cada palabra por separado (y "RTX 5090" junto)
            for i, part in enumerate(run):
                if part.isdigit():
                    continue
                nxt = run[i + 1] if i + 1 < len(run) else ""
                found.add(f"{part} {nxt}" if nxt.isdigit() else part)
        run = []
    return found


def trending(items, now, top=14):
    """Temas en tendencia: nombres propios que mas aparecen en las ultimas 24 h
    comparados con las 48 h anteriores, con una mini serie temporal por tramos de 6 h."""
    lower_hits = {}
    for it in items:
        for w in re.findall(r"[a-záéíóúñ][\w-]+", it["title"] + " " + it.get("summary", "")):
            lower_hits[w] = lower_hits.get(w, 0) + 1
    stats = {}
    for it in items:
        age_h = (now - datetime.fromisoformat(it["date"])).total_seconds() / 3600
        if age_h > 72:
            continue
        weight = len(it["sources"])
        for w in entities(it["title"]):
            key = w.lower()
            s = stats.setdefault(key, {"forms": {}, "recent": 0, "before": 0, "spark": [0] * 12, "n": 0})
            s["forms"][w] = s["forms"].get(w, 0) + 1
            s["n"] += 1
            s["recent" if age_h <= 24 else "before"] += weight
            s["spark"][11 - min(int(age_h // 6), 11)] += weight
    # "Jensen" y "Huang" sueltos se absorben en "Jensen Huang"
    for key in [k for k in stats if " " in k and not k.split()[-1].isdigit()]:
        for part in key.split():
            if part in stats and stats[key]["recent"] >= 3 and stats[part]["recent"] <= stats[key]["recent"] * 2.5:
                stats[key]["recent"] = max(stats[key]["recent"], stats[part]["recent"])
                stats[key]["spark"] = [max(a, b) for a, b in zip(stats[key]["spark"], stats[part]["spark"])]
                stats[part]["recent"] = 0
    out = []
    for key, s in stats.items():
        # palabra comun en minuscula en otros textos -> no es un nombre propio
        if lower_hits.get(key, 0) > s["n"] * 0.3 or s["recent"] < 3:
            continue
        label = max(s["forms"], key=s["forms"].get)
        delta = s["recent"] - s["before"] / 2
        out.append({"term": label, "count": s["recent"], "delta": round(delta, 1), "spark": s["spark"]})
    out.sort(key=lambda t: (-(t["count"] + max(t["delta"], 0)), t["term"]))
    return out[:top]

# ---------------------------------------------------------------- RSS de salida

def write_rss(items, now, path, site_url="./"):
    """feed.xml con lo mas relevante: para leer Pulso desde cualquier lector RSS."""
    from xml.sax.saxutils import escape
    top = sorted((i for i in items if i["kind"] != "noticia" or i["heat"] >= 20),
                 key=lambda i: i["date"], reverse=True)[:60]
    entries = "".join(
        f"<item><title>{escape(i['title'])}</title><link>{escape(i['url'])}</link>"
        f"<guid isPermaLink=\"false\">{escape(i['url'])}</guid>"
        f"<pubDate>{datetime.fromisoformat(i['date']).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>"
        f"<category>{escape(i['kind'])}</category>"
        f"<description>{escape(i.get('summary') or '')}</description></item>"
        for i in top)
    path.write_text(
        '<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel>'
        f"<title>Pulso</title><link>{escape(site_url)}</link>"
        "<description>The last 24 hours in tech: launches, papers, releases and news, every 3 hours.</description>"
        f"<lastBuildDate>{now.strftime('%a, %d %b %Y %H:%M:%S +0000')}</lastBuildDate>{entries}</channel></rss>",
        encoding="utf-8")

# ---------------------------------------------------------------- transparencia

def home_of(src):
    if src["name"] in HOME:
        return HOME[src["name"]]
    if src["type"] == "release":
        return f"https://github.com/{src['repo']}/releases"
    host = re.sub(r"^(feeds?|rss)\.", "", re.match(r"https?://([^/]+)", src["url"]).group(1))
    return f"https://{host}"


def source_weight(name):
    """Peso publico de la fuente. Las busquedas con varios medios no tienen uno: cuenta el de cada medio."""
    single = {"Google News: Reuters": "Reuters", "Google News: AP": "AP News", "Google News: CNN": "CNN",
              "Google News: Axios": "Axios", "Google News: Economist": "The Economist", "Google News: Nikkei": "Nikkei Asia"}
    if name.startswith("Google News") and name not in single:
        return None
    return weight(single.get(name, name))


def source_list(items, failed, now):
    """La lista publica de fuentes: tipo, seccion, si respondio y cuantas noticias aporto en 24 h."""
    since = now - timedelta(hours=24)
    counts = {}
    for it in items:
        if datetime.fromisoformat(it["date"]) >= since:
            for s in it["sources"]:
                via = s.get("via", s["name"])
                counts[via] = counts.get(via, 0) + 1
    rows = [{"name": src["name"].replace("Google News: bolsa tech", "Google News: tech markets")
                                .replace("Google News: IA negocio", "Google News: AI business"),
             "home": home_of(src), "tier": src["tier"], "weight": source_weight(src["name"]), "section": src.get("hint"),
             "ok": src["name"] not in failed, "stories": counts.get(src["name"], 0)} for src in SOURCES]
    return {"tiers": {k: {"label": v[0], "about": v[1]} for k, v in TIER_INFO.items()},
            "sources": rows, "gnews_outlets": sorted(GNEWS_ALLOW)}


# ---------------------------------------------------------------- main

def main():
    now = datetime.now(timezone.utc)
    print(f"Descargando {len(SOURCES)} fuentes…")
    with ThreadPoolExecutor(max_workers=10) as ex:
        batches = list(ex.map(fetch_source, SOURCES))
    fresh = [it for batch in batches if batch for it in batch]
    failed = [src["name"] for src, batch in zip(SOURCES, batches) if batch is None]
    if not fresh:
        sys.exit("Ninguna fuente respondio; no se sobrescribe data.json")

    for it in fresh:
        if it["date"] is None or it["date"] > now + timedelta(hours=1):
            it["date"] = now
    cutoff = now - timedelta(hours=KEEP_HOURS)
    fresh = [it for it in fresh if it["date"] >= cutoff and not BLOCKED.search(it["title"].lower())
             and is_english(it["title"])]

    # las previas van primero para conservar su fecha y fuentes originales
    prev = [p for p in load_previous() if p["date"] and p["date"] >= cutoff]
    flat = []
    for p in prev:
        for s in p["sources"]:
            flat.append(dict(p, source=s["name"], url=s["url"], via=s.get("via", s["name"])))
    groups = merge(flat + fresh)

    out = []
    for g in groups:
        g.pop("_tk", None)
        g.pop("_pn", None)
        g.pop("source", None)
        g.pop("hint", None)
        g["url"] = g["sources"][0]["url"]
        if BLOCKED.search(g["title"].lower()) or not is_english(g["title"]):
            continue
        # fuentes retiradas o medios fuera de la lista de Google News no sobreviven en el historial
        g["sources"] = [s for s in g["sources"] if s.get("via", s["name"]) in SRC_BY_NAME
                        and (not s.get("via", "").startswith("Google News") or s["name"] in GNEWS_ALLOW)]
        if not g["sources"]:
            continue
        g["url"] = g["sources"][0]["url"]
        g["summary"] = first_sentence(g.get("summary"), 260)
        cfgs = [SRC_BY_NAME.get(s.get("via", s["name"]), {}) for s in g["sources"]]
        g.pop("via", None)
        g["categories"] = classify(g | {"hint": cfgs[0].get("hint"), "hint_w": cfgs[0].get("hint_weight", 2)})
        if all(c.get("strict") for c in cfgs) and set(g["categories"]) <= {"otros", "mercados"}:
            continue  # medio generalista: economia sin tema tecnologico no entra
        g["kind"] = kind_of(g, cfgs)
        if g["kind"] == "paper" and "ciencia" not in g["categories"]:
            g["categories"] = ["ciencia"] + [c for c in g["categories"] if c != "otros"][:1]
        # "calor": cuantas fuentes la cubren + puntos HN
        g["heat"] = len(g["sources"]) * 10 + min(g.get("points", 0) // 40, 15)
        g["date"] = g["date"].isoformat()
        out.append(g)
    out.sort(key=lambda g: g["date"], reverse=True)

    OUT.parent.mkdir(exist_ok=True)
    previous_glossary = load_previous_glossary()
    picks = rank(out, now)   # antes de la IA: asi explica primero las esenciales
    add_context(out)
    trends = trending(out, now)
    glossary = build_glossary(trends, previous_glossary)
    OUT.write_text(json.dumps({
        "updated": now.isoformat(),
        "categories": CATEGORIES,
        "sources": [s["name"] for s in SOURCES],
        "trends": trends,
        "glossary": glossary,
        "health": {"sources": len(SOURCES), "failed": failed},
        "source_list": source_list(out, failed, now),
        "items": out,
    }, ensure_ascii=False, indent=0), encoding="utf-8")
    write_rss(out, now, OUT.parent / "feed.xml", os.environ.get("SITE_URL", "./"))
    for it in picks:
        print(f"  {it['pick']:>2}. {it['score']:>5} [{it['categories'][0]}] {it['title'][:90]} ({len(it.get('coverage') or it['sources'])} medios)")
    print(f"  semana: {update_store(out, now)} candidatas para el email semanal")
    print("  tendencias: " + ", ".join(f"{t['term']}({t['count']})" for t in trends))
    counts = {c: sum(c in g["categories"] for g in out) for c in CATEGORIES}
    kinds = {k: sum(g["kind"] == k for g in out) for k in ("paper", "release", "lanzamiento", "noticia")}
    print("  " + "  ".join(f"{k}:{n}" for k, n in kinds.items()))
    print(f"\n{len(out)} noticias ({len(fresh)} nuevas descargadas) -> {OUT}")
    print("  " + "  ".join(f"{c}:{n}" for c, n in counts.items()))


if __name__ == "__main__":
    main()
