"""Offline contract checks for NY diplomacy. Run from any directory with Python 3."""
from pathlib import Path
import json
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

triggers = parse(read("common/scripted_triggers/ny_confederation.txt"))
sg = parse(read("common/scripted_guis/ny_conf_diplomacy.txt"))
def evaluate(items, country, player, state):
    def item(key, value):
        if key in triggers:
            return evaluate(triggers[key], country, player, state) == (value == "yes")
        if key == "OR":
            return any(item(k,v) for k,v in value)
        if key == "AND":
            return evaluate(value, country, player, state)
        if key == "NOT":
            return not evaluate(value, country, player, state)
        if key in ("scope:player","c:MAM","c:MAN"):
            return evaluate(value, player if key=="scope:player" else key[2:], player, state)
        if key=="exists":
            return value in ("c:MAM","c:MAN") or value in state.get(country,[])
        if key=="tag":
            return country==value
        if key=="has_variable":
            return value in state.get(country,[])
        if key=="is_subject":
            return value=="no"
        if key=="war_with":
            return False
        raise AssertionError(key)
    return all(item(k,v) for k,v in items)

def shown(which, target, player, state):
    return evaluate(dict(sg["ny_conf_dip_"+which])["is_shown"],target,player,state)
active={"MAM":["ny_conf_compact"]}
for state, player,target,expected in [
    ({}, "MAM","MAN","none"),
    ({"MAM":["ny_conf_pending"]},"MAM","MAN","none"),
    (active,"MAM","MAN","own"),
    (active,"AAA","MAN","foreign"),
    (active,"MAM","AAA","none"),
    (json.loads(json.dumps(active)),"MAN","MAM","own"),
    ({"MAM":["ny_conf_recess"]},"MAM","MAN","none"),
]:
    assert [k for k in ("own","foreign","none") if shown(k,target,player,state)]==[expected]
assert shown("invite","MAN","MAM",{})
for target, player, state in [("AAA","MAM",{}),("MAN","AAA",{}),("MAN","MAM",active),
                              ("MAN","MAM",{"MAM":["ny_conf_pending"]})]:
    assert not shown("invite",target,player,state)

for path in ("gui/diplomatic_view.gui","gui/overview_view.gui"):
    text=read(path)
    stripped=re.sub(r'"[^"]*"|#[^\n]*',"",text)
    depth=0
    for char in stripped:
        depth+=(char=="{")-(char=="}")
        assert depth>=0,path
    assert depth==0,path
    assert set(re.findall(r"GetScriptedGui\('(ny_conf_\w+)'\)",text)) <= set(sg)
seal=(ROOT/"gfx/interface/icons/ny_conf_seal.dds").read_bytes()
assert seal[:4]==b"DDS " and struct.unpack_from("<II",seal,12)==(64,64)
print("OK: membership, viewer perspective, invite gates, serialized state, GUI bindings and seal")
