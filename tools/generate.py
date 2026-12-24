#!/usr/bin/env python3
"""
Deterministic stdlib-only generator for The Grey Havens (grey-havens-agy-theme) Antigravity theme plugin.

Outputs:
  - themes/grey-havens-light.json
  - themes/grey-havens-dark.json
  - assets/grey-havens-light-home.svg
  - assets/grey-havens-light-chat.svg
  - assets/grey-havens-dark-home.svg
  - assets/grey-havens-dark-chat.svg
"""
import base64
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_IMG = ROOT / "tools" / "source" / "grey-havens-base.jpg"
THEMES_DIR = ROOT / "themes"
ASSETS_DIR = ROOT / "assets"
SVG_BUDGET_BYTES = 400 * 1024

THEME_LIGHT = {
    "id": "grey-havens-light",
    "label": "The Grey Havens",
    "mode": "light",
    "seeds": {
        "background": "#eeeae4",
        "foreground": "#1e232b",
        "primary": "#23527c",
        "primaryForeground": "#f7f9fc",
        "codeForeground": "#704914",
        "sidebar": "#e5e0d8",
        "card": "#e9e4dc",
        "homeGlow": "#d4986026",
        "border": "#363c4824",
        "cardBorder": "#363c482e",
        "link": "#175c73",
        "success": "#246144",
        "warning": "#8a5208",
        "error": "#a8302a",
        "sidebarStrong": "#dbd5cb",
        "cardStrong": "#e0dad0",
        "borderStrong": "#2a303b4a",
        "cardBorderStrong": "#2a303b59",
    },
    "syntax": {
        "comment": "#5d6570",
        "punctuation": "#545b66",
        "property": "#175c73",
        "deleted": "#a8302a",
        "inserted": "#246144",
        "tag": "#23527c",
        "constant": "#854c0c",
        "number": "#8a5208",
        "string": "#266346",
        "attrName": "#704914",
        "builtin": "#1a6170",
        "operator": "#6e4e2a",
        "variable": "#1e232b",
        "attrValue": "#266346",
        "keyword": "#683e82",
        "function": "#23527c",
        "className": "#704914",
        "regex": "#9c3458",
    },
    "wallpapers": {
        "home": {
            "src": "assets/grey-havens-light-home.svg",
            "rendering": "auto",
            "opacity": 1,
        },
        "chat": {
            "src": "assets/grey-havens-light-chat.svg",
            "rendering": "auto",
            "opacity": 0.34,
        },
    },
}

THEME_DARK = {
    "id": "grey-havens-dark",
    "label": "The Grey Havens",
    "mode": "dark",
    "seeds": {
        "background": "#0c111b",
        "foreground": "#e5ecf5",
        "primary": "#ebb966",
        "primaryForeground": "#140f06",
        "codeForeground": "#f2d694",
        "sidebar": "#101724",
        "card": "#151e2e",
        "homeGlow": "#94c4eb26",
        "border": "#a4bce01f",
        "cardBorder": "#a4bce029",
        "link": "#84c2eb",
        "success": "#74cc9e",
        "warning": "#f2c25c",
        "error": "#f07572",
        "sidebarStrong": "#090d16",
        "cardStrong": "#1b263b",
        "borderStrong": "#b4ccf045",
        "cardBorderStrong": "#c2d8fa54",
    },
    "syntax": {
        "comment": "#7f90ab",
        "punctuation": "#9baac2",
        "property": "#84c2eb",
        "deleted": "#f07572",
        "inserted": "#74cc9e",
        "tag": "#ebb966",
        "constant": "#f2c25c",
        "number": "#f2ad68",
        "string": "#8fd4ae",
        "attrName": "#ebd28a",
        "builtin": "#78cbd6",
        "operator": "#d4aa74",
        "variable": "#e5ecf5",
        "attrValue": "#8fd4ae",
        "keyword": "#c4a4f0",
        "function": "#f0b86c",
        "className": "#f2d694",
        "regex": "#e38ca8",
    },
    "wallpapers": {
        "home": {
            "src": "assets/grey-havens-dark-home.svg",
            "rendering": "auto",
            "opacity": 1,
        },
        "chat": {
            "src": "assets/grey-havens-dark-chat.svg",
            "rendering": "auto",
            "opacity": 0.74,
        },
    },
}


def rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = rel_luminance(fg), rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_wcag(theme: dict) -> bool:
    seeds = theme["seeds"]
    syntax = theme["syntax"]
    checks = [
        ("foreground / background", seeds["foreground"], seeds["background"], 4.5),
        ("foreground / card", seeds["foreground"], seeds["card"], 4.5),
        ("primaryForeground / primary", seeds["primaryForeground"], seeds["primary"], 4.5),
        ("codeForeground / background", seeds["codeForeground"], seeds["background"], 3.0),
        ("codeForeground / card", seeds["codeForeground"], seeds["card"], 3.0),
        ("link / background", seeds["link"], seeds["background"], 3.0),
        ("link / card", seeds["link"], seeds["card"], 3.0),
        ("success / background", seeds["success"], seeds["background"], 3.0),
        ("success / card", seeds["success"], seeds["card"], 3.0),
        ("warning / background", seeds["warning"], seeds["background"], 3.0),
        ("warning / card", seeds["warning"], seeds["card"], 3.0),
        ("error / background", seeds["error"], seeds["background"], 3.0),
        ("error / card", seeds["error"], seeds["card"], 3.0),
        ("syntax.comment / background", syntax["comment"], seeds["background"], 3.0),
        ("syntax.comment / card", syntax["comment"], seeds["card"], 3.0),
    ]
    print(f"WCAG 2.1 Contrast Check ({theme['id']}):")
    ok = True
    for name, fg, bg, req in checks:
        ratio = contrast_ratio(fg, bg)
        status = "PASS" if ratio >= req else "LOW"
        if status == "LOW":
            ok = False
        print(f"  {status:4s}  {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
    return ok


def build_harbour_beacons() -> str:
    """Glowing lighthouse beacons and quay lanterns in Dark mode."""
    beacons = [
        (418, 314, 5.5, 32, 5.2, -0.4, "beacon-a"),
        (938, 314, 5.5, 32, 6.4, -2.9, "beacon-b"),
        (160, 294, 4.2, 24, 7.1, -4.5, "beacon-a"),
        (1120, 272, 4.5, 26, 5.8, -1.7, "beacon-b"),
        (496, 480, 2.8, 15, 4.6, -2.1, "beacon-a"),
        (854, 480, 2.8, 15, 6.1, -3.8, "beacon-b"),
        (234, 494, 3.2, 18, 5.3, -0.9, "beacon-a"),
        (1192, 514, 3.2, 18, 6.9, -4.2, "beacon-b"),
    ]
    out = []
    for cx, cy, rc, rh, dur, delay, cls in beacons:
        out.append(
            f'<g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<circle cx="{cx}" cy="{cy}" r="{rh}" fill="url(#beaconHalo)" filter="url(#blurGlow)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{rc:.1f}" fill="#fff6d6" filter="url(#blurTight)"/>'
            f"</g>"
        )
    return "\n      ".join(out)


def build_sea_glints(is_dark: bool) -> str:
    col = "#c8e4ff" if is_dark else "#ffe8b0"
    glints = [
        (782, 438, 26, 3.8, -0.4), (776, 474, 34, 4.5, -1.9),
        (788, 514, 42, 5.1, -3.2), (772, 558, 48, 4.2, -1.1),
        (790, 606, 56, 5.7, -2.7), (766, 658, 64, 4.9, -0.8),
        (648, 520, 28, 5.4, -2.3), (664, 588, 36, 4.7, -3.5),
    ]
    return "\n      ".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="1.8" fill="{col}" class="sea-glint" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, rx, dur, delay in glints
    )


