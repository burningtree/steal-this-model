#!/usr/bin/env python3
"""Build the English and Czech pages and their social preview images.

Needs only Python 3.9 or newer. Run: python3 build.py
"""
import base64
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://burningtree.github.io/steal-this-model/"
PUBLISHED = "2026-12-13"
EDITIONS = {
    "en": {
        "headline": "Steal This Model",
        "description": "Who owns a machine that has learnt from all of us? An illustrated history of copyright, from Elizabeth I to generative AI.",
        "alt": "Steal This Model. A flock of vinyl records flies out of a gramophone and turns into birds.",
        "locale": "en_GB",
        "url": SITE,
    },
    "cs": {
        "headline": "Ukradni tenhle model",
        "description": "Komu patří stroj, který se učil od nás všech? Ilustrované dějiny autorského práva od Alžběty I. po generativní umělou inteligenci.",
        "alt": "Ukradni tenhle model. Z gramofonu vylétá hejno desek a mění se v ptáky.",
        "locale": "cs_CZ",
        "url": SITE + "cs/",
    },
}
MIME = {".woff2": "font/woff2", ".webp": "image/webp"}
WORDS_PER_MINUTE = {"en": 225, "cs": 210}
STAFF = '<svg viewBox="0 0 680 116" preserveAspectRatio="none" aria-hidden="true" fill="none" stroke="#cf341c" stroke-linecap="round"><path d="M 1 28 q 155 1.3 316 .1 t 361 -.1" stroke-width="1.4" /><path d="M 4 43 q 155 -0.7 316 .1 t 359 -.1" stroke-width="1.45" /><path d="M 2 58 q 155 1.1 316 .1 t 358 -.1" stroke-width="1.7" /><path d="M 1 73 q 155 -0.6 316 .1 t 362 -.1" stroke-width="1.5" /><path d="M 4 88 q 155 0.8 316 .1 t 357 -.1" stroke-width="1.7" /></svg>'
SOURCE_LABEL = {"en": "Source", "cs": "Zdroj"}
CITE = re.compile(r"\[\^(\w+)\]")
QUOTATION = re.compile(r"> (.+)\n> — (.+)\[\^(\w+)\]")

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


def reference(key, lang, order):
    source, number = sources[key], order.index(key) + 1
    title = html.escape(source["title"])
    return (
        f'<a class="ref" href="{html.escape(source["url"])}" '
        f'data-ref="{number}" aria-haspopup="dialog" '
        f'aria-label="{SOURCE_LABEL[lang]} {number}, {title}">{number}</a>'
    )


def paragraph(text, lang, order):
    text = re.sub(r"\*\*(\w+)\*\*", r"<strong>\1</strong>", tidy(text, lang))
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)

    def cite(match):
        word, key = match.groups()
        return f'<span class="cite-word">{word}{reference(key, lang, order)}</span>'

    text = re.sub(r"([^\s ]+?)\[\^(\w+)\]", cite, text)
    return f"<p>{text}</p>"


