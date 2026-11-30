"""Genera site/og.png (1200x630), la imagen que muestran LinkedIn, X o WhatsApp
al compartir el enlace, a partir de los datos reales de site/data.json:
la noticia mas cubierta de las ultimas 24 h y el recuento por seccion.

Uso: python scripts/make_og.py   (necesita Pillow: pip install pillow)
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "og.png"
DATA = ROOT / "site" / "data.json"
W, H = 1200, 630
ORDER = ["ia", "chips", "gpu", "mercados", "software", "seguridad", "gadgets", "ciencia"]
SHORT = ["AI", "Chips", "GPUs", "Markets", "Software", "Security", "Devices", "Papers"]

BOLD = ["C:/Windows/Fonts/bahnschrift.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf"]
MONO = ["C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/System/Library/Fonts/Menlo.ttc"]


def font(cands, size, variation=None):
    for c in cands:
        if Path(c).exists():
            f = ImageFont.truetype(c, size)
            if variation:
                try:
                    f.set_variation_by_name(variation)
                except Exception:
                    pass
            return f
    sys.exit("No TTF font found; edit BOLD / MONO")


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    end = datetime.fromisoformat(data["updated"])
    start = end - timedelta(hours=24)
    items = [i for i in data["items"] if datetime.fromisoformat(i["date"]) >= start]

    S = 2
    img = Image.new("RGB", (W * S, H * S), "black")
    d = ImageDraw.Draw(img)
    big = font(BOLD, 74 * S, "Bold Condensed")
    mono = font(MONO, 17 * S)
    small = font(MONO, 15 * S)

    # front page: the most covered story, then stories per section
    pool = sorted((i for i in items if i["categories"] != ["otros"]),
                  key=lambda i: -(i["heat"] + (0 if i["kind"] == "noticia" else 12)))
    lead = pool[0]["title"] if pool else "The last 24 hours in tech"
    d.text((60 * S, 44 * S), "PULSO", font=font(BOLD, 30 * S, "Bold"), fill="white")
    d.text((1140 * S, 52 * S), "THE LAST 24 HOURS IN TECH", font=small, fill="white", anchor="ra")
    d.line([(60 * S, 100 * S), (1140 * S, 100 * S)], fill="white", width=S)
    # wrap the lead headline to two lines max
    words, lines, cur = lead.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=big) / S > 1060 and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    lines.append(cur)
    if len(lines) > 2:
        lines = lines[:2]; lines[1] = lines[1].rstrip(".,") + "…"
    for n, line in enumerate(lines):
        d.text((60 * S, (172 + n * 80) * S), line, font=big, fill="white")
    counts = sorted(((sum(c in i["categories"] for i in items), SHORT[k]) for k, c in enumerate(ORDER)), reverse=True)[:5]
    top = max(c for c, _ in counts) or 1
    for r, (c, name) in enumerate(counts):
        y = 372 + r * 34
        d.text((60 * S, y * S), name, font=small, fill="white")
        d.rectangle([180 * S, (y + 5) * S, int((180 + 760 * c / top) * S), (y + 15) * S], fill="white")
        d.text((1140 * S, y * S), str(c), font=small, fill="white", anchor="ra")
    stats = f"{len(items)} stories · {len(data['sources'])} sources · updated every 3 hours"
    d.text((60 * S, 566 * S), stats, font=mono, fill="white")

    img.resize((W, H), Image.LANCZOS).save(OUT, optimize=True)
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
