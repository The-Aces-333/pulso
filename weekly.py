"""El email semanal de Pulso.

- update_store(): en cada ejecucion (cada 3 h) guarda en site/weekly.json las
  noticias que podrian entrar en el resumen de la semana (7 dias).
- build_digest(): elige las 10 de la semana y escribe el email en Markdown.
- python weekly.py --send : crea el email en Buttondown y lo envia a todos
  (necesita BUTTONDOWN_API_KEY). Sin --send solo escribe una vista previa.

Solo libreria estandar.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from rank import coverage, essentials, headline_fit, similar, story_score, topics

SITE = Path(__file__).parent / "site"
STORE = SITE / "weekly.json"
DAYS = 7
TOP = 10
PER_SECTION = 3
NEAR = 0.08             # dos temas mas parecidos que esto no salen a la vez en el email
API = "https://api.buttondown.com/v1"
LABEL = {"ia": "AI", "chips": "Chips & CPUs", "gpu": "GPUs", "mercados": "Markets", "software": "Software & dev",
         "seguridad": "Security", "gadgets": "Devices", "ciencia": "Research", "otros": "Other"}


def _peak(it):
    """La mejor puntuacion que tuvo en la semana (sin el descuento por antiguedad)."""
    return story_score(it, coverage([it]), it.get("points") or 0)


def _score(it):
    return (_peak(it), it["date"])


def candidates(items, keep=40):
    """Las noticias de una ejecucion que merecen optar al resumen semanal."""
    on_topic = [it for it in items if it.get("categories") != ["otros"] and it.get("lead", True)]
    return sorted(on_topic, key=_score, reverse=True)[:keep]


def update_store(items, now, path=STORE):
    """Mezcla los candidatos de esta ejecucion con los de la semana y borra lo de hace mas de 7 dias."""
    try:
        store = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        store = {"items": {}}
    cutoff = now - timedelta(days=DAYS)
    kept = {u: it for u, it in store.get("items", {}).items() if datetime.fromisoformat(it["date"]) >= cutoff}
    for it in candidates(items):
        if datetime.fromisoformat(it["date"]) < cutoff:
            continue
        old = kept.get(it["url"], {})
        merged = dict(old, **{k: it[k] for k in ("title", "url", "date", "sources", "categories", "kind", "heat")})
        cover = coverage([it] + ([old] if old else []))   # los medios se acumulan durante la semana
        if len(cover) > 1:
            merged["coverage"] = cover
        merged["points"] = max(it.get("points") or 0, old.get("points") or 0)
        for k in ("summary", "context"):
            if it.get(k) or old.get(k):
                merged[k] = it.get(k) or old.get(k)
        kept[it["url"]] = merged
    path.write_text(json.dumps({"updated": now.isoformat(), "items": kept}, ensure_ascii=False, indent=0), encoding="utf-8")
    return len(kept)


def pick_week(store_items):
    """Las 10 de la semana: junta las del mismo tema y elige por el peso de los medios, con variedad."""
    leads, vec = [], {}
    for members, v in topics(store_items, window_h=24 * DAYS):
        best = max(members, key=lambda it: headline_fit(it, v))
        lead = dict(best, coverage=coverage([best] + members), points=max((m.get("points") or 0) for m in members))
        lead["score"] = _peak(lead)
        leads.append(lead)
        vec[id(lead)] = v
    def repeats(x, y):
        return similar(vec[id(x)], vec[id(y)]) >= NEAR

    week = essentials(leads, TOP, PER_SECTION, repeats)
    # semana con pocas secciones: completar hasta 10 sin el tope por seccion
    return week if len(week) == TOP else essentials(leads, TOP, TOP, repeats)


def build_digest(store_items, now, site_url, trends=None, glossary=None):
    """Asunto y cuerpo (Markdown) del email semanal."""
    week = pick_week(store_items)
    start = (now - timedelta(days=DAYS)).strftime("%d %b")
    end = now.strftime("%d %b %Y")
    subject = f"Pulso weekly, {end}: {week[0]['title'][:70]}" if week else f"Pulso weekly, {end}"
    lines = [
        f"**The week in tech, {start} – {end}.** The {len(week)} stories that mattered most, weighed by who covered them.",
        "",
    ]
    any_ai = False
    for i, it in enumerate(week, 1):
        note = it.get("context") or it.get("summary") or ""
        any_ai |= bool(it.get("context"))
        src = it["sources"][0]["name"]
        n = len(it.get("coverage") or it["sources"])
        more = f" and {n - 1} more" if n > 1 else ""
        section = LABEL.get(it["categories"][0], "")
        lines += [f"### {i}. [{it['title']}]({it['url']})", ""]
        if note:
            lines += [note + (" *(AI note)*" if it.get("context") else ""), ""]
        lines += [f"{section} · {src}{more}", ""]
    if trends:
        lines += ["---", "", "**Names in the news this week**", ""]
        for t in trends[:6]:
            g = (glossary or {}).get(t["term"].lower())
            lines.append(f"- **{t['term']}**" + (f": {g['text']}" if g else ""))
        lines.append("")
    lines += ["---", "",
              f"Every story links to the outlet that published it. The full list of sources is on [the site]({site_url}#sources)."]
    if any_ai:
        lines.append("Notes marked *AI note* are written by an AI model from the headline and summary and can be wrong.")
    lines += ["", f"[Open today's Pulso]({site_url})"]
    return subject, "\n".join(lines)


def _call(method, path, key, body=None, extra_headers=None):
    headers = {"Authorization": f"Token {key}", "Content-Type": "application/json", "User-Agent": "PulsoBot/1.0"}
    req = Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                  headers={**headers, **(extra_headers or {})})
    try:
        with urlopen(req, timeout=30) as r:
            raw = r.read()
    except HTTPError as e:
        # Buttondown explains the problem in the body: {"code": ..., "detail": ...}
        raise RuntimeError(f"HTTP {e.code} from Buttondown: {e.read().decode('utf-8', 'replace')[:500]}") from e
    return json.loads(raw) if raw else {}


def send(subject, body, key):
    """Crea el email con estado about_to_send: Buttondown lo envia a todos los suscriptores.

    Ojo: /emails/{id}/send-draft NO sirve para esto; solo envia a los
    destinatarios que se le pasen (es para pruebas).
    """
    # Buttondown asks API keys to confirm once that they really send to subscribers
    created = _call("POST", "/emails", key, {"subject": subject, "body": body, "status": "about_to_send"},
                    {"X-Buttondown-Live-Dangerously": "true"})
    email_id = created.get("id")
    if not email_id:
        raise RuntimeError(f"Buttondown did not return an email id: {created}")
    return email_id


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--send", action="store_true", help="create and send the email in Buttondown")
    args = ap.parse_args()
    now = datetime.now(timezone.utc)
    store = json.loads(STORE.read_text(encoding="utf-8"))["items"].values()
    try:
        data = json.loads((SITE / "data.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    site_url = os.environ.get("SITE_URL", "https://example.github.io/pulso/")
    subject, body = build_digest(list(store), now, site_url, data.get("trends"), data.get("glossary"))
    preview = SITE.parent / "weekly-preview.md"
    preview.write_text(f"# {subject}\n\n{body}\n", encoding="utf-8")
    print(f"preview -> {preview}")
    if not args.send:
        return
    key = os.environ.get("BUTTONDOWN_API_KEY")
    if not key:
        print("No BUTTONDOWN_API_KEY: nothing sent")
        return
    try:
        print(f"sent: email {send(subject, body, key)}")
    except (RuntimeError, HTTPError, URLError) as e:
        sys.exit(f"weekly email failed: {e}")


if __name__ == "__main__":
    main()
