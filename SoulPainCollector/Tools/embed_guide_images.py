# Keeps the base64 images inside the guide in step with Docs/img.
# Usage: python Tools/embed_guide_images.py map|apply <guide.md> <img dir>
import base64
import glob
import hashlib
import json
import os
import re
import sys

PAT = re.compile(r"!\[([^\]]*)\]\(data:image/png;base64,([A-Za-z0-9+/=]+)\)")
MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guide_image_map.json")


def load_files(img_dir):
    out = {}
    for p in glob.glob(os.path.join(img_dir, "*.png")):
        out[hashlib.sha256(open(p, "rb").read()).hexdigest()] = os.path.basename(p)
    return out


def main():
    mode, doc, img_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(doc, encoding="utf-8").read()
    matches = list(PAT.finditer(text))
    if mode == "map":
        files = load_files(img_dir)
        mapping, missing = {}, []
        for i, m in enumerate(matches):
            digest = hashlib.sha256(base64.b64decode(m.group(2))).hexdigest()
            if digest in files:
                mapping[str(i)] = files[digest]
            else:
                missing.append(i)
        json.dump(mapping, open(MAP, "w"), indent=1)
        print("images in guide: %d, matched: %d, unmatched: %s"
              % (len(matches), len(mapping), missing))
        return
    mapping = json.load(open(MAP))
    out, cur = [], 0
    for i, m in enumerate(matches):
        out.append(text[cur:m.start(2)])
        name = mapping.get(str(i))
        if name:
            data = base64.b64encode(open(os.path.join(img_dir, name), "rb").read()).decode()
        else:
            data = m.group(2)
        out.append(data)
        cur = m.end(2)
    out.append(text[cur:])
    open(doc, "w", encoding="utf-8", newline="").write("".join(out))
    print("re-embedded %d of %d images" % (len(mapping), len(matches)))


if __name__ == "__main__":
    main()
