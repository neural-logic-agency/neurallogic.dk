"""Head, header and footer shared by the front page (front.py) and the reading pages (pages.py),
so navigation, fonts and company details can never drift apart. Fonts are served from this site:
no page asks Google for anything."""
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = {"en": "/", "de": "/de/", "da": "/da/"}
LABEL = {"en": "EN", "de": "DE", "da": "DA"}
# "Films" points at the programme on the front page; the rest are reading pages.
NAV = {
    "en": [("#films", "Films"), ("how-it-works", "How it works"), ("archive-conversion", "Archive conversion"), ("questions", "Questions")],
    "de": [("#films", "Filme"), ("de/so-funktioniert-es", "So funktioniert es"), ("de/archiv-konvertierung", "Archivkonvertierung"), ("de/fragen", "Fragen")],
    "da": [("#films", "Film"), ("da/saadan-virker-det", "Sådan virker det"), ("da/arkiv-konvertering", "Arkivkonvertering"), ("da/spoergsmaal", "Spørgsmål")],
}
TRADES = {
    "en": [("for/property-and-asset-management", "Property and asset management"), ("for/law-and-accounting", "Law and accounting"), ("prices", "Prices for running a web shop")],
    "de": [("de/fuer/immobilienverwaltung", "Immobilienverwaltung"), ("de/fuer/kanzleien", "Kanzleien und Steuerberatung"), ("prices", "Preise für den Shop-Betrieb (EN)")],
    "da": [("da/for/ejendomsadministration", "Ejendomsadministration"), ("da/for/advokater-og-revisorer", "Advokater og revisorer"), ("prices", "Priser på drift af webshop (EN)")],
}
# The page "AI in order" (build/order.py). "hidden": it exists at its address and nowhere else:
# noindex, in no menu, footer, sitemap.xml or llms.txt. "shown": all of these at once.
# After changing it run build/front.py, build/pages.py and build/order.py.
AI_IN_ORDER = "hidden"
ORDER_PAGES = {"en": ("ai-in-order", "AI in order"), "de": ("de/ki-in-ordnung", "KI in Ordnung"), "da": ("da/ai-i-orden", "AI i orden")}
if AI_IN_ORDER not in ("hidden", "shown"):
    raise SystemExit(f"ERROR: AI_IN_ORDER in chrome.py is {AI_IN_ORDER!r}; it must be 'hidden' or 'shown'")
if AI_IN_ORDER == "shown":
    for _lang, _entry in ORDER_PAGES.items():
        NAV[_lang].insert(1, _entry)
WORDS = {
    "en": dict(nav="Pages", lang="Language", menu="Menu", write="Write to us", skip="Skip to the content",
               brand="Neural Logic is a brand of Axon Trade ApS. Contracts, invoices and the data-processing agreement carry the company name.",
               place="Copenhagen S · Denmark", founded="Founded 18 September 2025"),
    "de": dict(nav="Seiten", lang="Sprache", menu="Menü", write="Schreiben Sie uns", skip="Zum Inhalt",
               brand="Neural Logic ist eine Marke der Axon Trade ApS. Verträge, Rechnungen und der Auftragsverarbeitungsvertrag laufen auf den Firmennamen.",
               place="København S · Dänemark", founded="Gegründet am 18. September 2025"),
    "da": dict(nav="Sider", lang="Sprog", menu="Menu", write="Skriv til os", skip="Gå til indholdet",
               brand="Neural Logic er et brand under Axon Trade ApS. Kontrakter, fakturaer og databehandleraftalen står i selskabets navn.",
               place="København S · Danmark", founded="Stiftet 18. september 2025"),
}
ICON = ("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
        "<rect width='32' height='32' rx='6' fill='%230D1519'/>"
        "<path d='M4 9l9 5 15-8-9 12 2 8-7-5-6 2 2-6z' fill='%23F0B840'/></svg>")
BIRD = '<svg class="bird" viewBox="0 0 32 32" aria-hidden="true"><path d="M3 8l10 6-3 5z" fill="#C98F22"/><path d="M13 14L29 5 19 18z" fill="#F7D680"/><path d="M13 14l6 4 2 8-8-5-5 2 2-4z" fill="#F0B840"/></svg>'


def asset(name: str) -> str:
    """Address of a file in /assets with its fingerprint, so a changed file is never served stale."""
    return f"/assets/{name}?v={hashlib.sha1((ROOT / 'assets' / name).read_bytes()).hexdigest()[:8]}"


def head_common(*sheets: str) -> str:
    fonts = "\n".join(f'<link rel="preload" as="font" type="font/woff2" crossorigin href="/assets/{f}.woff2">'
                      for f in ("source-serif-600", "instrument-sans-500"))
    return f'<link rel="icon" href="{ICON}">\n{fonts}\n' + "\n".join(
        f'<link rel="stylesheet" href="{asset(s)}">' for s in ("site.css",) + sheets)


def header(lang: str, slug: str, versions: list, over: bool = False) -> str:
    """versions: [(language, address)] of this same page; the chooser switches, it never redirects."""
    w, cur = WORDS[lang], ' aria-current="page"'
    links = "".join(
        '<a href="{}"{}>{}</a>'.format(
            (HOME[lang] if slug else "") + s if s.startswith("#") else f"/{s}/", cur if s == slug else "", label)
        for s, label in NAV[lang])
    langs = "" if len(versions) < 2 else '<nav class="langs" aria-label="{}">{}</nav>'.format(
        w["lang"], "".join(f'<a href="{a}" hreflang="{c}" lang="{c}"{cur if c == lang else ""}>{LABEL[c]}</a>' for c, a in versions))
    write = f'<a class="write" href="{HOME[lang] if slug else ""}#contact">{w["write"]}</a>'
    return f"""<a class="skip" href="#main">{w['skip']}</a>
<header class="top{' over' if over else ''}"><div class="wrap">
  <a class="mark" href="{HOME[lang]}">{BIRD}Neural Logic</a>
  <nav class="links" aria-label="{w['nav']}">{links}</nav>
  {langs}{write}
  <details class="menu"><summary>{w['menu']}</summary><nav aria-label="{w['nav']}">{links}{write}</nav></details>
</div></header>"""


def footer(lang: str) -> str:
    w = WORDS[lang]
    a = "".join(f'<li><a href="/{s}/">{t}</a></li>' for s, t in NAV[lang] if not s.startswith("#"))
    b = "".join(f'<li><a href="/{s}/">{t}</a></li>' for s, t in TRADES[lang])
    return f"""<footer class="foot"><div class="wrap">
  <div><a class="mark" href="{HOME[lang]}">{BIRD}Neural Logic</a><p>{w['brand']}</p></div>
  <ul>{a}</ul>
  <ul>{b}</ul>
  <address>Axon Trade ApS<br>Njalsgade 21F, 2.<br>2300 {w['place']}<br>CVR 45 92 07 63<br>{w['founded']}<br><a href="mailto:info@neurallogic.dk">info@neurallogic.dk</a></address>
</div></footer>"""