def build_gulls() -> str:
    gulls = [
        (280, 188, 0.95, 42.0, -6.0, "gull-a"),
        (316, 202, 0.78, 46.0, -14.0, "gull-b"),
        (820, 152, 0.72, 52.0, -24.0, "gull-a"),
    ]
    return "\n      ".join(
        f'<g transform="translate({x},{y}) scale({sc:.2f})">'
        f'<g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
        f'<path d="M -7 1 Q -3.5 -2.8 0 0 Q 3.5 -2.8 7 1" fill="none" stroke="#f7f2eb" stroke-width="1.35" stroke-linecap="round" class="gull-flap"/>'
        f"</g></g>"
        for x, y, sc, dur, delay, cls in gulls
    )


def build_stars() -> str:
    stars = [
        (140, 48, 1.1, 4.7, -0.8), (285, 76, 1.0, 6.2, -2.5), (420, 38, 1.2, 5.1, -1.4),
        (560, 64, 1.0, 6.8, -3.9), (710, 32, 1.3, 4.5, -2.1), (860, 58, 1.1, 5.9, -0.6),
        (1010, 42, 1.2, 7.1, -4.3), (1165, 74, 1.0, 5.4, -1.9), (640, 118, 0.9, 6.4, -3.2),
    ]
    return "\n      ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eef5ff" class="star-twinkle" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, r, dur, delay in stars
    )


