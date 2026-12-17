#!/usr/bin/env python3
"""Create translations_<lang>.json with every key of en.xml and client.json and an empty value."""
import sys

from lang_keys import all_english, dump_json


def main():
    if len(sys.argv) != 2:
        print("usage: new_language.py <lang_id>")
        sys.exit(2)
    lang = sys.argv[1]

    keys = all_english()
    path = f"translations_{lang}.json"
    dump_json({k: "" for k in keys}, path)

    print(f"wrote {path} with {len(keys)} keys to translate (empty = stays English; English text in en.json and client.json)")


if __name__ == "__main__":
    main()
