#!/usr/bin/python3
# Make the translation template (po/<uuid>.pot) for xl-Powdered Sugar.
# Collects _("...") strings from the .js and .py files, and the visible text
# of metadata.json and settings-schema.json (the same things Cinnamon's
# cinnamon-xlet-makepot collects). Run from anywhere:
#     python3 tools/make-pot.py
import json
import os
import re
import sys

UUID = "xl-powdered-sugar@xlcheese"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, UUID, "files", UUID)
if len(sys.argv) > 1:
    SRC = os.path.abspath(sys.argv[1])

entries = {}      # msgid -> [references]


def add(text, ref):
    if text and text.strip():
        entries.setdefault(text, [])
        if ref not in entries[text]:
            entries[text].append(ref)


CALL = re.compile(r'\b_\(\s*"((?:[^"\\]|\\.)*)"\s*\)')
for name in sorted(os.listdir(SRC)):
    if not name.endswith((".js", ".py")):
        continue
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            for m in CALL.finditer(line):
                add(m.group(1).encode().decode("unicode_escape"), "%s:%d" % (name, n))

with open(os.path.join(SRC, "metadata.json"), encoding="utf-8") as f:
    meta = json.load(f)
for k in ("name", "description"):
    add(meta.get(k), "metadata.json->" + k)

with open(os.path.join(SRC, "settings-schema.json"), encoding="utf-8") as f:
    schema = json.load(f)
for key, v in schema.items():
    if not isinstance(v, dict):
        continue
    if key == "layout":
        for lk, lv in v.items():
            if isinstance(lv, dict) and "title" in lv:
                add(lv["title"], "settings-schema.json->layout->" + lk)
        continue
    for field in ("description", "tooltip", "units", "title"):
        add(v.get(field), "settings-schema.json->%s->%s" % (key, field))
    if isinstance(v.get("options"), dict):
        for label in v["options"]:
            add(label, "settings-schema.json->%s->options" % key)


def quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


out = ['# Translation template for xl-Powdered Sugar Animated Icons.',
       '# This file is distributed under the same license as the extension.',
       '#',
       'msgid ""',
       'msgstr ""',
       '"Project-Id-Version: %s %s\\n"' % (UUID, meta.get("version", "")),
       '"Report-Msgid-Bugs-To: https://github.com/linuxmint/cinnamon-spices-extensions/issues\\n"',
       '"POT-Creation-Date: %s\\n"' % __import__("time").strftime("%Y-%m-%d %H:%M%z"),
       '"PO-Revision-Date: YEAR-MO-DA HO:MI+ZONE\\n"',
       '"Last-Translator: FULL NAME <EMAIL@ADDRESS>\\n"',
       '"Language-Team: LANGUAGE <LL@li.org>\\n"',
       '"Language: \\n"',
       '"MIME-Version: 1.0\\n"',
       '"Content-Type: text/plain; charset=UTF-8\\n"',
       '"Content-Transfer-Encoding: 8bit\\n"',
       '"Plural-Forms: nplurals=INTEGER; plural=EXPRESSION;\\n"',
       '']
for text, refs in entries.items():
    for r in refs:
        out.append("#. " + r)
    out.append("msgid " + quote(text))
    out.append('msgstr ""')
    out.append("")

os.makedirs(os.path.join(SRC, "po"), exist_ok=True)
dest = os.path.join(SRC, "po", UUID + ".pot")
with open(dest, "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("%d strings written to %s" % (len(entries), dest))
