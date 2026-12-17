#!/usr/bin/env python3
"""The string keys of en.xml, shared by the other tools.

Every text element under <data> has a key: the names of the elements leading
to it, joined with dots. When a parent has several children with the same
name, the first keeps the bare name and the next ones get [1], [2], ...

    <data>
      <level><![CDATA[Level %s]]></level>                 -> level
      <items>
        <knife><![CDATA[Knife]]></knife>                  -> items.knife
      </items>
      <options_vid_preset_values>
        <param><![CDATA[Low]]></param>                    -> options_vid_preset_values.param
        <param><![CDATA[Medium]]></param>                 -> options_vid_preset_values.param[1]
      </options_vid_preset_values>
    </data>

Run it directly to regenerate en.json (key -> English) from en.xml:

    python3 tools/lang_keys.py           # write en.json
    python3 tools/lang_keys.py --check   # fail if en.json is out of date, or client.json is wrong

client.json holds the texts en.xml does not have (the web and Godot clients'
own), as key -> English, with the same kind of keys.
"""
import json
import re
import sys
from collections import Counter

EN_XML = "en.xml"
EN_JSON = "en.json"
CLIENT_JSON = "client.json"
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")

TOKEN = re.compile(
    r"<!--.*?-->"                       # comment
    r"|<!\[CDATA\[(?P<cdata>.*?)\]\]>"  # text
    r"|<[?!][^>]*>"                     # declaration
    r"|</(?P<end>[^\s>]+)\s*>"          # end tag
    r"|<(?P<start>[^\s/>]+)[^>]*?(?P<empty>/?)>",  # start or empty tag
    re.S,
)


class Leaf:
    """One text of en.xml: its key, its English text and where that text sits."""

    __slots__ = ("key", "english", "start", "end")

    def __init__(self, key, english, start, end):
        self.key, self.english, self.start, self.end = key, english, start, end


def scan(text):
    """The text leaves of en.xml's <data>, in document order, and where each
    element with children ends (key -> position of its end tag, "" for <data>)."""
    out = []
    ends = {}
    stack = []  # (key prefix for children, Counter of child names)
    inside = False
    for m in TOKEN.finditer(text):
        if m.group("start"):
            name = m.group("start")
            if not inside:
                if name == "data":
                    inside = True
                    stack = [("", Counter())]
                continue
            prefix, seen = stack[-1]
            n = seen[name]
            seen[name] += 1
            key = prefix + name + (f"[{n}]" if n else "")
            if not m.group("empty"):
                stack.append((key + ".", Counter()))
        elif m.group("end"):
            if inside:
                ends[stack[-1][0][:-1]] = m.start()
                stack.pop()
                if not stack:
                    inside = False
        elif m.group("cdata") is not None and inside:
            prefix = stack[-1][0]
            out.append(Leaf(prefix[:-1], m.group("cdata"), m.start("cdata"), m.end("cdata")))
    keys = Counter(leaf.key for leaf in out)
    repeated = [k for k, c in keys.items() if c > 1]
    if repeated:
        raise ValueError(f"en.xml: several texts share a key: {repeated[:5]}")
    for key in keys:
        ends.pop(key, None)  # a text, not a section
    return out, ends


def leaves(text):
    """The text leaves of en.xml's <data>, in document order."""
    return scan(text)[0]


def read_en(path=EN_XML):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return text, leaves(text)


def english(path=EN_XML):
    """key -> English text, in document order."""
    return {leaf.key: leaf.english for leaf in read_en(path)[1]}


def client(path=CLIENT_JSON):
    """key -> English text of the clients' own texts."""
    return load_translation(path)


def all_english():
    """key -> English text of every string a translation file can have."""
    return {**english(), **client()}


def client_problems(text, texts):
    """What stops client.json's keys from being added to en.xml."""
    found, ends = scan(text)
    taken = {leaf.key for leaf in found}
    own = set(texts)
    out = []
    for key, value in texts.items():
        names = key.split(".")
        parents = {".".join(names[:i]) for i in range(1, len(names))}
        if not all(NAME.fullmatch(n) for n in names):
            out.append(f"{key}: not a valid key (letters, digits, _ and -, joined with dots)")
        elif key in taken or key in ends:
            out.append(f"{key}: en.xml already has it")
        elif parents & (taken | own):
            out.append(f"{key}: {sorted(parents & (taken | own))[0]} is a text, not a section")
        if not isinstance(value, str) or not value.strip() or "]]>" in value:
            out.append(f"{key}: needs an English text")
    return out


def load_translation(path):
    """A translations_<lang>.json file; a key written twice is an error."""

    def no_duplicates(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError(f"{path}: key {k!r} appears more than once")
            d[k] = v
        return d

    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=no_duplicates)


def dump_json(data, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        print("usage: lang_keys.py [--check]")
        sys.exit(2)
    en = english()
    if check:
        try:
            current = load_translation(EN_JSON)
        except FileNotFoundError:
            current = None
        if current != en or list(current) != list(en):
            print(f"{EN_JSON} is out of date: run python3 tools/lang_keys.py")
            sys.exit(1)
        print(f"{EN_JSON} is up to date ({len(en)} keys)")
        own = client()
        problems = client_problems(read_en()[0], own)
        for p in problems:
            print(f"{CLIENT_JSON}: {p}")
        if problems:
            sys.exit(1)
        print(f"{CLIENT_JSON} is right ({len(own)} keys)")
        return
    dump_json(en, EN_JSON)
    print(f"wrote {EN_JSON} with {len(en)} keys")


if __name__ == "__main__":
    main()
