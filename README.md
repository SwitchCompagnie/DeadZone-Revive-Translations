# Dead Zone Revive - Translations

Community translations for **The Last Stand: Dead Zone** (Dead Zone Revive).
Help translate the game or fix existing translations by opening a pull request.

The game runs in English. The server can serve a different language file in
place of the English one, so translating the game is simply a matter of
providing a good translation for every English string.

> **Status: in testing.** Translations are a mix of community and machine work
> and are still being reviewed. Some strings may be wrong or overflow their box
> in the interface. Reporting and fixing those is exactly what this repo is for.

## Languages

| Code | Language   | File                     |
|------|------------|--------------------------|
| `en` | English    | `en.xml` (source, do not edit) |
| `fr` | Français   | `translations_fr.json`   |
| `es` | Español    | `translations_es.json`   |
| `de` | Deutsch    | `translations_de.json`   |
| `it` | Italiano   | `translations_it.json`   |
| `pt` | Português  | `translations_pt.json`   |

These languages are offered everywhere: the Flash game, the website /play page
and the web client. The Flash font only covers Latin characters and their
accents, so this list stays Latin-script.

### Web client only

| Code | Language   | File                     |
|------|------------|--------------------------|
| `nl` | Nederlands | `translations_nl.json`   |
| `pl` | Polski     | `translations_pl.json`   |
| `tr` | Türkçe     | `translations_tr.json`   |
| `el` | Ελληνικά   | `translations_el.json`   |
| `ru` | Русский    | `translations_ru.json`   |
| `zh` | 中文       | `translations_zh.json`   |
| `ja` | 日本語     | `translations_ja.json`   |
| `ko` | 한국어     | `translations_ko.json`   |

These are only offered by the web client, which renders text with the
browser's fonts and so supports any script, Greek, Cyrillic and CJK included. They are
**not** listed in `languages.xml`, so the Flash game and the website /play page
never use them. The web client downloads `deadnet game/data/lang/<lang>.xml.gz`
directly.

## How it works

- `en.xml` is the English master. Every translatable string lives inside a
  `<![CDATA[ ... ]]>` block.
- Every string has a **key**: the path of element names leading to it in
  `en.xml`, joined with dots. When a parent repeats a name, the first keeps the
  bare name and the next ones get `[1]`, `[2]`, ...

  ```xml
  <level><![CDATA[Level %s]]></level>                 <!-- level -->
  <items>
    <knife><![CDATA[Knife]]></knife>                  <!-- items.knife -->
  </items>
  <options_vid_preset_values>
    <param><![CDATA[Low]]></param>                    <!-- options_vid_preset_values.param -->
    <param><![CDATA[Medium]]></param>                 <!-- options_vid_preset_values.param[1] -->
  </options_vid_preset_values>
  ```

- `en.json` lists every key with its English text. It is generated from
  `en.xml` (`python3 tools/lang_keys.py`) and is there to read, not to edit.
- `client.json` lists the texts `en.xml` does not have: the ones the web client
  and the Godot client added themselves (see below). Same kind of keys, English
  as the value.
- `translations_<lang>.json` maps each **key** (of `en.xml` first, then of
  `client.json`) to its translation:

  ```json
  {
    "level": "Niveau %s",
    "items.knife": "Couteau"
  }
  ```

- The build tool copies `en.xml` and replaces the text of each key with its
  translation, then adds the texts of `client.json`, producing `<lang>.xml.gz`,
  which the game server serves in place of the English file. The Flash game
  never asks for the added keys, so it shows the same as without them.
- An empty value (`""`) means "not translated yet" and stays English in-game.

## The clients' own texts

The web (React) and Godot clients have options, buttons and messages the
original game did not. Their English is in `client.json`, and they are
translated in the same `translations_<lang>.json` files as the rest.

- The **web client** reads them by key from the built `<lang>.xml.gz`
  (`Language.getString`), with the English in its code as a fallback.
- The **Godot client** has this repository as a submodule and looks its texts up
  by their English, so an English text it uses must stay exactly as in its code.
- Use a key of `en.xml` when the game already has the text, and one key for both
  clients when they show the same text.
- A few keys (`stat.…`, `blds.…`) are texts the Revive server added to the game.

To add a text: add its key and English to `client.json`, and the key to every
`translations_<lang>.json` (`""` if not translated yet). Never reuse or rename a
key: a text that changes its meaning gets a new one.

### Machine translations to review

`needs_review.json` lists, per language, the keys translated by machine that
nobody has checked. `python3 tools/review_list.py <lang>` shows them with their
English. Remove a key from the list once its translation is checked. The texts
that came from the Godot client are first translations made for that client, not
by the community: they are not in the list, but corrections are welcome.

## Repository layout

```
en.xml                     English source (reference only, do not edit)
en.json                    Every key with its English text (generated, do not edit)
client.json                The clients' own texts: key -> English
needs_review.json          Machine translations still to be checked, per language
languages.xml              List of languages offered in-game
translations_<lang>.json   The editable translation dictionaries
tools/build_translation.py Build a <lang>.xml.gz from a dictionary
tools/validate_translation.py  Check placeholders, tags and length
tools/new_language.py      Create an empty dictionary for a new language
tools/lang_keys.py         The keys of en.xml; regenerates en.json
tools/review_list.py       Show the machine translations to check
tools/migrate_to_keys.py   Convert an old English-text-keyed file to keys
```

Built `*.xml` / `*.xml.gz` files are generated and are not committed.

## Edit a translation

1. Open the `translations_<lang>.json` file for your language.
2. Find the string's key (search `en.json` and `client.json` for the English text to get it) and
   edit its value.
3. Keep these intact — see [CONTRIBUTING.md](CONTRIBUTING.md) for details:
   - **Placeholders** like `%s`, `%d`, `%u` — same ones, same count.
   - **HTML tags** like `<br/>`, `<b>`, `<font color="#...">` — same tags.
   - **Length** — keep it close to the English so it fits on screen.

Then validate:

```bash
python3 tools/validate_translation.py translations_<lang>.json
```

Optionally build the file to preview it:

```bash
python3 tools/build_translation.py <lang> translations_<lang>.json
# produces <lang>.xml.gz
```

## Start a new language

```bash
python3 tools/new_language.py <lang>      # e.g. pl, tr
# creates translations_<lang>.json with every key, empty
```

Translate the entries, then open a pull request. A maintainer adds the language
to `languages.xml` and to the website language selector.

## Older branches (English text as key)

Translation files used to be keyed on the English text. A branch started
before the switch can be converted, then merged as usual:

```bash
python3 tools/migrate_to_keys.py translations_<lang>.json
```

## For maintainers

When `en.xml` changes, run `python3 tools/lang_keys.py` to regenerate
`en.json` (CI checks that it is up to date, and that no key of `client.json` is
also in `en.xml`).

Merged `translations_<lang>.json` files are copied into the game data
(`deadnet game/data/lang/`), rebuilt with `build_translation.py`, and deployed.
The website language selector and the server language route pick them up.

For a web-client-only language, publish `<lang>.xml.gz` in
`deadnet game/data/lang/` and add it to the web client language selector. Do not
add it to `languages.xml`.
