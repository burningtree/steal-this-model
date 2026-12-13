# Steal This Model

An illustrated essay on how art came to be owned, who holds the keys, and why the lock won't survive a machine that can learn. In English and Czech.

**Read it:** https://burningtree.github.io/steal-this-model/ · [česky](https://burningtree.github.io/steal-this-model/?lang=cs)

## Edit

| File | What's in it |
| --- | --- |
| `content/essay.en.md`, `content/essay.cs.md` | The text. `[^key]` cites a source and `{{player:tallis}}` places a player. |
| `content/o-nata-lux.json` | Tallis's *O nata lux* (1575) as notes: `[midi pitch, start, length]` in crotchets, one list per voice |
| `content/sources.json` | The sources, with notes in both languages |
| `template.html` | Layout, styles, the language switch and the sources panel |
| `assets/` | Illustrations and fonts |

Both languages need the same paragraphs in the same order, so that the switch keeps the reader's place.

## Build

```bash
python3 build.py
```

This writes `dist/index.html`, a single file with everything embedded. It needs only Python 3.9 or newer. Every push to `main` builds and publishes the page with GitHub Actions.

## Licence

No rights reserved. The text, the translation, the illustrations and the code are dedicated to the public domain under [CC0 1.0](LICENSE). You don't need to ask or give credit.

The fonts belong to their authors and are under the SIL Open Font License; see `assets/FONT-LICENCES.txt`. The notes of *O nata lux* come from [David Wake's edition](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=949) at the Mutopia Project, also CC0. The illustrations were generated with AI.
