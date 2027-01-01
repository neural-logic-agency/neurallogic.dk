#!/usr/bin/env python3
"""Build the page "AI in order" in three languages, and its line in llms.txt when it is shown.

    python3 build/order.py

One markup (this file), one text file per language (build/order/strings.<lang>.json). Whether the page is
hidden or shown is one setting, AI_IN_ORDER in build/chrome.py. Every claim beside the film links to its
second in the film (#film-85); every answer that rests on a law or a maker's terms links to that source.
"""
import html
import json
import pathlib
import re

from chrome import AI_IN_ORDER, HOME, ORDER_PAGES, asset, footer, head_common, header
from front import PLAY, SITE, clock, esc
from pages import BEACON

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT = ROOT / "build" / "order"
LANGS = ("en", "de", "da")
SPOKEN = {"en": "en", "de": "de", "da": "en"}       # the Danish page: English sound, Danish subtitles
LENGTH = {"en": "PT2M34S", "de": "PT2M40S"}
FILM_DATE = "2027-01-01"
LAW = "https://eur-lex.europa.eu/eli/reg"
SOURCES = {
    "dt": "https://www.datatilsynet.dk/afgoerelser/afgoerelser/2026/nov/skaerpet-fokus-paa-utilsigtet-brug-af-personoplysninger-i-ai",
    "ac": "https://www.anthropic.com/legal/commercial-terms",
    "ap": "https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training",
    "mi": "https://legal.mistral.ai/terms/commercial-terms-of-service",
    "ms1": "https://learn.microsoft.com/en-us/copilot/plan/enterprise-data-protection",
    "ms2": "https://learn.microsoft.com/en-us/copilot/plan/microsoft-365-copilot-privacy",
    **{k: f"{LAW}/2016/679/oj/" for k in ("gd26", "gd30", "gd33")}, "ai": f"{LAW}/2026/1744/oj/",
}
EU = {"en": "eng", "de": "deu", "da": "dan"}
LLMS = ("- https://neurallogic.dk/ai-in-order/ — AI in order, a service on its own: find out which AI tools a firm of about 30 to 150 "
        "people uses and with which data, sort them, move them to company accounts with agreements, test a protection for names and "
        "addresses, teach staff, come back every three months. Not legal advice.\n")


def cues(lang: str) -> list:
    text = (ROOT / "films" / f"ai-in-order-{SPOKEN[lang]}.{lang}.vtt").read_text(encoding="utf-8")
    return [(int(h) * 3600 + int(m) * 60 + int(s), " ".join(line.split()))
            for h, m, s, line in re.findall(r"(\d+):(\d+):(\d+)\.\d+ --> [^\n]+\n(.+?)(?:\n\n|\Z)", text, re.S)]


def transcript(lang: str, t: dict) -> str:
    paras, last = [[]], None
    for sec, line in cues(lang):
        if last is not None and sec - last > 5 and len(paras[-1]) > 2 or len(paras[-1]) > 7:
            paras.append([])
        paras[-1].append((sec, line)); last = sec
    return f'<details class="script"><summary>{t["transcript"]}</summary><div>' + "".join(
        f'<p><a href="#film-{p[0][0]}">{clock(p[0][0])}</a> {html.escape(" ".join(l for _, l in p), quote=False)}</p>' for p in paras) + "</div></details>"


def player(lang: str, t: dict) -> str:
    names, base = {"en": "English", "de": "Deutsch", "da": "Dansk"}, f"/films/ai-in-order-{SPOKEN[lang]}"
    tracks = "".join(f'<track kind="subtitles" srclang="{c}" label="{names[c]}" src="{base}.{c}.vtt"{" default" if c == lang else ""}>' for c in LANGS)
    return f"""<div class="player">
      <video controls playsinline preload="none" poster="/films/ai-in-order.jpg" aria-label="{esc(t['h1'])}"><source src="{base}-720.mp4" type="video/mp4" media="(max-width:800px)"><source src="{base}-1080.mp4" type="video/mp4">{tracks}</video>
      <a class="start" href="#film-0"><span class="disc">{PLAY}</span><span class="lbl">{t['play']} · {t['len']}</span></a>
      <div class="end" hidden><a class="btn" href="#contact">{t['ask']}</a><a class="quiet" href="#film-0">{t['again']}</a></div>
    </div>"""


def answer(lang: str, t: dict, paras: list, keys: list) -> str:
    out = "".join(f"<p>{p}</p>" for p in paras)
    if keys:
        links = ", ".join(f'<a href="{SOURCES[k]}{EU[lang] if SOURCES[k].startswith(LAW) else ""}">{t["src"][k]}</a>' for k in keys)
        out += f'<p class="src">{t["srcs_w"] if len(keys) > 1 else t["src_w"]}: {links}. {t["read"][0].upper() + t["read"][1:]}.</p>'
    return out


def own_house(lang: str) -> str:
    """"We started with ourselves". Off until our own house has been measured: the section appears when
    build/order/own-house.json exists ({"en": {"h": heading, "p": [paragraphs]}, "de": ..., "da": ...})."""
    f = TEXT / "own-house.json"
    if not f.exists():
        return ""
    o = json.loads(f.read_text(encoding="utf-8"))[lang]
    return f'<section class="own" id="own-house"><div class="wrap"><h2>{o["h"]}</h2>{"".join(f"<p>{p}</p>" for p in o["p"])}</div></section>\n'


