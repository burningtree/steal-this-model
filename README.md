# Steal This Model

An illustrated essay on how art came to be owned, who holds the keys, and why the lock won't survive a machine that can learn. In English and Czech.

**Read it:** https://burningtree.github.io/steal-this-model/ · [česky](https://burningtree.github.io/steal-this-model/?lang=cs)

## Edit

| File | What's in it |
| --- | --- |
| `content/essay.en.md`, `content/essay.cs.md` | The text. `[^key]` cites a source. |
| `content/sources.json` | The sources, with notes in both languages |
| `template.html` | Layout, styles, the language switch, the contents list and the sources panel |
| `melody.js` | The editable tune, playback and MIDI and WAV downloads |
| `assets/` | Illustrations and fonts |

Both languages need the same paragraphs in the same order, so that the switch keeps the reader's place. The build checks that headings, illustrations, paragraphs and citations line up.

The final staff plays an original eight-note tune. Tap notes or use the up and down arrow keys to change their pitch. **Change rhythm** cycles between three patterns. **Keep a copy** embeds your current arrangement in the offline page. The audio is synthesised locally.

## Build

```bash
python3 build.py
```

This writes `dist/index.html`, a single file with everything embedded. It needs only Python 3.9 or newer. Every push to `main` builds and publishes the page with GitHub Actions.

## Licence

No rights reserved. The text, the translation, the illustrations and the code are dedicated to the public domain under [CC0 1.0](LICENSE). You don't need to ask or give credit.

The fonts belong to their authors and are under the SIL Open Font License; see `assets/FONT-LICENCES.txt`. The illustrations were generated with AI.
