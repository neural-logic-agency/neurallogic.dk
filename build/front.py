#!/usr/bin/env python3
"""Build the front page of neurallogic.dk in every released language.

    python3 build/front.py

One markup (this file), one text file per language (build/front/strings.<lang>.json). The commitments
come from commitments.json, their single source for the page and for llms.txt. The films' subtitles
(films/film<N>-<lang>.vtt) are also the source of the transcripts on the page.

The idea of the page: it does what Frida does. Every claim beside a film carries its source, a link to
the exact second in the film where it is shown (#film-2-171), and those links can be shared.
"""
import html
import json
import pathlib
import re

from chrome import HOME, asset, footer, head_common, header
from pages import BEACON

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRONT = ROOT / "build" / "front"
SITE = "https://neurallogic.dk"
NUMBER = {"en": {7: "Seven"}, "de": {7: "Sieben"}, "da": {7: "Syv"}}
FILM_DATE = "2026-12-27"
esc = lambda s: html.escape(s, quote=True)
clock = lambda s: f"{s // 60}:{s % 60:02d}"
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg>'


def published() -> list:
    return json.loads((ROOT / "build" / "published.json").read_text(encoding="utf-8"))["languages"]


def cues(n: int, lang: str) -> list:
    text = (ROOT / "films" / f"film{n}-{lang}.vtt").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"(\d+):(\d+):(\d+)\.\d+ --> [^\n]+\n(.+?)(?:\n\n|\Z)", text, re.S):
        h, mi, s, line = m.groups()
        out.append((int(h) * 3600 + int(mi) * 60 + int(s), re.sub(r"<[^>]+>", "", " ".join(line.split()))))
    return out


def transcript(n: int, lang: str, t: dict) -> str:
    """The film as text, in paragraphs broken where the film pauses."""
    paras, last = [[]], None
    for sec, line in cues(n, lang):
        if last is not None and sec - last > 5 and len(paras[-1]) > 3 or len(paras[-1]) > 9:
            paras.append([])
        paras[-1].append((sec, line)); last = sec
    body = "".join(f'<p><a href="#film-{n}-{p[0][0]}">{clock(p[0][0])}</a> {html.escape(" ".join(l for _, l in p), quote=False)}</p>' for p in paras if p)
    return f'<details class="script"><summary>{t["transcript"]}</summary><div>{body}</div></details>'


SPOKEN = {"de"}  # page languages whose films are spoken in that language; the others hear English


def film_file(n: int, lang: str) -> str:
    """Film 1 has one file per language (its picture carries text). Films 2 to 4 have one English file
    and one more for each language in SPOKEN."""
    return f"film1-{lang}" if n == 1 else f"film{n}-{lang}" if lang in SPOKEN else f"film{n}"


def video(n: int, lang: str, t: dict) -> str:
    base = film_file(n, lang)
    names = {"en": "English", "de": "Deutsch", "da": "Dansk"}
    tracks = "".join(f'<track kind="subtitles" srclang="{c}" label="{names[c]}" src="/films/film{n}-{c}.vtt"{" default" if c == lang else ""}>'
                     for c in ("en", "de", "da"))
    return (f'<video controls playsinline preload="none" poster="/films/{n}.jpg" aria-label="{esc(t["films"][n-1]["q"])}">'
            f'<source src="/films/{base}-720.mp4" type="video/mp4" media="(max-width:800px)">'
            f'<source src="/films/{base}-1080.mp4" type="video/mp4">{tracks}</video>')


def player(n: int, lang: str, t: dict) -> str:
    f = t["films"][n - 1]
    nxt = (f'<a class="btn" href="#film-{n+1}-0">{PLAY}<span>{t["next_film"]}: {t["films"][n]["q"]}</span></a>' if n < 4
           else f'<a class="btn" href="#contact">{t["contact_h"]}</a>')
    return f"""<div class="player" data-film="{n}">
      {video(n, lang, t)}
      <a class="start" href="#film-{n}-0"><span class="disc">{PLAY}</span><span class="lbl">{t['play_film']} · {f['len']}</span></a>
      <div class="end" hidden>{nxt}<a class="quiet" href="#film-{n}-0">{t['again']}</a></div>
    </div>"""


def claims(n: int, t: dict) -> str:
    rows = "".join(f'<li><a href="#film-{n}-{s}" data-t="{s}"><span>{c}</span><time title="{esc(t["show_me"])}">{clock(s)}</time></a></li>'
                   for s, c in t[f"f{n}_claims"])
    return f'<ol class="claims" aria-label="{esc(t["show_me"])}">{rows}</ol>'


