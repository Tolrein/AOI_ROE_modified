"""Offline contract checks for NY diplomacy. Run from any directory with Python 3."""
from pathlib import Path

import re
import struct

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT / path).read_text("utf-8-sig")

def parse(text):
    # The adapter uses Clausewitz assignments, nested boolean blocks and saved scopes.
    tokens = iter(re.findall(r'"[^"]*"|[{}=]|[^\s{}=]+', re.sub(r"#[^\n]*", "", text)))
    def block():
        result = []
        for name in tokens:
            if name == "}":
                break
            sep = next(tokens)
            if sep == "}":  # saved_scopes = { player }
                break
            assert sep == "=", (name, sep)
            value = next(tokens)
            result.append((name, block() if value == "{" else value))
        return result
    return dict(block())

sg = parse(read("common/scripted_guis/ny_conf_diplomacy.txt"))

def shown(kind, target, viewer, seats):
    def evaluate(items):
        for name, value in items:
            if name == "NOT":
                result = not evaluate(value)
            elif name in ("ny_conf_live", "ny_conf_member_of_brit"):
                result = target in seats
            elif name == "var:ny_conf_seat":
                assert value == "scope:player.var:ny_conf_seat"
                result = seats.get(target) == seats.get(viewer)
            else:
                raise AssertionError(name)
            if not result:
                return False
        return True
    return evaluate(dict(sg["ny_conf_dip_" + kind])["is_shown"])

seats = {"A": "A", "B": "A", "C": "A", "D": "D"}
for viewer in "ABCDE":
    for target in "ABCDE":
        expected = "none" if target not in seats else "own" if seats[target] == seats.get(viewer) else "foreign"
        assert [k for k in ("own", "foreign", "none") if shown(k,target,viewer,seats)] == [expected]

gui_ids = set()
for definitions in (ROOT / "common/scripted_guis").glob("*.txt"):
    gui_ids.update(re.findall(r"(?m)^[ \t]*(ny_conf_\w+)\s*=\s*\{", definitions.read_text("utf-8-sig")))

for path in ("gui/diplomatic_view.gui","gui/overview_view.gui"):
    text=read(path)
    stripped=re.sub(r'"[^"]*"|#[^\n]*',"",text)
    depth=0
    for char in stripped:
        depth+=(char=="{")-(char=="}")
        assert depth>=0,path
    assert depth==0,path
    assert set(re.findall(r"GetScriptedGui\('(ny_conf_\w+)'\)",text)) <= gui_ids
seal=(ROOT/"gfx/interface/icons/ny_conf_seal.dds").read_bytes()
assert seal[:4]==b"DDS " and struct.unpack_from("<II",seal,12)==(64,64)
print("OK: 25 viewer/target pairs, GUI bindings and seal")
