# dw-languages

Every text of [dw-engine](https://github.com/Indie-Modding-Games/dw-engine) games, in 27 languages.

- `packs/game_texts/localization/<language>`: the interface: menus, options, battles, cards, the world map.
  `orion.yaml` has what only the windows of [dw-ui-modern](https://github.com/Indie-Modding-Games/dw-ui-modern) say.
- `packs/game_texts/text/<language>`: items the engine adds.
- `packs/<language>-translation`: the story, the names and the signs of one language.

To correct a text, change it in its language's file and keep everything in braces, like `{name}`, as it is. A new text
goes into every language, English first.

dw-engine still ships its own copy while the move is under way, so for now a correction reaches the game once it is
copied there.

`python3 checks/texts.py` checks the files: no text missing in any language, the same `{placeholders}` as in English and
valid YAML. Pull requests run it too.

## License

[MIT](LICENSE).
