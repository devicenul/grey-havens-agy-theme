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
            "opacity": 0.58,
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


def build_lighthouse_mist_halos(is_dark: bool, is_home: bool) -> str:
    """Soft directional lighthouse mist-halo glow right beside both lighthouse towers (x=418, x=938), synced to 5.3s & 6.7s."""
    op = ("0.72" if is_home else "0.48") if is_dark else ("0.34" if is_home else "0.46")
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
    """Differentiated lighthouse tower breathing, quay lantern flicker, and tide-bobbing ship deck lanterns."""
    # (cx, cy, r_core, r_halo, dur, delay, cls)
    beacons = [
        # Lighthouse towers (steady rhythmic breathing)
        (418, 314, 5.5, 32, 5.3, -0.7, "lighthouse-breath"),
        (938, 314, 5.5, 32, 6.7, -2.9, "lighthouse-breath"),
        (160, 294, 4.2, 24, 7.3, -4.5, "lighthouse-breath"),
        (1120, 272, 4.5, 26, 5.9, -1.8, "lighthouse-breath"),
        # Quay lanterns (gentle warm flicker)
        (496, 480, 2.8, 15, 4.3, -2.1, "quay-flicker"),
        (854, 480, 2.8, 15, 5.7, -3.8, "quay-flicker"),
        (234, 494, 3.2, 18, 6.1, -0.9, "quay-flicker"),
        (1192, 514, 3.2, 18, 6.9, -4.2, "quay-flicker"),
        # Elven swan-ship deck lanterns (vertical tide-bob +-1.2px)
        (352, 526, 2.6, 15, 4.7, -1.3, "ship-bob"),
        (616, 496, 2.6, 16, 5.3, -3.1, "ship-bob"),
        (1012, 526, 2.6, 15, 6.3, -2.2, "ship-bob"),
    ]
    halos = []
    cores = []
    for cx, cy, rc, rh, dur, delay, cls in beacons:
        halos.append(
            f'<circle cx="{cx}" cy="{cy}" r="{rh}" fill="url(#beaconHalo)" class="{cls}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
        cores.append(
            f'<circle cx="{cx}" cy="{cy}" r="{rc:.1f}" fill="#fff6d6" class="{cls}" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
    halos_xml = "\n        ".join(halos)
    cores_xml = "\n        ".join(cores)
    return (
        f'<g id="beacon-halos">\n        {halos_xml}\n      </g>\n'
        f'      <g id="beacon-cores" filter="url(#blurTight)">\n        {cores_xml}\n      </g>'
    )


def build_gulls() -> str:
    """Slow coastal gulls: a loose 2-gull pair gliding together plus solo gulls on coprime cycles (Light Home only)."""
    # (x, y, scale, glide_dur, glide_delay, cls, flap_dur, flap_delay)
    gulls = [
        # Loose 2-gull pair sharing a 41.3s glide thermal with slight phase & wing-flap offset
        (272, 184, 0.94, 41.3, -6.7, "gull-a", 1.13, -0.24),
        (298, 196, 0.82, 41.3, -7.4, "gull-a", 1.21, -0.68),
        # Solo coastal gulls on coprime glide cycles
        (815, 148, 0.72, 53.7, -31.1, "gull-a", 1.47, -0.43),
        (470, 212, 0.78, 61.9, -19.3, "gull-b", 1.31, -0.79),
    ]
    return "\n      ".join(
        f'<g transform="translate({x},{y}) scale({sc:.2f})">'
        f'<g class="{cls}" style="animation-duration:{g_dur:.1f}s;animation-delay:{g_del:.1f}s">'
        f'<path d="M -7 1 Q -3.5 -2.8 0 0 Q 3.5 -2.8 7 1" fill="none" stroke="#f7f2eb" '
        f'stroke-width="1.35" stroke-linecap="round" class="gull-flap" '
        f'style="animation-duration:{f_dur:.2f}s;animation-delay:{f_del:.2f}s"/>'
        f"</g></g>"
        for x, y, sc, g_dur, g_del, cls, f_dur, f_del in gulls
    )


def build_dock_water_motion(is_dark: bool, is_home: bool) -> str:
    """Gentle dockside waterline slosh arcs, piling laps, and reflected hull/lantern water-sheen under both moored boats."""
    slosh_hi = "#c2e0f0" if is_dark else "#fff4df"
    slosh_lo = "#9ec4da" if is_dark else "#ffe4be"
    slosh_op = ("0.82" if is_dark else "0.86") if is_home else ("0.62" if is_dark else "0.82")
    sheen_op = ("0.74" if is_dark else "0.78") if is_home else ("0.58" if is_dark else "0.76")

    # (path_d, stroke_color, stroke_width, cls, dur, delay)
    arcs = [
        # Left moored swan-boat hull waterline & inner dock pilings
        ("M 294 556 Q 352 567 414 552", slosh_hi, 1.15, "dock-slosh-a", 5.3, -1.1),
        ("M 302 563 Q 354 573 406 560", slosh_lo, 0.95, "dock-slosh-b", 7.9, -3.7),
        ("M 268 572 Q 338 584 422 570", slosh_hi, 0.90, "dock-slosh-a", 6.7, -2.4),
        ("M 218 627 Q 286 635 352 628", slosh_lo, 0.85, "dock-slosh-b", 9.1, -5.3),
        # Right moored swan-boat hull waterline & inner dock pilings
        ("M 946 552 Q 1008 567 1068 556", slosh_hi, 1.15, "dock-slosh-b", 6.7, -1.9),
        ("M 956 560 Q 1008 573 1060 563", slosh_lo, 0.95, "dock-slosh-a", 9.1, -4.8),
        ("M 936 570 Q 1018 584 1090 572", slosh_hi, 0.90, "dock-slosh-b", 5.3, -2.9),
        ("M 1004 628 Q 1072 635 1138 627", slosh_lo, 0.85, "dock-slosh-a", 7.9, -6.1),
    ]
    arc_xml = "\n        ".join(
        f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round" '
        f'class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for d, col, sw, cls, dur, delay in arcs
    )

    # Reflected hull & deck-lantern water-sheen undulations right under both moored vessels
    # (cx, cy, rx, ry, dur, delay)
    sheens = [
        (352, 566, 56, 7.5, 5.3, -0.8),
        (348, 574, 42, 5.2, 7.9, -4.1),
        (1012, 566, 56, 7.5, 6.7, -2.3),
        (1016, 574, 42, 5.2, 9.1, -5.7),
    ]
    sheen_xml = "\n        ".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#hullSheenGrad)" '
        f'class="hull-sheen" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for cx, cy, rx, ry, dur, delay in sheens
    )

    return (
        f'<g id="dock-hull-sheen" opacity="{sheen_op}" style="mix-blend-mode:screen">\n'
        f'        {sheen_xml}\n'
        f'      </g>\n'
        f'      <g id="dock-water-slosh" opacity="{slosh_op}" style="mix-blend-mode:screen" filter="url(#blurTight)">\n'
        f'        {arc_xml}\n'
        f'      </g>'
    )


def build_beacon_water_reflections(is_dark: bool, is_home: bool) -> str:
    """Softly shifting vertical/rippling reflection streaks beneath the two lighthouse towers and quay lanterns."""
    group_op = ("0.80" if is_home else "0.56") if is_dark else ("0.34" if is_home else "0.54")
    # Synced to lighthouse-breath (5.3s/-0.7s, 6.7s/-2.9s) and quay-flicker (4.3s/-2.1s, 5.7s/-3.8s)
    # (cx, top_y, height, base_w, dur, delay, ripples)
    columns = [
        # Left lighthouse tower reflection column (x=418)
        (418, 526, 126, 20, 5.3, -0.7, [(536, 13, 1.5, 4.1, -0.6), (562, 16, 1.7, 5.9, -2.1), (594, 19, 1.8, 6.7, -3.4), (628, 15, 1.6, 7.3, -1.5)]),
        # Right lighthouse tower reflection column (x=938)
        (938, 526, 126, 20, 6.7, -2.9, [(536, 13, 1.5, 4.7, -1.3), (562, 16, 1.7, 6.1, -2.8), (594, 19, 1.8, 7.1, -4.2), (628, 15, 1.6, 5.3, -0.9)]),
        # Left inner quay lantern reflection (x=496)
        (496, 518, 64, 11, 4.3, -2.1, [(528, 8, 1.2, 3.7, -0.8), (552, 10, 1.3, 5.1, -2.5)]),
        # Right inner quay lantern reflection (x=854)
        (854, 518, 64, 11, 5.7, -3.8, [(528, 8, 1.2, 4.3, -1.7), (552, 10, 1.3, 5.9, -3.1)]),
    ]
    col_color = "#ffe49e" if is_dark else "#fff0c8"
    groups = []
    for cx, top_y, h, w, dur, delay, ripples in columns:
        rip_xml = "\n          ".join(
            f'<ellipse cx="{cx}" cy="{ry_pos}" rx="{rx}" ry="{ry}" fill="{col_color}" '
            f'class="beacon-refl-ripple" style="animation-duration:{r_dur:.1f}s;animation-delay:{r_del:.1f}s"/>'
            for ry_pos, rx, ry, r_dur, r_del in ripples
        )
        groups.append(
            f'<g class="beacon-refl-breath" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">\n'
            f'          <rect x="{cx - w // 2}" y="{top_y}" width="{w}" height="{h}" rx="{w // 2}" fill="url(#beaconReflGrad)"/>\n'
            f'          {rip_xml}\n'
            f'        </g>'
        )
    inner = "\n        ".join(groups)
    return f'<g id="beacon-water-reflections" opacity="{group_op}" style="mix-blend-mode:screen" filter="url(#blurTight)">\n        {inner}\n      </g>'


def build_stars() -> str:
    stars = [
        (140, 48, 1.1, 4.7, -0.8), (285, 76, 1.0, 6.1, -2.5), (420, 38, 1.2, 5.3, -1.4),
        (560, 64, 1.0, 6.7, -3.9), (710, 32, 1.3, 4.3, -2.1), (860, 58, 1.1, 5.9, -0.6),
        (1010, 42, 1.2, 7.1, -4.3), (1165, 74, 1.0, 5.5, -1.9), (640, 118, 0.9, 6.3, -3.2),
    ]
    return "\n      ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eef5ff" class="star-twinkle" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, r, dur, delay in stars
    )


