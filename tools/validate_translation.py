#!/usr/bin/env python3
"""Check a translations_<lang>.json file (key -> translation) against
the English: known keys, same placeholders, same tags, similar length."""
import re
import sys

from lang_keys import all_english, load_translation

PLACEHOLDER = re.compile(r"%(?:[A-Za-z]|[0-9](?![0-9]))")  # not a percentage ("%100" in Turkish)
TAG = re.compile(r"<[^>]+>")
OPEN_TAG = re.compile(r"<(?!\s)")  # a < left once the complete tags are removed
CDATA = ("<![CDATA[", "]]>")


def placeholders(s):
    return sorted(PLACEHOLDER.findall(s))


def tags(s):
    return sorted(t.replace(" ", "").lower() for t in TAG.findall(s))


def main():
    if len(sys.argv) != 2:
        print("usage: validate_translation.py <translations_<lang>.json>")
        sys.exit(2)
    path = sys.argv[1]

    en = all_english()
    try:
        trans = load_translation(path)
    except ValueError as e:
        print(f"ERROR     {e}")
        sys.exit(1)

    errors = 0
    warnings = 0
    translated = 0

    for key, dst in trans.items():
        if not isinstance(dst, str):
            errors += 1
            print(f"TYPE      {key}: the value must be a string")
            continue
        src = en.get(key)
        if src is None:
            errors += 1
            print(f"UNKNOWN   {key}: no such key (see en.json and client.json)")
            continue
        if not dst:
            continue
        translated += 1
        if any(marker in dst for marker in CDATA):
            errors += 1
            print(f"CDATA     {key}: a translation cannot contain a CDATA marker")
            continue
        if OPEN_TAG.search(TAG.sub("", dst)):
            errors += 1
            print(f"OPEN TAG  {key}: a tag is not closed with >")
        if placeholders(src) != placeholders(dst):
            errors += 1
            print(f"PLACEHOLD {key}: {src!r}")
            print(f"          {placeholders(src)} != {placeholders(dst)}")
        if tags(src) != tags(dst):
            errors += 1
            print(f"TAGS      {key}: {src!r}")
            print(f"          {tags(src)} != {tags(dst)}")
        if len(dst) > len(src) + 8:
            warnings += 1

    print(f"\n{path}: {translated} / {len(en)} translated, {errors} errors, {warnings} length warnings")
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
