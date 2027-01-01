#!/usr/bin/env python3
"""The book's drawings as public pictures, so StoryMaker and AI Reader show them on every device.

    python3 learning/courses/<course id>/tools/pictures.py DIR              # draw the PNGs into DIR; upload nothing
    python3 learning/courses/<course id>/tools/pictures.py DIR --upload     # and publish them

Each units/<id>/figures/NN-fN.svg is drawn by headless Chrome at twice its size, because the iPhone cannot draw an SVG
from the web. --upload copies them to mChatAI's public downloads bucket, in the one folder of it the readers load
pictures from (content/markdown-images.json), then reads each one back without signing in and compares the bytes.
Uploading is publishing: run it on the owner's word. Run it again after a drawing changes, then storymaker.py."""
import hashlib
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

COURSE = pathlib.Path(__file__).resolve().parents[1]
FOLDER = f"mchatai-downloads/books/learning-{COURSE.name}"
URL = f"https://storage.googleapis.com/{FOLDER}"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def draw(svgs, pngs):
    """One Chrome launch for all of them, stacked on one page and cut apart: a launch each was slow, and failed when
    several ran at once."""
    sizes = [tuple(map(int, re.search(r'width="(\d+)" height="(\d+)"', s.read_text()).groups())) for s in svgs]
    with tempfile.TemporaryDirectory() as tmp:
        page, sheet = pathlib.Path(tmp, "all.html"), pathlib.Path(tmp, "all.png")
        page.write_text('<meta charset="utf-8"><style>body{margin:0}svg{display:block}</style>'
                        + "".join(s.read_text() for s in svgs))
        shot = subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--default-background-color=00000000", f"--user-data-dir={tmp}/profile",
                        f"--window-size={max(w for w, _ in sizes)},{sum(h for _, h in sizes)}",
                        f"--screenshot={sheet}", page.as_uri()], capture_output=True, text=True, timeout=120)
        if not sheet.exists():
            sys.exit(f"Chrome drew nothing (exit {shot.returncode}); on a busy Mac run it again\n{shot.stderr[-600:]}")
        cut, top = ["magick", str(sheet)], 0
        for (wide, high), png in zip(sizes, pngs):
            cut += ["(", "-clone", "0", "-crop", f"{2 * wide}x{2 * high}+0+{2 * top}", "+repage", "-write", f"PNG32:{png}",
                    "+delete", ")"]
            top += high
        subprocess.run(cut + ["null:"], check=True, capture_output=True)
    for (wide, high), png in zip(sizes, pngs):
        got = png.read_bytes()[16:24]
        if (int.from_bytes(got[:4], "big"), int.from_bytes(got[4:], "big")) != (2 * wide, 2 * high):
            sys.exit(f"{png.name} did not come out at twice {wide} by {high}")


def main():
    args = [a for a in sys.argv[1:] if a != "--upload"]
    if len(args) != 1:
        sys.exit(__doc__)
    out = pathlib.Path(args[0]).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    svgs = sorted(COURSE.glob("units/*/figures/*.svg"))
    if not svgs:
        print("this book has no drawings")
        return
    pngs = [out / f"{svg.stem}.png" for svg in svgs]
    draw(svgs, pngs)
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
