# Draws Blueprint graphs in Unreal's node style, from a text spec.
# Usage: python Tools/bp_render.py <out dir> [graph id ...]
from PIL import Image, ImageDraw, ImageFont
import os
import sys

S = 1  # pixel scale; 1 keeps the image narrow enough to read in the doc

FONT = "C:/Windows/Fonts/segoeui.ttf"
FONT_B = "C:/Windows/Fonts/segoeuib.ttf"

BG = "#262626"
GRID = "#2D2D2D"

KIND = {
    "event": "#8E1B1B",
    "func": "#1E56A0",
    "pure": "#2E6930",
    "get": "#1E6B4F",
    "set": "#1E56A0",
    "flow": "#3F3F3F",
    "timeline": "#7A2E2E",
    "macro": "#3A3A3A",
    "cast": "#1E56A0",
    "delegate": "#8E1B1B",
}

PIN = {
    "exec": "#FFFFFF",
    "bool": "#8D0000",
    "int": "#1FE3A0",
    "float": "#8CE600",
    "name": "#E0A0FF",
    "string": "#FF00FF",
    "text": "#FF00FF",
    "vector": "#FFC800",
    "object": "#00A2FF",
    "class": "#8A2BE2",
    "struct": "#0055FF",
    "delegate": "#B00000",
    "wild": "#BBBBBB",
    "rot": "#FFC800",
}


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, int(size * S))


def tw(draw, text, f):
    box = draw.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


class Node:
    def __init__(self, nid, title, kind, col, ins, outs, subtitle=""):
        self.id = nid
        self.title = title
        self.kind = kind
        self.col = col
        self.ins = ins
        self.outs = outs
        self.subtitle = subtitle
        self.w = 0
        self.h = 0
        self.x = 0
        self.y = 0


def build(spec):
    nodes = [Node(**n) for n in spec["nodes"]]
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f_title = font(12, True)
    f_pin = font(10.5)
    pad = 11 * S
    row = 19 * S
    for n in nodes:
        wid = tw(tmp, n.title, f_title)[0] + 42 * S
        if n.subtitle:
            wid = max(wid, tw(tmp, n.subtitle, f_pin)[0] + 30 * S)
        for nm, _ in list(n.ins) + list(n.outs):
            if nm:
                wid = max(wid, tw(tmp, nm, f_pin)[0] + 84 * S)
        n.w = max(wid, 150 * S)
        rows = max(len(n.ins), len(n.outs))
        n.h = 27 * S + rows * row + pad - 4 * S + (14 * S if n.subtitle else 0)

    # Layout: columns left to right, stacked with gaps.
    cols = {}
    for n in nodes:
        cols.setdefault(n.col, []).append(n)
    gapx = 95 * S
    x = 30 * S
    for c in sorted(cols):
        cw = max(n.w for n in cols[c])
        y = 30 * S
        for n in cols[c]:
            n.x = x
            n.y = y
            y += n.h + 42 * S
        x += cw + gapx

    width = int(x - gapx + 30 * S)
    height = int(max(n.y + n.h for n in nodes) + 40 * S)
    return nodes, width, height


def rounded(draw, box, r, fill, outline=None, w=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)


def draw_pin_arrow(draw, x, y, color, direction):
    s = 4 * S
    if direction == "in":
        pts = [(x, y - s), (x, y + s), (x + s * 1.4, y)]
    else:
        pts = [(x - s * 1.4, y - s), (x - s * 1.4, y + s), (x, y)]
    draw.polygon(pts, fill=color)


def pin_pos(n, name, side):
    f_pin = font(10.5)
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    pins = n.ins if side == "in" else n.outs
    idx = 0
    for i, (nm, _) in enumerate(pins):
        if nm == name:
            idx = i
            break
    y = n.y + 27 * S + 10 * S + idx * 19 * S
    return (n.x - 7 * S, y) if side == "in" else (n.x + n.w + 2 * S, y)