def film_section(n: int, lang: str, t: dict) -> str:
    return f"""<section class="film f{n}" id="film-{n}"><div class="wrap">
    <div class="intro"><h2>{t['films'][n-1]['q']}</h2><p>{t[f'f{n}_p']}</p></div>
    {player(n, lang, t)}
    {claims(n, t)}
    {transcript(n, lang, t)}
  </div></section>"""


def commitments(lang: str) -> str:
    items = json.loads((ROOT / "commitments.json").read_text(encoding="utf-8"))["commitments"]
    g = lambda i, k: i[k] if lang == "en" else i.get(f"{k}_{lang}", i[k])
    return len(items), "".join(f'<div><dt>{g(i,"key")}<b>{g(i,"value")}</b></dt><dd>{g(i,"page")}</dd></div>' for i in items)


def structured(lang: str, t: dict) -> str:
    url = SITE + HOME[lang]
    org = {"@id": f"{SITE}/#org"}
    graph = [
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Neural Logic", "inLanguage": ["en", "da", "de"], "publisher": org},
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": t["title"], "description": t["meta_description"],
         "isPartOf": {"@id": f"{SITE}/#website"}, "about": org, "publisher": org, "inLanguage": lang},
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Neural Logic", "alternateName": "Axon Trade ApS", "legalName": "Axon Trade ApS",
         "url": f"{SITE}/", "logo": f"{SITE}/og.png", "description": "Neural Logic builds AI colleagues that read what a company already holds, lay out the complete file for any case, quote it word for word, and state what was not found.",
         "email": "info@neurallogic.dk", "foundingDate": "2025-09-18", "founder": {"@type": "Person", "name": "Thomas Möller"},
         "address": {"@type": "PostalAddress", "streetAddress": "Njalsgade 21F, 2.", "postalCode": "2300", "addressLocality": "København S", "addressCountry": "DK"},
         "identifier": {"@type": "PropertyValue", "propertyID": "CVR", "value": "45920763"}, "sameAs": ["https://axontrade.dk/"]},
        {"@type": "Service", "@id": f"{SITE}/#service", "name": "AI colleagues for companies with a lot of data", "provider": org,
         "serviceType": "AI assistant that reads a company's archives and lays out the complete file for any case, quoted word for word, stating what was not found",
         "areaServed": ["DK", "DE", "EU"], "audience": {"@type": "BusinessAudience", "name": "Businesses whose knowledge sits in data and files: property and asset management, law and accounting practices, insurance, trading and wholesale, engineering and construction, agencies"},
         "termsOfService": "Processed in Europe under a data-processing agreement; a difficult question can go to an expert model outside Europe with placeholders instead of personal data; decisions stay with people; the converted archive stays the client's."},
    ]
    for n, f in enumerate(t["films"], 1):
        base = film_file(n, lang)
        graph.append({"@type": "VideoObject", "@id": f"{url}#film-{n}", "name": f["q"], "description": f["desc"], "duration": f["iso"],
                      "thumbnailUrl": f"{SITE}/films/{n}.jpg", "contentUrl": f"{SITE}/films/{base}-1080.mp4", "uploadDate": FILM_DATE,
                      "inLanguage": lang if lang in SPOKEN else "en", "publisher": org, "transcript": " ".join(l for _, l in cues(n, lang))})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render(lang: str, langs: list) -> str:
    t = json.loads((FRONT / f"strings.{lang}.json").read_text(encoding="utf-8"))
    count, rows = commitments(lang)
    url = SITE + HOME[lang]
    alt = "\n".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}{HOME[c]}">' for c in langs) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/">'
    strip = "".join(
        f'<li><a href="#film-{n}-0"><img src="/films/{n}-s.jpg" width="480" height="270" alt=""><span class="q">{f["q"]}</span><span class="len">{f["len"]}</span></a></li>'
        for n, f in enumerate(t["films"], 1))
    papers = "".join(f'<li><small>{d}</small><b>{h}</b><mark>{m}</mark><i></i><i></i><i></i></li>' for d, h, m in t["papers"])
    steps = "".join(f"<li><h3>{h}</h3><p>{p}</p></li>" for h, p in t["steps"])
    links = "".join(f'<a class="more" href="{a}">{l}</a>' for a, l in t["start_links"])
    people = "".join(f'<li{" class=live" if live else ""}><h3>{n}</h3><p>{p}</p><span class="st">{s}</span></li>' for n, p, s, live in t["colleagues"])
    fits = "".join(f'<li>{f"<a href={chr(34)}{a}{chr(34)}>" if a else "<div>"}<h3>{h}</h3><p>{p}</p>{"</a>" if a else "</div>"}</li>' for h, p, a in t["fits"])
    how = {"en": "/how-it-works/", "de": "/de/so-funktioniert-es/", "da": "/da/saadan-virker-det/"}[lang]
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.classList.add('js')</script>
<title>{t['title']}</title>
<meta name="description" content="{esc(t['meta_description'])}">
<meta property="og:title" content="Neural Logic">
<meta property="og:description" content="{esc(t['og_description'])}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0D1519">
<link rel="canonical" href="{url}">
{alt}
{head_common('front.css')}
<script type="application/ld+json">
{structured(lang, t)}
</script>
</head>
<body class="front">
{header(lang, "", [(c, HOME[c]) for c in langs], over=True)}
<main id="main">
<section class="hero" id="film-1">
  <div class="sky" aria-hidden="true"><video muted loop playsinline preload="none" poster="/films/opening.jpg" data-wide="/films/opening.mp4" data-phone="/films/opening-phone.mp4"></video></div>
  <div class="wrap words">
    <h1>{t['h1']}</h1>
    <p>{t['hero_p']}</p>
    <div class="act"><a class="btn big" href="#film-1-0">{PLAY}<span>{t['watch']}</span><small>{t['watch_len']}</small></a></div>
  </div>
  <button class="still" type="button" data-pause="{esc(t['pause'])}" data-play="{esc(t['resume'])}" hidden>{t['pause']}</button>
  <div class="screen">{player(1, lang, t)}<button class="shut" type="button">{t['close']}</button></div>
