# Steal This Model

An illustrated essay on how music came to be owned, who holds the keys, and why the lock won't survive a machine that can learn. In English and Czech.

**Read it:** https://burningtree.github.io/steal-this-model/ · [česky](https://burningtree.github.io/steal-this-model/?lang=cs)

## Edit

| File | What's in it |
| --- | --- |
| `content/essay.en.md`, `content/essay.cs.md` | The text. `[^key]` cites a source. |
| `content/sources.json` | The sources, with notes in both languages |
| `template.html` | Layout, styles, the language switch and the sources panel |
| `assets/` | Illustrations and fonts |

Both languages need the same paragraphs in the same order, so that the switch keeps the reader's place.

## Build

```bash
python3 build.py
```

This writes `dist/index.html`, a single file with everything embedded. It needs only Python 3.9 or newer. Every push to `main` builds and publishes the page with GitHub Actions.

## Credits

The illustrations were generated with AI. The fonts are under the SIL Open Font License; see `assets/FONT-LICENCES.txt`.