def render(spec, out_path):
    nodes, w, h = build(spec)
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    for gx in range(0, w, 24 * S):
        d.line([(gx, 0), (gx, h)], fill=GRID)
    for gy in range(0, h, 24 * S):
        d.line([(0, gy), (w, gy)], fill=GRID)

    mark = "BLUEPRINT"
    f_mark = font(30, True)
    mw, mh = tw(d, mark, f_mark)
    d.text((w - mw - 18 * S, h - mh - 22 * S), mark, font=f_mark, fill="#333333")

    byid = {n.id: n for n in nodes}
    f_title = font(12, True)
    f_pin = font(10.5)
    f_sub = font(9.5)

    # wires first, so node bodies cover their ends
    for src, sp, dst, dp in spec["wires"]:
        a, b = byid[src], byid[dst]
        p0 = pin_pos(a, sp, "out")
        p1 = pin_pos(b, dp, "in")
        color = "#FFFFFF"
        for nm, t in a.outs:
            if nm == sp:
                color = PIN.get(t, "#BBBBBB")
        if a.y == b.y:
            color = color if color != "#FFFFFF" else "#FFFFFF"
        c = max(abs(p1[0] - p0[0]) * 0.5, 40 * S)
        pts = []
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * (p0[0] + c) + \
                3 * (1 - t) * t ** 2 * (p1[0] - c) + t ** 3 * p1[0]
            y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p0[1] + \
                3 * (1 - t) * t ** 2 * p1[1] + t ** 3 * p1[1]
            pts.append((x, y))
        wid = 3 * S if color == "#FFFFFF" else 2 * S
        d.line(pts, fill=color, width=wid, joint="curve")

    for n in nodes:
        box = [n.x, n.y, n.x + n.w, n.y + n.h]
        rounded(d, [box[0], box[1], box[2], box[3]], 4 * S, "#1B1B1B", "#3A3A3A", S)
        hx0, hy0, hx1, hy1 = box[0] + 1, box[1] + 1, box[2] - 1, box[1] + 26 * S
        rounded(d, [hx0, hy0, hx1, hy1 + 4 * S], 4 * S, KIND.get(n.kind, "#3F3F3F"))
        d.rectangle([hx0, hy1 - 4 * S, hx1, hy1], fill=KIND.get(n.kind, "#3F3F3F"))
        title_x = (box[0] + box[2]) / 2
        wtxt = tw(d, n.title, f_title)[0]
        d.text((title_x - wtxt / 2, box[1] + 6 * S), n.title, font=f_title, fill="#FFFFFF")
        if n.subtitle:
            d.text((box[0] + 11 * S, box[3] - 15 * S), n.subtitle, font=f_sub, fill="#8E8E8E")

        for i, (nm, t) in enumerate(n.ins):
            y = box[1] + 27 * S + 10 * S + i * 19 * S
            d.ellipse([box[0] + 7 * S, y - 2 * S, box[0] + 11 * S, y + 2 * S],
                      fill=PIN.get(t, "#BBBBBB"))
            draw_pin_arrow(d, box[0] + 2 * S, y, PIN.get(t, "#BBBBBB"), "in")
            if nm:
                d.text((box[0] + 17 * S, y - 8 * S), nm, font=f_pin, fill="#D8D8D8")
        for i, (nm, t) in enumerate(n.outs):
            y = box[1] + 27 * S + 10 * S + i * 19 * S
            d.ellipse([box[2] - 11 * S, y - 2 * S, box[2] - 7 * S, y + 2 * S],
                      fill=PIN.get(t, "#BBBBBB"))
            draw_pin_arrow(d, box[2] - 2 * S, y, PIN.get(t, "#BBBBBB"), "out")
            if nm:
                wt = tw(d, nm, f_pin)[0]
                d.text((box[2] - 18 * S - wt, y - 8 * S), nm, font=f_pin, fill="#D8D8D8")

    img.save(out_path)
    return out_path, (w, h)


# ---------------------------------------------------------------- graph specs

def graph_roadlamp():
    return {
        "id": "BP_RoadLamp_EventGraph",
        "caption": "BP_RoadLamp Event Graph. BeginPlay starts the Flicker timeline; every Update drives the Glow light and the sprite visibility.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0,
                 ins=[], outs=[("", "exec")]),
            dict(nid="play", title="Play from Start", kind="func", col=1,
                 ins=[("", "exec")], outs=[("Update", "exec"), ("Finished", "exec")],
                 subtitle="Flicker"),
            dict(nid="int", title="Set Intensity", kind="func", col=2,
                 ins=[("", "exec"), ("New Intensity", "float")], outs=[("", "exec")],
                 subtitle="Glow"),
            dict(nid="mul", title="Level x 4000", kind="pure", col=1,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "float")]),
            dict(nid="vis", title="Set Visibility", kind="func", col=3,
                 ins=[("", "exec"), ("New Visibility", "bool")], outs=[("", "exec")],
                 subtitle="Art"),
            dict(nid="gt", title="Level > 0.05", kind="pure", col=2,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")]),
        ],
        "wires": [
            ("bp", "", "play", ""),
            ("play", "Update", "int", ""),
            ("mul", "Return Value", "int", "New Intensity"),
            ("int", "", "vis", ""),
            ("gt", "Return Value", "vis", "New Visibility"),
        ],
    }


