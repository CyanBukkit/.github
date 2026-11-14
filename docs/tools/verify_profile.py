"""Verify profile assets without third-party dependencies.

Run from any directory with Python 3.10 or newer.
Browser playback and layout checks are recorded in docs/PROFILE.md.
"""

import base64
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/assets"
SVG = "{http://www.w3.org/2000/svg}"
RAW = "https://raw.githubusercontent.com/CyanBukkit/.github/main/"


class ProfileParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        assert tag not in {"script", "style", "iframe"}, tag
        if tag == "img":
            self.images.append(attrs)
        if tag == "a":
            self.links.append(attrs["href"])


def main():
    files = [ROOT / "profile/README.md"] + [
        p for p in (ROOT / "docs").rglob("*")
        if p.is_file() and p.suffix in {".md", ".svg", ".py"}
    ]
    for file in files:
        data = file.read_bytes()
        data.decode("utf-8")
        assert not data.startswith(b"\xef\xbb\xbf"), file
        assert b"\r" not in data, file
    print(f"PASS UTF-8 without BOM and LF: {len(files)} text files")

    readme = (ROOT / "profile/README.md").read_text(encoding="utf-8")
    profile = ProfileParser()
    profile.feed(readme)
    assert len(profile.images) == 4
    for image in profile.images:
        assert image.get("alt")
        assert image["src"].startswith(RAW)
        assert (ROOT / image["src"].removeprefix(RAW)).is_file()
    assert "https://github.com/CyanBukkit/qianniu-cli-macos" in profile.links
    assert "https://github.com/CyanBukkit/AVMWandMod" in profile.links
    assert not any(ord(c) >= 0x1F000 for c in readme)
    assert "来自中国的开源社区" in readme and "An open-source community" in readme
    print("PASS four local image references, alt text, project links and bilingual copy")

    for file in ASSETS.rglob("*.svg"):
        root = ET.parse(file).getroot()
        assert root.tag == SVG + "svg", file
        for element in root.iter():
            assert element.tag not in {SVG + "script", SVG + "foreignObject"}
            for key, value in element.attrib.items():
                assert not key.startswith("on"), file
                if key.endswith("href"):
                    assert value.startswith(("data:", "#")), file
    hero = ET.parse(ASSETS / "cyanbukkit.svg").getroot()
    image = hero.find(SVG + "image")
    encoded = image.attrib["{http://www.w3.org/1999/xlink}href"].split(",", 1)[1]
    assert base64.b64decode(encoded) == (ASSETS / "source/logo.png").read_bytes()
    css = hero.find(".//" + SVG + "style").text
    assert "prefers-reduced-motion: no-preference" in css
    assert "infinite" not in css
    assert ".original { opacity: 1; }" in css
    assert ".outline { opacity: 0; }" in css
    print("PASS SVG XML, self-contained assets, exact original PNG and motion fallback")

    outputs = sorted(ASSETS.glob("*.svg"))
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs}
    subprocess.run([sys.executable, str(ROOT / "docs/tools/build_assets.py")], check=True)
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs}
    assert before == after, "Asset build is not reproducible"
    print("PASS deterministic asset build")


if __name__ == "__main__":
    main()
