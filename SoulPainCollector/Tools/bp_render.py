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


def dashed(d, p0, p1, color, width=3 * S, dash=7 * S, gap=5 * S):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length < 1:
        return
    ux, uy = dx / length, dy / length
    t = 0.0
    while t < length:
        e = min(t + dash, length)
        d.line([(p0[0] + ux * t, p0[1] + uy * t), (p0[0] + ux * e, p0[1] + uy * e)],
               fill=color, width=width)
        t = e + gap


def render(spec, out_path):
    nodes, w, h = build(spec)
    notes = spec.get("notes") or []
    f_note = font(9.5)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    left_pad = 0
    right_pad = 0
    for nt in notes:
        need = tw(probe, nt["text"], f_note)[0] + 46 * S
        if nt["side"] == "in":
            left_pad = max(left_pad, need)
        else:
            right_pad = max(right_pad, need)
    if left_pad:
        for n in nodes:
            n.x += left_pad
        w += left_pad
    w += right_pad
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

    # stubs for wires that leave this part of a split graph
    if notes:
        byid = {n.id: n for n in nodes}
        for nt in notes:
            n = byid[nt["nid"]]
            p = pin_pos(n, nt["pin"], "out" if nt["side"] == "out" else "in")
            color = PIN.get(nt.get("ptype"), "#BBBBBB")
            wtxt = tw(d, nt["text"], f_note)[0]
            if nt["side"] == "out":
                end = (p[0] + 20 * S, p[1])
                dashed(d, p, end, color)
                bx = end[0] + 6 * S
            else:
                end = (p[0] - 20 * S, p[1])
                dashed(d, p, end, color)
                bx = end[0] - 6 * S - (wtxt + 12 * S)
            rounded(d, [bx, p[1] - 9 * S, bx + wtxt + 12 * S, p[1] + 8 * S], 3 * S,
                    "#1B1B1B", "#3A3A3A", S)
            d.text((bx + 6 * S, p[1] - 7 * S), nt["text"], font=f_note, fill="#C8C8C8")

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


