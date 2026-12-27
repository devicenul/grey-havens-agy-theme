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
        "sidebar": "#d8d1c7",
        "card": "#f9f7f4",
        "homeGlow": "#d4986026",
        "border": "#363c483d",
        "cardBorder": "#363c484d",
        "link": "#175c73",
        "success": "#246144",
        "warning": "#8a5208",
        "error": "#a8302a",
        "sidebarStrong": "#cbc3b7",
        "cardStrong": "#f0ece6",
        "borderStrong": "#2a303b61",
        "cardBorderStrong": "#2a303b73",
    },
    "syntax": {
        "comment": "#555d68",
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
            "opacity": 0.36,
        },
    },
}

THEME_DARK = {
    "id": "grey-havens-dark",
    "label": "The Grey Havens",
    "mode": "dark",
    "seeds": {
        "background": "#0a1319",
        "foreground": "#e4eff2",
        "primary": "#72c7d4",
        "primaryForeground": "#071418",
        "codeForeground": "#f0cf86",
        "sidebar": "#0e1a22",
        "card": "#13222c",
        "homeGlow": "#72c7d428",
        "border": "#8fc4cf21",
        "cardBorder": "#8fc4cf2c",
        "link": "#7dd6dc",
        "success": "#6ed1a8",
        "warning": "#f0be5e",
        "error": "#f07a78",
        "sidebarStrong": "#070e14",
        "cardStrong": "#192c38",
        "borderStrong": "#9ed2de47",
        "cardBorderStrong": "#aedee856",
    },
    "syntax": {
        "comment": "#849ca8",
        "punctuation": "#9cb4bf",
        "property": "#7dd6dc",
        "deleted": "#f07a78",
        "inserted": "#6ed1a8",
        "tag": "#72c7d4",
        "constant": "#f0be5e",
        "number": "#f0ac6e",
        "string": "#8ad4b8",
        "attrName": "#ecd088",
        "builtin": "#76d1cf",
        "operator": "#d1ad7d",
        "variable": "#e4eff2",
        "attrValue": "#8ad4b8",
        "keyword": "#b7b2f2",
        "function": "#90d0eb",
        "className": "#f0cf86",
        "regex": "#e391ad",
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
        ("foreground / cardStrong", seeds["foreground"], seeds["cardStrong"], 4.5),
        ("primaryForeground / primary", seeds["primaryForeground"], seeds["primary"], 4.5),
        ("codeForeground / background", seeds["codeForeground"], seeds["background"], 4.5),
        ("codeForeground / card", seeds["codeForeground"], seeds["card"], 4.5),
        ("codeForeground / cardStrong", seeds["codeForeground"], seeds["cardStrong"], 4.5),
        ("link / background", seeds["link"], seeds["background"], 4.5),
        ("link / card", seeds["link"], seeds["card"], 4.5),
        ("link / cardStrong", seeds["link"], seeds["cardStrong"], 4.5),
        ("success / background", seeds["success"], seeds["background"], 4.5),
        ("success / card", seeds["success"], seeds["card"], 4.5),
        ("success / cardStrong", seeds["success"], seeds["cardStrong"], 4.5),
        ("warning / background", seeds["warning"], seeds["background"], 4.5),
        ("warning / card", seeds["warning"], seeds["card"], 4.5),
        ("warning / cardStrong", seeds["warning"], seeds["cardStrong"], 4.5),
        ("error / background", seeds["error"], seeds["background"], 4.5),
        ("error / card", seeds["error"], seeds["card"], 4.5),
        ("error / cardStrong", seeds["error"], seeds["cardStrong"], 4.5),
    ]
    for tok, color in syntax.items():
        for surface_key in ("background", "card", "cardStrong"):
            checks.append((f"syntax.{tok} / {surface_key}", color, seeds[surface_key], 4.5))

    print(f"WCAG 2.1 Contrast Check ({theme['id']}):")
    ok = True
    min_ratio = 99.0
    min_pair = ""
    for name, fg, bg, req in checks:
        ratio = contrast_ratio(fg, bg)
        if ratio < min_ratio:
            min_ratio = ratio
            min_pair = f"{name} ({fg} on {bg})"
        if ratio < req:
            ok = False
            print(f"  LOW   {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
    if ok:
        print(f"  PASS  All {len(checks)} pairs >= 4.5:1 (min {min_ratio:.2f}:1 on {min_pair})")
    return ok


def build_lighthouse_mist_halos(is_home: bool) -> str:
    """Soft directional lighthouse mist-halo glow right beside both lighthouse towers (Dark only), synced to 5.3s & 6.7s."""
    op = "0.70" if is_home else "0.52"
    return (
        f'<g id="lighthouse-mist-halos" opacity="{op}" style="mix-blend-mode:screen">\n'
        f'      <!-- Left lighthouse tower directional harbour mist glow (x=418, synced to 5.3s / -0.7s) -->\n'
        f'      <g transform="translate(418,314)">\n'
        f'        <g class="lh-mist-left" style="animation-duration:5.3s;animation-delay:-0.7s">\n'
        f'          <ellipse cx="44" cy="8" rx="82" ry="30" fill="url(#lighthouseMistHalo)"/>\n'
        f'          <ellipse cx="-16" cy="4" rx="46" ry="22" fill="url(#lighthouseMistHalo)" opacity="0.56"/>\n'
        f'        </g>\n'
        f'      </g>\n'
        f'      <!-- Right lighthouse tower directional harbour mist glow (x=938, synced to 6.7s / -2.9s) -->\n'
        f'      <g transform="translate(938,314)">\n'
        f'        <g class="lh-mist-right" style="animation-duration:6.7s;animation-delay:-2.9s">\n'
        f'          <ellipse cx="-44" cy="8" rx="82" ry="30" fill="url(#lighthouseMistHalo)"/>\n'
        f'          <ellipse cx="16" cy="4" rx="46" ry="22" fill="url(#lighthouseMistHalo)" opacity="0.56"/>\n'
        f'        </g>\n'
        f'      </g>\n'
        f'    </g>'
    )


def build_harbour_beacons() -> str:
    """Differentiated lighthouse tower breathing, quay lantern flicker (including foreground pier posts), and tide-bobbing ship deck lanterns."""
    # (cx, cy, r_core, r_halo, dur, delay, cls)
    beacons = [
        # Lighthouse towers (steady rhythmic breathing)
        (418, 314, 8.2, 32, 5.3, -0.7, "lighthouse-breath"),
        (938, 314, 8.2, 32, 6.7, -2.9, "lighthouse-breath"),
        (160, 294, 6.4, 24, 7.3, -4.5, "lighthouse-breath"),
        (1120, 272, 6.8, 26, 5.9, -1.8, "lighthouse-breath"),
        # Inner quay & arcade lanterns (gentle warm flicker)
        (496, 480, 4.4, 15, 4.3, -2.1, "quay-flicker"),
        (854, 480, 4.4, 15, 5.7, -3.8, "quay-flicker"),
        (234, 494, 5.0, 18, 6.1, -0.9, "quay-flicker"),
        (1192, 514, 5.0, 18, 6.9, -4.2, "quay-flicker"),
        # Foreground pier lamp posts (prominent dark-mode anchors)
        (335, 547, 4.8, 17, 6.5, -1.7, "quay-flicker"),
        (1023, 547, 4.8, 17, 7.7, -5.2, "quay-flicker"),
        # Elven swan-ship deck lanterns (vertical tide-bob +-1.2px)
        (352, 526, 4.2, 15, 4.7, -1.3, "ship-bob"),
        (616, 496, 4.2, 16, 5.3, -3.1, "ship-bob"),
        (1012, 526, 4.2, 15, 6.3, -2.2, "ship-bob"),
    ]
    halos = []
    cores = []
    for cx, cy, rc, rh, dur, delay, cls in beacons:
        halos.append(
            f'<circle cx="{cx}" cy="{cy}" r="{rh}" fill="url(#beaconHalo)" class="{cls}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
        cores.append(
            f'<circle cx="{cx}" cy="{cy}" r="{rc:.1f}" fill="url(#beaconCore)" class="{cls}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
    halos_xml = "\n        ".join(halos)
    cores_xml = "\n        ".join(cores)
    return (
        f'<g id="beacon-halos">\n        {halos_xml}\n      </g>\n'
        f'      <g id="beacon-cores">\n        {cores_xml}\n      </g>'
    )


def build_gulls() -> str:
    """Slow coastal gulls: a loose 2-gull pair gliding together plus solo gulls on coprime cycles (Light)."""
    # (x, y, scale, glide_dur, glide_delay, cls, flap_dur, flap_delay)
    gulls = [
        # Loose 2-gull pair sharing a 41.3s glide thermal with slight phase & wing-flap offset
        (272, 184, 0.84, 41.3, -6.7, "gull-a", 1.13, -0.24),
        (298, 196, 0.72, 41.3, -7.4, "gull-a", 1.21, -0.68),
        # Solo coastal gulls on coprime glide cycles
        (815, 148, 0.64, 53.7, -31.1, "gull-a", 1.47, -0.43),
        (470, 212, 0.70, 61.9, -19.3, "gull-b", 1.31, -0.79),
    ]
    return "\n      ".join(
        f'<g transform="translate({x},{y}) scale({sc:.2f})">'
        f'<g class="{cls}" style="animation-duration:{g_dur:.1f}s;animation-delay:{g_del:.1f}s">'
        f'<path d="M -6.5 1.1 Q -3.2 -2.2 0 0 Q 3.2 -2.2 6.5 1.1" fill="none" stroke="#e8dfd3" '
        f'stroke-width="1.15" stroke-linecap="round" class="gull-flap" '
        f'style="animation-duration:{f_dur:.2f}s;animation-delay:{f_del:.2f}s"/>'
        f"</g></g>"
        for x, y, sc, g_dur, g_del, cls, f_dur, f_del in gulls
    )


def build_dock_water_motion(is_dark: bool, is_home: bool) -> str:
    """Gentle dockside waterline slosh arcs, piling laps, and reflected hull/lantern water-sheen under both moored boats."""
    slosh_hi = "#b8d8ea" if is_dark else "#fff2db"
    slosh_lo = "#94bdd6" if is_dark else "#ffe0b6"
    slosh_op = ("0.68" if is_dark else "0.72") if is_home else ("0.50" if is_dark else "0.64")
    sheen_op = ("0.68" if is_dark else "0.70") if is_home else ("0.52" if is_dark else "0.62")

    # (path_d, stroke_color, stroke_width, cls, dur, delay) — spread 8.9–14.1s
    arcs = [
        # Left moored swan-boat hull waterline & inner dock pilings
        ("M 294 556 Q 352 567 414 552", slosh_hi, 1.05, "dock-slosh-a", 8.9, -1.1),
        ("M 302 563 Q 354 573 406 560", slosh_lo, 0.90, "dock-slosh-b", 10.7, -3.7),
        ("M 268 572 Q 338 584 422 570", slosh_hi, 0.85, "dock-slosh-a", 11.9, -2.4),
        ("M 218 627 Q 286 635 352 628", slosh_lo, 0.80, "dock-slosh-b", 13.3, -5.3),
        # Right moored swan-boat hull waterline & inner dock pilings
        ("M 946 552 Q 1008 567 1068 556", slosh_hi, 1.05, "dock-slosh-b", 9.7, -1.9),
        ("M 956 560 Q 1008 573 1060 563", slosh_lo, 0.90, "dock-slosh-a", 11.3, -4.8),
        ("M 936 570 Q 1018 584 1090 572", slosh_hi, 0.85, "dock-slosh-b", 12.7, -2.9),
        ("M 1004 628 Q 1072 635 1138 627", slosh_lo, 0.80, "dock-slosh-a", 14.1, -6.1),
    ]
    arc_xml = "\n        ".join(
        f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round" '
        f'class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for d, col, sw, cls, dur, delay in arcs
    )

    # Reflected hull & deck-lantern water-sheen undulations right under both moored vessels
    # (cx, cy, rx, ry, dur, delay) — spread 11.3–14.9s
    sheens = [
        (352, 566, 56, 7.5, 11.3, -0.8),
        (348, 574, 42, 5.2, 13.7, -4.1),
        (1012, 566, 56, 7.5, 12.3, -2.3),
        (1016, 574, 42, 5.2, 14.9, -5.7),
    ]
    sheen_xml = "\n        ".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#hullSheenGrad)" '
        f'class="hull-sheen" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for cx, cy, rx, ry, dur, delay in sheens
    )

    return (
        f'<g id="dock-hull-sheen" opacity="{sheen_op}">\n'
        f'        {sheen_xml}\n'
        f'      </g>\n'
        f'      <g id="dock-water-slosh" opacity="{slosh_op}">\n'
        f'        {arc_xml}\n'
        f'      </g>'
    )


def build_beacon_water_reflections(is_home: bool) -> str:
    """Broken horizontal shimmer-dash water reflections beneath lit Dark-mode beacons, strictly below moored swan-ship hulls."""
    group_op = "0.84" if is_home else "0.62"
    # Synced to lighthouse-breath (5.3s/-0.7s, 6.7s/-2.9s) and quay-flicker (4.3s/-2.1s, 5.7s/-3.8s, 6.5s/-1.7s, 7.7s/-5.2s)
    # Each dash: (y, half_w, stroke_w, dasharray, base_op, rip_dur, rip_delay)
    columns = [
        # Left lighthouse tower reflection (x=418, starts at y=564 below left swan-ship stern)
        (418, 5.3, -0.7, [
            (566, 11, 1.4, "7 4 5 3", 0.34, 8.3, -0.6),
            (578, 13, 1.3, "8 5 6 4", 0.30, 9.7, -2.1),
            (592, 15, 1.3, "6 5 9 4", 0.28, 11.1, -3.4),
            (608, 14, 1.2, "7 6 5 5", 0.24, 10.3, -1.5),
            (625, 11, 1.1, "5 6 4 5", 0.20, 12.7, -4.8),
            (642, 8, 1.0, "4 5 3 5", 0.16, 13.9, -2.9),
        ]),
        # Right lighthouse tower reflection (x=938, starts at y=564 below right swan-ship stern)
        (938, 6.7, -2.9, [
            (566, 11, 1.4, "6 4 7 3", 0.34, 8.9, -1.3),
            (578, 13, 1.3, "9 5 5 4", 0.30, 10.1, -2.8),
            (592, 15, 1.3, "5 5 8 4", 0.28, 11.7, -4.2),
            (608, 14, 1.2, "6 6 6 5", 0.24, 9.3, -0.9),
            (625, 11, 1.1, "5 5 5 6", 0.20, 12.1, -5.1),
            (642, 8, 1.0, "4 5 4 5", 0.16, 13.3, -3.6),
        ]),
        # Left inner quay lantern reflection (x=496, open water below inner pier)
        (496, 4.3, -2.1, [
            (522, 8, 1.2, "5 4 4 3", 0.32, 7.9, -0.8),
            (534, 9, 1.1, "6 4 5 4", 0.26, 9.3, -2.5),
            (548, 7, 1.0, "4 5 4 4", 0.20, 10.9, -4.1),
            (562, 5, 0.9, "4 4 3 4", 0.15, 11.7, -1.9),
        ]),
        # Right inner quay lantern reflection (x=854, open water below inner pier)
        (854, 5.7, -3.8, [
            (522, 8, 1.2, "4 4 5 3", 0.32, 8.3, -1.7),
            (534, 9, 1.1, "5 4 6 4", 0.26, 9.7, -3.1),
            (548, 7, 1.0, "4 5 3 4", 0.20, 11.3, -4.9),
            (562, 5, 0.9, "3 4 4 4", 0.15, 12.3, -2.4),
        ]),
        # Left foreground pier lamp post reflection (x=335, water below foreground stone quay)
        (335, 6.5, -1.7, [
            (640, 9, 1.2, "6 4 5 4", 0.28, 8.7, -1.2),
            (652, 10, 1.1, "5 5 6 4", 0.22, 10.3, -3.7),
            (665, 7, 1.0, "4 5 4 5", 0.16, 11.9, -2.1),
        ]),
        # Right foreground pier lamp post reflection (x=1023, water below foreground stone quay)
        (1023, 7.7, -5.2, [
            (640, 9, 1.2, "5 4 6 4", 0.28, 9.1, -2.6),
            (652, 10, 1.1, "6 5 5 4", 0.22, 10.7, -4.4),
            (665, 7, 1.0, "4 5 3 5", 0.16, 12.5, -1.8),
        ]),
    ]
    groups = []
    for cx, dur, delay, dashes in columns:
        dash_xml = "\n          ".join(
            f'<line x1="{cx - hw}" y1="{y}" x2="{cx + hw}" y2="{y}" '
            f'stroke="#ffe49e" stroke-width="{sw:.1f}" stroke-linecap="round" '
            f'stroke-dasharray="{da}" stroke-opacity="{op:.2f}" '
            f'class="beacon-refl-ripple" style="animation-duration:{r_dur:.1f}s;animation-delay:{r_del:.1f}s"/>'
            for y, hw, sw, da, op, r_dur, r_del in dashes
        )
        groups.append(
            f'<g class="beacon-refl-breath" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">\n'
            f'          {dash_xml}\n'
            f'        </g>'
        )
    inner = "\n        ".join(groups)
    return f'<g id="beacon-water-reflections" opacity="{group_op}" style="mix-blend-mode:screen">\n        {inner}\n      </g>'


def build_stars() -> str:
    """Crisp starfield positioned in unshifted canvas sky coordinates so no stars are clipped in Home."""
    stars = [
        (140, 38, 1.0, 4.7, -0.8), (285, 62, 1.0, 6.1, -2.5), (420, 28, 1.1, 5.3, -1.4),
        (560, 52, 1.0, 6.7, -3.9), (710, 24, 1.2, 4.3, -2.1), (860, 48, 1.0, 5.9, -0.6),
        (1010, 34, 1.1, 7.1, -4.3), (1165, 64, 1.0, 5.5, -1.9), (640, 96, 0.9, 6.3, -3.2),
        # Additional faint mid-sky stars for balanced celestial depth
        (215, 118, 0.8, 7.9, -3.1), (495, 112, 0.75, 8.3, -5.4),
        (930, 108, 0.8, 6.9, -1.7), (1095, 134, 0.75, 7.3, -4.6),
    ]
    return "\n      ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eef5ff" class="star-twinkle" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, r, dur, delay in stars
    )


def build_water_shimmer(is_dark: bool) -> str:
    """Ultra-thin dashed harbour water shimmer glints on slow 9–17s cycles."""
    c1 = "#b8dced" if is_dark else "#fff1cf"
    c2 = "#8ebcd4" if is_dark else "#ffdda4"
    # (x1, x2, y, sw, dasharray, dur, delay, color)
    if is_dark:
        glints = [
            (720, 756, 446, 0.85, "6 9 3 12", 9.1, -0.9, c1),
            (690, 738, 474, 0.90, "8 11 4 13", 11.3, -2.4, c2),
            (748, 788, 498, 0.85, "5 10 4 11", 12.7, -6.1, c1),
            (668, 722, 534, 0.95, "7 12 3 14", 13.9, -4.6, c2),
            (730, 778, 568, 0.90, "6 10 5 12", 15.1, -8.3, c1),
            (614, 658, 594, 0.85, "5 9 4 12", 16.3, -11.8, c2),
            (776, 824, 608, 0.90, "7 11 3 13", 17.9, -5.5, c1),
        ]
    else:
        # Concentrated naturally along the painted golden sunset sun-path (x ~ 745..835)
        glints = [
            (762, 798, 434, 0.85, "6 9 3 12", 9.1, -0.9, c1),
            (754, 804, 462, 0.90, "8 11 4 13", 11.3, -2.4, c2),
            (768, 816, 492, 0.90, "5 10 4 11", 12.7, -6.1, c1),
            (748, 808, 526, 0.95, "7 12 3 14", 13.9, -4.6, c2),
            (762, 822, 560, 0.95, "6 10 5 12", 15.1, -8.3, c1),
            (742, 796, 592, 0.90, "5 9 4 12", 16.3, -11.8, c2),
            (778, 834, 614, 0.85, "7 11 3 13", 17.9, -5.5, c1),
        ]
    return "\n      ".join(
        f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{col}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round" stroke-dasharray="{da}" class="water-glint" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x1, x2, y, sw, da, dur, delay, col in glints
    )


def build_departing_ship(is_dark: bool, is_home: bool) -> str:
    """Distant white Elven swan-ship sailing beyond the painted ship into the western horizon mist."""
    # Painterly atmospheric palette matching the graded matte (no brown hull in light, no glowing white icon in dark)
    sail_main = "#8aa4c0" if is_dark else "#f0e3cc"
    sail_fore = "#7590ad" if is_dark else "#e4d2b4"
    hull = "#647c99" if is_dark else "#dfd6c7"
    hull_shadow = "#445973" if is_dark else "#b5a590"
    wake = "#7da2be" if is_dark else "#f5e3c2"
    calm_cls = "" if is_home else ' class="calm-hide"'
    return (
        f'<g id="departing-ship"{calm_cls} transform="translate(698, 405)">\n'
        f'        <g class="ship-depart">\n'
        f'          <!-- Soft horizon waterline reflection -->\n'
        f'          <line x1="-10" y1="2.8" x2="10" y2="2.8" stroke="{wake}" stroke-width="1.1" '
        f'stroke-linecap="round" stroke-dasharray="5 3 4 3" opacity="0.34"/>\n'
        f'          <!-- Graceful swan-prowed Elven hull in matching white/silver matte tones -->\n'
        f'          <path d="M -10 1.2 Q -2.5 3.4 7.5 1.2 Q 10.2 -0.5 10.6 -3.0 Q 9.5 -3.1 8.6 -1.5 Q 5.6 0.6 -8.4 0.3 Z" '
        f'fill="{hull}" stroke="{hull_shadow}" stroke-width="0.35"/>\n'
        f'          <!-- Soft shaded sails (no harsh clip-art outlines) -->\n'
        f'          <path d="M -0.8 0.4 Q 3.6 -6.8 0.8 -14.0 Q -4.6 -7.6 -4.0 0.4 Z" fill="{sail_main}" opacity="0.90"/>\n'
        f'          <path d="M 2.2 0.4 Q 5.8 -4.8 4.0 -10.4 Q 1.0 -5.6 1.2 0.4 Z" fill="{sail_fore}" opacity="0.82"/>\n'
        f"        </g>\n"
        f"      </g>"
    )


def build_harbour_mist() -> str:
    """Organic multi-lobe drifting western sea-mist masked cleanly behind the two foreground lighthouse towers."""
    return (
        '<g id="harbour-mist" mask="url(#mistTowerMask)" style="mix-blend-mode:screen">\n'
        '      <!-- Central harbour mist bank (multi-lobe organic cloud) -->\n'
        '      <g class="mist-drift" style="animation-duration:37.3s;animation-delay:-7.3s">\n'
        '        <ellipse cx="660" cy="404" rx="220" ry="26" fill="url(#seaMistGrad)"/>\n'
        '        <ellipse cx="755" cy="412" rx="150" ry="20" fill="url(#seaMistGrad)" opacity="0.72"/>\n'
        '        <ellipse cx="585" cy="410" rx="120" ry="18" fill="url(#seaMistGrad)" opacity="0.65"/>\n'
        '      </g>\n'
        '      <!-- Western cliff-side mist bank (masked behind left lighthouse tower) -->\n'
        '      <g class="mist-drift" style="animation-duration:47.9s;animation-delay:-19.1s">\n'
        '        <ellipse cx="310" cy="396" rx="130" ry="22" fill="url(#seaMistGrad)"/>\n'
        '        <ellipse cx="378" cy="404" rx="92" ry="16" fill="url(#seaMistGrad)" opacity="0.68"/>\n'
        '      </g>\n'
        '      <!-- Eastern cliff-side mist bank (masked behind right lighthouse tower) -->\n'
        '      <g class="mist-drift" style="animation-duration:59.3s;animation-delay:-31.7s">\n'
        '        <ellipse cx="1030" cy="396" rx="130" ry="22" fill="url(#seaMistGrad)"/>\n'
        '        <ellipse cx="964" cy="404" rx="92" ry="16" fill="url(#seaMistGrad)" opacity="0.68"/>\n'
        '      </g>\n'
        '    </g>'
    )


def render_svg(b64_img: str, variant: str, surface: str) -> str:
    is_dark = variant == "dark"
    is_home = surface == "home"
    y_shift = -46 if is_home else 0

    base_bg = "#0a1319" if is_dark else "#eeeae4"
    img_filter = ' filter="url(#nightGrade)"' if is_dark else ' filter="url(#dayRichness)"'

    if is_home:
        extra_fade = '<rect x="0" y="500" width="1344" height="256" fill="url(#homeBottomFade)"/>'
        surface_grad = f"""    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="0"/>
      <stop offset="42%" stop-color="{base_bg}" stop-opacity="0.64"/>
      <stop offset="68%" stop-color="{base_bg}" stop-opacity="0.96"/>
      <stop offset="76%" stop-color="{base_bg}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="1"/>
    </linearGradient>"""
    else:
        extra_fade = '<rect x="0" y="0" width="1344" height="756" fill="url(#chatVignette)"/>'
        surface_grad = f"""    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="{0.30 if is_dark else 0.05}"/>
      <stop offset="72%" stop-color="{base_bg}" stop-opacity="{0.40 if is_dark else 0.12}"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="{0.62 if is_dark else 0.24}"/>
    </radialGradient>"""

    if is_dark:
        beacons_xml = build_harbour_beacons()
        stars_xml = build_stars()
        beacon_op = "1" if is_home else "0.82"
        lh_mist_xml = build_lighthouse_mist_halos(is_home)
        beacon_refl_xml = build_beacon_water_reflections(is_home)

        defs_mode = """    <filter id="nightGrade" color-interpolation-filters="sRGB">
      <feColorMatrix type="matrix"
        values="0.22 0.14 0.08 0 -0.02
                0.13 0.29 0.20 0 -0.01
                0.16 0.35 0.54 0  0.03
                0    0    0    1  0"/>
    </filter>
    <radialGradient id="beaconHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff0ba" stop-opacity="0.88"/>
      <stop offset="40%" stop-color="#e8b254" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#9e6818" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="beaconCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fffbe8" stop-opacity="0.96"/>
      <stop offset="45%" stop-color="#fff2c4" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#ffe094" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="lighthouseMistHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffe9a8" stop-opacity="0.46"/>
      <stop offset="44%" stop-color="#e6ad50" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#966218" stop-opacity="0"/>
    </radialGradient>"""

        mode_css = """    @keyframes lighthouseBreath {
      0%, 100% { opacity: 0.72; transform: scale(0.95); }
      50% { opacity: 1.00; transform: scale(1.06); }
    }
    @keyframes quayFlicker {
      0%, 100% { opacity: 0.74; }
      28% { opacity: 0.96; }
      58% { opacity: 0.68; }
      82% { opacity: 0.92; }
    }
    @keyframes shipBob {
      0%, 100% { transform: translateY(-1.2px); opacity: 0.80; }
      50% { transform: translateY(1.2px); opacity: 0.98; }
    }
    @keyframes starTwinkle {
      0%, 100% { opacity: 0.28; transform: scale(0.82); }
      50% { opacity: 1; transform: scale(1.2); }
    }
    @keyframes beaconReflBreath {
      0%, 100% { opacity: 0.56; }
      50% { opacity: 1.00; }
    }
    @keyframes beaconReflRipple {
      0%, 100% { transform: translateX(-2.2px); opacity: 0.45; }
      50% { transform: translateX(2.4px); opacity: 1.00; }
    }
    @keyframes lhMistLeft {
      0%, 100% { transform: translateX(-3px) scale(0.92); opacity: 0.56; }
      50% { transform: translateX(7px) scale(1.09); opacity: 1.00; }
    }
    @keyframes lhMistRight {
      0%, 100% { transform: translateX(3px) scale(0.92); opacity: 0.56; }
      50% { transform: translateX(-7px) scale(1.09); opacity: 1.00; }
    }
    .lighthouse-breath { transform-box: fill-box; transform-origin: center; animation: lighthouseBreath 5.9s ease-in-out infinite; }
    .quay-flicker { animation: quayFlicker 5.3s ease-in-out infinite; }
    .ship-bob { animation: shipBob 5.3s ease-in-out infinite; }
    .star-twinkle { transform-box: fill-box; transform-origin: center; animation: starTwinkle 5.5s ease-in-out infinite; }
    .beacon-refl-breath { animation: beaconReflBreath 5.9s ease-in-out infinite; }
    .beacon-refl-ripple { animation: beaconReflRipple 9.7s ease-in-out infinite; }
    .lh-mist-left { transform-origin: 0px 0px; animation: lhMistLeft 5.3s ease-in-out infinite; }
    .lh-mist-right { transform-origin: 0px 0px; animation: lhMistRight 6.7s ease-in-out infinite; }"""

        mode_reduced = """.lighthouse-breath, .quay-flicker, .ship-bob { opacity: 0.86; transform: none; }
      .star-twinkle { opacity: 0.8; }
      .beacon-refl-breath { opacity: 0.72; }
      .beacon-refl-ripple { opacity: 0.72; transform: none; }
      .lh-mist-left, .lh-mist-right { opacity: 0.72; transform: none; }"""

        mode_fx = f"""
    <!-- 1b. Soft Directional Lighthouse Mist-Halo Glow (Dark only) -->
    {lh_mist_xml}
    <!-- 2. Differentiated Harbour Beacons (Dark only) -->
    <g id="harbour-beacons" opacity="{beacon_op}" style="mix-blend-mode:screen">
      {beacons_xml}
    </g>"""
        sky_overlay_fx = f"""
  <!-- Unshifted Starlit Sky (so no stars clip above canvas top in Home) -->
  <g id="night-sky">
    {stars_xml}
  </g>"""
    else:
        lh_mist_xml = ""
        beacon_refl_xml = ""
        sky_overlay_fx = ""
        defs_mode = """    <filter id="dayRichness" color-interpolation-filters="sRGB">
      <feColorMatrix type="saturate" values="1.18" result="sat"/>
      <feComponentTransfer in="sat">
        <feFuncR type="linear" slope="0.87" intercept="-0.02"/>
        <feFuncG type="linear" slope="0.86" intercept="-0.02"/>
        <feFuncB type="linear" slope="0.87" intercept="-0.02"/>
      </feComponentTransfer>
    </filter>
    <radialGradient id="sunsetCloudLit" cx="50%" cy="42%" r="52%">
      <stop offset="0%" stop-color="#fff0cc" stop-opacity="0.40"/>
      <stop offset="50%" stop-color="#f8ca94" stop-opacity="0.20"/>
      <stop offset="84%" stop-color="#df9e74" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#c98864" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sunsetCloudShade" cx="50%" cy="62%" r="52%">
      <stop offset="0%" stop-color="#9e645a" stop-opacity="0.20"/>
      <stop offset="56%" stop-color="#b57868" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#c9886e" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sunsetSunGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff8dc" stop-opacity="0.68"/>
      <stop offset="36%" stop-color="#ffdc96" stop-opacity="0.34"/>
      <stop offset="72%" stop-color="#f2a864" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#d88248" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sunsetRayCross" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffe8b0" stop-opacity="0"/>
      <stop offset="28%" stop-color="#ffdfa0" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="#fff6d8" stop-opacity="0.40"/>
      <stop offset="72%" stop-color="#ffd894" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#f2b870" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="sunsetRayFade" cx="788" cy="332" r="540" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="11%" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="22%" stop-color="#ffffff" stop-opacity="0.96"/>
      <stop offset="58%" stop-color="#ffffff" stop-opacity="0.64"/>
      <stop offset="88%" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sunsetHorizonCut" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="1"/>
    </linearGradient>
    <mask id="sunsetRayMask" maskUnits="userSpaceOnUse" x="0" y="0" width="1344" height="365">
      <rect x="0" y="0" width="1344" height="365" fill="url(#sunsetRayFade)"/>
      <rect x="0" y="290" width="1344" height="75" fill="url(#sunsetHorizonCut)"/>
    </mask>"""

        gulls_xml = build_gulls()
        gulls_calm_cls = "" if is_home else ' class="calm-hide"'
        mode_css = """    @keyframes sunsetCloudDrift {
      0% { transform: translateX(-340px); opacity: 0; }
      12% { opacity: 0.94; }
      88% { opacity: 0.90; }
      100% { transform: translateX(1360px); opacity: 0; }
    }
    @keyframes sunsetRayA {
      0%, 100% { opacity: 0.24; transform: rotate(-2.5deg) scaleX(0.92); }
      50% { opacity: 0.96; transform: rotate(2.5deg) scaleX(1.08); }
    }
    @keyframes sunsetRayB {
      0%, 100% { opacity: 0.92; transform: rotate(2.2deg) scaleX(1.06); }
      52% { opacity: 0.22; transform: rotate(-2.4deg) scaleX(0.90); }
    }
    @keyframes sunsetSunPulse {
      0%, 100% { opacity: 0.56; transform: scale(0.94); }
      50% { opacity: 1.00; transform: scale(1.10); }
    }
    @keyframes gullGlideA {
      0% { transform: translate(-80px, 10px); opacity: 0; }
      14% { opacity: 0.84; }
      55% { transform: translate(110px, -16px); opacity: 0.84; }
      86% { opacity: 0.76; }
      100% { transform: translate(280px, 6px); opacity: 0; }
    }
    @keyframes gullGlideB {
      0% { transform: translate(240px, -8px); opacity: 0; }
      15% { opacity: 0.80; }
      52% { transform: translate(60px, 12px); opacity: 0.80; }
      85% { opacity: 0.72; }
      100% { transform: translate(-90px, -4px); opacity: 0; }
    }
    @keyframes gullFlap {
      0%, 68%, 100% { transform: scaleY(1); }
      76% { transform: scaleY(0.38); }
      84% { transform: scaleY(0.95); }
      91% { transform: scaleY(0.62); }
    }
    .sunset-cloud-1 { animation: sunsetCloudDrift 61.3s linear infinite -17s; }
    .sunset-cloud-2 { animation: sunsetCloudDrift 79.7s linear infinite -43s; }
    .sunset-cloud-3 { animation: sunsetCloudDrift 97.1s linear infinite -71s; }
    .sunset-ray-a { transform-origin: 0px 0px; animation: sunsetRayA 11.7s ease-in-out infinite; }
    .sunset-ray-b { transform-origin: 0px 0px; animation: sunsetRayB 15.3s ease-in-out infinite -4.1s; }
    .sunset-sun-glow { transform-box: fill-box; transform-origin: center; animation: sunsetSunPulse 9.7s ease-in-out infinite; }
    .gull-a { animation: gullGlideA 41.3s ease-in-out infinite; }
    .gull-b { animation: gullGlideB 47.9s ease-in-out infinite; }
    .gull-flap { transform-box: fill-box; transform-origin: center; animation: gullFlap 6.7s ease-in-out infinite; }"""
        ray_op = "0.94" if is_home else "0.72"
        cloud_op = "0.92" if is_home else "0.70"
        mode_fx = f"""
    <!-- 2a. Soft Drifting Golden Sunset Clouds Behind the Lighthouse Spires -->
    <g id="sunset-clouds" mask="url(#mistTowerMask)" opacity="{cloud_op}">
      <g class="sunset-cloud-1">
        <ellipse cx="145" cy="132" rx="135" ry="18" fill="url(#sunsetCloudShade)"/>
        <ellipse cx="235" cy="122" rx="108" ry="16" fill="url(#sunsetCloudShade)"/>
        <ellipse cx="320" cy="130" rx="88" ry="13" fill="url(#sunsetCloudShade)"/>
        <ellipse cx="122" cy="120" rx="112" ry="17" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="206" cy="108" rx="94" ry="19" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="282" cy="117" rx="86" ry="14" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="348" cy="126" rx="64" ry="10" fill="url(#sunsetCloudLit)"/>
      </g>
      <g class="sunset-cloud-2">
        <ellipse cx="135" cy="200" rx="125" ry="16" fill="url(#sunsetCloudShade)"/>
        <ellipse cx="230" cy="193" rx="96" ry="14" fill="url(#sunsetCloudShade)"/>
        <ellipse cx="115" cy="192" rx="105" ry="14" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="195" cy="182" rx="88" ry="16" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="268" cy="190" rx="74" ry="11" fill="url(#sunsetCloudLit)"/>
      </g>
      <g class="sunset-cloud-3">
        <ellipse cx="118" cy="80" rx="118" ry="14" fill="url(#sunsetCloudShade)"/>
        <ellipse cx="96" cy="72" rx="96" ry="13" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="176" cy="66" rx="82" ry="15" fill="url(#sunsetCloudLit)"/>
        <ellipse cx="244" cy="75" rx="68" ry="10" fill="url(#sunsetCloudLit)"/>
      </g>
    </g>

    <!-- 2b. Feathered Crepuscular Sunset Rays & Warm Sun Glow Fanning from the Western Horizon -->
    <g id="sunset-sun" opacity="{ray_op}" style="mix-blend-mode:screen">
      <ellipse cx="788" cy="332" rx="185" ry="82" fill="url(#sunsetSunGlow)" class="sunset-sun-glow"/>
    </g>
    <g id="sunset-rays" mask="url(#sunsetRayMask)" opacity="{ray_op}" style="mix-blend-mode:screen">
      <g transform="translate(788,332) rotate(-52)">
        <rect x="-78" y="-480" width="156" height="520" fill="url(#sunsetRayCross)" class="sunset-ray-b" style="animation-delay:-2.8s"/>
      </g>
      <g transform="translate(788,332) rotate(-28)">
        <rect x="-92" y="-480" width="184" height="520" fill="url(#sunsetRayCross)" class="sunset-ray-a"/>
      </g>
      <g transform="translate(788,332) rotate(-4)">
        <rect x="-102" y="-480" width="204" height="520" fill="url(#sunsetRayCross)" class="sunset-ray-b"/>
      </g>
      <g transform="translate(788,332) rotate(22)">
        <rect x="-86" y="-480" width="172" height="520" fill="url(#sunsetRayCross)" class="sunset-ray-a" style="animation-delay:-5.9s"/>
      </g>
      <g transform="translate(788,332) rotate(46)">
        <rect x="-74" y="-480" width="148" height="520" fill="url(#sunsetRayCross)" class="sunset-ray-b" style="animation-delay:-8.7s"/>
      </g>
    </g>

    <!-- 2c. Slow Coastal Gulls (Light) -->
    <g id="coastal-gulls"{gulls_calm_cls} opacity="0.68">
      {gulls_xml}
    </g>"""
        mode_reduced = """.sunset-cloud-1 { transform: translateX(220px); opacity: 0.68; }
      .sunset-cloud-2 { transform: translateX(680px); opacity: 0.62; }
      .sunset-cloud-3 { transform: translateX(420px); opacity: 0.56; }
      .sunset-ray-a, .sunset-ray-b { opacity: 0.58; transform: none; }
      .sunset-sun-glow { opacity: 0.68; transform: none; }
      .gull-a { transform: translate(60px, -8px); opacity: 0.66; }
      .gull-b { transform: translate(80px, 6px); opacity: 0.62; }"""

    shimmer_xml = build_water_shimmer(is_dark)
    ship_xml = build_departing_ship(is_dark, is_home)
    shimmer_calm_cls = "" if is_home else ' class="calm-hide"'
    home_fx = f"""
    <!-- 3b. Harbour Water Shimmer Glints & Distant Departing Swan-Ship -->
    <g id="water-shimmer"{shimmer_calm_cls}>
      {shimmer_xml}
    </g>
    {ship_xml}"""
    ship_peak = "0.52" if is_dark else "0.58"
    ship_mid = "0.46" if is_dark else "0.52"
    ship_red = "0.44" if is_dark else "0.50"
    home_css = f"""    @keyframes waterGlint {{
      0%, 100% {{ opacity: 0.06; }}
      45% {{ opacity: 0.30; }}
      75% {{ opacity: 0.14; }}
    }}
    @keyframes shipDepart {{
      0% {{ transform: translate(0px, 0px) scale(0.68); opacity: 0; }}
      8% {{ opacity: {ship_peak}; }}
      26% {{ transform: translate(16px, -9px) scale(0.48); opacity: {ship_mid}; }}
      40% {{ transform: translate(28px, -16px) scale(0.32); opacity: 0; }}
      100% {{ transform: translate(28px, -16px) scale(0.32); opacity: 0; }}
    }}
    .water-glint {{ animation: waterGlint 12.7s ease-in-out infinite; }}
    .ship-depart {{ transform-box: fill-box; transform-origin: center; animation: shipDepart 83s linear infinite -15s; }}"""
    home_reduced = f""".water-glint {{ opacity: 0.22; }}
      .ship-depart {{ transform: translate(14px, -8px) scale(0.50); opacity: {ship_red}; }}"""

    dock_water_xml = build_dock_water_motion(is_dark, is_home)
    mist_xml = build_harbour_mist()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1344 756" preserveAspectRatio="xMidYMid slice">
  <defs>
{defs_mode}
    <radialGradient id="seaMistGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{"#b8d4ea" if is_dark else "#ffeed6"}" stop-opacity="{"0.20" if is_dark else "0.20"}"/>
      <stop offset="60%" stop-color="{"#7aa4c2" if is_dark else "#f0d8be"}" stop-opacity="{"0.08" if is_dark else "0.06"}"/>
      <stop offset="100%" stop-color="{"#2b4a5e" if is_dark else "#d8c4b0"}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hullSheenGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{"#d4ecf8" if is_dark else "#fff4da"}" stop-opacity="{"0.26" if is_dark else "0.28"}"/>
      <stop offset="55%" stop-color="{"#9ecae0" if is_dark else "#ffdca8"}" stop-opacity="{"0.12" if is_dark else "0.14"}"/>
      <stop offset="100%" stop-color="{"#4a7a96" if is_dark else "#e8c494"}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rippleArcHi" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{"#b8d8ec" if is_dark else "#fff4df"}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{"#c6e2f4" if is_dark else "#fff6e5"}" stop-opacity="0.88"/>
      <stop offset="52%" stop-color="{"#d4ecfa" if is_dark else "#fff9ec"}" stop-opacity="1"/>
      <stop offset="80%" stop-color="{"#b8d8ec" if is_dark else "#ffe8c6"}" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="{"#9ec4da" if is_dark else "#ffe0b6"}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rippleArcLo" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{"#9ec4da" if is_dark else "#ffe6c4"}" stop-opacity="0"/>
      <stop offset="24%" stop-color="{"#b0d2e6" if is_dark else "#ffeed6"}" stop-opacity="0.78"/>
      <stop offset="55%" stop-color="{"#c0deef" if is_dark else "#fff3df"}" stop-opacity="0.92"/>
      <stop offset="82%" stop-color="{"#9ec4da" if is_dark else "#ffe4be"}" stop-opacity="0.70"/>
      <stop offset="100%" stop-color="{"#86aec8" if is_dark else "#f4d2a6"}" stop-opacity="0"/>
    </linearGradient>
    <!-- Masks out both foreground lighthouse towers so harbour mist drifts cleanly behind them -->
    <mask id="mistTowerMask" maskUnits="userSpaceOnUse" x="0" y="0" width="1344" height="756">
      <rect x="0" y="0" width="1344" height="756" fill="#fff"/>
      <rect x="401" y="276" width="36" height="222" rx="8" fill="#000"/>
      <rect x="394" y="418" width="50" height="82" rx="6" fill="#000"/>
      <rect x="920" y="276" width="36" height="222" rx="8" fill="#000"/>
      <rect x="913" y="418" width="50" height="82" rx="6" fill="#000"/>
    </mask>
{surface_grad}
  </defs>

  <style>
    /* Gentle Harbour Sea-Mist, Ship Wakes, Dockside Water Motion, Beacon Reflections and Hull Ripples */
    @keyframes mistDrift {{
      0%, 100% {{ transform: translateX(-24px); opacity: 0.44; }}
      50% {{ transform: translateX(28px); opacity: 0.78; }}
    }}
    @keyframes wakeFlow {{
      from {{ stroke-dashoffset: 64; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes hullRipple {{
      0% {{ transform: translateY(0px) scaleX(0.95); opacity: 0; }}
      22% {{ opacity: 0.40; }}
      72% {{ opacity: 0.18; }}
      100% {{ transform: translateY(7px) scaleX(1.12); opacity: 0; }}
    }}
    @keyframes dockSloshA {{
      0%, 100% {{ transform: translateX(-3.2px); stroke-dashoffset: 24; opacity: 0.14; }}
      50% {{ transform: translateX(3.6px); stroke-dashoffset: 0; opacity: 0.36; }}
    }}
    @keyframes dockSloshB {{
      0%, 100% {{ transform: translateX(4.0px); stroke-dashoffset: 0; opacity: 0.16; }}
      50% {{ transform: translateX(-3.2px); stroke-dashoffset: 24; opacity: 0.34; }}
    }}
    @keyframes hullSheenUndulate {{
      0%, 100% {{ transform: translateX(-3.0px) scaleX(0.94); opacity: 0.32; }}
      50% {{ transform: translateX(3.4px) scaleX(1.06); opacity: 0.66; }}
    }}
{mode_css}
{home_css}
    .wake-flow-1 {{ stroke-dasharray: 12 14 7 15 6 10; animation: wakeFlow 10.3s linear infinite; }}
    .wake-flow-2 {{ stroke-dasharray: 10 16 6 14 8 10; animation: wakeFlow 12.7s linear infinite -3.1s; }}
    .hull-ripple {{ transform-box: fill-box; transform-origin: center top; stroke-linecap: round; animation: hullRipple 11.3s ease-out infinite; }}
    .dock-slosh-a {{ stroke-dasharray: 14 10 8 12; animation: dockSloshA 8.9s ease-in-out infinite; }}
    .dock-slosh-b {{ stroke-dasharray: 11 13 7 11; animation: dockSloshB 10.7s ease-in-out infinite; }}
    .hull-sheen {{ transform-box: fill-box; transform-origin: center; animation: hullSheenUndulate 12.3s ease-in-out infinite; }}
    .mist-drift {{ animation: mistDrift 47.9s ease-in-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .mist-drift {{ opacity: 0.58; }}
      .hull-ripple {{ opacity: 0.14; }}
      .dock-slosh-a, .dock-slosh-b {{ opacity: 0.22; transform: none; }}
      .hull-sheen {{ opacity: 0.32; transform: none; }}
      {mode_reduced}
      {home_reduced}
    }}
  </style>

  <rect width="1344" height="756" fill="{base_bg}"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Grey Havens Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"{img_filter}/>
    {mode_fx}

    <!-- 3. Subtle Ship Wakes, Dockside Water Motion, Beacon Reflections and Moored-Hull Ripples -->
    {beacon_refl_xml}
    {dock_water_xml}
    <g id="ship-water-fx">
      <!-- Central sailing swan-ship: gentle moving V-wake flowing aft (right-to-left) -->
      <path d="M 654 520 Q 598 522 505 514" fill="none" stroke="{"#c4e0f0" if is_dark else "#fff5e2"}"
            stroke-width="1.25" stroke-linecap="round" opacity="{"0.22" if is_dark else "0.28"}" class="wake-flow-1"/>
      <path d="M 650 524 Q 592 532 512 535" fill="none" stroke="{"#b0d4e8" if is_dark else "#ffe8c8"}"
            stroke-width="1.05" stroke-linecap="round" opacity="{"0.18" if is_dark else "0.22"}" class="wake-flow-2"/>
      <!-- Soft open bow-wave arc at the central ship's waterline -->
      <path d="M 632 522 Q 648 527 664 521" fill="none" stroke="url(#rippleArcHi)"
            stroke-width="1.0" stroke-dasharray="10 5 12" class="hull-ripple" style="animation-duration:9.7s;animation-delay:-1.9s"/>
      <!-- Broken, end-faded harbour wavelets lapping outward below the moored left & right swan-ship hulls -->
      <path d="M 298 559 Q 352 570 408 557" fill="none" stroke="url(#rippleArcHi)"
            stroke-width="1.15" stroke-dasharray="19 8 11 9 16 7 14" class="hull-ripple" style="animation-duration:10.3s;animation-delay:-1.3s"/>
      <path d="M 308 564 Q 354 574 402 562" fill="none" stroke="url(#rippleArcLo)"
            stroke-width="0.95" stroke-dasharray="14 9 18 8 12" class="hull-ripple" style="animation-duration:13.1s;animation-delay:-5.4s"/>
      <path d="M 288 568 Q 352 580 416 566" fill="none" stroke="url(#rippleArcLo)"
            stroke-width="0.85" stroke-dasharray="12 11 16 9 14 10" class="hull-ripple" style="animation-duration:15.7s;animation-delay:-9.8s"/>
      <path d="M 956 557 Q 1012 570 1066 559" fill="none" stroke="url(#rippleArcHi)"
            stroke-width="1.15" stroke-dasharray="17 9 13 8 18 7 12" class="hull-ripple" style="animation-duration:11.3s;animation-delay:-2.9s"/>
      <path d="M 964 562 Q 1012 574 1058 564" fill="none" stroke="url(#rippleArcLo)"
            stroke-width="0.95" stroke-dasharray="15 8 12 10 16" class="hull-ripple" style="animation-duration:14.3s;animation-delay:-6.7s"/>
      <path d="M 948 566 Q 1012 580 1076 568" fill="none" stroke="url(#rippleArcLo)"
            stroke-width="0.85" stroke-dasharray="13 10 17 8 12 11" class="hull-ripple" style="animation-duration:16.7s;animation-delay:-11.2s"/>
    </g>
    {home_fx}

    <!-- 4. Soft Drifting Western Sea-Mist (multi-lobe organic banks masked behind lighthouse towers) -->
    {mist_xml}
  </g>
{sky_overlay_fx}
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