def graph_building_eg():
    return {
        "id": "BP_Building_Ghost_EventGraph",
        "caption": "BP_Building_Ghost Event Graph. StartFlicker refuses anchors; FlickerStep toggles the sprite, the hum and the 1.04 scale pop, then re-arms itself.",
        "nodes": [
            dict(nid="sf", title="StartFlicker", kind="event", col=0,
                 ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="anchor", title="Get bAnchor", kind="get", col=0,
                 ins=[], outs=[("bAnchor", "bool")]),
            dict(nid="allow", title="Set bAllowFlicker", kind="set", col=2,
                 ins=[("", "exec"), ("bAllowFlicker", "bool")], outs=[("", "exec")]),
            dict(nid="timer", title="Set Timer by Event", kind="func", col=3,
                 ins=[("", "exec"), ("Event", "delegate"), ("Time", "float"), ("Looping", "bool")],
                 outs=[("", "exec"), ("Handle", "struct")]),
            dict(nid="ret", title="Return Node", kind="func", col=2,
                 ins=[("", "exec")], outs=[], subtitle="anchor buildings never flicker"),
            dict(nid="fs", title="FlickerStep", kind="event", col=0,
                 ins=[], outs=[("", "exec")]),
            dict(nid="tog", title="Toggle bVisibleNow", kind="set", col=1,
                 ins=[("", "exec")], outs=[("", "exec")]),
            dict(nid="vis", title="Set Visibility", kind="func", col=2,
                 ins=[("", "exec"), ("New Visibility", "bool")], outs=[("", "exec")], subtitle="Art"),
            dict(nid="hum", title="Set Active", kind="func", col=3,
                 ins=[("", "exec"), ("New Active", "bool")], outs=[("", "exec")], subtitle="GhostHum"),
            dict(nid="sc", title="Set Relative Scale 3D", kind="func", col=4,
                 ins=[("", "exec"), ("New Scale 3D", "vector")], outs=[("", "exec")]),
            dict(nid="t2", title="Set Timer by Event", kind="func", col=5,
                 ins=[("", "exec"), ("Event", "delegate"), ("Time", "float"), ("Looping", "bool")],
                 outs=[("", "exec"), ("Handle", "struct")]),
        ],
        "wires": [
            ("sf", "", "br", ""), ("anchor", "bAnchor", "br", "Condition"),
            ("br", "False", "allow", ""), ("allow", "", "timer", ""),
            ("br", "True", "ret", ""),
            ("fs", "", "tog", ""), ("tog", "", "vis", ""), ("vis", "", "hum", ""),
            ("hum", "", "sc", ""), ("sc", "", "t2", ""),
        ],
    }


def graph_building_cs():
    return {
        "id": "BP_Building_Ghost_ConstructionScript",
        "caption": "BP_Building_Ghost Construction Script. The collision of the Footprint box follows bAnchor, so an anchor blocks and a flickerer never does.",
        "nodes": [
            dict(nid="cs", title="Construction Script", kind="event", col=0,
                 ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="anchor", title="Get bAnchor", kind="get", col=0,
                 ins=[], outs=[("bAnchor", "bool")]),
            dict(nid="block", title="Set Collision Profile Name", kind="set", col=2,
                 ins=[("", "exec"), ("Collision Profile Name", "name")], outs=[("", "exec")],
                 subtitle="Footprint = BlockAll"),
            dict(nid="none", title="Set Collision Profile Name", kind="set", col=2,
                 ins=[("", "exec"), ("Collision Profile Name", "name")], outs=[("", "exec")],
                 subtitle="Footprint = NoCollision"),
        ],
        "wires": [
            ("cs", "", "br", ""), ("anchor", "bAnchor", "br", "Condition"),
            ("br", "True", "block", ""), ("br", "False", "none", ""),
        ],
    }


