import base64, json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_call

TS = "EditorToolset.EditorAppToolset"

def raw(tool, args, toolset=None):
    return mcp_call._post({"method": "tools/call", "params": {
        "name": "call_tool",
        "arguments": {"toolset_name": toolset or TS, "tool_name": tool, "arguments": args}}})


SLATE = "SlateInspectorToolset.SlateInspectorToolset"


def shot_window(out):
    return decode(raw("Screenshot", {"ref": ""}, SLATE), out)

def set_cam(x, y, z, pitch, yaw):
    xf = {"location": {"x": x, "y": y, "z": z},
          "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0}}
    return raw("SetCameraTransform", {"transform": xf})

def decode(res, out):
    if "error" in res:
        raise RuntimeError(json.dumps(res)[:500])
    content = res["result"]["content"]
    for c in content:
        if c.get("type") == "image":
            with open(out, "wb") as f:
                f.write(base64.b64decode(c["data"]))
            return out + " " + c.get("mimeType", "")
        if c.get("type") == "text":
            try:
                obj = json.loads(c["text"])
                rv = obj["returnValue"]
                img = rv["image"] if "image" in rv else rv
                with open(out, "wb") as f:
                    f.write(base64.b64decode(img["data"]))
                return out + " " + img.get("mimeType", "")
            except Exception:
                continue
    raise RuntimeError("no image: " + json.dumps(content)[:400])

def capture(out, labels=0, cam=(0, 0, 11000, -90, 0)):
    ann = {"gridSpacing": 1000, "gridExtent": 9000, "gridHeight": 0,
           "maxLabelDistance": labels, "classFilter": None, "maxLabels": 14}
    xf = {"location": {"x": cam[0], "y": cam[1], "z": cam[2]},
          "rotation": {"pitch": cam[3], "yaw": cam[4], "roll": 0}}
    return decode(raw("CaptureViewport", {"captureTransform": xf, "annotations": ann}), out)

if __name__ == "__main__":
    mcp_call.init()
    mode = sys.argv[1]
    out = sys.argv[2]
    if mode == "top":
        cam = (0, 0, 11000, -90, 0)
        set_cam(*cam)
        print(capture(out, 0, cam))
    elif mode == "game":
        cam = (-8000, -3500, 5000, -45, 55)
        set_cam(*cam)
        print(capture(out, 1, cam))
    elif mode == "window":
        print(shot_window(out))
    elif mode == "asset":
        print(decode(raw("CaptureAssetImage", {"assetPath": sys.argv[3]}), out))
    elif mode == "editor":
        print(decode(raw("CaptureEditorImage", {}), out))
    elif mode == "map":
        cam = (0, 0, 12500, -90, -90)
        set_cam(*cam)
        print(capture(out, 0, cam))
    elif mode == "hero":
        tx, ty, yaw = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
        arm = 2828.0
        rad = yaw * math.pi / 180.0
        cam = (tx - arm * math.cos(rad), ty - arm * math.sin(rad), arm, -45, yaw)
        set_cam(*cam)
        print(capture(out, 1, cam))
    elif mode == "raw":
        cam = (float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]),
               float(sys.argv[6]), float(sys.argv[7]))
        set_cam(*cam)
        print(capture(out, int(sys.argv[8]) if len(sys.argv) > 8 else 0, cam))
    elif mode == "cam":
        print(set_cam(float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]),
                      float(sys.argv[6]), float(sys.argv[7])))