def build_water_shimmer(is_dark: bool) -> str:
    """Subtle harbour water shimmer glints catching sunset gold or moonlit silver (Home only)."""
    c1 = "#c8e8f5" if is_dark else "#fff2d4"
    c2 = "#9ad2e8" if is_dark else "#ffdca8"
    glints = [
        (735, 446, 18, 1.3, 3.7, -0.9, c1),
        (706, 472, 24, 1.5, 4.3, -2.4, c2),
        (764, 496, 20, 1.4, 5.1, -3.1, c1),
        (686, 532, 28, 1.7, 5.9, -1.6, c2),
        (748, 566, 26, 1.6, 6.7, -4.3, c1),
        (628, 594, 22, 1.5, 7.3, -2.8, c2),
        (792, 608, 24, 1.6, 4.9, -0.5, c1),
    ]
    return "\n      ".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}" class="water-glint" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for cx, cy, rx, ry, dur, delay, col in glints
    )


def build_departing_ship(is_dark: bool, is_home: bool) -> str:
    """Gentle distant departing white Elven swan-ship sailing into the western mist."""
    sail = "#d8ebf5" if is_dark else "#fffaf0"
    sail_trim = "#6a90ad" if is_dark else "#8c6848"
    hull = "#9ec4dc" if is_dark else "#5c3b22"
    hull_rim = "#d0e6f5" if is_dark else "#3b2312"
    wake = "#a8d2e8" if is_dark else "#fff4dc"
    calm_cls = "" if is_home else ' class="calm-hide"'
    return (
        f'<g id="departing-ship"{calm_cls} transform="translate(620, 452)">\n'
        f'        <g class="ship-depart">\n'
        f'          <!-- Tiny shimmering waterline reflection -->\n'
        f'          <ellipse cx="0" cy="3.4" rx="13" ry="1.6" fill="{wake}" opacity="0.52"/>\n'
        f'          <!-- Curved swan-prowed Elven hull -->\n'
        f'          <path d="M -11 1.5 Q -3 4.2 8 1.5 Q 11 -0.6 11.5 -3.6 Q 10.2 -3.8 9.2 -1.8 Q 6 0.8 -9 0.4 Z" fill="{hull}" stroke="{hull_rim}" stroke-width="0.45"/>\n'
        f'          <!-- Graceful billowing white sail with subtle shaded edge trim -->\n'
        f'          <path d="M -1 0.5 Q 4 -7.5 1 -15.5 Q -5 -8.5 -4.5 0.5 Z" fill="{sail}" stroke="{sail_trim}" stroke-width="0.65" stroke-linejoin="round"/>\n'
        f'          <path d="M 2.5 0.5 Q 6.5 -5.2 4.5 -11.5 Q 1 -6.2 1.2 0.5 Z" fill="{sail}" stroke="{sail_trim}" stroke-width="0.55" stroke-linejoin="round" opacity="0.88"/>\n'
        f"        </g>\n"
        f"      </g>"
    )


