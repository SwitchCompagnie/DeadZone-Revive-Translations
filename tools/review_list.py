#!/usr/bin/env python3
"""The machine translations nobody has checked yet: needs_review.json, the keys per language.

    python3 tools/review_list.py            # how many per language
    python3 tools/review_list.py <lang>     # each key with its English and its translation
    python3 tools/review_list.py --check    # fail if the list names a key or language that does not exist

Once you have checked (or corrected) a translation, remove its key from the list.
"""
import os
import sys

from lang_keys import all_english, load_translation


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # a Windows console's own encoding lacks most scripts
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    todo = load_translation("needs_review.json")
    if arg == "--check":
        en = all_english()
        wrong = [f"{lang}: no translations_{lang}.json" for lang in todo if not os.path.exists(f"translations_{lang}.json")]
        wrong += [f"{lang}: {key} is not a key" for lang, keys in todo.items() for key in keys if key not in en]
        for w in wrong:
            print(f"needs_review.json: {w}")
        sys.exit(1 if wrong else 0)
    if arg:
        en, trans = all_english(), load_translation(f"translations_{arg}.json")
        for key in todo.get(arg, []):
            print(f"{key}\n  en: {en[key]}\n  {arg}: {trans.get(key, '')}")
        return
    for lang, keys in todo.items():
        print(f"{lang}: {len(keys)} to check")


if __name__ == "__main__":
    main()