def graph_enemybase_died():
    return {
        "id": "BP_EnemyBase_Greel_OnDied",
        "caption": "BP_EnemyBase_Greel, bound to the health component's OnDied. Every enemy death is broadcast on the enemy's own dispatcher, then the actor cleans itself up.",
        "nodes": [
            dict(nid="d", title="OnDied", kind="event", col=0, ins=[], outs=[("", "exec")],
                 subtitle="BPC_Health_Greel dispatcher"),
            dict(nid="fx", title="Spawn Emitter at Location", kind="func", col=1,
                 ins=[("", "exec"), ("Emitter Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_Enemy_Death"),
            dict(nid="call", title="Call OnEnemyDied", kind="delegate", col=3,
                 ins=[("", "exec")], outs=[("", "exec")],
                 subtitle="this enemy's dispatcher; the zone manager listens"),
            dict(nid="des", title="Destroy Actor", kind="func", col=4, ins=[("", "exec")], outs=[]),
        ],
        "wires": [
            ("d", "", "fx", ""), ("fx", "", "call", ""), ("call", "", "des", ""),
        ],
    }


def graph_melee_contact():
    return {
        "id": "BP_Enemy_Melee_Contact",
        "caption": "BP_Enemy_Melee Event Graph, contact damage. A one-second cooldown on bCanHit stops the overlap from draining the player's whole health bar in one touch.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="set", title="Set bCanHit", kind="set", col=1,
                 ins=[("", "exec"), ("bCanHit", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="ov", title="On Component Begin Overlap", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Other Actor", "object")], subtitle="Capsule"),
            dict(nid="tag", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Actor", "object"), ("Tag", "name")], outs=[("Return Value", "bool")],
                 subtitle="Player"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="br2", title="Branch", kind="flow", col=3,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="get", title="Get bCanHit", kind="get", col=2, ins=[], outs=[("bCanHit", "bool")]),
            dict(nid="ap", title="Apply Damage", kind="func", col=4,
                 ins=[("", "exec"), ("Damaged Actor", "object"), ("Base Damage", "float")],
                 outs=[("", "exec")], subtitle="ContactDamage = 15"),
            dict(nid="setf", title="Set bCanHit", kind="set", col=5,
                 ins=[("", "exec"), ("bCanHit", "bool")], outs=[("", "exec")], subtitle="false"),
            dict(nid="delay", title="Delay", kind="func", col=6,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec"), ("Completed", "exec")],
                 subtitle="1.0"),
            dict(nid="sett", title="Set bCanHit", kind="set", col=7,
                 ins=[("", "exec"), ("bCanHit", "bool")], outs=[("", "exec")], subtitle="true"),
        ],
        "wires": [
            ("bp", "", "set", ""),
            ("ov", "", "br", ""), ("ov", "Other Actor", "tag", "Actor"),
            ("tag", "Return Value", "br", "Condition"),
            ("br", "True", "br2", ""), ("get", "bCanHit", "br2", "Condition"),
            ("br2", "True", "ap", ""), ("ap", "", "setf", ""), ("setf", "", "delay", ""),
            ("delay", "Completed", "sett", ""),
        ],
    }


def graph_melee_move():
    return {
        "id": "BP_Enemy_Melee_TickMove",
        "caption": "BP_Enemy_Melee Tick, chase the player. The direction is fed to Character Movement, so the capsule sweeps, steps up kerbs and keeps gravity; Max Walk Speed (set from MoveSpeed on BeginPlay) gives the pace.",
        "nodes": [
            dict(nid="tick", title="Event Tick", kind="event", col=0, ins=[], outs=[("", "exec"), ("Delta Seconds", "float")]),
            dict(nid="alive", title="Is Valid", kind="flow", col=1,
                 ins=[("", "exec"), ("Input Object", "object")],
                 outs=[("", "exec"), ("Is Valid", "exec")], subtitle="PlayerRef"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="pc", title="Get Player Character", kind="pure", col=2,
                 ins=[("Player Index", "int")], outs=[("Return Value", "object")]),
            dict(nid="self", title="Get Actor Location", kind="pure", col=3,
                 ins=[("Target", "object")], outs=[("Return Value", "vector")], subtitle="Self"),
            dict(nid="tgt", title="Get Actor Location", kind="pure", col=4,
                 ins=[("Target", "object")], outs=[("Return Value", "vector")], subtitle="PlayerRef"),
            dict(nid="dir", title="Get Direction Unit Vector", kind="pure", col=5,
                 ins=[("From", "vector"), ("To", "vector")], outs=[("Return Value", "vector")]),
            dict(nid="cm", title="Get Character Movement", kind="pure", col=6,
                 ins=[("Target", "object")], outs=[("Return Value", "object")], subtitle="Self"),
            dict(nid="add", title="Add Input Vector", kind="func", col=7,
                 ins=[("", "exec"), ("Target", "object"), ("World Direction", "vector")],
                 outs=[("", "exec")], subtitle="Character Movement"),
        ],
        "wires": [
            ("tick", "", "alive", ""),
            ("alive", "Is Valid", "br", ""), ("pc", "Return Value", "alive", "Input Object"),
            ("br", "True", "add", ""), ("cm", "Return Value", "add", "Target"),
            ("self", "Return Value", "dir", "From"), ("tgt", "Return Value", "dir", "To"),
            ("dir", "Return Value", "add", "World Direction"),
        ],
    }


def graph_caster_laser():
    return {
        "id": "BP_Enemy_Caster_LaserCannon",
        "caption": "BP_Enemy_Caster (the rigged crystal monster), laser cannon. The looping timer only checks range; FireLaser plays the cast animation and the charge star first, then spawns the beam from the Core socket on the head, then returns to the walk loop.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="timer", title="Set Timer by Event", kind="func", col=1,
                 ins=[("", "exec"), ("Event", "delegate"), ("Time", "float"), ("Looping", "bool")],
                 outs=[("", "exec"), ("Handle", "struct")], subtitle="FireInterval = 2.5, looping"),
            dict(nid="fire", title="FireLaser", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="pc", title="Get Player Character", kind="pure", col=0,
                 ins=[("Player Index", "int")], outs=[("Return Value", "object")]),
            dict(nid="dist", title="Get Distance To", kind="pure", col=1,
                 ins=[("Target", "object")], outs=[("Return Value", "float")]),
            dict(nid="lt", title="Distance < AttackRange", kind="pure", col=2,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")],
                 subtitle="AttackRange = 2000"),
            dict(nid="anim", title="Play Animation", kind="func", col=3,
                 ins=[("", "exec"), ("Target", "object"), ("Animation to Play", "object")],
                 outs=[("", "exec")],
                 subtitle="Mesh - A_CrystalMonster_Cast, Looping off"),
            dict(nid="fx", title="Spawn System at Location", kind="func", col=3,
                 ins=[("", "exec"), ("System Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_StarTrack_Medium at Core socket"),
            dict(nid="sfx", title="Play Sound at Location", kind="func", col=4,
                 ins=[("", "exec"), ("Sound", "object"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="SC_Laser_ChargeUp"),
            dict(nid="delay", title="Delay", kind="func", col=5,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec"), ("Completed", "exec")],
                 subtitle="ChargeTime = 0.6"),
            dict(nid="sock", title="Get Socket Transform", kind="pure", col=6,
                 ins=[("In Bone Name", "name")], outs=[("Return Value", "struct")],
                 subtitle="Mesh socket Core"),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=7,
                 ins=[("", "exec"), ("Class", "class"), ("Spawn Transform", "struct")],
                 outs=[("", "exec"), ("Return Value", "object")], subtitle="BP_LaserBeam"),
            dict(nid="walk", title="Play Animation", kind="func", col=8,
                 ins=[("", "exec"), ("Target", "object"), ("Animation to Play", "object")],
                 outs=[("", "exec")],
                 subtitle="Mesh - A_CrystalMonster_Walk, Looping on"),
        ],
        "wires": [
            ("bp", "", "timer", ""),
            ("fire", "", "br", ""),
            ("pc", "Return Value", "dist", "Target"), ("dist", "Return Value", "lt", "A"),
            ("lt", "Return Value", "br", "Condition"),
            ("br", "True", "anim", ""), ("anim", "", "fx", ""), ("fx", "", "sfx", ""),
            ("sfx", "", "delay", ""),
            ("delay", "Completed", "spawn", ""), ("sock", "Return Value", "spawn", "Spawn Transform"),
            ("spawn", "", "walk", ""),
        ],
    }


def graph_laserbeam():
    return {
        "id": "BP_LaserBeam_EventGraph",
        "caption": "BP_LaserBeam, the cannon bolt. Projectile Movement drives the flight; on hit only the Player tag takes LaserDamage, and every impact spawns the impact Niagara before the actor dies.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="vel", title="Set Velocity", kind="set", col=1,
                 ins=[("", "exec"), ("Velocity", "vector")], outs=[("", "exec")],
                 subtitle="ProjectileMovement: Initial Speed = 2400"),
            dict(nid="life", title="Set Life Span", kind="func", col=2,
                 ins=[("", "exec"), ("In Lifespan", "float")], outs=[("", "exec")], subtitle="3.0 s"),
            dict(nid="ov", title="On Component Begin Overlap", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Other Actor", "object")], subtitle="Collision sphere"),
            dict(nid="tag", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Actor", "object"), ("Tag", "name")], outs=[("Return Value", "bool")],
                 subtitle="Player"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="ap", title="Apply Damage", kind="func", col=3,
                 ins=[("", "exec"), ("Damaged Actor", "object"), ("Base Damage", "float")],
                 outs=[("", "exec")], subtitle="LaserDamage = 20"),
            dict(nid="fx", title="Spawn Emitter at Location", kind="func", col=4,
                 ins=[("", "exec"), ("Emitter Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_Laser_Impact"),
            dict(nid="des", title="Destroy Actor", kind="func", col=5, ins=[("", "exec")], outs=[]),
            dict(nid="des2", title="Destroy Actor", kind="func", col=3, ins=[("", "exec")], outs=[]),
        ],
        "wires": [
            ("bp", "", "vel", ""), ("vel", "", "life", ""),
            ("ov", "", "br", ""), ("ov", "Other Actor", "tag", "Actor"),
            ("tag", "Return Value", "br", "Condition"),
            ("br", "True", "ap", ""), ("ap", "", "fx", ""), ("fx", "", "des", ""),
            ("br", "False", "des2", ""),
        ],
    }


def graph_lightprojectile():
    return {
        "id": "BP_LightProjectile_EventGraph",
        "caption": "BP_LightProjectile, the boss bolt, built on an empty Actor. Projectile Movement drives the flight; on hit only the Player tag takes LightDamage, and every impact spawns the magic impact before the actor dies.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="vel", title="Set Velocity", kind="set", col=1,
                 ins=[("", "exec"), ("Velocity", "vector")], outs=[("", "exec")],
                 subtitle="ProjectileMovement: Initial Speed = 900"),
            dict(nid="life", title="Set Life Span", kind="func", col=2,
                 ins=[("", "exec"), ("In Lifespan", "float")], outs=[("", "exec")], subtitle="4.0 s"),
            dict(nid="ov", title="On Component Begin Overlap", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Other Actor", "object")], subtitle="Collision sphere"),
            dict(nid="tag", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Actor", "object"), ("Tag", "name")], outs=[("Return Value", "bool")],
                 subtitle="Player"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="ap", title="Apply Damage", kind="func", col=3,
                 ins=[("", "exec"), ("Damaged Actor", "object"), ("Base Damage", "float")],
                 outs=[("", "exec")], subtitle="LightDamage = 12"),
            dict(nid="fx", title="Spawn System at Location", kind="func", col=4,
                 ins=[("", "exec"), ("System Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_Free_Magic_Hit1"),
            dict(nid="des", title="Destroy Actor", kind="func", col=5, ins=[("", "exec")], outs=[]),
            dict(nid="des2", title="Destroy Actor", kind="func", col=3, ins=[("", "exec")], outs=[]),
        ],
        "wires": [
            ("bp", "", "vel", ""), ("vel", "", "life", ""),
            ("ov", "", "br", ""), ("ov", "Other Actor", "tag", "Actor"),
            ("tag", "Return Value", "br", "Condition"),
            ("br", "True", "ap", ""), ("ap", "", "fx", ""), ("fx", "", "des", ""),
            ("br", "False", "des2", ""),
        ],
    }


def graph_director_startzone():
    return {
        "id": "BP_WaveDirector_Greel_StartNextZone",
        "caption": "BP_WaveDirector_Greel StartNextZone, part 1 of 2. It walks the Zones array in order; each entry is a BP_ZoneWaveManager actor already placed on the road, and the last entry is the cathedral court.",
        "nodes": [
            dict(nid="ev", title="StartNextZone", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="lt", title="ZoneIndex < Zones.Length", kind="pure", col=0,
                 ins=[("A", "int"), ("B", "int")], outs=[("Return Value", "bool")]),
            dict(nid="get", title="Get Zones", kind="get", col=0, ins=[], outs=[("Zones", "wild")]),
            dict(nid="elem", title="Get (copy)", kind="pure", col=2,
                 ins=[("Target Array", "wild"), ("Index", "int")], outs=[("Element", "wild")],
                 subtitle="ZoneIndex"),
            dict(nid="bind", title="Bind Event to OnZoneCleared", kind="func", col=3,
                 ins=[("", "exec"), ("Event", "delegate"), ("Target", "object")],
                 outs=[("", "exec")], subtitle="HandleZoneCleared"),
            dict(nid="start", title="StartZone", kind="func", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="message to the zone element"),
        ],
        "wires": [
            ("ev", "", "br", ""), ("lt", "Return Value", "br", "Condition"),
            ("br", "True", "elem", ""),
            ("get", "Zones", "elem", "Target Array"),
            ("elem", "Element", "bind", "Target"), ("bind", "", "start", ""),
        ],
    }


def graph_director_cleared():
    return {
        "id": "BP_WaveDirector_Greel_HandleZoneCleared",
        "caption": "BP_WaveDirector_Greel HandleZoneCleared, part 2 of 2. Zones before the cathedral advance the index; the last zone arms the boss trigger instead of ending the run.",
        "nodes": [
            dict(nid="ev", title="HandleZoneCleared", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="sub", title="ZoneIndex >= Zones.Length - 1", kind="pure", col=1,
                 ins=[("A", "int"), ("B", "int")], outs=[("Return Value", "bool")]),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="gate", title="Open Gate", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="cathedral gate BP_ZoneGate"),
            dict(nid="arm", title="ArmBossTrigger", kind="func", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="BP_CathedralBossTrigger"),
            dict(nid="inc", title="Set ZoneIndex", kind="set", col=3,
                 ins=[("", "exec"), ("ZoneIndex", "int")], outs=[("", "exec")],
                 subtitle="ZoneIndex + 1"),
            dict(nid="next", title="StartNextZone", kind="func", col=4,
                 ins=[("", "exec")], outs=[("", "exec")]),
        ],
        "wires": [
            ("ev", "", "br", ""), ("sub", "Return Value", "br", "Condition"),
            ("br", "True", "gate", ""), ("gate", "", "arm", ""),
            ("br", "False", "inc", ""), ("inc", "", "next", ""),
        ],
    }


def graph_boss_trigger():
    return {
        "id": "BP_CathedralBossTrigger_EventGraph",
        "caption": "BP_CathedralBossTrigger, the big sphere over the cathedral court. First player touch starts the fight, seals the gate and removes the trigger so it cannot fire twice.",
        "nodes": [
            dict(nid="ov", title="On Actor Begin Overlap", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Other Actor", "object")]),
            dict(nid="tag", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Actor", "object"), ("Tag", "name")], outs=[("Return Value", "bool")],
                 subtitle="Player"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="close", title="Close Gate", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="BP_ZoneGate in the arch"),
            dict(nid="boss", title="StartBossFight", kind="func", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="message to BP_CathedralBoss"),
            dict(nid="des", title="Destroy Actor", kind="func", col=5, ins=[("", "exec")], outs=[]),
        ],
        "wires": [
            ("ov", "", "br", ""), ("ov", "Other Actor", "tag", "Actor"),
            ("tag", "Return Value", "br", "Condition"),
            ("br", "True", "close", ""), ("close", "", "boss", ""), ("boss", "", "des", ""),
        ],
    }


def graph_autoshoot_find():
    return {
        "id": "BP_Hero_AutoShoot_FindTarget",
        "caption": "BP_Hero AutoShoot, part 1 of 2, FindTarget. Every 0.15 s it scans BP_EnemyBase actors, keeps the closest one inside AutoRange, and stores it in BestTarget.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="timer", title="Set Timer by Event", kind="func", col=1,
                 ins=[("", "exec"), ("Event", "delegate"), ("Time", "float"), ("Looping", "bool")],
                 outs=[("", "exec"), ("Handle", "struct")], subtitle="0.15, looping"),
            dict(nid="fire", title="AutoShoot", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="clr", title="Set BestTarget", kind="set", col=1,
                 ins=[("", "exec"), ("BestTarget", "object")], outs=[("", "exec")], subtitle="none"),
            dict(nid="all", title="Get All Actors of Class", kind="func", col=2,
                 ins=[("", "exec"), ("Actor Class", "class")], outs=[("", "exec"), ("Out Actors", "wild")],
                 subtitle="BP_EnemyBase"),
            dict(nid="loop", title="For Each Loop", kind="macro", col=3,
                 ins=[("", "exec"), ("Array", "wild")],
                 outs=[("Loop Body", "exec"), ("Array Element", "object"), ("Array Index", "int"), ("Completed", "exec")]),
            dict(nid="dist", title="Get Distance To", kind="pure", col=4,
                 ins=[("Target", "object")], outs=[("Return Value", "float")]),
            dict(nid="lt", title="Distance < AutoRange", kind="pure", col=5,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")],
                 subtitle="AutoRange = 2200"),
            dict(nid="br", title="Branch", kind="flow", col=6,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="cur", title="Get BestTarget", kind="get", col=5, ins=[], outs=[("BestTarget", "object")]),
            dict(nid="isv", title="Is Valid / empty", kind="pure", col=6,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")],
                 subtitle="A < B, or BestTarget is none"),
            dict(nid="set", title="Set BestTarget", kind="set", col=7,
                 ins=[("", "exec"), ("BestTarget", "object")], outs=[("", "exec")],
                 subtitle="Array Element"),
            dict(nid="go", title="FireDualPistols", kind="event", col=4, ins=[], outs=[("", "exec")],
                 subtitle="runs on Completed, next image"),
        ],
        "wires": [
            ("bp", "", "timer", ""), ("fire", "", "clr", ""), ("clr", "", "all", ""),
            ("all", "Out Actors", "loop", "Array"),
            ("loop", "Loop Body", "dist", "Target"),
            ("dist", "Return Value", "lt", "A"), ("lt", "Return Value", "br", "Condition"),
            ("br", "True", "set", ""), ("loop", "Array Element", "set", "BestTarget"),
            ("loop", "Completed", "go", ""),
        ],
    }


def graph_autoshoot_fire():
    return {
        "id": "BP_Hero_AutoShoot_FireDualPistols",
        "caption": "BP_Hero FireDualPistols, part 2 of 2. A flip-flop alternates the two muzzle sockets so the pistols alternate; each shot spawns BP_HeroBullet with the direction to BestTarget baked into its rotation.",
        "nodes": [
            dict(nid="ev", title="FireDualPistols", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="isv", title="Is Valid", kind="flow", col=1,
                 ins=[("", "exec"), ("Input Object", "object")],
                 outs=[("", "exec"), ("Is Valid", "exec")], subtitle="BestTarget"),
            dict(nid="ff", title="Flip Flop", kind="macro", col=2,
                 ins=[("", "exec")], outs=[("A", "exec"), ("B", "exec")]),
            dict(nid="sock", title="Get Socket Transform", kind="pure", col=3,
                 ins=[("In Bone Name", "name")], outs=[("Return Value", "struct")],
                 subtitle="A = Muzzle_L, B = Muzzle_R"),
            dict(nid="dir", title="Get Direction Unit Vector", kind="pure", col=3,
                 ins=[("From", "vector"), ("To", "vector")], outs=[("Return Value", "vector")],
                 subtitle="muzzle to BestTarget"),
            dict(nid="rot", title="Make Rot From X", kind="pure", col=4,
                 ins=[("X", "vector")], outs=[("Return Value", "struct")]),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=5,
                 ins=[("", "exec"), ("Class", "class"), ("Spawn Transform", "struct")],
                 outs=[("", "exec"), ("Return Value", "object")], subtitle="BP_HeroBullet"),
            dict(nid="fx", title="Spawn Emitter Attached", kind="func", col=6,
                 ins=[("", "exec"), ("Emitter Template", "class"), ("Attach to Component", "object")],
                 outs=[("", "exec")], subtitle="NS_Pistol_Muzzle on Mesh"),
        ],
        "wires": [
            ("ev", "", "isv", ""), ("isv", "Is Valid", "br", ""),
            ("br", "True", "ff", ""), ("ff", "A", "sock", ""),
            ("sock", "Return Value", "dir", "From"), ("dir", "Return Value", "rot", "X"),
            ("rot", "Return Value", "spawn", "Spawn Transform"), ("spawn", "", "fx", ""),
            ("fx", "", "ff", "A"),
        ],
    }


def graph_boss_pickattack():
    return {
        "id": "BP_CathedralBoss_PickAttack",
        "caption": "BP_CathedralBoss PickAttack. A fast looping timer rolls a random pattern from a Switch; phase 2 widens the roll so the harder patterns start showing up before the switch itself.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="timer", title="Set Timer by Event", kind="func", col=1,
                 ins=[("", "exec"), ("Event", "delegate"), ("Time", "float"), ("Looping", "bool")],
                 outs=[("", "exec"), ("Handle", "struct")], subtitle="AttackInterval, looping"),
            dict(nid="pick", title="PickAttack", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="busy", title="bAttacking", kind="get", col=0, ins=[], outs=[("bAttacking", "bool")]),
            dict(nid="rnd", title="Random Integer in Range", kind="pure", col=2,
                 ins=[("Min", "int"), ("Max", "int")], outs=[("Return Value", "int")],
                 subtitle="phase 1: 0..1, phase 2: 0..3"),
            dict(nid="sw", title="Switch on Int", kind="flow", col=3,
                 ins=[("", "exec"), ("Selection", "int")],
                 outs=[("0", "exec"), ("1", "exec"), ("2", "exec"), ("3", "exec")]),
            dict(nid="ring", title="RingBurst", kind="event", col=4, ins=[], outs=[("", "exec")]),
            dict(nid="spir", title="SpiralBeam", kind="event", col=4, ins=[], outs=[("", "exec")]),
            dict(nid="adds", title="SummonAdds", kind="event", col=4, ins=[], outs=[("", "exec")]),
            dict(nid="cross", title="CrossLaser", kind="event", col=4, ins=[], outs=[("", "exec")]),
        ],
        "wires": [
            ("bp", "", "timer", ""),
            ("pick", "", "br", ""), ("busy", "bAttacking", "br", "Condition"),
            ("br", "False", "rnd", ""), ("rnd", "Return Value", "sw", "Selection"),
            ("sw", "0", "ring", ""), ("sw", "1", "spir", ""),
            ("sw", "2", "adds", ""), ("sw", "3", "cross", ""),
        ],
    }


def graph_boss_ring():
    return {
        "id": "BP_CathedralBoss_RingBurst",
        "caption": "BP_CathedralBoss RingBurst. Evenly spaced light projectiles in a circle; SpinOffset grows every volley, so the next ring lands between the gaps of the previous one and phase 2 fires two rings at once.",
        "nodes": [
            dict(nid="ev", title="RingBurst", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="set", title="Set bAttacking", kind="set", col=1,
                 ins=[("", "exec"), ("bAttacking", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="loop", title="For Loop", kind="macro", col=2,
                 ins=[("", "exec"), ("First Index", "int"), ("Last Index", "int")],
                 outs=[("Loop Body", "exec"), ("Index", "int"), ("Completed", "exec")], subtitle="0 .. RingCount - 1"),
            dict(nid="mul", title="Multiply", kind="pure", col=3,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "float")],
                 subtitle="(Index * 360 / RingCount) + SpinOffset"),
            dict(nid="rot", title="Make Rotator", kind="pure", col=4,
                 ins=[("Yaw", "float")], outs=[("Return Value", "struct")]),
            dict(nid="fwd", title="Get Forward Vector", kind="pure", col=5,
                 ins=[("In Rot", "struct")], outs=[("Return Value", "vector")]),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=6,
                 ins=[("", "exec"), ("Class", "class"), ("Spawn Transform", "struct")],
                 outs=[("", "exec"), ("Return Value", "object")],
                 subtitle="BP_LightProjectile at Core socket"),
            dict(nid="inc", title="Set SpinOffset", kind="set", col=7,
                 ins=[("", "exec"), ("SpinOffset", "float")], outs=[("", "exec")],
                 subtitle="phase 1: +17, phase 2: +23 and loop again"),
        ],
        "wires": [
            ("ev", "", "set", ""), ("set", "", "loop", ""),
            ("loop", "Loop Body", "mul", "A"), ("mul", "Return Value", "rot", "Yaw"),
            ("rot", "Return Value", "fwd", "In Rot"), ("fwd", "Return Value", "spawn", ""),
            ("loop", "Completed", "inc", ""),
        ],
    }


