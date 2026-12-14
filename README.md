# Steal This Model

An illustrated essay on how art came to be owned, who holds the keys, and who'll be allowed to own a machine that can learn. In English and Czech.

**Read it:** https://burningtree.github.io/steal-this-model/ · [česky](https://burningtree.github.io/steal-this-model/cs/)

## Edit

| File | What's in it |
| --- | --- |
| `content/essay.en.md`, `content/essay.cs.md` | The text. `[^key]` cites a source. |
| `content/sources.json` | The sources, with notes in both languages |
| `template.html` | Layout, styles, the language switch, the contents list and the sources panel |
| `assets/` | Illustrations, fonts and the 1200 × 630 social cards `og-en.jpg` and `og-cs.jpg` |
| `build.py` | Site URL, localized descriptions, article metadata and the page builder |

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

The build needs only Python 3.9 or newer. It writes `dist/index.html` and `dist/cs/index.html`. Each file contains both languages, fonts and illustrations for offline reading. The two JPEG cards sit alongside the English page so social platforms can fetch them separately. Every push to `main` publishes `dist/` with GitHub Actions.

Share the root URL for English and `/steal-this-model/cs/` for Czech. Older `?lang=cs` links still work for readers. The dedicated Czech URL also gives link previews the Czech text and artwork without running JavaScript.

## Licence

No rights reserved. The text, the translation, the illustrations and the code are dedicated to the public domain under [CC0 1.0](LICENSE). You don't need to ask or give credit.

The fonts belong to their authors and are under the SIL Open Font License; see `assets/FONT-LICENCES.txt`. The essay was written by GPT-6.3-Astra and Opus-5.5. The illustrations were generated with AI.
