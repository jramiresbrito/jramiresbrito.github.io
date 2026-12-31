#!/usr/bin/env python3
"""Offline tests: python3 scripts/test_city.py"""
import datetime as dt
import os
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import city as c

start = dt.date(2026, 1, 4)
ws = c.weeks({str(start + dt.timedelta(days=i)): (i % 9) * (i > 300) for i in range(370)})
assert len(ws) == 53
body = c.city(ws, True, ["octocat"])
assert body.count('class="b"') == 53, "one building per week"
assert body.count("<a href=") == len(c.SHOPS) + 1, "every shop and the guest tower is a door"
assert "octocat lives here" in body
assert body == c.city(ws, True, ["octocat"]), "the same data gives the same city"
assert "a quiet week" in body
edges = [(a, b) for a, b, *_ in c.spots]
assert all(b <= a2 for (_, b), (a2, _) in zip(edges, edges[1:])) and edges[-1][1] < c.W - 33, "no shop covers another"
banner = c.profile(ws, [], ["A title: with 'signs' & accents, João?"])
assert abs(sum(float(x) for x in re.findall(r'width="([\d.]+)%"', banner)) - 400) < 0.01, "each of the four rows fills the width"
assert " " not in re.sub(r"<[^>]*>", "", banner), "no space between two pieces"
many = c.city(ws, False, ["u%d" % i for i in range(300)])
assert many.count("<g data-t=\"u") == c.GUEST_ROWS * c.GUEST_COLS, "the tower keeps the newest guests"
for bad in ("", "a b", "x;rm", "<b>", "-a", "a--b", "$(id)", "a" * 40, "a\n"):
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "guest.py")], env={**os.environ, "GUEST": bad}, capture_output=True)
    assert r.returncode, "refused: %r" % bad
print("all pass")