def structured(lang: str, t: dict, url: str) -> str:
    org, base = {"@id": f"{SITE}/#org"}, f"{SITE}/films/ai-in-order-{SPOKEN[lang]}"
    graph = [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": t["title"], "description": t["meta"], "publisher": org, "inLanguage": lang},
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Neural Logic", "legalName": "Axon Trade ApS", "url": f"{SITE}/", "email": "info@neurallogic.dk"},
        {"@type": "Service", "@id": url + "#service", "name": t["name"], "description": t["meta"], "provider": org, "areaServed": ["DK", "DE"]},
        {"@type": "VideoObject", "@id": url + "#film", "name": t["h1"], "description": t["lead"], "duration": LENGTH[SPOKEN[lang]], "thumbnailUrl": f"{SITE}/films/ai-in-order.jpg",
         "contentUrl": f"{base}-1080.mp4", "uploadDate": FILM_DATE, "inLanguage": SPOKEN[lang], "publisher": org, "transcript": " ".join(l for _, l in cues(lang))},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(a)}} for q, a, _k in t["faq"]]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render(lang: str) -> str:
    t = json.loads((TEXT / f"strings.{lang}.json").read_text(encoding="utf-8"))
    slug = ORDER_PAGES[lang][0]
    url = f"{SITE}/{slug}/"
    top = header(lang, slug, [(c, f"/{ORDER_PAGES[c][0]}/") for c in LANGS]).replace(f'href="{HOME[lang]}#contact"', 'href="#contact"')
    alt = "\n".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}/{ORDER_PAGES[c][0]}/">' for c in LANGS) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/{ORDER_PAGES["en"][0]}/">'
    robots = '<meta name="robots" content="noindex">\n' if AI_IN_ORDER == "hidden" else ""
    claims = "".join(f'<li><a href="#film-{s}" data-t="{s}"><span>{c}</span><time title="{esc(t["show"])}">{clock(s)}</time></a></li>' for s, c in t["claims"])
    know = "".join(f"<li><h3>{h}</h3><p>{p}</p></li>" for h, p in t["know"])
    steps = "".join(f'<li><h3>{h}</h3><dl>{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in zip(t["k"], cells))}</dl></li>' for h, *cells in t["steps"])
    have = "".join(f"<li>{x}</li>" for x in t["have"])
    nots = "".join(f"<li><h3>{h}</h3><p>{p}</p></li>" for h, p in t["not"])
    faq = "".join(f"<details><summary><h3>{q}</h3></summary><div>{answer(lang, t, a, k)}</div></details>" for q, a, k in t["faq"])
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{robots}<script>document.documentElement.classList.add('js')</script>
<title>{t['title']}</title>
<meta name="description" content="{esc(t['meta'])}">
<meta property="og:title" content="{esc(t['name'])} | Neural Logic">
<meta property="og:description" content="{esc(t['meta'])}">
<meta property="og:image" content="{SITE}/films/ai-in-order.jpg">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0D1519">
<link rel="canonical" href="{url}">
{alt}
{head_common('front.css', 'order.css')}
<script type="application/ld+json">
{structured(lang, t, url)}
</script>
</head>
<body class="order">
{top}
<main id="main">
<section class="film lead" id="film"><div class="wrap">
  <div class="intro"><h1>{t['h1']}</h1><p><b>{t['name']}.</b> {t['lead']}</p></div>
  {player(lang, t)}
  <div class="side"><ol class="claims" aria-label="{esc(t['show'])}">{claims}</ol></div>
  {transcript(lang, t)}
  <p class="note">{t['who']} {t['note']}</p>
</div></section>

<section class="know" id="familiar"><div class="wrap"><h2>{t['know_h']}</h2><ul>{know}</ul></div></section>

<section class="five" id="steps"><div class="wrap"><h2>{t['steps_h']}</h2><ol>{steps}</ol></div></section>

<section class="have" id="afterwards"><div class="wrap"><div><h2>{t['have_h']}</h2><p>{t['have_p']}</p></div><ul>{have}</ul></div></section>

<section class="nots" id="what-it-is-not"><div class="wrap"><h2>{t['not_h']}</h2><ul>{nots}</ul></div></section>

{own_house(lang)}<section class="faq" id="questions"><div class="wrap"><h2>{t['faq_h']}</h2><div>{faq}</div></div></section>

<section class="contact" id="contact"><div class="wrap">
  <div class="card"><h2>{t['contact_h']}</h2><p>{t['contact_p']}</p>
  <form action="mailto:info@neurallogic.dk" method="get"><label for="q">{t['contact_label']}</label>
    <div><input id="q" name="subject" type="text" autocomplete="off" placeholder="{esc(t['contact_ph'])}"><button class="btn" type="submit">{json.loads((ROOT / 'build' / 'front' / f'strings.{lang}.json').read_text(encoding='utf-8'))['contact_btn']}</button></div>
    <small>{json.loads((ROOT / 'build' / 'front' / f'strings.{lang}.json').read_text(encoding='utf-8'))['contact_small']}</small></form></div>
</div></section>
</main>
{footer(lang)}
<script src="{asset('order.js')}" defer></script>
{BEACON}
</body>
</html>
"""


def llms() -> None:
    f = ROOT / "llms.txt"
    text = f.read_text(encoding="utf-8").replace(LLMS, "")
    if AI_IN_ORDER == "shown":
        anchor = "- https://neurallogic.dk/questions/"
        if text.count(anchor) != 1:
            raise SystemExit("ERROR: the list of pages was not found in llms.txt")
        text = text.replace(anchor, LLMS + anchor)
    f.write_text(text, encoding="utf-8")


def main() -> None:
    for lang in LANGS:
        out = ROOT / ORDER_PAGES[lang][0] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(lang), encoding="utf-8")
        print("wrote", out.relative_to(ROOT))
    llms()
    print("AI in order is", AI_IN_ORDER)


if __name__ == "__main__":
    main()
