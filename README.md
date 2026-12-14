# Steal This Model

An illustrated essay on how art came to be owned, who holds the keys, and who'll be allowed to own a machine that can learn. In English and Czech.

**Read it:** https://burningtree.github.io/steal-this-model/ · [česky](https://burningtree.github.io/steal-this-model/?lang=cs)

## Edit

| File | What's in it |
| --- | --- |
| `content/essay.en.md`, `content/essay.cs.md` | The text. `[^key]` cites a source. |
| `content/sources.json` | The sources, with notes in both languages |
| `template.html` | Layout, styles, the language switch, the contents list and the sources panel |
| `assets/` | Illustrations and fonts |

Both languages need the same paragraphs in the same order, so that the switch keeps the reader's place. The build checks that headings, illustrations, paragraphs and citations line up.

Double asterisks set a word or a letter in bold red, as in `**V**ýslovný`.

A single line beginning with `> ` sets one of the essay’s own lines in red. For a quotation in black italics, put the credit and citation on the next line, as in this example from the essay.

```md
> You have a duty to share it with the world.
> — Aaron Swartz, 2008[^manifesto]
```

## Build

```bash
python3 build.py
```

This writes `dist/index.html`, a single file with everything embedded. It needs only Python 3.9 or newer. Every push to `main` builds and publishes the page with GitHub Actions.

## Licence

No rights reserved. The text, the translation, the illustrations and the code are dedicated to the public domain under [CC0 1.0](LICENSE). You don't need to ask or give credit.

The fonts belong to their authors and are under the SIL Open Font License; see `assets/FONT-LICENCES.txt`. The essay was written by GPT-6.3-Astra and Opus-5.5. The illustrations were generated with AI.
