# Saves a PNG of a Blueprint graph, using the editor's Slate screenshot tool.
# Usage: python Tools/bp_graph_shot.py <asset path> <graph tab name> <meta.json> <out.png>
# Steps: open the asset, click the graph tab, press Home so the graph fits,
# screenshot the editor window, crop to the graph area.
import base64
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_call as m
import cap

SLATE = "SlateInspectorToolset.SlateInspectorToolset"


def snapshot():
    s = m.call(SLATE, "Snapshot", {"ref": "", "maxDepth": 40})
    try:
        return json.loads(s)["returnValue"]
    except Exception:
        return str(s)


def rect(line):
    mm = re.search(r"\[pos=(\d+),(\d+) size=(\d+),(\d+)\]", line)
    if not mm:
        return None
    return tuple(int(v) for v in mm.groups())


def ref_of(line):
    mm = re.search(r"\[ref=([^\]]+)\]", line)
    return mm.group(1) if mm else ""


def find(lines, start):
    for i, ln in enumerate(lines):
        if ln.strip().startswith(start):
            return i, rect(ln)
    return None, None


def window_box(txt):
    mm = re.search(r'window "[^"]*" \[pos=(\d+),(\d+) size=(\d+),(\d+)\]', txt)
    return tuple(int(v) for v in mm.groups()) if mm else (0, 0, 960, 1080)


def shot_window(out):
    """Screenshot the editor window. Tolerates a clipped JSON wrapper around the PNG."""
    res = cap.raw("Screenshot", {"ref": ""}, SLATE)
    if "error" in res:
        raise RuntimeError(json.dumps(res)[:300])
    for c in res["result"]["content"]:
        if c.get("type") == "image":
            data = c["data"]
        elif c.get("type") == "text":
            mm = re.search(r'"data"\s*:\s*"([A-Za-z0-9+/=]+)', c.get("text", ""))
            if not mm:
                continue
            data = mm.group(1)
        else:
            continue
        with open(out, "wb") as f:
            f.write(base64.b64decode(data + "=" * (-len(data) % 4)))
        return out
    raise RuntimeError("no image in Screenshot result")


def capture(asset, graph, out_png, open_asset=True):
    """Open the asset, show one graph tab, fit it, and save the cropped PNG."""
    if open_asset:
        try:
            cap.raw("OpenEditorForAsset", {"assetPath": asset})
        except Exception:
            pass
        time.sleep(2.5)

    txt = snapshot()
    lines = txt.splitlines()
    i_tab, r_tab = find(lines, 'tab "' + graph + '"')
    if i_tab is None:
        raise RuntimeError("graph tab not found: " + graph)

    m.call(SLATE, "Click", {"ref": ref_of(lines[i_tab])})
    time.sleep(1.0)
    try:
        m.call(SLATE, "PressKey", {"key": "Home"})
        time.sleep(0.8)
    except Exception:
        pass

    txt = snapshot()
    lines = txt.splitlines()
    i_tab, r_tab = find(lines, 'tab "' + graph + '"')
    if i_tab is None:
        raise RuntimeError("graph tab lost: " + graph)

    depth = len(lines[i_tab]) - len(lines[i_tab].lstrip())
    host = None
    for j in range(i_tab - 1, -1, -1):
        ln = lines[j]
        if len(ln) - len(ln.lstrip()) < depth:
            if "splitter" in ln:
                host = rect(ln)
            break
    if host is None:
        host = window_box(txt)

    top = r_tab[1] + r_tab[3] + 26
    bottom = host[1] + host[3]
    i_res, r_res = find(lines, 'tab "Compiler Results"')
    if i_res is not None and r_res[1] > top:
        bottom = r_res[1]
    left, right = host[0] + 4, host[0] + host[2] - 4

    tmp = out_png + ".win.png"
    shot_window(tmp)

    from PIL import Image
    im = Image.open(tmp)
    box = (max(0, left), max(0, top), min(im.width, right), min(im.height, bottom))
    crop = im.crop(box).convert("RGB")
    crop.save(out_png)
    os.remove(tmp)
    return {"asset": asset, "graph": graph, "crop": box, "image": os.path.basename(out_png),
            "size": list(crop.size)}


def main():
    asset, graph, out_md, out_png = sys.argv[1:5]
    m.init()
    meta = capture(asset, graph, out_png)
    meta["window"] = window_box(snapshot())
    open(out_md, "w", encoding="utf-8").write(json.dumps(meta, indent=1))
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