def graph_flickerzone():
    return {
        "id": "BP_FlickerZone_EventGraph",
        "caption": "BP_FlickerZone Event Graph. Each building within 3,500 units of the zone starts flickering when the player walks in.",
        "nodes": [
            dict(nid="ov", title="On Component Begin Overlap", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Other Actor", "object")]),
            dict(nid="tag", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Actor", "object"), ("Tag", "name")], outs=[("Return Value", "bool")]),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="get", title="Get All Actors of Class", kind="func", col=3,
                 ins=[("", "exec"), ("Actor Class", "class")], outs=[("", "exec"), ("Out Actors", "wild")],
                 subtitle="BP_Building_Ghost"),
            dict(nid="loop", title="For Each Loop", kind="macro", col=4,
                 ins=[("", "exec"), ("Array", "wild")],
                 outs=[("Loop Body", "exec"), ("Array Element", "object"), ("Array Index", "int"), ("Completed", "exec")]),
            dict(nid="dist", title="Get Distance To", kind="pure", col=5,
                 ins=[("Target", "object")], outs=[("Return Value", "float")]),
            dict(nid="lt", title="Distance < 3500", kind="pure", col=6,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")],
                 subtitle="3500"),
            dict(nid="br2", title="Branch", kind="flow", col=7,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="call", title="StartFlicker", kind="func", col=8,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="Array Element"),
        ],
        "wires": [
            ("ov", "", "br", ""),
            ("ov", "Other Actor", "tag", "Actor"),
            ("tag", "Return Value", "br", "Condition"),
            ("br", "True", "get", ""), ("get", "Out Actors", "loop", "Array"),
            ("loop", "Loop Body", "br2", ""),
            ("loop", "Array Element", "dist", "Target"),
            ("dist", "Return Value", "lt", "A"),
            ("lt", "Return Value", "br2", "Condition"),
            ("br2", "True", "call", ""),
        ],
    }


def graph_zone_manager():
    return {
        "id": "BP_ZoneWaveManager_StartNextWave",
        "caption": "BP_ZoneWaveManager StartNextWave. Wave goes up first; the branch then ends the zone through the dispatcher or spawns the next wave.",
        "nodes": [
            dict(nid="ev", title="WaveCleared", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="delay", title="Delay", kind="func", col=1,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec"), ("Completed", "exec")],
                 subtitle="TimeBetweenWaves"),
            dict(nid="inc", title="Set Wave", kind="set", col=2,
                 ins=[("", "exec"), ("Wave", "int")], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=3,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="cmp", title="Wave > MaxWaves", kind="pure", col=2,
                 ins=[("A", "int"), ("B", "int")], outs=[("Return Value", "bool")]),
            dict(nid="disp", title="Call OnZoneCleared", kind="delegate", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="event dispatcher"),
            dict(nid="loop", title="For Loop", kind="macro", col=4,
                 ins=[("", "exec"), ("First Index", "int"), ("Last Index", "int")],
                 outs=[("Loop Body", "exec"), ("Index", "int"), ("Completed", "exec")]),
            dict(nid="spawn", title="SpawnEnemy", kind="func", col=5,
                 ins=[("", "exec")], outs=[("", "exec")]),
        ],
        "wires": [
            ("ev", "", "delay", ""), ("delay", "Completed", "inc", ""),
            ("inc", "", "br", ""), ("cmp", "Return Value", "br", "Condition"),
            ("br", "True", "disp", ""), ("br", "False", "loop", ""),
            ("loop", "Loop Body", "spawn", ""),
        ],
    }


def graph_spawn_tag():
    return {
        "id": "BP_ZoneWaveManager_SpawnEnemy",
        "caption": "BP_ZoneWaveManager SpawnEnemy. The tag pin uses SpawnTag and the class comes from the array, which is what keeps three zones apart.",
        "nodes": [
            dict(nid="ev", title="SpawnEnemy", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="get", title="Get All Actors With Tag", kind="pure", col=1,
                 ins=[("Tag", "name")], outs=[("Actor Class", "class"), ("Out Actors", "wild")]),
            dict(nid="tag", title="Get SpawnTag", kind="get", col=0,
                 ins=[], outs=[("SpawnTag", "name")]),
            dict(nid="rnd", title="Random Array Item", kind="pure", col=1,
                 ins=[("Array", "wild")], outs=[("Item", "wild"), ("Index", "int")],
                 subtitle="EnemyClasses"),
            dict(nid="rnd2", title="Random Array Item", kind="pure", col=1,
                 ins=[("Array", "wild")], outs=[("Item", "wild"), ("Index", "int")],
                 subtitle="Out Actors"),
            dict(nid="arr", title="Get EnemyClasses", kind="get", col=0,
                 ins=[], outs=[("EnemyClasses", "wild")]),
            dict(nid="xform", title="Get Actor Transform", kind="pure", col=2,
                 ins=[("Target", "object")], outs=[("Return Value", "struct")]),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=3,
                 ins=[("", "exec"), ("Class", "class"), ("Spawn Transform", "struct")],
                 outs=[("", "exec"), ("Return Value", "object")]),
            dict(nid="addto", title="Add to AliveCount", kind="set", col=4,
                 ins=[("", "exec"), ("AliveCount", "int")], outs=[("", "exec")]),
        ],
        "wires": [
            ("ev", "", "spawn", ""),
            ("tag", "SpawnTag", "get", "Tag"),
            ("arr", "EnemyClasses", "rnd", "Array"),
            ("get", "Out Actors", "rnd2", "Array"),
            ("rnd2", "Item", "xform", "Target"),
            ("rnd", "Item", "spawn", "Class"),
            ("xform", "Return Value", "spawn", "Spawn Transform"),
            ("spawn", "", "addto", ""),
        ],
    }