def graph_boss_phase2():
    return {
        "id": "BP_CathedralBoss_EnterPhase2",
        "caption": "BP_CathedralBoss EnterPhase2, bound to BPC_Health OnHealthChanged. Half health stops the current volley, clears the floor, and turns on the phase-2 settings the pattern picker reads.",
        "nodes": [
            dict(nid="d", title="OnHealthChanged", kind="event", col=0,
                 ins=[], outs=[("", "exec"), ("Health", "float"), ("Max Health", "float")],
                 subtitle="BPC_Health dispatcher"),
            dict(nid="cmp", title="Health <= Max Health * 0.5", kind="pure", col=1,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")]),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="p2", title="Branch", kind="flow", col=3,
                 ins=[("", "exec"), ("Condition", "bool")], outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="get", title="Get bPhase2", kind="get", col=2, ins=[], outs=[("bPhase2", "bool")]),
            dict(nid="set", title="Set bPhase2", kind="set", col=4,
                 ins=[("", "exec"), ("bPhase2", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="clr", title="Clear and Invalidate Timer by Handle", kind="func", col=5,
                 ins=[("", "exec"), ("Handle", "struct")], outs=[("", "exec")], subtitle="AttackTimer"),
            dict(nid="fx", title="Spawn Emitter at Location", kind="func", col=6,
                 ins=[("", "exec"), ("Emitter Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_Phase2_Burst on the sigil circle"),
            dict(nid="cam", title="Client Start Camera Shake", kind="func", col=7,
                 ins=[("", "exec"), ("Cam Shake Class", "class")], outs=[("", "exec")],
                 subtitle="CM_Phase2_Slam"),
            dict(nid="cfg", title="Apply Phase2 Config", kind="func", col=8,
                 ins=[("", "exec")], outs=[("", "exec")],
                 subtitle="AttackInterval 0.35 to 0.22, RingCount 12 to 16, restart timer"),
        ],
        "wires": [
            ("d", "", "br", ""), ("cmp", "Return Value", "br", "Condition"),
            ("br", "True", "p2", ""), ("get", "bPhase2", "p2", "Condition"),
            ("p2", "True", "set", ""), ("set", "", "clr", ""), ("clr", "", "fx", ""),
            ("fx", "", "cam", ""), ("cam", "", "cfg", ""),
        ],
    }


def graph_boss_cast():
    return {
        "id": "BP_CathedralBoss_CastWindup",
        "caption": "BP_CathedralBoss CastWindup. The pattern timer calls this event instead of PickAttack: the boss mesh plays its cast animation and charges a light star at Core before the roll, so every volley is telegraphed by the body, not only by the ring.",
        "nodes": [
            dict(nid="ev", title="CastWindup", kind="event", col=0, ins=[], outs=[("", "exec")],
                 subtitle="timer event, AttackInterval"),
            dict(nid="play", title="Play Animation", kind="func", col=1,
                 ins=[("", "exec"), ("Target", "object"), ("Animation to Play", "object")],
                 outs=[("", "exec"), ("", "delegate")],
                 subtitle="BossMesh - Cast, Looping off"),
            dict(nid="fx", title="Spawn System at Location", kind="func", col=2,
                 ins=[("", "exec"), ("System Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_StarTrack_Medium at Core"),
            dict(nid="scale", title="Set Actor Scale 3D", kind="func", col=3,
                 ins=[("", "exec"), ("New Scale 3D", "vector")], outs=[("", "exec")],
                 subtitle="1.0, then back after the delay"),
            dict(nid="delay", title="Delay", kind="func", col=4,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec")],
                 subtitle="0.45 s"),
            dict(nid="pick", title="PickAttack", kind="event", col=5, ins=[], outs=[("", "exec")]),
        ],
        "wires": [
            ("ev", "", "play", ""), ("play", "", "fx", ""), ("fx", "", "scale", ""),
            ("scale", "", "delay", ""), ("delay", "", "pick", ""),
        ],
    }


def graph_health_beginplay():
    return {
        "id": "BPC_Health_Greel_EventGraph",
        "caption": "BPC_Health_Greel Event Graph. BeginPlay fills CurrentHealth and binds the owner's OnTakeAnyDamage event, so every Apply Damage call on the enemy lands in this component.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="getmax", title="Get MaxHealth", kind="get", col=0, ins=[],
                 outs=[("MaxHealth", "float")]),
            dict(nid="setcur", title="Set CurrentHealth", kind="set", col=1,
                 ins=[("", "exec"), ("CurrentHealth", "float")], outs=[("", "exec")],
                 subtitle="= MaxHealth"),
            dict(nid="owner", title="Get Owner", kind="pure", col=1, ins=[],
                 outs=[("Return Value", "object")], subtitle="the enemy that owns this component"),
            dict(nid="bind", title="Bind Event to OnTakeAnyDamage", kind="func", col=2,
                 ins=[("", "exec"), ("Delegate", "delegate"), ("Target", "object")],
                 outs=[("", "exec")], subtitle="HandleDamage"),
            dict(nid="ev", title="HandleDamage", kind="event", col=3, ins=[],
                 outs=[("", "exec"), ("Damage", "float"), ("DamagedActor", "object"),
                       ("DamageCauser", "object"), ("InstigatedBy", "object"),
                       ("DamageType", "class")], subtitle="created from the red Delegate pin"),
        ],
        "wires": [
            ("bp", "", "setcur", ""), ("getmax", "MaxHealth", "setcur", "CurrentHealth"),
            ("setcur", "", "bind", ""), ("owner", "Return Value", "bind", "Target"),
            ("bind", "", "ev", ""),
        ],
    }


def graph_health_handledamage():
    return {
        "id": "BPC_Health_Greel_HandleDamage",
        "caption": "BPC_Health_Greel HandleDamage. A dead owner ignores damage; otherwise the hit is subtracted once, clamped at zero, broadcast through OnHealthChanged, and at zero health OnDied fires exactly once.",
        "nodes": [
            dict(nid="ev", title="HandleDamage", kind="event", col=0, ins=[],
                 outs=[("", "exec"), ("Damage", "float"), ("DamagedActor", "object"),
                       ("DamageCauser", "object"), ("InstigatedBy", "object"),
                       ("DamageType", "class")]),
            dict(nid="dead", title="Get bDead", kind="get", col=0, ins=[], outs=[("bDead", "bool")]),
            dict(nid="br", title="Branch", kind="flow", col=1,
                 ins=[("", "exec"), ("Condition", "bool")],
                 outs=[("True", "exec"), ("False", "exec")], subtitle="True = ignore the hit"),
            dict(nid="sub", title="CurrentHealth - Damage", kind="pure", col=1,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "float")]),
            dict(nid="clamp", title="Clamp (float)", kind="pure", col=2,
                 ins=[("Value", "float"), ("Min", "float"), ("Max", "float")],
                 outs=[("Return Value", "float")], subtitle="Min 0, Max = MaxHealth"),
            dict(nid="set", title="Set CurrentHealth", kind="set", col=3,
                 ins=[("", "exec"), ("CurrentHealth", "float")], outs=[("", "exec")]),
            dict(nid="hc", title="Call OnHealthChanged", kind="delegate", col=4,
                 ins=[("", "exec"), ("Health", "float"), ("Max Health", "float")],
                 outs=[("", "exec")], subtitle="event dispatcher"),
            dict(nid="cmp", title="CurrentHealth <= 0", kind="pure", col=4,
                 ins=[("A", "float"), ("B", "float")], outs=[("Return Value", "bool")]),
            dict(nid="br2", title="Branch", kind="flow", col=5,
                 ins=[("", "exec"), ("Condition", "bool")],
                 outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="sd", title="Set bDead", kind="set", col=6,
                 ins=[("", "exec"), ("bDead", "bool")], outs=[("", "exec")], subtitle="true"),
            dict(nid="died", title="Call OnDied", kind="delegate", col=7,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="event dispatcher"),
        ],
        "wires": [
            ("ev", "", "br", ""), ("dead", "bDead", "br", "Condition"),
            ("sub", "Return Value", "clamp", "Value"),
            ("clamp", "Return Value", "set", "CurrentHealth"),
            ("br", "False", "set", ""),
            ("set", "", "hc", ""), ("hc", "", "br2", ""),
            ("cmp", "Return Value", "br2", "Condition"),
            ("br2", "True", "sd", ""), ("sd", "", "died", ""),
        ],
    }


def graph_zone_startzone():
    return {
        "id": "BP_ZoneWaveManager_Greel_StartZone",
        "caption": "BP_ZoneWaveManager_Greel StartZone. The director calls this once per zone: counters reset, then the first wave spawns.",
        "nodes": [
            dict(nid="ev", title="StartZone", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="w", title="Set Wave", kind="set", col=1,
                 ins=[("", "exec"), ("Wave", "int")], outs=[("", "exec")], subtitle="1"),
            dict(nid="a", title="Set AliveCount", kind="set", col=2,
                 ins=[("", "exec"), ("AliveCount", "int")], outs=[("", "exec")], subtitle="0"),
            dict(nid="go", title="SpawnWave", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")]),
        ],
        "wires": [("ev", "", "w", ""), ("w", "", "a", ""), ("a", "", "go", "")],
    }


def graph_zone_spawnwave():
    return {
        "id": "BP_ZoneWaveManager_Greel_SpawnWave",
        "caption": "BP_ZoneWaveManager_Greel SpawnWave. One loop body per enemy in the wave; WaveSize decides how many times it repeats.",
        "nodes": [
            dict(nid="ev", title="SpawnWave", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="loop", title="For Loop", kind="macro", col=1,
                 ins=[("", "exec"), ("First Index", "int"), ("Last Index", "int")],
                 outs=[("Loop Body", "exec"), ("Index", "int"), ("Completed", "exec")],
                 subtitle="Last Index = WaveSize"),
            dict(nid="spawn", title="SpawnEnemy", kind="func", col=2,
                 ins=[("", "exec")], outs=[("", "exec")]),
        ],
        "wires": [("ev", "", "loop", ""), ("loop", "Loop Body", "spawn", "")],
    }


def graph_zone_spawnenemy():
    return {
        "id": "BP_ZoneWaveManager_Greel_SpawnEnemy",
        "caption": "BP_ZoneWaveManager_Greel SpawnEnemy. A random class from EnemyClasses spawns at a random actor carrying SpawnTag; the new enemy's OnEnemyDied is bound here and AliveCount goes up.",
        "nodes": [
            dict(nid="ev", title="SpawnEnemy", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="arr", title="Get EnemyClasses", kind="get", col=0, ins=[],
                 outs=[("EnemyClasses", "wild")]),
            dict(nid="tag", title="Get SpawnTag", kind="get", col=0, ins=[], outs=[("SpawnTag", "name")]),
            dict(nid="rnd", title="Random Array Item", kind="pure", col=1,
                 ins=[("Array", "wild")], outs=[("Item", "wild"), ("Index", "int")],
                 subtitle="EnemyClasses"),
            dict(nid="all", title="Get All Actors With Tag", kind="pure", col=1,
                 ins=[("Actor Tag", "name")], outs=[("Out Actors", "wild")], subtitle="SpawnTag"),
            dict(nid="rnd2", title="Random Array Item", kind="pure", col=2,
                 ins=[("Array", "wild")], outs=[("Item", "wild"), ("Index", "int")],
                 subtitle="spawn points, picked fresh every time"),
            dict(nid="xform", title="Get Actor Transform", kind="pure", col=3,
                 ins=[("Target", "object")], outs=[("Return Value", "struct")]),
            dict(nid="spawn", title="Spawn Actor from Class", kind="func", col=4,
                 ins=[("", "exec"), ("Class", "class"), ("Spawn Transform", "struct")],
                 outs=[("", "exec"), ("Return Value", "object")]),
            dict(nid="bind", title="Bind Event to OnEnemyDied", kind="func", col=5,
                 ins=[("", "exec"), ("Event", "delegate"), ("Target", "object")],
                 outs=[("", "exec")], subtitle="this zone's OnEnemyDied"),
            dict(nid="addto", title="Set AliveCount", kind="set", col=6,
                 ins=[("", "exec"), ("AliveCount", "int")], outs=[("", "exec")],
                 subtitle="AliveCount + 1"),
        ],
        "wires": [
            ("ev", "", "spawn", ""),
            ("tag", "SpawnTag", "all", "Actor Tag"),
            ("arr", "EnemyClasses", "rnd", "Array"),
            ("all", "Out Actors", "rnd2", "Array"),
            ("rnd2", "Item", "xform", "Target"),
            ("rnd", "Item", "spawn", "Class"),
            ("xform", "Return Value", "spawn", "Spawn Transform"),
            ("spawn", "", "bind", ""), ("spawn", "Return Value", "bind", "Target"),
            ("bind", "", "addto", ""),
        ],
    }


def graph_zone_enemydied():
    return {
        "id": "BP_ZoneWaveManager_Greel_OnEnemyDied",
        "caption": "BP_ZoneWaveManager_Greel OnEnemyDied. Each death lowers AliveCount; the last one out asks for the next wave.",
        "nodes": [
            dict(nid="ev", title="OnEnemyDied", kind="event", col=0, ins=[], outs=[("", "exec")],
                 subtitle="bound to every spawned enemy"),
            dict(nid="dec", title="Set AliveCount", kind="set", col=1,
                 ins=[("", "exec"), ("AliveCount", "int")], outs=[("", "exec")],
                 subtitle="AliveCount - 1"),
            dict(nid="cmp", title="AliveCount <= 0", kind="pure", col=1,
                 ins=[("A", "int"), ("B", "int")], outs=[("Return Value", "bool")]),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")],
                 outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="go", title="StartNextWave", kind="func", col=3,
                 ins=[("", "exec")], outs=[("", "exec")]),
        ],
        "wires": [
            ("ev", "", "dec", ""), ("dec", "", "br", ""),
            ("cmp", "Return Value", "br", "Condition"), ("br", "True", "go", ""),
        ],
    }


def graph_zone_nextwave():
    return {
        "id": "BP_ZoneWaveManager_Greel_StartNextWave",
        "caption": "BP_ZoneWaveManager_Greel StartNextWave. A beat between waves, then either the zone ends through OnZoneCleared or a bigger wave spawns.",
        "nodes": [
            dict(nid="ev", title="StartNextWave", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="delay", title="Delay", kind="func", col=1,
                 ins=[("", "exec"), ("Duration", "float")], outs=[("", "exec"), ("Completed", "exec")],
                 subtitle="TimeBetweenWaves"),
            dict(nid="w", title="Set Wave", kind="set", col=2,
                 ins=[("", "exec"), ("Wave", "int")], outs=[("", "exec")], subtitle="Wave + 1"),
            dict(nid="cmp", title="Wave > MaxWaves", kind="pure", col=2,
                 ins=[("A", "int"), ("B", "int")], outs=[("Return Value", "bool")]),
            dict(nid="br", title="Branch", kind="flow", col=3,
                 ins=[("", "exec"), ("Condition", "bool")],
                 outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="disp", title="Call OnZoneCleared", kind="delegate", col=4,
                 ins=[("", "exec")], outs=[("", "exec")], subtitle="event dispatcher"),
            dict(nid="grow", title="Set WaveSize", kind="set", col=4,
                 ins=[("", "exec"), ("WaveSize", "int")], outs=[("", "exec")],
                 subtitle="WaveSize + 2. Then 4, 6, 8 enemies."),
            dict(nid="a", title="Set AliveCount", kind="set", col=5,
                 ins=[("", "exec"), ("AliveCount", "int")], outs=[("", "exec")], subtitle="0"),
            dict(nid="go", title="SpawnWave", kind="func", col=6,
                 ins=[("", "exec")], outs=[("", "exec")]),
        ],
        "wires": [
            ("ev", "", "delay", ""), ("delay", "Completed", "w", ""),
            ("w", "", "br", ""), ("cmp", "Return Value", "br", "Condition"),
            ("br", "True", "disp", ""), ("br", "False", "grow", ""),
            ("grow", "", "a", ""), ("a", "", "go", ""),
        ],
    }


def graph_herobullet():
    return {
        "id": "BP_HeroBullet_EventGraph",
        "caption": "BP_HeroBullet Event Graph. The bullet lives two seconds, and only actors tagged Enemy take its damage before it dies on the first wall.",
        "nodes": [
            dict(nid="bp", title="Event BeginPlay", kind="event", col=0, ins=[], outs=[("", "exec")]),
            dict(nid="life", title="Set Life Span", kind="set", col=1,
                 ins=[("", "exec"), ("In Lifespan", "float")], outs=[("", "exec")], subtitle="2.0"),
            dict(nid="ev", title="On Component Begin Overlap", kind="event", col=0, ins=[],
                 outs=[("", "exec"), ("Overlapped Component", "object"), ("Other Actor", "object"),
                       ("Other Comp", "object"), ("Other Body Index", "int"),
                       ("bFrom Sweep", "bool"), ("Sweep Result", "struct")],
                 subtitle="Sphere Collision"),
            dict(nid="has", title="Actor Has Tag", kind="pure", col=1,
                 ins=[("Target", "object"), ("Tag", "name")], outs=[("Return Value", "bool")],
                 subtitle="Enemy"),
            dict(nid="br", title="Branch", kind="flow", col=2,
                 ins=[("", "exec"), ("Condition", "bool")],
                 outs=[("True", "exec"), ("False", "exec")]),
            dict(nid="dmg", title="Apply Damage", kind="func", col=3,
                 ins=[("", "exec"), ("Damaged Actor", "object"), ("Base Damage", "float"),
                      ("Event Instigator", "object"), ("Damage Causer", "object")],
                 outs=[("", "exec"), ("Actual Damage", "float")], subtitle="Damage = 10"),
            dict(nid="fx", title="Spawn System at Location", kind="func", col=4,
                 ins=[("", "exec"), ("System Template", "class"), ("Location", "vector")],
                 outs=[("", "exec")], subtitle="NS_Free_Magic_Hit1"),
            dict(nid="des", title="Destroy Actor", kind="func", col=5,
                 ins=[("", "exec")], outs=[]),
        ],
        "wires": [
            ("bp", "", "life", ""),
            ("ev", "", "br", ""), ("has", "Return Value", "br", "Condition"),
            ("br", "True", "dmg", ""), ("dmg", "", "fx", ""), ("fx", "", "des", ""),
        ],
    }


GRAPHS = {g["id"]: g for g in [
    graph_roadlamp(), graph_building_eg(), graph_building_cs(), graph_flickerzone(),
    graph_zone_manager(), graph_spawn_tag(), graph_gate(), graph_caster(), graph_bolt(),
    graph_dialogue_box(), graph_trigger(), graph_arena(), graph_greel_attack(),
    graph_greel_defeated(), graph_greel_defeated_only(), graph_titlecard(),
    graph_enemybase_died(), graph_melee_contact(), graph_melee_move(),
    graph_caster_laser(), graph_laserbeam(), graph_director_startzone(),
    graph_director_cleared(), graph_boss_trigger(), graph_autoshoot_find(),
    graph_autoshoot_fire(), graph_boss_pickattack(), graph_boss_ring(),
    graph_boss_phase2(), graph_boss_cast(),
    graph_health_beginplay(), graph_health_handledamage(),
    graph_zone_startzone(), graph_zone_spawnwave(), graph_zone_spawnenemy(),
    graph_zone_enemydied(), graph_zone_nextwave(), graph_herobullet(),
    graph_lightprojectile(),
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
            "notes": cross_notes(spec, ids, groups, i),
        }
        out.append((i + 1, sub))
    return out


def cross_notes(spec, ids, groups, i):
    """Stubs for wires that leave this part, so no pin looks unhooked."""
    ptype = {}
    for n in spec["nodes"]:
        for nm, t in list(n["ins"]) + list(n["outs"]):
            ptype[(n["nid"], nm)] = t
    part_of = {}
    for pi, group in enumerate(groups):
        for c in group:
            part_of[c] = pi
    col = {n["nid"]: n["col"] for n in spec["nodes"]}
    notes = []
    for a, ap, b, bp in spec["wires"]:
        if a in ids and b not in ids:
            notes.append(dict(nid=a, pin=ap, side="out", ptype=ptype.get((a, ap), "exec"),
                              text="to part %d" % (part_of[col[b]] + 1)))
        elif b in ids and a not in ids:
            notes.append(dict(nid=b, pin=bp, side="in", ptype=ptype.get((b, bp), "exec"),
                              text="from part %d" % (part_of[col[a]] + 1)))
    return notes


def json_line(path, size):
    import json
    return json.dumps({"image": path, "size": list(size)})


if __name__ == "__main__":
    main()