</section>
<nav class="programme" id="films" aria-label="{esc(t['programme'])}"><div class="wrap"><h2>{t['programme']}</h2><ol>{strip}</ol>
  <p class="note">{t['films_note']}</p>{transcript(1, lang, t)}</div></nav>

<section class="case" id="case"><div class="wrap">
  <div class="say"><h2>{t['case_h']}</h2>{''.join(f'<p>{p}</p>' for p in t['case_p'])}<a class="more" href="{how}">{t['case_link']}</a></div>
  <figure class="desk">
    <div class="mail"><small>{t['mail_from']}</small><span class="sent">{t['mail_state']}</span><b>{t['mail_subject']}</b><p>{t['mail_text']}</p></div>
    <ol class="papers">{papers}<li class="gone"><b>{t['missing'][0]}</b><span>{t['missing'][1]}</span></li></ol>
    <div class="answer"><svg class="bird" viewBox="0 0 32 32" aria-hidden="true"><path d="M3 8l10 6-3 5z" fill="#A87414"/><path d="M13 14L29 5 19 18z" fill="#EDBE55"/><path d="M13 14l6 4 2 8-8-5-5 2 2-4z" fill="#D2982B"/></svg><p>{t['answer']}</p></div>
    <figcaption>{t['case_note']}</figcaption>
  </figure>
</div></section>

{film_section(2, lang, t)}
{film_section(3, lang, t)}
{film_section(4, lang, t)}

<section class="begin" id="start"><div class="wrap">
  <div class="intro"><h2>{t['start_h']}</h2><p>{t['start_p']}</p></div>
  <ol class="steps">{steps}</ol>
  <p class="links">{links}</p>
</div></section>

<section class="vows" id="commitments"><div class="wrap">
  <h2>{t['commitments_h'].replace('{n}', NUMBER[lang][count])}</h2>
  <dl>{rows}</dl>
</div></section>

<section class="team" id="colleagues"><div class="wrap">
  <h2>{t['colleagues_h']}</h2>
  <ul>{people}</ul>
</div></section>

<section class="fits" id="fits"><div class="wrap">
  <h2>{t['fits_h']}</h2>
  <ul>{fits}</ul>
</div></section>

<section class="contact" id="contact"><div class="wrap">
  <div class="card"><h2>{t['contact_h']}</h2><p>{t['contact_p']}</p>
  <form action="mailto:info@neurallogic.dk" method="get"><label for="q">{t['contact_label']}</label>
    <div><input id="q" name="subject" type="text" autocomplete="off" placeholder="{esc(t['contact_ph'])}"><button class="btn" type="submit">{t['contact_btn']}</button></div>
    <small>{t['contact_small']}</small></form></div>
</div></section>
</main>
{footer(lang)}
<script src="{asset('front.js')}" defer></script>
{BEACON}
</body>
</html>
"""


def main() -> None:
    langs = [c for c in ("en", "de", "da") if c in published()]
    for lang in langs:
        out = ROOT / HOME[lang].strip("/") / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(lang, langs), encoding="utf-8")
        print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