def graph_gate():
    return {
        "id": "BP_ZoneGate_EventGraph",
        "caption": "BP_ZoneGate Event Graph. Close and Open only flip the cube's visibility and collision, so the gate costs nothing while it is open.",
        "nodes": [
            dict(nid="cl", title="Close", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="hid", title="Set Actor Hidden In Game", kind="set", col=1,
                 ins=[("", "exec"), ("New Hidden", "bool")], outs=[("", "exec")]),
            dict(nid="col", title="Set Collision Enabled", kind="func", col=2,
                 ins=[("", "exec"), ("New Type", "struct")], outs=[("", "exec")],
                 subtitle="Query and Physics"),
            dict(nid="op", title="Open", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="hid2", title="Set Actor Hidden In Game", kind="set", col=1,
                 ins=[("", "exec"), ("New Hidden", "bool")], outs=[("", "exec")]),
            dict(nid="col2", title="Set Collision Enabled", kind="func", col=2,
                 ins=[("", "exec"), ("New Type", "struct")], outs=[("", "exec")],
                 subtitle="No Collision"),
        ],
        "wires": [
            ("cl", "", "hid", ""), ("hid", "", "col", ""),
            ("op", "", "hid2", ""), ("hid2", "", "col2", ""),
        ],
    }


def graph_caster():
    return {
        "id": "BP_Enemy_Caster_EventGraph",
        "caption": "BP_Enemy_Caster Event Graph. The timer fires every 2.2 s; the range branch stops it shelling empty road.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="timer", title="Set Timer by Event", kind="func", col=1,
                 ins=[("", "exec"), ("Event", "delegate"), ("Time", "float"), ("Looping", "bool")],
                 outs=[("", "exec"), ("Handle", "struct")], subtitle="2.2, looping"),
            dict(nid="fire", title="FireBolt", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="pc", title="Get Player Character", kind="pure", col=1,
                 ins=[("Player Index", "int")], outs=[("Return Value", "object")]),
            dict(nid="dist", title="Get Distance To", kind="pure", col=2,
                 ins=[("Target", "object")], outs=[("Return Value", "float")]),
            dict(nid="lt", title="Distance < 2000", kind="pure", col=3,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")],
                 subtitle="2000"),
            dict(nid="br", title="Branch", kind="flow", col=4,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=5,
                 ins=[("", "exec"), ("Class", "class"), ("Spawn Transform", "struct")],
                 outs=[("", "exec"), ("Return Value", "object")], subtitle="BP_EnemyBolt at Muzzle"),
            dict(nid="dmg", title="Set Damage", kind="set", col=6,
                 ins=[("", "exec"), ("Damage", "float")], outs=[("", "exec")], subtitle="8"),
        ],
        "wires": [
            ("bp", "", "timer", ""),
            ("fire", "", "br", ""),
            ("pc", "Return Value", "dist", "Target"),
            ("dist", "Return Value", "lt", "A"),
            ("lt", "Return Value", "br", "Condition"),
            ("br", "True", "spawn", ""), ("spawn", "", "dmg", ""),
        ],
    }


def graph_bolt():
    return {
        "id": "BP_EnemyBolt_EventGraph",
        "caption": "BP_EnemyBolt Event Graph. Only a Player-tagged actor takes damage; anything else just eats the bolt.",
        "nodes": [
            dict(nid="ov", title="On Component Begin Overlap", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Other Actor", "object")]),
            dict(nid="tag", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Actor", "object"), ("Tag", "name")], outs=[("Return Value", "bool")],
                 subtitle="Player"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="ap", title="Apply Damage", kind="func", col=3,
                 ins=[("", "exec"), ("Damaged Actor", "object"), ("Base Damage", "float")],
                 outs=[("", "exec")]),
            dict(nid="des", title="Destroy Actor", kind="func", col=4, ins=[("", "exec")], outs=[]),
            dict(nid="des2", title="Destroy Actor", kind="func", col=3, ins=[("", "exec")], outs=[]),
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="life", title="Set Life Span", kind="func", col=1,
                 ins=[("", "exec"), ("In Lifespan", "float")], outs=[("", "exec")], subtitle="3.0 s"),
        ],
        "wires": [
            ("ov", "", "br", ""), ("ov", "Other Actor", "tag", "Actor"),
            ("tag", "Return Value", "br", "Condition"),
            ("br", "True", "ap", ""), ("ap", "", "des", ""), ("br", "False", "des2", ""),
            ("bp", "", "life", ""),
        ],
    }


def graph_dialogue_box():
    return {
        "id": "WBP_DialogueBox_FinishLine",
        "caption": "WBP_DialogueBox, end of FinishLine. Clearing bDialogueActive and enabling input must come before the new dispatcher call.",
        "nodes": [
            dict(nid="fin", title="FinishLine", kind="func", col=0,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="existing function, last node"),
            dict(nid="gim", title="Get Game Instance", kind="pure", col=0,
                 ins=[], outs=[("Return Value", "object")]),
            dict(nid="gi", title="Cast To BP_GI_SoulPain", kind="cast", col=1,
                 ins=[("", "exec"), ("Object", "object")], outs=[("", "exec"), ("As BP GI SoulPain", "object")]),
            dict(nid="setb", title="Set bDialogueActive", kind="set", col=2,
                 ins=[("", "exec"), ("bDialogueActive", "bool")], outs=[("", "exec")], subtitle="false"),
            dict(nid="pc", title="Get Player Controller", kind="pure", col=2,
                 ins=[("Player Index", "int")], outs=[("Return Value", "object")]),
            dict(nid="en", title="Enable Input", kind="func", col=3,
                 ins=[("", "exec"), ("Player Controller", "object")], outs=[("", "exec")]),
            dict(nid="call", title="Call OnSceneFinished", kind="delegate", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="new event dispatcher"),
        ],
        "wires": [
            ("fin", "", "gi", ""), ("gim", "Return Value", "gi", "Object"),
            ("gi", "", "setb", ""),
            ("setb", "", "en", ""), ("pc", "Return Value", "en", "Player Controller"),
            ("en", "", "call", ""),
        ],
    }


