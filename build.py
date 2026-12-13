#!/usr/bin/env python3
"""Build the essay into one self-contained page: dist/index.html.

Needs only Python 3.9 or newer. Run: python3 build.py
"""
import base64
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MIME = {".woff2": "font/woff2", ".webp": "image/webp"}
WORDS_PER_MINUTE = {"en": 225, "cs": 210}
SOURCE_LABEL = {"en": "Source", "cs": "Zdroj"}
MBUBE = "https://www.youtube.com/watch?v=KOoyDZSQbXw"
PLAYERS = {
    "mbube": {
        "en": {
            "title": "Mbube",
            "by": "Solomon Linda’s Original Evening Birds · Johannesburg, 1939",
            "state": "Locked here until 31 December 2039",
            "link": "Listen on YouTube",
        },
        "cs": {
            "title": "Mbube",
            "by": "Solomon Linda’s Original Evening Birds · Johannesburg, 1939",
            "state": "Tady pod zámkem do 31. prosince 2039",
            "link": "Poslechnout na YouTube",
        },
    },
    "tallis": {
        "en": {
            "title": "O nata lux",
            "by": "Thomas Tallis · London, 1575",
            "play": "Play O nata lux",
            "pause": "Pause O nata lux",
            "alt": "Two empty staves. As the piece plays, its five voices are written onto them.",
            "state": "Free. Sung by your browser.",
        },
        "cs": {
            "title": "O nata lux",
            "by": "Thomas Tallis · Londýn, 1575",
            "play": "Přehrát O nata lux",
            "pause": "Pozastavit O nata lux",
            "alt": "Dvě prázdné osnovy. Jak skladba hraje, zapisuje se do nich jejích pět hlasů.",
            "state": "Volné dílo. Zpívá váš prohlížeč.",
        },
    },
}
CITE = re.compile(r"\[\^(\w+)\]")

sources = json.loads((ROOT / "content/sources.json").read_text("utf-8"))


def asset(name):
    path = ROOT / "assets" / name
    data = base64.b64encode(path.read_bytes()).decode()
    return f"data:{MIME[path.suffix]};base64,{data}"


def tidy(text, lang):
    """Keep Czech one-letter words and numbers with the word that follows."""
    if lang != "cs":
        return text
    nbsp = " "
    text = re.sub(r"(?<![\w’])([KkSsVvZzOoUuAaIi]) ", rf"\1{nbsp}", text)
    text = re.sub(rf"(?<={nbsp})([KkSsVvZzOoUuAaIi]) ", rf"\1{nbsp}", text)
    return re.sub(r"(\d\.?) (?=\w)", rf"\1{nbsp}", text)


def paragraph(text, lang, order):
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", tidy(text, lang))

    def cite(match):
        word, key = match.groups()
        source, number = sources[key], order.index(key) + 1
        title = html.escape(source["title"])
        return (
            f'<span class="cite-word">{word}<a class="ref" href="{html.escape(source["url"])}" '
            f'data-ref="{number}" aria-haspopup="dialog" '
            f'aria-label="{SOURCE_LABEL[lang]} {number}, {title}">{number}</a></span>'
        )

    text = re.sub(r"([^\s ]+?)\[\^(\w+)\]", cite, text)
    return f"<p>{text}</p>"


def player(name, lang):
    """A piece the page can play, or an empty stave for one it may not."""
    words = {key: html.escape(tidy(value, lang)) for key, value in PLAYERS[name][lang].items()}
    head = (
        f'<div class="piece"><div class="piece-title">{words["title"]}</div>'
        f'<div class="piece-by">{words["by"]}</div></div>'
    )
    if name == "mbube":
        return (
            '<div class="player locked"><div class="player-head"><span class="disc" aria-hidden="true">'
            '<svg viewBox="0 0 24 24"><rect x="5.5" y="10.5" width="13" height="9" rx="1.2"/>'
            '<path d="M8.5 10.5V7.6a3.5 3.5 0 0 1 7 0v2.9"/></svg></span>'
            f'{head}</div><div class="stave" aria-hidden="true"></div>'
            f'<div class="player-foot"><span>{words["state"]}</span>'
            f'<a href="{MBUBE}" target="_blank" rel="noopener noreferrer">{words["link"]}</a></div></div>'
        )
    return (
        '<div class="player"><div class="player-head">'
        f'<button type="button" class="disc play" aria-label="{words["play"]}" '
        f'data-play="{words["play"]}" data-pause="{words["pause"]}">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-play" d="M8.5 5.8v12.4L18.6 12z"/>'
        '<path class="i-pause" d="M8 6h3v12H8zM13.4 6h3v12h-3z"/></svg></button>'
        f'{head}</div><canvas class="score" role="img" aria-label="{words["alt"]}"></canvas>'
        f'<div class="player-foot"><span>{words["state"]}</span><span class="clock"></span></div></div>'
    )


