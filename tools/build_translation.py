#!/usr/bin/env python3
"""Build <lang>.xml and <lang>.xml.gz: en.xml with each text replaced by its
translation from translations_<lang>.json (en.xml key -> translation)."""
import gzip
import sys

from lang_keys import load_translation, read_en


def main():
    if len(sys.argv) != 3:
        print("usage: build_translation.py <lang_id> <translations.json>")
        sys.exit(2)
    lang_id, trans_path = sys.argv[1], sys.argv[2]

    en, leaves = read_en()
    trans = load_translation(trans_path)

    parts = []
    pos = 0
    applied = 0
    too_long = []
    for leaf in leaves:
        dst = trans.get(leaf.key)
        if not dst:
            continue
        parts.append(en[pos:leaf.start])
        parts.append(dst)
        pos = leaf.end
        applied += 1
        if len(dst) > len(leaf.english):
            too_long.append((leaf.key, dst, len(leaf.english), len(dst)))
    parts.append(en[pos:])
    out = "".join(parts)

    with open(f"{lang_id}.xml", "w", encoding="utf-8", newline="") as f:
        f.write(out)
    with gzip.open(f"{lang_id}.xml.gz", "wb") as f:
        f.write(out.encode("utf-8"))

    print(f"[{lang_id}] {applied} texts translated / {len(leaves)} total")
    known = {leaf.key for leaf in leaves}
    unknown = [k for k in trans if k not in known]
    if unknown:
        print(f"  {len(unknown)} keys are not in en.xml and were ignored")
        for k in unknown[:8]:
            print(f"    - {k}")
    if too_long:
        over = sorted(too_long, key=lambda t: t[3] - t[2], reverse=True)
        print(f"  {len(too_long)} translations longer than the English (worst overruns):")
        for key, dst, le, lt in over[:15]:
            print(f"    +{lt - le}: {key} -> {dst!r}")


if __name__ == "__main__":
    main()
