"""Build self-contained profile artwork using only the Python standard library."""

import base64
from pathlib import Path
import xml.etree.ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets"
NS = "{http://www.w3.org/2000/svg}"


def write(name, content):
    (ASSETS / name).write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")


def build_logo():
    source = ET.parse(ASSETS / "source/logo-outline.svg")
    polygons = list(source.iter(NS + "polygon"))
    paths = list(source.iter(NS + "path"))
    # The original wordmark uses a bucket in place of the letter u.
    letters = [
        [polygons[0]], [polygons[1]], [polygons[2], polygons[3]],
        [polygons[4]], [polygons[5], polygons[8], polygons[9]], paths,
        [polygons[6]], [polygons[7]], [polygons[10], polygons[11]],
        [polygons[12]],
    ]
    outlines = []
    for index, letter in enumerate(letters):
        shapes = []
        for shape in letter:
            tag = shape.tag.removeprefix(NS)
            attribute = "points" if tag == "polygon" else "d"
            shapes.append(
                f'<{tag} {attribute}="{shape.attrib[attribute]}" pathLength="1"/>'
            )
        outlines.append(
            f'      <g class="letter letter-{index}">{"".join(shapes)}</g>'
        )
    delays = "\n".join(
        f"      .letter-{i} {{ --delay: {i * 0.20:.2f}s; }}" for i in range(10)
    )
    outline_markup = "\n".join(outlines)
    png = base64.b64encode((ASSETS / "source/logo.png").read_bytes()).decode("ascii")
    write("cyanbukkit.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="960" height="310" viewBox="0 0 960 310" role="img" aria-labelledby="title desc">
  <title id="title">CyanBukkit</title>
  <desc id="desc">The original cyan wordmark, drawn letter by letter before resolving into the supplied logo. Plays once and respects reduced motion.</desc>
  <defs>
    <linearGradient id="paper" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="#ffffff"/>
      <stop offset="1" stop-color="#ecfeff"/>
    </linearGradient>
    <style>
      .outline {{ opacity: 0; }}
      .original {{ opacity: 1; }}
      @media (prefers-reduced-motion: no-preference) {{
        .outline {{ opacity: 1; animation: settle .6s ease 3.15s forwards; }}
        .letter > * {{ stroke-dasharray: 1; animation: draw 1.1s ease var(--delay) both; }}
        .original {{ animation: reveal .9s ease 2.85s both; }}
{delays}
      }}
      @keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes reveal {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
      @keyframes settle {{ to {{ opacity: 0; }} }}
    </style>
  </defs>
  <rect x=".5" y=".5" width="959" height="309" rx="20" fill="url(#paper)" stroke="#c7eef2"/>
  <g fill="#0e7490" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="11" font-weight="600" letter-spacing="2">
    <text x="36" y="34">MINECRAFT &amp; BEYOND</text>
    <text x="924" y="34" text-anchor="end">OPEN SOURCE COMMUNITY</text>
  </g>
  <path d="M36 51H924" stroke="#d8f3f5"/>
  <svg x="104" y="76" width="752" height="210" viewBox="0 0 593.4 163.17" preserveAspectRatio="none" class="outline" fill="none" stroke="#0891b2" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">
{outline_markup}
  </svg>
  <image class="original" x="104" y="76" width="752" height="210" xlink:href="data:image/png;base64,{png}"/>
</svg>''')


def build_badge(name, label, width):
    write(name, f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="{label}">
  <rect x=".5" y=".5" width="{width - 1}" height="27" rx="6" fill="#ffffff" stroke="#a5e4eb"/>
  <text x="{width / 2:g}" y="18" text-anchor="middle" fill="#0e7490" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="12" font-weight="600">{label}</text>
</svg>''')


if __name__ == "__main__":
    build_logo()
    build_badge("tag-minecraft.svg", "Minecraft", 98)
    build_badge("tag-java-kotlin.svg", "Java &amp; Kotlin", 114)
    build_badge("tag-open-source.svg", "Open source", 110)
    print("Built 4 self-contained SVG assets")