def essay(lang, order):
    """Render one language. Returns its HTML and reading time in minutes."""
    blocks = (ROOT / f"content/essay.{lang}.md").read_text("utf-8").strip().split("\n\n")
    out, words, pictures = [], 0, 0
    for block in blocks:
        picture = re.fullmatch(r"!\[(.*)\]\((.+)\)", block)
        if picture:
            alt, name = picture.groups()
            # The Czech page borrows the English pictures, so each is embedded once.
            attrs = f'data-copy="{pictures}" ' if lang != "en" else ""
            tail = "" if lang != "en" else f' loading="lazy" src="{asset(name)}"'
            out.append(f'<figure><img class="ink" {attrs}alt="{html.escape(alt)}" width="1942" height="809"{tail}></figure>')
            pictures += 1
            continue
        piece = re.fullmatch(r"\{\{player:(\w+)\}\}", block)
        if piece:
            out.append(player(piece[1], lang))
            continue
        words += len(CITE.sub("", block).split())
        if block.startswith("> "):
            out.append(f"<blockquote>{tidy(block[2:], lang)}</blockquote>")
        elif block.startswith("## "):
            out.append(f"<h2>{tidy(block[3:], lang)}</h2>")
        else:
            out.append(paragraph(block, lang, order))
    return "\n".join(out), round(words / WORDS_PER_MINUTE[lang])


def source_item(number, key):
    source = sources[key]
    esc = html.escape
    en, cs = source["en"], source["cs"]
    return (
        f'<li id="ref-{number}" data-index="{number}">'
        f'<header data-l="en">{esc(en["source"])}</header>'
        f'<header data-l="cs" lang="cs">{esc(tidy(cs["source"], "cs"))}</header>'
        f'<a href="{esc(source["url"])}" target="_blank" rel="noopener noreferrer">{esc(source["title"])}</a>'
        f'<p data-l="en">{esc(en["note"])}</p>'
        f'<p data-l="cs" lang="cs">{esc(tidy(cs["note"], "cs"))}</p></li>'
    )


def main():
    cited = {
        lang: CITE.findall((ROOT / f"content/essay.{lang}.md").read_text("utf-8"))
        for lang in ("en", "cs")
    }
    order = cited["en"]
    if cited["cs"] != order:
        raise SystemExit("The two languages must cite the same sources in the same order.")
    if len(set(order)) != len(order) or set(order) != set(sources):
        raise SystemExit(f"Cite every source exactly once. Check: {set(order) ^ set(sources) or 'repeats'}")

    values = {
        "notes": (ROOT / "content/o-nata-lux.json").read_text("utf-8").replace("\n", ""),
        "sources": "\n".join(source_item(n, key) for n, key in enumerate(order, 1)),
        "font-licences": html.escape((ROOT / "assets/FONT-LICENCES.txt").read_text("utf-8")),
    }
    for lang in ("en", "cs"):
        values[f"essay:{lang}"], minutes = essay(lang, order)
        values[f"minutes:{lang}"] = str(minutes)

    page = (ROOT / "template.html").read_text("utf-8")
    page = re.sub(
        r"\{\{([\w:.-]+)\}\}",
        lambda m: asset(m[1][6:]) if m[1].startswith("asset:") else values[m[1]],
        page,
    )
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, "utf-8")
    print(f"dist/index.html  {len(page) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
