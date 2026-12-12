#!/usr/bin/env python3
"""Convert a translation file from the old layout (English text -> translation)
to the key layout (en.xml key -> translation).

    python3 tools/migrate_to_keys.py translations_<lang>.json [...]

The file is rewritten in place. Every key of en.xml is written, in en.xml's
order; a string with no translation gets "" (stays English). An English
string used in several places gives its translation to every one of them,
which can now be changed one by one.

Use it on a branch that was started before the switch: migrate the file, then
merge or rebase onto main.
"""
import sys

from lang_keys import dump_json, english, load_translation


def migrate(old, en):
    trimmed = {}
    for src, dst in old.items():
        if dst and dst.strip():
            trimmed.setdefault(src.strip(), dst)
    out = {}
    used = set()
    for key, text in en.items():
        dst = old.get(text)
        if dst and dst.strip():
            used.add(text)
        else:
            dst = trimmed.get(text.strip(), "") if text.strip() else ""
            if dst:
                used.update(s for s in old if s.strip() == text.strip())
        out[key] = dst
    unused = [s for s, d in old.items() if d and d.strip() and s not in used]
    return out, unused


def main():
    paths = sys.argv[1:]
    if not paths:
        print("usage: migrate_to_keys.py translations_<lang>.json [...]")
        sys.exit(2)
    en = english()
    for path in paths:
        old = load_translation(path)
        if old and set(old) <= set(en):
            print(f"{path}: already keyed, skipped")
            continue
        new, unused = migrate(old, en)
        dump_json(new, path)
        done = sum(1 for v in new.values() if v)
        print(f"{path}: {done} / {len(new)} keys translated")
        if unused:
            print(f"  {len(unused)} old entries match no English string and were dropped:")
            for s in unused[:10]:
                print(f"    - {s!r}")


if __name__ == "__main__":
    main()