def essay(lang, order, primary):
    """Render one language. Returns its HTML, its contents list and reading time in minutes."""
    blocks = (ROOT / f"content/essay.{lang}.md").read_text("utf-8").strip().split("\n\n")
    out, contents, words, pictures = [], [], 0, 0
    for block in blocks:
        picture = re.fullmatch(r"!\[(.*)\]\((.+)\)", block)
        if picture:
            alt, name = picture.groups()
            # The initial language works without JavaScript. Embed each picture only once.
            attrs = f'data-copy="{pictures}" ' if lang != primary else ""
            tail = "" if lang != primary else f' loading="lazy" src="{asset(name)}"'
            out.append(f'<figure class="illustration"><img class="ink" {attrs}alt="{html.escape(alt)}" width="1942" height="809"{tail}></figure>')
            pictures += 1
            continue
        words += len(CITE.sub("", block).split())
        quotation = QUOTATION.fullmatch(block)
        if quotation:
            quote, credit, key = quotation.groups()
            url = html.escape(sources[key]["url"])
            out.append(
                f'<figure class="quotation"><blockquote cite="{url}">{html.escape(tidy(quote, lang))}</blockquote>'
                f'<figcaption>{html.escape(credit)}{reference(key, lang, order)}</figcaption></figure>'
            )
        elif block.startswith("> "):
            if "\n" in block or CITE.search(block):
                raise SystemExit(f"Check quote attribution: {block}")
            out.append(f"<blockquote>{tidy(block[2:], lang)}</blockquote>")
        elif block.startswith("## "):
            title, anchor = tidy(block[3:], lang), f"{lang}-{len(contents) + 1}"
            out.append(f'<h2 id="{anchor}">{title}</h2>')
            contents.append(f'<li><a href="#{anchor}">{title}</a></li>')
        else:
            out.append(paragraph(block, lang, order))
            if len(out) == 1:
                out.append(f'<div class="paper-score" aria-hidden="true">{STAFF}</div>')
    return "\n".join(out), "".join(contents), round(words / WORDS_PER_MINUTE[lang])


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


def script_json(value):
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")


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

    # The language switch and picture reuse both depend on matching block positions.
    def layout(lang):
        blocks = (ROOT / f"content/essay.{lang}.md").read_text("utf-8").strip().split("\n\n")
        return [("picture", b.rsplit("](", 1)[-1]) if b.startswith("![") else
                "quotation" if QUOTATION.fullmatch(b) else "heading" if b.startswith("## ") else
                "quote" if b.startswith("> ") else "p"
                for b in blocks]

    if layout("en") != layout("cs"):
        raise SystemExit("Match the paragraphs, headings and illustrations in English and Czech.")

    editions = {
        lang: {**info, "image": SITE + f"og-{lang}.jpg"}
        for lang, info in EDITIONS.items()
    }
    common = {
        "editions": script_json(editions),
        "published": PUBLISHED,
        "site": SITE,
        "sources": "\n".join(source_item(n, key) for n, key in enumerate(order, 1)),
        "font-licences": html.escape((ROOT / "assets/FONT-LICENCES.txt").read_text("utf-8")),
    }
    template = (ROOT / "template.html").read_text("utf-8")
    out = ROOT / "dist"
    for primary, info in editions.items():
        other = "cs" if primary == "en" else "en"
        values = {**common, **{k: html.escape(v) for k, v in info.items()}}
        values["language"] = "cs" if primary == "cs" else "en-GB"
        values["alternate"] = editions[other]["locale"]
        values["en-pressed"] = str(primary == "en").lower()
        values["cs-pressed"] = str(primary == "cs").lower()
        values["article"] = script_json({
            "@context": "https://schema.org",
            "@type": "Article",
            "publisher": {"@type": "Organization", "name": "Public Copy"},
            "creditText": "GPT-6.3-Astra & Opus-5.5",
            "datePublished": PUBLISHED,
            "license": "https://creativecommons.org/publicdomain/zero/1.0/",
            "inLanguage": values["language"],
            **{k: info[k] for k in ("headline", "description", "image", "url")},
        })
        for lang in editions:
            body, contents, minutes = essay(lang, order, primary)
            values[f"essay:{lang}"] = body
            values[f"contents:{lang}"] = contents
            values[f"minutes:{lang}"] = str(minutes)
        page = re.sub(
            r"\{\{([\w:.-]+)\}\}",
            lambda m: asset(m[1][6:]) if m[1].startswith("asset:") else values[m[1]],
            template,
        )
        dest = out / info["url"].removeprefix(SITE) / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, "utf-8")
        shutil.copyfile(ROOT / "assets" / f"og-{primary}.jpg", out / f"og-{primary}.jpg")
        print(f"{dest.relative_to(ROOT)}  {dest.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
