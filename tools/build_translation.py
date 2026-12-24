#!/usr/bin/env python3
"""Build <lang>.xml and <lang>.xml.gz: en.xml with each text replaced by its
translation from translations_<lang>.json (key -> translation), and the
clients' own texts (client.json) added to it."""
import gzip
import sys

from lang_keys import client, load_translation, read_en, scan


def add_client_texts(xml, english, trans):
    """The language file with client.json's texts added: at the end of the
    section their key names, or of <data>. One not translated yet is written
    in English, as en.xml's are. Nothing already in the file changes."""
    _, ends = scan(xml)
    added = {}  # section key -> tree of the new elements under it
    for key, text in english.items():
        names = key.split(".")
        n = len(names) - 1
        while n and ".".join(names[:n]) not in ends:
            n -= 1
        node = added.setdefault(".".join(names[:n]), {})
        for name in names[n:-1]:
            node = node.setdefault(name, {})
        node[names[-1]] = trans.get(key) or text

    def write(tree, depth):
        out = []
        for name, value in tree.items():
            indent = "\t" * depth
            inner = f"<![CDATA[{value}]]>" if isinstance(value, str) else "\n" + write(value, depth + 1) + indent
            out.append(f"{indent}<{name}>{inner}</{name}>\n")
        return "".join(out)

    for section, tree in sorted(added.items(), key=lambda s: ends[s[0]], reverse=True):
        # Before the end tag's own indentation, so the file stays readable.
        at = len(xml[:ends[section]].rstrip("\t "))
        depth = 2 + (section.count(".") + 1 if section else 0)
        xml = xml[:at] + write(tree, depth) + xml[at:]
    return xml


def main():
    if len(sys.argv) != 3:
        print("usage: build_translation.py <lang_id> <translations.json>")
        sys.exit(2)
    lang_id, trans_path = sys.argv[1], sys.argv[2]

    en, leaves = read_en()
    trans = load_translation(trans_path)
    for key, dst in trans.items():
        if isinstance(dst, str) and "]]>" in dst:
            raise ValueError(f"{trans_path}: {key} contains a CDATA terminator")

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
    own = client()
    out = add_client_texts("".join(parts), own, trans)
    applied += sum(1 for key in own if trans.get(key))

    with open(f"{lang_id}.xml", "w", encoding="utf-8", newline="") as f:
        f.write(out)
    with gzip.open(f"{lang_id}.xml.gz", "wb") as f:
        f.write(out.encode("utf-8"))

    print(f"[{lang_id}] {applied} texts translated / {len(leaves) + len(own)} total")
    known = {leaf.key for leaf in leaves} | set(own)
    unknown = [k for k in trans if k not in known]
    if unknown:
        print(f"  {len(unknown)} keys are in neither en.xml nor client.json and were ignored")
        for k in unknown[:8]:
            print(f"    - {k}")
    if too_long:
        over = sorted(too_long, key=lambda t: t[3] - t[2], reverse=True)
        print(f"  {len(too_long)} translations longer than the English (worst overruns):")
        for key, dst, le, lt in over[:15]:
            print(f"    +{lt - le}: {key} -> {dst!r}")


if __name__ == "__main__":
    main()