def render_svg(b64_img: str, variant: str, surface: str) -> str:
    is_dark = variant == "dark"
    is_home = surface == "home"
    y_shift = -46 if is_home else 0

    base_bg = "#0a1319" if is_dark else "#eeeae4"
    img_filter = ' filter="url(#nightGrade)"' if is_dark else ' filter="url(#dayRichness)"'

    if is_home:
        extra_fade = '<rect x="0" y="545" width="1344" height="211" fill="url(#homeBottomFade)"/>'
        surface_grad = f"""    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="0"/>
      <stop offset="48%" stop-color="{base_bg}" stop-opacity="0.72"/>
      <stop offset="84%" stop-color="{base_bg}" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="1"/>
    </linearGradient>"""
    else:
        extra_fade = '<rect x="0" y="0" width="1344" height="756" fill="url(#chatVignette)"/>'
        surface_grad = f"""    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="{0.22 if is_dark else 0.05}"/>
      <stop offset="72%" stop-color="{base_bg}" stop-opacity="{0.34 if is_dark else 0.12}"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="{0.58 if is_dark else 0.24}"/>
    </radialGradient>"""

    if is_dark:
        beacons_xml = build_harbour_beacons()
        stars_xml = build_stars()
        beacon_op = "1" if is_home else "0.68"

        defs_mode = """    <filter id="blurTight" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>
    <filter id="nightGrade" color-interpolation-filters="sRGB">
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
    .lighthouse-breath { transform-box: fill-box; transform-origin: center; animation: lighthouseBreath 5.9s ease-in-out infinite; }
    .quay-flicker { animation: quayFlicker 5.3s ease-in-out infinite; }
    .ship-bob { animation: shipBob 5.3s ease-in-out infinite; }
    .star-twinkle { transform-box: fill-box; transform-origin: center; animation: starTwinkle 5.5s ease-in-out infinite; }"""

        mode_reduced = """.lighthouse-breath, .quay-flicker, .ship-bob { opacity: 0.86; transform: none; }
      .star-twinkle { opacity: 0.8; }"""

        mode_fx = f"""
    <!-- 2. Starlit Sky & Differentiated Harbour Beacons -->
    <g id="night-sky" style="mix-blend-mode:screen">
      {stars_xml}
    </g>
    <g id="harbour-beacons" opacity="{beacon_op}" style="mix-blend-mode:screen">
      {beacons_xml}
    </g>"""
    else:
        defs_mode = """    <filter id="blurTight" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>
    <filter id="dayRichness" color-interpolation-filters="sRGB">
      <feColorMatrix type="saturate" values="1.18" result="sat"/>
      <feComponentTransfer in="sat">
        <feFuncR type="linear" slope="0.87" intercept="-0.02"/>
        <feFuncG type="linear" slope="0.86" intercept="-0.02"/>
        <feFuncB type="linear" slope="0.87" intercept="-0.02"/>
      </feComponentTransfer>
    </filter>"""

        gulls_xml = build_gulls()
        gulls_calm_cls = "" if is_home else ' class="calm-hide"'
        mode_css = """    @keyframes gullGlideA {
      0% { transform: translate(-80px, 10px); opacity: 0; }
      14% { opacity: 0.88; }
      55% { transform: translate(110px, -16px); opacity: 0.88; }
      86% { opacity: 0.8; }
      100% { transform: translate(280px, 6px); opacity: 0; }
    }
    @keyframes gullGlideB {
      0% { transform: translate(240px, -8px); opacity: 0; }
      15% { opacity: 0.84; }
      52% { transform: translate(60px, 12px); opacity: 0.84; }
      85% { opacity: 0.76; }
      100% { transform: translate(-90px, -4px); opacity: 0; }
    }
    @keyframes gullFlap {
      0%, 100% { transform: scaleY(1); }
      22% { transform: scaleY(0.32); }
      44% { transform: scaleY(0.95); }
      66%, 88% { transform: scaleY(0.84); }
    }
    .gull-a { animation: gullGlideA 41.3s ease-in-out infinite; }
    .gull-b { animation: gullGlideB 47.9s ease-in-out infinite; }
    .gull-flap { transform-box: fill-box; transform-origin: center; animation: gullFlap 1.31s ease-in-out infinite; }"""
        mode_fx = f"""
    <!-- 2. Slow Coastal Gulls -->
    <g id="coastal-gulls"{gulls_calm_cls} opacity="0.82">
      {gulls_xml}
    </g>"""
        mode_reduced = """.gull-a { transform: translate(60px, -8px); opacity: 0.72; }
      .gull-b { transform: translate(80px, 6px); opacity: 0.68; }"""

    shimmer_xml = build_water_shimmer(is_dark)
    ship_xml = build_departing_ship(is_dark, is_home)
    shimmer_calm_cls = "" if is_home else ' class="calm-hide"'
    home_fx = f"""
    <!-- 3b. Harbour Water Shimmer Glints & Distant Departing Swan-Ship -->
    <g id="water-shimmer"{shimmer_calm_cls} style="mix-blend-mode:screen" filter="url(#blurTight)">
      {shimmer_xml}
    </g>
    {ship_xml}"""
    home_css = """    @keyframes waterGlint {
      0%, 100% { opacity: 0.08; transform: scaleX(0.75); }
      45% { opacity: 0.56; transform: scaleX(1.16); }
      75% { opacity: 0.22; transform: scaleX(0.92); }
    }
    @keyframes shipDepart {
      0% { transform: translate(0px, 0px) scale(1.0); opacity: 0; }
      12% { opacity: 0.86; }
      55% { transform: translate(38px, -28px) scale(0.76); opacity: 0.78; }
      88% { opacity: 0.42; }
      100% { transform: translate(70px, -48px) scale(0.56); opacity: 0; }
    }
    .water-glint { transform-box: fill-box; transform-origin: center; animation: waterGlint 5.1s ease-in-out infinite; }
    .ship-depart { transform-box: fill-box; transform-origin: center; animation: shipDepart 59s linear infinite -19s; }"""
    home_reduced = """.water-glint { opacity: 0.30; transform: none; }
      .ship-depart { transform: translate(32px, -22px) scale(0.76); opacity: 0.68; }"""

    dock_water_xml = build_dock_water_motion(is_dark, is_home)
    beacon_refl_xml = build_beacon_water_reflections(is_dark, is_home)
    lh_mist_xml = build_lighthouse_mist_halos(is_dark, is_home)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1344 756" preserveAspectRatio="xMidYMid slice">
  <defs>
{defs_mode}
    <radialGradient id="lighthouseMistHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{"#ffe9a8" if is_dark else "#fff4d4"}" stop-opacity="{"0.46" if is_dark else "0.44"}"/>
      <stop offset="44%" stop-color="{"#e6ad50" if is_dark else "#f2cc85"}" stop-opacity="{"0.18" if is_dark else "0.16"}"/>
      <stop offset="100%" stop-color="{"#966218" if is_dark else "#d8a65a"}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="seaMistGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{"#a4c8d8" if is_dark else "#ffeed6"}" stop-opacity="{"0.14" if is_dark else "0.22"}"/>
      <stop offset="65%" stop-color="{"#668ea6" if is_dark else "#f0d8be"}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{"#2b4a5e" if is_dark else "#d8c4b0"}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hullSheenGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{"#d4ecf8" if is_dark else "#fff4da"}" stop-opacity="{"0.30" if is_dark else "0.34"}"/>
      <stop offset="55%" stop-color="{"#9ecae0" if is_dark else "#ffdca8"}" stop-opacity="{"0.14" if is_dark else "0.16"}"/>
      <stop offset="100%" stop-color="{"#4a7a96" if is_dark else "#e8c494"}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beaconReflGrad" x1="50%" y1="0%" x2="50%" y2="100%">
      <stop offset="0%" stop-color="{"#ffe8a6" if is_dark else "#fff2cc"}" stop-opacity="{"0.42" if is_dark else "0.34"}"/>
      <stop offset="48%" stop-color="{"#e8a848" if is_dark else "#ffd68a"}" stop-opacity="{"0.20" if is_dark else "0.16"}"/>
      <stop offset="100%" stop-color="{"#8a5614" if is_dark else "#e6b468"}" stop-opacity="0"/>
    </linearGradient>
{surface_grad}
  </defs>

  <style>
    /* Gentle Harbour Sea-Mist, Ship Wakes, Dockside Water Motion, Beacon Reflections and Hull Ripples */
    @keyframes mistDrift {{
      0%, 100% {{ transform: translateX(-28px); opacity: 0.44; }}
      50% {{ transform: translateX(32px); opacity: 0.80; }}
    }}
    @keyframes wakeFlow {{
      from {{ stroke-dashoffset: 64; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes hullRipple {{
      0% {{ transform: scale(0.92); opacity: 0; }}
      25% {{ opacity: 0.28; }}
      80% {{ opacity: 0.12; }}
      100% {{ transform: scale(1.18); opacity: 0; }}
    }}
    @keyframes dockSloshA {{
      0%, 100% {{ transform: translateX(-3.5px); stroke-dashoffset: 24; opacity: 0.16; }}
      50% {{ transform: translateX(4.0px); stroke-dashoffset: 0; opacity: 0.44; }}
    }}
    @keyframes dockSloshB {{
      0%, 100% {{ transform: translateX(4.5px); stroke-dashoffset: 0; opacity: 0.18; }}
      50% {{ transform: translateX(-3.5px); stroke-dashoffset: 24; opacity: 0.40; }}
    }}
    @keyframes hullSheenUndulate {{
      0%, 100% {{ transform: translateX(-3.2px) scaleX(0.94); opacity: 0.34; }}
      50% {{ transform: translateX(3.6px) scaleX(1.07); opacity: 0.72; }}
    }}
    @keyframes beaconReflBreath {{
      0%, 100% {{ opacity: 0.54; transform: scaleX(0.94); }}
      50% {{ opacity: 0.96; transform: scaleX(1.08); }}
    }}
    @keyframes beaconReflRipple {{
      0%, 100% {{ transform: translateX(-2.6px) scaleX(0.84); opacity: 0.22; }}
      50% {{ transform: translateX(2.8px) scaleX(1.14); opacity: 0.62; }}
    }}
    @keyframes lhMistLeft {{
      0%, 100% {{ transform: translateX(-3px) scale(0.92); opacity: 0.56; }}
      50% {{ transform: translateX(7px) scale(1.09); opacity: 1.00; }}
    }}
    @keyframes lhMistRight {{
      0%, 100% {{ transform: translateX(3px) scale(0.92); opacity: 0.56; }}
      50% {{ transform: translateX(-7px) scale(1.09); opacity: 1.00; }}
    }}
{mode_css}
{home_css}
    .lh-mist-left {{ transform-origin: 0px 0px; animation: lhMistLeft 5.3s ease-in-out infinite; }}
    .lh-mist-right {{ transform-origin: 0px 0px; animation: lhMistRight 6.7s ease-in-out infinite; }}
    .wake-flow-1 {{ stroke-dasharray: 12 14 7 15 6 10; animation: wakeFlow 8.3s linear infinite; }}
    .wake-flow-2 {{ stroke-dasharray: 10 16 6 14 8 10; animation: wakeFlow 9.7s linear infinite -3.1s; }}
    .hull-ripple {{ transform-box: fill-box; transform-origin: center; animation: hullRipple 7.1s ease-out infinite; }}
    .dock-slosh-a {{ stroke-dasharray: 14 10 8 12; animation: dockSloshA 5.3s ease-in-out infinite; }}
    .dock-slosh-b {{ stroke-dasharray: 11 13 7 11; animation: dockSloshB 6.7s ease-in-out infinite; }}
    .hull-sheen {{ transform-box: fill-box; transform-origin: center; animation: hullSheenUndulate 6.7s ease-in-out infinite; }}
    .beacon-refl-breath {{ transform-box: fill-box; transform-origin: center; animation: beaconReflBreath 5.9s ease-in-out infinite; }}
    .beacon-refl-ripple {{ transform-box: fill-box; transform-origin: center; animation: beaconReflRipple 5.3s ease-in-out infinite; }}
    .mist-drift {{ animation: mistDrift 41.3s ease-in-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .mist-drift {{ opacity: 0.58; }}
      .hull-ripple {{ opacity: 0.16; }}
      .dock-slosh-a, .dock-slosh-b {{ opacity: 0.24; transform: none; }}
      .hull-sheen {{ opacity: 0.34; transform: none; }}
      .beacon-refl-breath {{ opacity: 0.65; transform: none; }}
      .beacon-refl-ripple {{ opacity: 0.36; transform: none; }}
      .lh-mist-left, .lh-mist-right {{ opacity: 0.72; transform: none; }}
      {mode_reduced}
      {home_reduced}
    }}
  </style>

  <rect width="1344" height="756" fill="{base_bg}"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Grey Havens Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"{img_filter}/>
    <!-- 1b. Soft Directional Lighthouse Mist-Halo Glow -->
    {lh_mist_xml}
    {mode_fx}

    <!-- 3. Subtle Ship Wakes, Dockside Water Motion, Beacon Reflections and Moored-Hull Ripples -->
    {beacon_refl_xml}
    {dock_water_xml}
    <g id="ship-water-fx" style="mix-blend-mode:screen" filter="url(#blurTight)">
      <!-- Central sailing swan-ship: gentle moving V-wake flowing aft (right-to-left) -->
      <path d="M 654 520 Q 598 522 505 514" fill="none" stroke="{"#c4e0f0" if is_dark else "#fff5e2"}"
            stroke-width="1.35" stroke-linecap="round" opacity="{"0.24" if is_dark else "0.32"}" class="wake-flow-1"/>
      <path d="M 650 524 Q 592 532 512 535" fill="none" stroke="{"#b0d4e8" if is_dark else "#ffe8c8"}"
            stroke-width="1.15" stroke-linecap="round" opacity="{"0.20" if is_dark else "0.26"}" class="wake-flow-2"/>
      <!-- Soft bow-wave ripple at the central ship's waterline -->
      <ellipse cx="648" cy="521" rx="14" ry="2.6" fill="none" stroke="{"#cfe6f5" if is_dark else "#fff6e5"}"
               stroke-width="0.9" class="hull-ripple" style="animation-duration:6.7s;animation-delay:-1.9s"/>
      <!-- Gentle harbour water lapping around the moored left & right swan-ships (coprime durations) -->
      <ellipse cx="352" cy="558" rx="52" ry="6.5" fill="none" stroke="{"#b4d4e6" if is_dark else "#ffeed6"}"
               stroke-width="0.95" class="hull-ripple" style="animation-duration:7.1s;animation-delay:-1.3s"/>
      <ellipse cx="352" cy="560" rx="44" ry="5.0" fill="none" stroke="{"#9ec4da" if is_dark else "#ffe4c0"}"
               stroke-width="0.8" class="hull-ripple" style="animation-duration:8.3s;animation-delay:-4.7s"/>
      <ellipse cx="1012" cy="558" rx="52" ry="6.5" fill="none" stroke="{"#b4d4e6" if is_dark else "#ffeed6"}"
               stroke-width="0.95" class="hull-ripple" style="animation-duration:7.9s;animation-delay:-2.9s"/>
      <ellipse cx="1012" cy="560" rx="44" ry="5.0" fill="none" stroke="{"#9ec4da" if is_dark else "#ffe4c0"}"
               stroke-width="0.8" class="hull-ripple" style="animation-duration:9.3s;animation-delay:-5.9s"/>
    </g>
    {home_fx}

    <!-- 4. Soft Drifting Western Sea-Mist (radial gradient feathering, no blurSoft pass) -->
    <g id="harbour-mist" style="mix-blend-mode:screen">
      <ellipse cx="680" cy="406" rx="280" ry="34" fill="url(#seaMistGrad)" class="mist-drift" style="animation-duration:31.7s;animation-delay:-7.3s"/>
      <ellipse cx="330" cy="395" rx="145" ry="26" fill="url(#seaMistGrad)" class="mist-drift" style="animation-duration:41.3s;animation-delay:-19.1s"/>
      <ellipse cx="1020" cy="395" rx="145" ry="26" fill="url(#seaMistGrad)" class="mist-drift" style="animation-duration:53.1s;animation-delay:-31.7s"/>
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
