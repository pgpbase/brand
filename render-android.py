#!/usr/bin/env python3
# Render the pgpbase icon into the client fork's Android and in-app image slots,
# keeping every existing file name and pixel size. Needs rsvg-convert.
import re, subprocess, sys, tempfile, os
root = sys.argv[1]                      # client checkout root
brand = os.path.dirname(os.path.abspath(__file__))
icon = open(os.path.join(brand, "pgpbase-icon.svg")).read()
inner = re.search(r"<svg[^>]*>(.*)</svg>", icon, re.S).group(1)
glyph = re.sub(r"<rect[^>]*/>", "", inner).replace('fill="#2dd4bf"', 'fill="#ffffff"').replace('stroke="#e8fffb"', 'stroke="#ffffff"')

def size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")

def render(svg, path, w, h):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg)
    subprocess.check_call(["rsvg-convert", "-w", str(w), "-h", str(h), f.name, "-o", path])
    os.unlink(f.name)

def placed(content, w, h, box, bg=None):
    # content drawn in a 512 box, scaled to `box` px and centred on w x h
    s = box / 512
    x, y = (w - box) / 2, (h - box) / 2
    back = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'{back}<g transform="translate({x},{y}) scale({s})">{content}</g></svg>')

res = os.path.join(root, "shared/android/app/src/main/res")
done = []
for d in os.listdir(res):
    for name in ("ic_launcher.png", "splash.png", "ic_notification.png"):
        p = os.path.join(res, d, name)
        if not os.path.exists(p):
            continue
        w, h = size(p)
        if name == "ic_launcher.png":
            render(placed(inner, w, h, min(w, h)), p, w, h)
        elif name == "splash.png":
            render(placed(inner, w, h, int(min(w, h) * 0.32), bg="#ffffff"), p, w, h)
        else:
            render(placed(glyph, w, h, min(w, h)), p, w, h)
        done.append(p)
icons = os.path.join(root, "shared/images/icons")
for name in sorted(os.listdir(icons)):
    if name.startswith("icon-keybase-logo") and name.endswith(".png"):
        p = os.path.join(icons, name)
        w, h = size(p)
        render(placed(inner, w, h, min(w, h)), p, w, h)
        done.append(p)
print(f"rendered {len(done)} files")