def graph_trigger():
    return {
        "id": "BP_DialogueTrigger_NEW_StartScene",
        "caption": "BP_DialogueTrigger_NEW StartScene. The widget's new OnSceneFinished is bound straight to the trigger's OnDialogueFinished.",
        "nodes": [
            dict(nid="st", title="StartScene", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="cw", title="Create Widget", kind="pure", col=1,
                 ins=[("Class", "class")], outs=[("Return Value", "object")], subtitle="WBP_DialogueBox"),
            dict(nid="setw", title="Set DialogueWidget", kind="set", col=2,
                 ins=[("", "exec"), ("DialogueWidget", "object")], outs=[("", "exec")]),
            dict(nid="add", title="Add to Viewport", kind="func", col=3,
                 ins=[("", "exec"), ("Target", "object"), ("ZOrder", "int")], outs=[("", "exec")],
                 subtitle="on DialogueWidget"),
            dict(nid="disp", title="OnDialogueFinished", kind="delegate", col=4,
                 ins=[], outs=[("", "delegate")], subtitle="new dispatcher, bound to Event"),
            dict(nid="bind", title="Bind Event to OnSceneFinished", kind="func", col=5,
                 ins=[("", "exec"), ("Event", "delegate")], outs=[("", "exec")],
                 subtitle="on DialogueWidget"),
        ],
        "wires": [
            ("st", "", "setw", ""), ("cw", "Return Value", "setw", "DialogueWidget"),
            ("setw", "", "add", ""), ("add", "", "bind", ""),
            ("disp", "", "bind", "Event"),
        ],
    }


