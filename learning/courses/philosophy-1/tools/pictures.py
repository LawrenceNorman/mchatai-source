#!/usr/bin/env python3
"""The book's drawings as public pictures, so StoryMaker and AI Reader show them on every device.

    python3 learning/courses/philosophy-1/tools/pictures.py DIR              # draw the PNGs into DIR; upload nothing
    python3 learning/courses/philosophy-1/tools/pictures.py DIR --upload     # and publish them

Each units/<id>/figures/NN-main.svg is drawn by headless Chrome at twice its size, because the iPhone cannot draw an SVG
from the web. --upload copies them to mChatAI's public downloads bucket, in the one folder of it the readers load
pictures from (content/markdown-images.json), then reads each one back without signing in and compares the bytes.
Uploading is publishing: run it on the owner's word. Run it again after a drawing changes, then storymaker.py."""
import hashlib
import pathlib
import re
import subprocess
import sys
import urllib.request

COURSE = pathlib.Path(__file__).resolve().parents[1]
FOLDER = "mchatai-downloads/books/learning-philosophy-1"
URL = f"https://storage.googleapis.com/{FOLDER}"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def draw(svg, png):
    wide, high = re.search(r'width="(\d+)" height="(\d+)"', svg.read_text()).groups()
    page = png.with_suffix(".html")
    page.write_text(f'<body style="margin:0;background:transparent">{svg.read_text()}</body>')
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--default-background-color=00000000", f"--window-size={wide},{high}", f"--screenshot={png}",
                    page.as_uri()], check=True, capture_output=True)
    page.unlink()
    got = png.read_bytes()[16:24]
    if (int.from_bytes(got[:4], "big"), int.from_bytes(got[4:], "big")) != (2 * int(wide), 2 * int(high)):
        sys.exit(f"{png.name} did not come out at twice {wide} by {high}")


def main():
    args = [a for a in sys.argv[1:] if a != "--upload"]
    if len(args) != 1:
        sys.exit(__doc__)
    out = pathlib.Path(args[0]).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    pngs = []
    for svg in sorted(COURSE.glob("units/*/figures/*.svg")):
        pngs.append(out / f"{svg.stem}.png")
        draw(svg, pngs[-1])
    print(f"{len(pngs)} pictures drawn in {out}, {sum(p.stat().st_size for p in pngs) // 1024} KB")
    if "--upload" not in sys.argv:
        return
    subprocess.run(["gcloud", "storage", "cp", *map(str, pngs), f"gs://{FOLDER}/", "--content-type=image/png",
                    "--cache-control=public, max-age=3600"], check=True, capture_output=True)
    for p in pngs:
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        with urllib.request.urlopen(f"{URL}/{p.name}?check={digest[:12]}") as r:
            if hashlib.sha256(r.read()).hexdigest() != digest or r.headers["Content-Type"] != "image/png":
                sys.exit(f"{URL}/{p.name} is not the picture that was sent")
    print(f"{len(pngs)} pictures public at {URL}/ and read back the same")


if __name__ == "__main__":
    main()
