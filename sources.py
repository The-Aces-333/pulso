"""Fuentes de noticias y reglas de clasificacion.

Cada fuente: nombre, url, tipo ("rss" o "hn") y una categoria "pista"
que suma puntos si las palabras clave no deciden claramente.
Anadir una fuente = anadir una linea aqui.
"""

def gnews(query, lang="en"):
    """Busqueda de Google News como RSS (util para noticias economicas)."""
    from urllib.parse import quote
    hl, gl, ceid = ("es", "ES", "ES:es") if lang == "es" else ("en-US", "US", "US:en")
    return f"https://news.google.com/rss/search?q={quote(query)}+when:2d&hl={hl}&gl={gl}&ceid={ceid}"


SOURCES = [
    # --- General tech ---
    {"name": "Hacker News", "url": "https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=60", "type": "hn", "hint": None, "strict": True},
    {"name": "Ars Technica", "url": "https://feeds.arstechnica.com/arstechnica/index", "type": "rss", "hint": None, "strict": True},
    {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml", "type": "rss", "hint": None, "strict": True},
    {"name": "TechCrunch", "url": "https://techcrunch.com/feed/", "type": "rss", "hint": None, "strict": True},
    {"name": "The Register", "url": "https://www.theregister.com/headlines.atom", "type": "rss", "hint": None, "strict": True},
    # --- Hardware / chips / GPUs ---
    {"name": "Tom's Hardware", "url": "https://www.tomshardware.com/feeds/all", "type": "rss", "hint": "chips"},
    {"name": "Phoronix", "url": "https://www.phoronix.com/rss.php", "type": "rss", "hint": "chips"},
    {"name": "ServeTheHome", "url": "https://www.servethehome.com/feed/", "type": "rss", "hint": "chips"},
    # --- IA ---
    {"name": "MIT Tech Review IA", "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed", "type": "rss", "hint": "ia"},
    {"name": "Hugging Face Blog", "url": "https://huggingface.co/blog/feed.xml", "type": "rss", "hint": "ia"},
    {"name": "OpenAI News", "url": "https://openai.com/news/rss.xml", "type": "rss", "hint": "ia"},
    {"name": "Simon Willison", "url": "https://simonwillison.net/atom/everything/", "type": "rss", "hint": "ia", "limit": 10},
    # --- Papers (lo que la comunidad esta leyendo) ---
    {"name": "HF Daily Papers", "url": "https://huggingface.co/api/daily_papers?limit=50", "type": "hfpapers", "hint": "ciencia", "kind": "paper", "limit": 25},
    {"name": "arXiv cs.AI", "url": "https://rss.arxiv.org/rss/cs.AI", "type": "rss", "hint": "ciencia", "kind": "paper", "limit": 8},
    {"name": "arXiv cs.CR", "url": "https://rss.arxiv.org/rss/cs.CR", "type": "rss", "hint": "ciencia", "kind": "paper", "limit": 5},
    # --- Lanzamientos ---
    {"name": "Show HN", "url": "https://hn.algolia.com/api/v1/search_by_date?tags=show_hn&numericFilters=points%3E40&hitsPerPage=20", "type": "hn", "hint": "software", "kind": "lanzamiento"},
    # --- Software / dev ---
    {"name": "GitHub Blog", "url": "https://github.blog/feed/", "type": "rss", "hint": "software"},
    {"name": "InfoQ", "url": "https://feed.infoq.com/", "type": "rss", "hint": "software"},
    # --- Seguridad ---
    {"name": "BleepingComputer", "url": "https://www.bleepingcomputer.com/feed/", "type": "rss", "hint": "seguridad"},
    {"name": "The Hacker News", "url": "https://feeds.feedburner.com/TheHackersNews", "type": "rss", "hint": "seguridad"},
    {"name": "Krebs on Security", "url": "https://krebsonsecurity.com/feed/", "type": "rss", "hint": "seguridad"},
    # --- Mercados y negocio ---
    {"name": "CNBC Tech", "url": "https://www.cnbc.com/id/19854910/device/rss/rss.html", "type": "rss", "hint": "mercados", "strict": True},
    {"name": "Google News: bolsa tech", "url": gnews("Nvidia OR AMD OR Intel OR TSMC OR Apple OR Microsoft stock shares"), "type": "rss", "hint": "mercados", "strict": True, "limit": 40},
    {"name": "Google News: IA negocio", "url": gnews("AI startup funding OR valuation OR acquisition"), "type": "rss", "hint": "mercados", "strict": True, "limit": 30},
]

# "strict": True -> de esa fuente solo entran noticias que encajan en alguna
# categoria (evita el ruido de medios generalistas).

# Titulos que se descartan siempre (ofertas, reviews de cine...).
BLOCKLIST = [
    "cyber monday", "black friday", "deal", "deals", "ofertas", "oferta", "descuento", "descuentos",
    "chollo", "get $", "down to $", "lowest in months", "drop to $", "drops to $", "prediction:", "stock to buy", "stocks to buy", "should you buy", "buy now", "worth by 20", "invested in", "millionaire", "dividend", "cramer", "price target", "falls to $", "drops to $", "lego", "gameplay", "goty", "nominados", "dlc", "season pass", "discount", "discounts", "% off", "$100 off", "$50 off", "record low", "how to ", "cómo ", "all-time low", "mínimo histórico", "sale", "on sale", "lowest price", "price drop", "rebajas", "save $", "gift guide", "gifts", "regalos", "review: ", "trailer",
]

SOURCES += [
    # --- Mas medios generalistas (strict: solo lo que encaja en una seccion) ---
    {"name": "Engadget", "url": "https://www.engadget.com/rss.xml", "type": "rss", "hint": None, "strict": True},
    {"name": "Wired", "url": "https://www.wired.com/feed/rss", "type": "rss", "hint": None, "strict": True},
    {"name": "The Next Web", "url": "https://thenextweb.com/feed", "type": "rss", "hint": None, "strict": True},
    {"name": "ZDNet", "url": "https://www.zdnet.com/news/rss.xml", "type": "rss", "hint": None, "strict": True},
    # --- Hardware ---
    {"name": "TechPowerUp", "url": "https://www.techpowerup.com/rss/news", "type": "rss", "hint": "chips"},
    {"name": "Notebookcheck", "url": "https://www.notebookcheck.net/News.152.100.html?&ns_feeds=1", "type": "rss", "hint": "gadgets", "strict": True},
    {"name": "HotHardware", "url": "https://hothardware.com/rss/news.aspx", "type": "rss", "hint": "chips"},
    {"name": "Hackaday", "url": "https://hackaday.com/blog/feed/", "type": "rss", "hint": "chips"},
    {"name": "SemiAnalysis", "url": "https://semianalysis.com/feed/", "type": "rss", "hint": "chips"},
    {"name": "NVIDIA Blog", "url": "https://blogs.nvidia.com/feed/", "type": "rss", "hint": "gpu"},
    # --- Moviles ---
    {"name": "9to5Mac", "url": "https://9to5mac.com/feed/", "type": "rss", "hint": "gadgets"},
    {"name": "9to5Google", "url": "https://9to5google.com/feed/", "type": "rss", "hint": "gadgets"},
    {"name": "Android Authority", "url": "https://www.androidauthority.com/feed/", "type": "rss", "hint": "gadgets"},
    # --- IA ---
    {"name": "The Decoder", "url": "https://the-decoder.com/feed/", "type": "rss", "hint": "ia"},
    {"name": "Google AI Blog", "url": "https://blog.google/technology/ai/rss/", "type": "rss", "hint": "ia"},
    {"name": "Import AI", "url": "https://importai.substack.com/feed", "type": "rss", "hint": "ia"},
    {"name": "Latent Space", "url": "https://www.latent.space/feed", "type": "rss", "hint": "ia"},
    # --- Software / dev ---
    {"name": "Lobsters", "url": "https://lobste.rs/rss", "type": "rss", "hint": "software"},
    {"name": "LWN", "url": "https://lwn.net/headlines/rss", "type": "rss", "hint": "software"},
    {"name": "AWS News", "url": "https://aws.amazon.com/blogs/aws/feed/", "type": "rss", "hint": "software"},
    {"name": "Cloudflare Blog", "url": "https://blog.cloudflare.com/rss/", "type": "rss", "hint": "software"},
    # --- Seguridad ---
    {"name": "SecurityWeek", "url": "https://www.securityweek.com/feed/", "type": "rss", "hint": "seguridad"},
    {"name": "Dark Reading", "url": "https://www.darkreading.com/rss.xml", "type": "rss", "hint": "seguridad"},
    # --- Mercados ---
    {"name": "Stratechery", "url": "https://stratechery.com/feed/", "type": "rss", "hint": "mercados"},
]

# Prensa general de referencia: lo que sale aqui le importa a mucha gente.
SOURCES += [
    {"name": "BBC Technology", "url": "https://feeds.bbci.co.uk/news/technology/rss.xml", "type": "rss", "hint": None, "strict": True},
    {"name": "The Guardian", "url": "https://www.theguardian.com/technology/rss", "type": "rss", "hint": None, "strict": True},
    {"name": "The New York Times", "url": "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml", "type": "rss", "hint": None, "strict": True},
    {"name": "NPR", "url": "https://feeds.npr.org/1019/rss.xml", "type": "rss", "hint": None, "strict": True},
    {"name": "The Record", "url": "https://therecord.media/feed", "type": "rss", "hint": "seguridad"},
    {"name": "Google News: Reuters", "url": gnews("(AI OR cybersecurity OR chips OR software OR tech) site:reuters.com"), "type": "rss", "hint": None, "strict": True, "limit": 50},
    {"name": "Google News: AP", "url": gnews("(AI OR cybersecurity OR chips OR software OR tech) site:apnews.com"), "type": "rss", "hint": None, "strict": True, "limit": 40},
]

# Mas prensa de referencia (solo lo que encaja en una seccion).
SOURCES += [
    {"name": "Financial Times", "url": "https://www.ft.com/technology?format=rss", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "The Wall Street Journal", "url": "https://feeds.content.dowjones.io/public/rss/RSSWSJD", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "The Washington Post", "url": "https://feeds.washingtonpost.com/rss/business/technology", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Bloomberg", "url": "https://feeds.bloomberg.com/technology/news.rss", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "ABC News", "url": "https://abcnews.go.com/abcnews/technologyheadlines", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "CBS News", "url": "https://www.cbsnews.com/latest/rss/technology", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "NBC News", "url": "https://feeds.nbcnews.com/nbcnews/public/tech", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Politico", "url": "https://rss.politico.com/technology.xml", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "The Atlantic", "url": "https://www.theatlantic.com/feed/channel/technology/", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "The Information", "url": "https://www.theinformation.com/feed", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "South China Morning Post", "url": "https://www.scmp.com/rss/36/feed", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Euronews Next", "url": "https://www.euronews.com/rss?level=vertical&name=next", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Rest of World", "url": "https://restofworld.org/feed/latest/", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "404 Media", "url": "https://www.404media.co/rss/", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "GeekWire", "url": "https://www.geekwire.com/feed/", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Sifted", "url": "https://sifted.eu/feed", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "New Scientist", "url": "https://www.newscientist.com/subject/technology/feed/", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "MacRumors", "url": "https://feeds.macrumors.com/MacRumors-All", "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "EFF", "url": "https://www.eff.org/rss/updates.xml", "type": "rss", "hint": None, "strict": True, "limit": 40},
    # especialistas, laboratorios y fuentes oficiales
    {"name": "IEEE Spectrum", "url": "https://spectrum.ieee.org/feeds/feed.rss", "type": "rss", "hint": "chips", "limit": 25},
    {"name": "The Next Platform", "url": "https://www.nextplatform.com/feed/", "type": "rss", "hint": "chips", "limit": 25},
    {"name": "Data Center Dynamics", "url": "https://www.datacenterdynamics.com/en/rss/", "type": "rss", "hint": "chips", "limit": 25},
    {"name": "SemiEngineering", "url": "https://semiengineering.com/feed/", "type": "rss", "hint": "chips", "limit": 25},
    {"name": "CyberScoop", "url": "https://cyberscoop.com/feed/", "type": "rss", "hint": "seguridad", "limit": 25},
    {"name": "Schneier on Security", "url": "https://www.schneier.com/feed/atom/", "type": "rss", "hint": "seguridad", "limit": 25},
    {"name": "Cisco Talos", "url": "https://blog.talosintelligence.com/rss/", "type": "rss", "hint": "seguridad", "limit": 25},
    {"name": "Unit 42", "url": "https://unit42.paloaltonetworks.com/feed/", "type": "rss", "hint": "seguridad", "limit": 25},
    {"name": "Microsoft Security", "url": "https://www.microsoft.com/en-us/security/blog/feed/", "type": "rss", "hint": "seguridad", "limit": 25},
    {"name": "Google DeepMind", "url": "https://deepmind.google/blog/rss.xml", "type": "rss", "hint": "ia", "limit": 25},
    {"name": "Microsoft Research", "url": "https://www.microsoft.com/en-us/research/feed/", "type": "rss", "hint": "ia", "limit": 25},
    {"name": "Google Research", "url": "https://research.google/blog/rss/", "type": "rss", "hint": "ia", "limit": 25},
    {"name": "Apple Newsroom", "url": "https://www.apple.com/newsroom/rss-feed.rss", "type": "rss", "hint": "gadgets", "limit": 25},
    {"name": "Meta Engineering", "url": "https://engineering.fb.com/feed/", "type": "rss", "hint": "software", "limit": 25},
    {"name": "Mozilla", "url": "https://blog.mozilla.org/en/feed/", "type": "rss", "hint": "software", "limit": 25},
    {"name": "Rust Blog", "url": "https://blog.rust-lang.org/feed.xml", "type": "rss", "hint": "software", "limit": 25},
    {"name": "Kubernetes Blog", "url": "https://kubernetes.io/feed.xml", "type": "rss", "hint": "software", "limit": 25},
    {"name": "The New Stack", "url": "https://thenewstack.io/feed/", "type": "rss", "hint": "software", "limit": 25},
    {"name": "InfoWorld", "url": "https://www.infoworld.com/feed/", "type": "rss", "hint": "software", "limit": 25},
    {"name": "Pragmatic Engineer", "url": "https://newsletter.pragmaticengineer.com/feed", "type": "rss", "hint": "software", "limit": 25},
    {"name": "Platformer", "url": "https://www.platformer.news/rss/", "type": "rss", "hint": None, "strict": True, "limit": 25},
    {"name": "Google News: Axios", "url": gnews("(AI OR cybersecurity OR chips OR tech) site:axios.com"), "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Google News: CNN", "url": gnews("(AI OR cybersecurity OR chips OR tech) site:cnn.com"), "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Google News: Economist", "url": gnews("(AI OR cybersecurity OR chips OR tech) site:economist.com"), "type": "rss", "hint": None, "strict": True, "limit": 40},
    {"name": "Google News: Nikkei", "url": gnews("(AI OR cybersecurity OR chips OR tech) site:asia.nikkei.com"), "type": "rss", "hint": None, "strict": True, "limit": 40},
]

# Releases: ultima version estable de herramientas que usa medio sector.
RELEASE_REPOS = [
    "pytorch/pytorch", "huggingface/transformers","vllm-project/vllm", "ollama/ollama",
    "openai/codex", "anthropics/claude-code", "microsoft/vscode", "rust-lang/rust", "nodejs/node",
    "denoland/deno", "oven-sh/bun", "astral-sh/uv", "facebook/react", "vercel/next.js", "kubernetes/kubernetes",
    "docker/compose", "tensorflow/tensorflow", "langchain-ai/langchain", "microsoft/TypeScript", "godotengine/godot",
    "neovim/neovim", "postgres/postgres", "home-assistant/core",
]
SOURCES += [
    {"name": f"GitHub · {r}", "url": f"https://github.com/{r}/releases.atom", "type": "release", "repo": r,
     "hint": "software", "kind": "release", "limit": 1}
    for r in RELEASE_REPOS
]

# Google News trae de todo: solo se aceptan sus noticias de estos medios
# (fuera webs de "acciones para comprar", cripto y agregadores).
GNEWS_ALLOW = {
    "CNN", "Reuters", "Bloomberg", "Bloomberg.com", "CNBC", "Financial Times", "The Wall Street Journal", "WSJ",
    "The New York Times", "The Washington Post", "Axios", "Fortune", "Business Insider", "The Information",
    "Forbes", "The Economist", "Nikkei Asia", "South China Morning Post", "The Guardian", "BBC", "AP News",
    "TechCrunch", "The Verge", "Ars Technica", "Wired", "Engadget", "VentureBeat", "ZDNET", "ZDNet",
    "Tom's Hardware", "TechPowerUp", "Notebookcheck", "PCWorld", "PC Gamer",
    "AnandTech", "The Register", "Digital Trends", "Yahoo Tech", "Gizmodo", "9to5Mac", "MacRumors",
    }

# Fuentes especializadas: su seccion "pista" vale tanto como una palabra clave
# (una release de ollama o un post de LWN son de su seccion aunque el titulo no lo diga).
SPECIALIST = {
    "Phoronix", "ServeTheHome", "SemiAnalysis", "NVIDIA Blog", "MIT Tech Review IA", "Hugging Face Blog",
    "OpenAI News", "Simon Willison", "The Decoder", "Google AI Blog", "Import AI", "Latent Space",
    "GitHub Blog", "InfoQ", "Lobsters", "LWN", "AWS News", "Cloudflare Blog", "Show HN",
    "BleepingComputer", "The Hacker News", "Krebs on Security", "SecurityWeek", "Dark Reading", "Una al día",
    "HF Daily Papers", "arXiv cs.AI", "arXiv cs.CR", "Stratechery",
    "CyberScoop", "Schneier on Security", "Cisco Talos", "Unit 42", "Microsoft Security", "Google DeepMind",
    "Rust Blog", "Kubernetes Blog", "The Next Platform", "SemiEngineering",
}
for _s in SOURCES:
    _s["hint_weight"] = 3 if (_s["name"] in SPECIALIST or _s.get("kind") in ("release", "paper")) else 2

# Transparencia: que tipo de fuente es cada una. Se muestra al usuario en la web.
TIER_INFO = {
    "newsroom": ("Newsrooms", "Tech publications with editors and a corrections policy."),
    "official": ("Official", "Announcements from the company or project itself, including GitHub releases."),
    "research": ("Research", "Papers from arXiv and the Hugging Face daily papers list. Not peer-reviewed yet."),
    "expert": ("Expert writers", "Independent analysts and engineers with a long public track record."),
    "community": ("Community-voted", "Links that developers vote up. The story itself comes from the linked site."),
}
TIERS = {
    "official": ["Hugging Face Blog", "OpenAI News", "GitHub Blog", "NVIDIA Blog", "Google AI Blog", "AWS News",
                 "Cloudflare Blog", "Cisco Talos", "Unit 42", "Microsoft Security", "Google DeepMind", "Microsoft Research",
                 "Google Research", "Apple Newsroom", "Meta Engineering", "Mozilla", "Rust Blog", "Kubernetes Blog"],
    "research": ["HF Daily Papers", "arXiv cs.AI", "arXiv cs.CR"],
    "expert": ["Simon Willison", "Krebs on Security", "SemiAnalysis", "Import AI", "Latent Space", "Stratechery", "Schneier on Security",
               "Pragmatic Engineer", "Platformer", "EFF"],
    "community": ["Hacker News", "Show HN", "Lobsters"],
}
# Pagina principal de cada fuente (cuando no se deduce de la URL del feed).
HOME = {
    "Hacker News": "https://news.ycombinator.com", "Show HN": "https://news.ycombinator.com/show",
    "HF Daily Papers": "https://huggingface.co/papers", "arXiv cs.AI": "https://arxiv.org/list/cs.AI/recent",
    "arXiv cs.CR": "https://arxiv.org/list/cs.CR/recent", "The Hacker News": "https://thehackernews.com",
    "Ars Technica": "https://arstechnica.com", "CNBC Tech": "https://www.cnbc.com/technology/",
    "Financial Times": "https://www.ft.com/technology",
    "The Wall Street Journal": "https://www.wsj.com/tech",
    "The Washington Post": "https://www.washingtonpost.com/technology/",
    "Bloomberg": "https://www.bloomberg.com/technology",
    "ABC News": "https://abcnews.go.com/Technology",
    "CBS News": "https://www.cbsnews.com/technology/",
    "NBC News": "https://www.nbcnews.com/tech",
    "Politico": "https://www.politico.com/technology",
    "The Atlantic": "https://www.theatlantic.com/technology/",
    "The Information": "https://www.theinformation.com",
    "South China Morning Post": "https://www.scmp.com/tech",
    "Euronews Next": "https://www.euronews.com/next",
    "Rest of World": "https://restofworld.org",
    "404 Media": "https://www.404media.co",
    "GeekWire": "https://www.geekwire.com",
    "Sifted": "https://sifted.eu",
    "New Scientist": "https://www.newscientist.com",
    "MacRumors": "https://www.macrumors.com",
    "EFF": "https://www.eff.org",
    "IEEE Spectrum": "https://spectrum.ieee.org",
    "The Next Platform": "https://www.nextplatform.com",
    "Data Center Dynamics": "https://www.datacenterdynamics.com",
    "SemiEngineering": "https://semiengineering.com",
    "CyberScoop": "https://cyberscoop.com",
    "Schneier on Security": "https://www.schneier.com",
    "Cisco Talos": "https://blog.talosintelligence.com",
    "Unit 42": "https://unit42.paloaltonetworks.com",
    "Microsoft Security": "https://www.microsoft.com/en-us/security/blog/",
    "Google DeepMind": "https://deepmind.google",
    "Microsoft Research": "https://www.microsoft.com/en-us/research/",
    "Google Research": "https://research.google/blog/",
    "Apple Newsroom": "https://www.apple.com/newsroom/",
    "Meta Engineering": "https://engineering.fb.com",
    "Mozilla": "https://blog.mozilla.org",
    "Rust Blog": "https://blog.rust-lang.org",
    "Kubernetes Blog": "https://kubernetes.io/blog/",
    "The New Stack": "https://thenewstack.io",
    "InfoWorld": "https://www.infoworld.com",
    "Pragmatic Engineer": "https://newsletter.pragmaticengineer.com",
    "Platformer": "https://www.platformer.news",
    "Google News: Axios": "https://www.axios.com",
    "Google News: CNN": "https://www.cnn.com",
    "Google News: Economist": "https://www.economist.com",
    "Google News: Nikkei": "https://asia.nikkei.com",
    "BBC Technology": "https://www.bbc.com/technology", "The Guardian": "https://www.theguardian.com/technology",
    "The New York Times": "https://www.nytimes.com/section/technology", "NPR": "https://www.npr.org/sections/technology/",
    "Google News: Reuters": "https://www.reuters.com/technology/", "Google News: AP": "https://apnews.com/technology",
    "Google News: bolsa tech": "https://news.google.com", "Google News: IA negocio": "https://news.google.com",
    "MIT Tech Review IA": "https://www.technologyreview.com", "Notebookcheck": "https://www.notebookcheck.net",
    "InfoQ": "https://www.infoq.com", "Google AI Blog": "https://blog.google/technology/ai/",
    "AWS News": "https://aws.amazon.com/blogs/aws/", "Import AI": "https://importai.substack.com",
}
for _s in SOURCES:
    _s["tier"] = next((t for t, names in TIERS.items() if _s["name"] in names),
                      "official" if _s["type"] == "release" else "newsroom")

# Categorias en el orden en que se muestran en la web.
CATEGORIES = {
    "ia":        {"label": "Inteligencia Artificial"},
    "chips":     {"label": "Chips y CPUs"},
    "gpu":       {"label": "Gráficas (GPU)"},
    "mercados":  {"label": "Mercados y negocio"},
    "software":  {"label": "Software y Dev"},
    "seguridad": {"label": "Ciberseguridad"},
    "gadgets":   {"label": "Móviles y gadgets"},
    "ciencia":   {"label": "Papers e investigación"},
    "otros":     {"label": "Otros"},
}

# Palabras que restan puntos: si aparecen en el titulo, la noticia no es de esa
# seccion aunque coincida otra palabra clave.
NEGATIVE = {
    "chips": ["word processor", "food processor", "potato chips", "chocolate chips"],
    "software": ["horror", "adventure game"],
    "gadgets": ["mod", "speedrun"],
}
# Videojuegos, cine y series: restan en todas las secciones (no es noticia de informatica).
NEGATIVE_ALL = [
    "gameplay", "footage", "trailer", "goty", "nominados", "videojuego", "videojuegos", "sequel", "remake",
    "star wars", "marvel", "netflix series", "season 2", "season 3", "episode", "counter-strike",
    "boss fight", "open-world", "open world",
]

# Palabras clave (minusculas). Se busca palabra completa en titulo + resumen.
# Titulo cuenta x3. Puntuacion minima para entrar en una categoria: 2.
KEYWORDS = {
    "ia": [
        "ai", "ia", "artificial intelligence", "inteligencia artificial", "llm", "llms", "gpt", "chatgpt",
        "openai", "anthropic", "claude", "gemini", "deepmind", "mistral", "llama", "copilot", "machine learning",
        "deep learning", "neural", "transformer", "agent", "agents", "agentic", "diffusion", "generative",
        "hugging face", "inference", "training run", "model weights", "rag", "multimodal", "xai", "grok",
        "deepseek", "qwen", "agi", "chatbot", "prompt",
    ],
    "chips": [
        "cpu", "cpus", "processor", "procesador", "chip", "chips", "semiconductor", "semiconductors",
        "semiconductores", "tsmc", "intel", "amd", "arm", "risc-v", "qualcomm", "snapdragon", "apple silicon",
        "m4", "m5", "ryzen", "epyc", "xeon", "core ultra", "foundry", "wafer", "nm", "2nm", "3nm", "18a",
        "lithography", "asml", "euv", "samsung foundry", "broadcom", "micron", "hbm", "dram", "nand", "ssd",
        "motherboard", "chipset", "datacenter", "data center", "server", "servers", "tpu", "npu",
    ],
    "gpu": [
        "gpu", "gpus", "graphics card", "tarjeta gráfica", "gráfica", "gráficas", "geforce", "rtx", "radeon",
        "rx", "arc", "nvidia", "cuda", "blackwell", "rubin", "hopper", "h100", "h200", "b200", "gb200",
        "rdna", "dlss", "fsr", "ray tracing", "vram",
    ],
    "mercados": [
        "jensen huang", "crypto", "bitcoin", "congress", "congreso", "stock", "stocks", "shares", "share price", "market cap", "valuation", "investors", "investor",
        "earnings", "revenue", "profit", "quarter", "quarterly", "q1", "q2", "q3", "q4", "nasdaq", "s&p",
        "wall street", "ipo", "acquisition", "acquires", "acquire", "merger", "funding", "raises", "billion",
        "trillion", "layoffs", "despidos", "bolsa", "acciones", "inversores", "valoración", "beneficios",
        "ingresos", "resultados", "adquisición", "tariff", "tariffs", "aranceles", "export controls",
        "antitrust", "lawsuit", "multa", "regulation", "regulación", "ftc", "eu commission",
        "comisión europea", "selloff", "plunge", "plunges", "soars", "rally", "desploma", "dispara", "bubble",
        "burbuja", "ceo", "startup", "series a", "series b", "unicorn",
    ],
    "software": [
        "s3", "css", "protocol", "compilers", "browsers", "language", "lenguaje", "userland", "failover", "snaps", "software", "developer", "developers", "programming", "programación", "programmer", "github", "gitlab",
        "open source", "código abierto", "linux", "kernel", "windows", "macos", "ios", "android", "python",
        "javascript", "typescript", "rust", "java", "kotlin", "swift", "c++", "framework", "library",
        "api", "sdk", "actualización", "browser", "navegador", "chrome",
        "firefox", "database", "postgres", "kubernetes", "docker", "cloud", "aws", "azure", "devops", "ide",
        "vscode", "compiler", "npm", "pypi",
    ],
    "seguridad": [
        "encryption", "cryptography", "post-quantum", "pqc", "cybersecurity", "cyber", "nsa", "kev", "known exploited", "flaw", "flaws", "breached", "hackeo", "password", "passwords", "contraseñas", "two-factor", "2fa", "security", "seguridad", "vulnerability", "vulnerabilidad", "cve", "exploit", "exploited", "zero-day",
        "0-day", "malware", "ransomware", "phishing", "breach", "hack", "hacked", "hackers", "hacker",
        "ciberataque", "cyberattack", "attack", "backdoor", "botnet", "patch", "parche", "leak", "filtración",
        "data breach", "spyware", "trojan", "apt", "cisa", "infostealer", "ddos",
    ],
    "gadgets": [
        "esim", "wifi", "wi-fi", "wifi 7", "router", "earbuds", "power bank", "kindle", "tvs", "televisores", "buds", "altavoz", "gopro", "starlink", "iphone", "ipad", "pixel", "galaxy", "smartphone", "móvil", "phone", "watch", "smartwatch", "headphones",
        "airpods", "laptop", "portátil", "macbook", "tablet", "vision pro", "vr", "headset", "wearable",
        "console", "consola", "playstation", "xbox", "steam deck", "camera", "gadget",
    ],
    "ciencia": [
        "paper", "research", "researchers", "investigación", "study", "estudio", "arxiv", "quantum", "cuántica",
        "qubit", "qubits", "benchmark", "dataset", "university", "universidad",
    ],
}