def graph_arena():
    return {
        "id": "BP_ArenaController_EventGraph",
        "caption": "BP_ArenaController Event Graph. BeginFight starts the fight once; PlayTitleCard hands the ending over to the widget.",
        "nodes": [
            dict(nid="bf", title="BeginFight", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="started", title="Get bFightStarted", kind="get", col=0,
                 ins=[], outs=[("bFightStarted", "bool")]),
            dict(nid="setb", title="Set bFightStarted", kind="set", col=2,
                 ins=[("", "exec"), ("bFightStarted", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="gate", title="Close", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="Gate_Arena"),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=4,
                 ins=[("", "exec"), ("Class", "class")], outs=[("", "exec"), ("Return Value", "object")],
                 subtitle="BossClass at (12200, 0, 200)"),
            dict(nid="setboss", title="Set Boss", kind="set", col=5,
                 ins=[("", "exec"), ("Boss", "object")], outs=[("", "exec")]),
            dict(nid="pc", title="PlayTitleCard", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="cw", title="Create Widget", kind="pure", col=1,
                 ins=[("Class", "class")], outs=[("Return Value", "object")], subtitle="WBP_TitleCard"),
            dict(nid="vp", title="Add to Viewport", kind="func", col=2,
                 ins=[("", "exec"), ("Target", "object"), ("ZOrder", "int")], outs=[("", "exec")]),
            dict(nid="pctrl", title="Get Player Controller", kind="pure", col=2,
                 ins=[("Player Index", "int")], outs=[("Return Value", "object")],
                 subtitle="0"),
            dict(nid="di", title="Disable Input", kind="func", col=3,
                 ins=[("", "exec"), ("Player Controller", "object")], outs=[("", "exec")]),
            dict(nid="bind", title="Bind OnTitleFinished", kind="func", col=4,
                 ins=[("", "exec"), ("Event", "delegate")], outs=[("", "exec")]),
        ],
        "wires": [
            ("bf", "", "br", ""), ("started", "bFightStarted", "br", "Condition"),
            ("br", "False", "setb", ""), ("setb", "", "gate", ""), ("gate", "", "spawn", ""),
            ("spawn", "", "setboss", ""),
            ("pc", "", "vp", ""), ("cw", "Return Value", "vp", "Target"),
            ("pctrl", "Return Value", "di", "Player Controller"),
            ("vp", "", "di", ""), ("di", "", "bind", ""),
        ],
    }


def graph_greel_attack():
    return {
        "id": "BP_Greel_PickAttack",
        "caption": "BP_Greel PickAttack. bBusy skips a beat; the rest of the rand range is the phase, so phase 3 gets all four attacks.",
        "nodes": [
            dict(nid="pa", title="PickAttack", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="busy", title="Get bBusy", kind="get", col=0, ins=[], outs=[("bBusy", "bool")]),
            dict(nid="rnd", title="Random Integer in Range", kind="pure", col=1,
                 ins=[("Min", "int"), ("Max", "int")], outs=[("Return Value", "int")], subtitle="1 to 2 / 3 / 4 by phase"),
            dict(nid="sw", title="Switch on Int", kind="flow", col=2,
                 ins=[("", "exec"), ("Selection", "int")],
                 outs=[("1", "exec"), ("2", "exec"), ("3", "exec"), ("4", "exec")]),
            dict(nid="fan", title="Fan Shot", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="for loop 0 to 4, 15 degrees apart"),
            dict(nid="aim", title="Aimed Burst", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="3 bolts, 0.15 s apart"),
            dict(nid="ring", title="Ring", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="12 bolts, 30 degrees apart"),
            dict(nid="tp", title="Teleport", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")]),
            dict(nid="clear", title="Set bBusy", kind="set", col=4,
                 ins=[("", "exec"), ("bBusy", "bool")], outs=[("", "exec")], subtitle="false after every attack"),
        ],
        "wires": [
            ("pa", "", "br", ""), ("busy", "bBusy", "br", "Condition"),
            ("br", "False", "sw", ""), ("rnd", "Return Value", "sw", "Selection"),
            ("sw", "1", "fan", ""), ("sw", "2", "aim", ""), ("sw", "3", "ring", ""), ("sw", "4", "tp", ""),
            ("fan", "", "clear", ""), ("aim", "", "clear", ""),
            ("ring", "", "clear", ""), ("tp", "", "clear", ""),
        ],
    }


def graph_greel_defeated():
    return {
        "id": "BP_Greel_Teleport",
        "caption": "BP_Greel Teleport. He blinks: hide the art, move, show it again, then drop two decoys where he stood.",
        "nodes": [
            dict(nid="tp", title="Teleport", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="busy", title="Set bBusy", kind="set", col=1,
                 ins=[("", "exec"), ("bBusy", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="hide", title="Set Visibility", kind="func", col=2,
                 ins=[("", "exec"), ("New Visibility", "bool")], outs=[("", "exec")], subtitle="BossArt = false"),
            dict(nid="wait", title="Delay", kind="func", col=3,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec"), ("Completed", "exec")], subtitle="0.25"),
            dict(nid="loc", title="Set Actor Location", kind="func", col=4,
                 ins=[("", "exec"), ("New Location", "vector")], outs=[("", "exec")],
                 subtitle="center + cone x 800..1400"),
            dict(nid="wait2", title="Delay", kind="func", col=5,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec"), ("Completed", "exec")], subtitle="0.15"),
            dict(nid="show", title="Set Visibility", kind="func", col=6,
                 ins=[("", "exec"), ("New Visibility", "bool")], outs=[("", "exec")], subtitle="BossArt = true"),
            dict(nid="decoy", title="Spawn Actor from Class", kind="func", col=7,
                 ins=[("", "exec"), ("Class", "class")], outs=[("", "exec")], subtitle="BP_Greel_Decoy, two of them, at the old spot"),
        ],
        "wires": [
            ("tp", "", "busy", ""), ("busy", "", "hide", ""), ("hide", "", "wait", ""),
            ("wait", "Completed", "loc", ""), ("loc", "", "wait2", ""),
            ("wait2", "Completed", "show", ""), ("show", "", "decoy", ""),
        ],
    }


def graph_greel_defeated_only():
    return {
        "id": "BP_Greel_Defeated",
        "caption": "BP_Greel Defeated, bound to BPC_Health OnDied. Nothing explodes: he stops, clears the bolts and hands over to Scene 4.",
        "nodes": [
            dict(nid="d", title="Defeated", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="inv", title="Set bInvulnerable", kind="set", col=1,
                 ins=[("", "exec"), ("bInvulnerable", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="clr", title="Clear and Invalidate Timer by Handle", kind="func", col=2,
                 ins=[("", "exec"), ("Handle", "struct")], outs=[("", "exec")], subtitle="AttackTimer"),
            dict(nid="bolts", title="Get All Actors of Class", kind="func", col=3,
                 ins=[("", "exec"), ("Actor Class", "class")], outs=[("", "exec"), ("Out Actors", "wild")],
                 subtitle="BP_EnemyBolt, then Destroy Actor each"),
            dict(nid="scene", title="StartScene", kind="func", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="DLG_Scene4"),
        ],
        "wires": [
            ("d", "", "inv", ""), ("inv", "", "clr", ""), ("clr", "", "bolts", ""), ("bolts", "", "scene", ""),
        ],
    }


def graph_titlecard():
    return {
        "id": "WBP_TitleCard_EventGraph",
        "caption": "WBP_TitleCard Event Graph. Construct plays TitleIn; the finished animation fires the dispatcher the arena controller waits for.",
        "nodes": [
            dict(nid="con", title="Event Construct", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="play", title="Play Animation", kind="func", col=1,
                 ins=[("", "exec"), ("In Animation", "object")], outs=[("", "exec")],
                 subtitle="TitleIn"),
            dict(nid="fin", title="On Animation Finished", kind="event", col=2,
                 ins=[], outs=[("", "exec")]),
            dict(nid="call", title="Call OnTitleFinished", kind="delegate", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="new event dispatcher"),
        ],
        "wires": [("con", "", "play", ""), ("fin", "", "call", "")],
    }


GRAPHS = {g["id"]: g for g in [
    graph_roadlamp(), graph_building_eg(), graph_building_cs(), graph_flickerzone(),
    graph_zone_manager(), graph_spawn_tag(), graph_gate(), graph_caster(), graph_bolt(),
    graph_dialogue_box(), graph_trigger(), graph_arena(), graph_greel_attack(),
    graph_greel_defeated(), graph_greel_defeated_only(), graph_titlecard(),
]}


STACKS = {
    "BP_Enemy_Caster_EventGraph": ["BP_Enemy_Caster_EventGraph"],
    "BP_EnemyBolt_EventGraph": ["BP_EnemyBolt_EventGraph"],
    "WBP_DialogueBox_FinishLine": ["WBP_DialogueBox_FinishLine"],
    "BP_DialogueTrigger_NEW_StartScene": ["BP_DialogueTrigger_NEW_StartScene"],
    "BP_ArenaController_EventGraph": ["BP_ArenaController_EventGraph"],
    "BP_Greel_PickAttack": ["BP_Greel_PickAttack"],
    "BP_Greel_Teleport": ["BP_Greel_Teleport"],
    "BP_Greel_Defeated": ["BP_Greel_Defeated"],
    "WBP_TitleCard_EventGraph": ["WBP_TitleCard_EventGraph"],
    "BP_FlickerZone_EventGraph": ["BP_FlickerZone_EventGraph"],
    "BP_ZoneWaveManager_SpawnEnemy": ["BP_ZoneWaveManager_SpawnEnemy"],
}


def render_stack(name, ids, out_dir):
    """Render the parts of one graph and stack them into a single PNG."""
    imgs = []
    for gid in ids:
        for part, sub in chunks(GRAPHS[gid]):
            tmp = os.path.join(out_dir, "_tmp_%s_%d.png" % (gid, part))
            render(sub, tmp)
            imgs.append(Image.open(tmp).convert("RGB"))
            os.remove(tmp)
    w = max(i.width for i in imgs)
    h = sum(i.height for i in imgs) + 12 * (len(imgs) - 1)
    canvas = Image.new("RGB", (w, h), BG)
    y = 0
    for i in imgs:
        canvas.paste(i, (0, y))
        y += i.height + 12
    path = os.path.join(out_dir, name + ".png")
    canvas.save(path)
    return path, canvas.size


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "--stacks":
        for name, ids in STACKS.items():
            p, size = render_stack(name, ids, out_dir)
            print(json_line(p, size))
        return
    ids = sys.argv[2:] or sorted(GRAPHS)
    for gid in ids:
        spec = GRAPHS[gid]
        for part, sub in chunks(spec):
            path = os.path.join(out_dir, sub["id"] + ".png")
            p, size = render(sub, path)
            print(json_line(p, size))


def chunks(spec, per=4):
    """Split a wide graph into parts of at most `per` columns, so each image stays readable."""
    cols = sorted({n["col"] for n in spec["nodes"]})
    if len(cols) <= per:
        return [(1, spec)]
    n = len(cols)
    parts = -(-n // per)
    size = -(-n // parts)  # even split, so no part is a single stray node
    groups = [cols[i:i + size] for i in range(0, n, size)]
    out = []
    for i, group in enumerate(groups):
        keep = set(group)
        nodes = [dict(n, col=n["col"] - group[0]) for n in spec["nodes"] if n["col"] in keep]
        ids = {n["nid"] for n in nodes}
        wires = [w for w in spec["wires"] if w[0] in ids and w[2] in ids]
        sub = {
            "id": "%s_p%d" % (spec["id"], i + 1),
            "caption": spec["caption"] + " (part %d of %d)" % (i + 1, len(groups)),
            "nodes": nodes,
            "wires": wires,
        }
        out.append((i + 1, sub))
    return out


def json_line(path, size):
    import json
    return json.dumps({"image": path, "size": list(size)})


if __name__ == "__main__":
    main()
