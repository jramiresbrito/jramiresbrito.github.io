#!/usr/bin/env python3
"""Add the visitor in $GUEST to data/guests.json. The name is checked: it comes from outside."""
import json
import os
import pathlib
import re
import sys

name = os.environ.get("GUEST", "")
if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}", name):
    sys.exit("not a GitHub user name")
f = pathlib.Path(__file__).resolve().parent.parent / "data" / "guests.json"
guests = json.loads(f.read_text()) if f.exists() else []
if name.lower() not in map(str.lower, guests):
    f.write_text(json.dumps(guests + [name], indent=0) + "\n")
print("%s has a window" % name)