def render_svg(b64_img: str, variant: str, surface: str) -> str:
    is_dark = variant == "dark"
    y_shift = -46 if surface == "home" else 0

    beacons_xml = build_harbour_beacons() if is_dark else ""
    glints_xml = build_sea_glints(is_dark)
    gulls_xml = "" if is_dark else build_gulls()
    stars_xml = build_stars() if is_dark else ""

    base_bg = "#0c111b" if is_dark else "#eeeae4"
    img_filter = ' filter="url(#nightGrade)"' if is_dark else ' filter="url(#dayRichness)"'
    sail_fill = "#d8e6f5" if is_dark else "#fffaf0"
    hull_fill = "#b8cce0" if is_dark else "#efe4d2"

    extra_fade = (
        '<rect x="0" y="545" width="1344" height="211" fill="url(#homeBottomFade)"/>'
        if surface == "home"
        else '<rect x="0" y="0" width="1344" height="756" fill="url(#chatVignette)"/>'
    )

    mode_fx = (
        f"""
    <!-- 2. Starlit Sky & Harbour Lighthouses -->
    <g id="night-sky" style="mix-blend-mode:screen">
      {stars_xml}
    </g>
    <g id="harbour-beacons" style="mix-blend-mode:screen">
      {beacons_xml}
    </g>"""
        if is_dark
        else f"""
    <!-- 2. Slow Coastal Gulls -->
    <g id="coastal-gulls" opacity="0.82">
      {gulls_xml}
    </g>"""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1344 756" preserveAspectRatio="xMidYMid slice">
  <defs>
    <filter id="blurSoft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="16"/>
    </filter>
    <filter id="blurGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="6"/>
    </filter>
    <filter id="blurTight" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>
    <filter id="dayRichness" color-interpolation-filters="sRGB">
      <feColorMatrix type="saturate" values="1.10" result="sat"/>
      <feComponentTransfer in="sat">
        <feFuncR type="linear" slope="0.93" intercept="-0.01"/>
        <feFuncG type="linear" slope="0.92" intercept="-0.01"/>
        <feFuncB type="linear" slope="0.93" intercept="-0.01"/>
      </feComponentTransfer>
    </filter>
    <filter id="nightGrade" color-interpolation-filters="sRGB">
      <feColorMatrix type="matrix"
        values="0.24 0.14 0.08 0 -0.02
                0.14 0.28 0.18 0 -0.01
                0.18 0.34 0.56 0  0.03
                0    0    0    1  0"/>
    </filter>

    <radialGradient id="beaconHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff0ba" stop-opacity="0.92"/>
      <stop offset="42%" stop-color="#e8b254" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#9e6818" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="0"/>
      <stop offset="48%" stop-color="{base_bg}" stop-opacity="0.72"/>
      <stop offset="84%" stop-color="{base_bg}" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="1"/>
    </linearGradient>
    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="{0.14 if is_dark else 0.04}"/>
      <stop offset="72%" stop-color="{base_bg}" stop-opacity="{0.24 if is_dark else 0.10}"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="{0.54 if is_dark else 0.22}"/>
    </radialGradient>
  </defs>

  <style>
    /* Departing White Elven Swan-Ship Sailing West into the Sea-Mist (96s voyage) */
    @keyframes elvenVoyage {{
      0% {{ transform: translate(632px, 646px) scale(1.0); opacity: 0; }}
      8% {{ transform: translate(636px, 622px) scale(0.92); opacity: 0.94; }}
      35% {{ transform: translate(646px, 540px) scale(0.66); opacity: 0.92; }}
      66% {{ transform: translate(658px, 464px) scale(0.40); opacity: 0.78; }}
      88% {{ transform: translate(668px, 412px) scale(0.22); opacity: 0.28; }}
      96%, 100% {{ transform: translate(672px, 398px) scale(0.16); opacity: 0; }}
    }}
    @keyframes shipRock {{
      0%, 100% {{ transform: rotate(-1.2deg) translateY(0px); }}
      50% {{ transform: rotate(1.2deg) translateY(-1.5px); }}
    }}
    @keyframes seaGlint {{
      0%, 100% {{ opacity: 0.18; transform: scaleX(0.85); }}
      50% {{ opacity: 0.72; transform: scaleX(1.18); }}
    }}
    @keyframes beaconPulse {{
      0%, 100% {{ opacity: 0.72; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes gullGlideA {{
      0% {{ transform: translate(-80px, 10px); opacity: 0; }}
      14% {{ opacity: 0.88; }}
      55% {{ transform: translate(110px, -16px); opacity: 0.88; }}
      86% {{ opacity: 0.8; }}
      100% {{ transform: translate(280px, 6px); opacity: 0; }}
    }}
    @keyframes gullGlideB {{
      0% {{ transform: translate(240px, -8px); opacity: 0; }}
      15% {{ opacity: 0.84; }}
      52% {{ transform: translate(60px, 12px); opacity: 0.84; }}
      85% {{ opacity: 0.76; }}
      100% {{ transform: translate(-90px, -4px); opacity: 0; }}
    }}
    @keyframes gullFlap {{
      0%, 100% {{ transform: scaleY(1); }}
      50% {{ transform: scaleY(0.32); }}
    }}
    @keyframes starTwinkle {{
      0%, 100% {{ opacity: 0.28; transform: scale(0.82); }}
      50% {{ opacity: 1; transform: scale(1.2); }}
    }}
    .elven-voyage {{ animation: elvenVoyage 96s linear infinite -28s; }}
    .ship-rock {{ transform-box: fill-box; transform-origin: center bottom; animation: shipRock 4.8s ease-in-out infinite; }}
    .sea-glint {{ transform-box: fill-box; transform-origin: center; animation: seaGlint 4.6s ease-in-out infinite; }}
    .beacon-a {{ animation: beaconPulse 5.2s ease-in-out infinite; }}
    .beacon-b {{ animation: beaconPulse 6.4s ease-in-out infinite; }}
    .gull-a {{ animation: gullGlideA 44s ease-in-out infinite; }}
    .gull-b {{ animation: gullGlideB 48s ease-in-out infinite; }}
    .gull-flap {{ transform-box: fill-box; transform-origin: center; animation: gullFlap 1.25s ease-in-out infinite; }}
    .star-twinkle {{ transform-box: fill-box; transform-origin: center; animation: starTwinkle 5.5s ease-in-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .elven-voyage {{ transform: translate(646px, 540px) scale(0.66); opacity: 0.90; }}
      .beacon-a, .beacon-b {{ opacity: 0.88; }}
      .star-twinkle {{ opacity: 0.8; }}
    }}
  </style>

  <rect width="1344" height="756" fill="{base_bg}"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Grey Havens Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"{img_filter}/>
    {mode_fx}

    <!-- 3. Shimmering Sea Reflections -->
    <g id="sea-glints" style="mix-blend-mode:screen" filter="url(#blurTight)">
      {glints_xml}
    </g>

    <!-- 4. Departing White Elven Swan-Ship + Soft Water Reflection -->
    <g class="elven-voyage">
      <g class="ship-rock">
        <!-- Soft water reflection -->
        <ellipse cx="0" cy="7" rx="18" ry="3.2" fill="{sail_fill}" opacity="0.28" filter="url(#blurTight)"/>
        <!-- Graceful swan-prow hull -->
        <path d="M -22 0 Q -14 6 0 6 Q 14 6 22 0 Q 25 -6 27 -10 Q 22 -3 16 -1 L -16 -1 Q -20 -3 -22 0 Z" fill="{hull_fill}"/>
        <!-- Billowing white Elven sail -->
        <path d="M -2 -3 L -2 -34 Q 14 -24 12 -5 Q 4 -3 -2 -3 Z" fill="{sail_fill}" opacity="0.96"/>
        <path d="M -4 -3 L -4 -28 Q -13 -19 -11 -5 Q -7 -3 -4 -3 Z" fill="{sail_fill}" opacity="0.82"/>
        <!-- Tiny warm prow lantern -->
        <circle cx="0" cy="-2" r="2.2" fill="#ffe294" opacity="0.9" filter="url(#blurTight)"/>
      </g>
    </g>
  </g>

  {extra_fade}
</svg>
"""


def main() -> int:
    if not SRC_IMG.is_file():
        print(f"ERROR: Missing source matte painting: {SRC_IMG}", file=sys.stderr)
        return 1

    for theme in (THEME_LIGHT, THEME_DARK):
        if not check_wcag(theme):
            print(f"ERROR: WCAG contrast check failed for {theme['id']}!", file=sys.stderr)
            return 1

    THEMES_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    for theme in (THEME_LIGHT, THEME_DARK):
        theme_path = THEMES_DIR / f"{theme['id']}.json"
        theme_json = json.dumps(theme, indent=2) + "\n"
        theme_path.write_text(theme_json, encoding="utf-8")
        assert len(theme_json.encode("utf-8")) <= 64 * 1024
        print(f"Wrote {theme_path.relative_to(ROOT)} ({len(theme_json.encode('utf-8')):,} bytes)")

    b64_img = base64.b64encode(SRC_IMG.read_bytes()).decode("ascii")
    for variant, surface, fname in [
        ("light", "home", "grey-havens-light-home.svg"),
        ("light", "chat", "grey-havens-light-chat.svg"),
        ("dark", "home", "grey-havens-dark-home.svg"),
        ("dark", "chat", "grey-havens-dark-chat.svg"),
    ]:
        svg = render_svg(b64_img, variant, surface)
        out_path = ASSETS_DIR / fname
        out_path.write_text(svg, encoding="utf-8")
        sz = out_path.stat().st_size
        assert sz <= SVG_BUDGET_BYTES, f"{fname} exceeds {SVG_BUDGET_BYTES} bytes: {sz}"
        assert "<!DOCTYPE" not in svg and "<script" not in svg.lower()
        assert "prefers-reduced-motion" in svg
        root = ET.fromstring(svg)
        assert root.tag == "{http://www.w3.org/2000/svg}svg"
        print(f"Wrote {out_path.relative_to(ROOT)} ({sz:,} bytes / {sz / 1024:.1f} KiB) - XML OK")

    print("All checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
