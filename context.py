"""Frase de contexto ("que es y por que importa") para las noticias mas
relevantes, escrita por un modelo gratuito de Groq (API compatible con OpenAI).

Es opcional: sin la variable de entorno GROQ_API_KEY, o si Groq falla o se
agota la cuota gratuita, la web funciona igual sin esa frase.
Cada noticia se resume una sola vez: el contexto se guarda en data.json y se
reutiliza en las siguientes ejecuciones.
"""
import hashlib
import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API = "https://api.groq.com/openai/v1/chat/completions"
# Se prueban en orden; el primero que exista en Groq se usa para toda la ejecucion.
MODELS = [m for m in os.environ.get("PULSO_MODELS", "openai/gpt-oss-120b,llama-3.3-70b-versatile,openai/gpt-oss-20b").split(",") if m]
PER_RUN = int(os.environ.get("PULSO_CONTEXT_PER_RUN", "60"))   # noticias nuevas por ejecucion (cuota gratuita)
BATCH = 15
MAX_WORDS = 32

SYSTEM = (
    "You add context to tech headlines for people who work in tech but do not follow the news closely. "
    "For each item, write ONE plain-English sentence (max 28 words) that says what the product, company, "
    "project or result is, and why it matters to someone in tech. Do not repeat the headline. "
    "Use only facts in the headline and summary plus widely known background (for example, what Nvidia or "
    "PyTorch is). If you are not sure what something is, say only what the headline states. No hype, no "
    "marketing words, no investment advice. Headlines may be in Spanish; always answer in English. "
    'Reply with JSON only: {"items": [{"id": "<id>", "context": "<sentence>"}]}'
)


def item_id(it):
    return hashlib.sha1(it["url"].encode()).hexdigest()[:10]


def candidates(items, limit=PER_RUN):
    """Las noticias sin contexto que mas lo merecen: novedades y las mas cubiertas primero."""
    todo = [it for it in items if not it.get("context") and it.get("categories") != ["otros"]]
    # primero las esenciales del dia (rank.py), luego las de mas puntuacion
    todo.sort(key=lambda it: (-it.get("pick", 99), it.get("score", 0), len(it.get("sources", [])), it.get("kind", "noticia") != "noticia", it.get("heat", 0), it["date"]), reverse=True)
    return todo[:limit]


def clean(text):
    """Una frase, sin comillas ni saltos, con un maximo de palabras."""
    text = " ".join(str(text or "").replace("\n", " ").split()).strip(" \"'")
    words = text.split()
    if len(words) > MAX_WORDS:
        text = " ".join(words[:MAX_WORDS]).rstrip(",;:") + "…"
    return text


def parse_reply(content, wanted):
    """Lee la respuesta JSON del modelo y devuelve {id: frase} solo para ids pedidos."""
    try:
        data = json.loads(content)
    except (json.JSONDecodeError, TypeError):
        start, end = (content or "").find("{"), (content or "").rfind("}")
        if start < 0 or end <= start:
            return {}
        try:
            data = json.loads(content[start:end + 1])
        except json.JSONDecodeError:
            return {}
    out = {}
    for row in data.get("items", []) if isinstance(data, dict) else []:
        if isinstance(row, dict) and row.get("id") in wanted:
            sentence = clean(row.get("context"))
            if len(sentence) >= 20:
                out[row["id"]] = sentence
    return out


def call(model, batch, key):
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 1500,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps([
                {"id": item_id(it), "headline": it["title"], "summary": it.get("summary", ""), "source": it["sources"][0]["name"]}
                for it in batch], ensure_ascii=False)},
        ],
    }
    if model.startswith("openai/gpt-oss"):
        payload["reasoning_effort"] = "low"
    req = Request(API, data=json.dumps(payload).encode(), method="POST",
                  headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                           "User-Agent": "PulsoBot/1.0"})
    with urlopen(req, timeout=60) as r:
        body = json.loads(r.read())
    return body["choices"][0]["message"]["content"]


def add_context(items, key=None, sleep=2.5):
    """Rellena it["context"] en las noticias elegidas. Devuelve cuantas ha completado."""
    key = key or os.environ.get("GROQ_API_KEY")
    if not key:
        print("  contexto IA: sin GROQ_API_KEY, se omite")
        return 0
    todo = candidates(items)
    models = list(MODELS)
    done = 0
    for i in range(0, len(todo), BATCH):
        batch = todo[i:i + BATCH]
        wanted = {item_id(it): it for it in batch}
        while models:
            try:
                got = parse_reply(call(models[0], batch, key), wanted)
                break
            except HTTPError as e:
                if e.code in (400, 404) and len(models) > 1:   # modelo retirado o sin soporte: probar el siguiente
                    print(f"  contexto IA: {models[0]} no disponible ({e.code}), pruebo {models[1]}", file=sys.stderr)
                    models.pop(0)
                    continue
                print(f"  contexto IA: parada por HTTP {e.code} (cuota o error); {done} hechas", file=sys.stderr)
                return done
            except (URLError, TimeoutError, KeyError, ValueError) as e:
                print(f"  contexto IA: parada por {type(e).__name__}: {e}; {done} hechas", file=sys.stderr)
                return done
        else:
            return done
        for iid, sentence in got.items():
            wanted[iid]["context"] = sentence
            wanted[iid]["context_model"] = models[0]
            done += 1
        if i + BATCH < len(todo):
            time.sleep(sleep)   # cuota gratuita: pocas peticiones por minuto
    print(f"  contexto IA: {done} noticias con contexto ({models[0] if models else '-'})")
    return done


TERMS_SYSTEM = (
    "You define names that are trending in tech news for people who work in tech but do not follow the news. "
    "For each term write ONE plain-English sentence (max 20 words) saying what it is (company, product, person, "
    "technology, game...). Use only widely known facts; if you are not sure what the term refers to in tech, "
    'return an empty string for it. Reply with JSON only: {"items": [{"id": "<term>", "context": "<sentence>"}]}'
)


def define_terms(terms, key=None, limit=10):
    """Definicion de una frase para nombres en tendencia que no estan en el glosario fijo."""
    key = key or os.environ.get("GROQ_API_KEY")
    terms = [t for t in terms if t][:limit]
    if not key or not terms:
        return {}
    for model in MODELS:
        payload = {
            "model": model, "temperature": 0.1, "max_tokens": 800, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": TERMS_SYSTEM},
                         {"role": "user", "content": json.dumps([{"id": t} for t in terms], ensure_ascii=False)}],
        }
        if model.startswith("openai/gpt-oss"):
            payload["reasoning_effort"] = "low"
        req = Request(API, data=json.dumps(payload).encode(), method="POST",
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "PulsoBot/1.0"})
        try:
            with urlopen(req, timeout=60) as r:
                content = json.loads(r.read())["choices"][0]["message"]["content"]
            return parse_reply(content, {t: 1 for t in terms})
        except HTTPError as e:
            if e.code in (400, 404):
                continue
            print(f"  glosario IA: HTTP {e.code}, se omite", file=sys.stderr)
            return {}
        except (URLError, TimeoutError, KeyError, ValueError) as e:
            print(f"  glosario IA: {type(e).__name__}, se omite", file=sys.stderr)
            return {}
    return {}
