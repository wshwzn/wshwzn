#!/usr/bin/env python3
"""Generate the Swiss-Bauhaus Pixel Poster SVG suite for wshwzn's GitHub Profile.

Produces Light & Dark paired SVGs in assets/, validates all output as strict XML,
and keeps typography, 0px architectural rules, orthogonal pixel weaves, pixel portrait
(modeled on wshwzn's orchid GitHub identicon), and 16x16 project emblems deterministic.
"""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

FONT_SANS = (
    '"Inter Tight", -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", '
    '"Noto Sans CJK SC", "Helvetica Neue", Arial, sans-serif'
)
FONT_MONO = (
    '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'
)

# ---------------------------------------------------------------------------
# 9-row monumental bold pixel display font (Swiss-Bauhaus proportions)
# ---------------------------------------------------------------------------
GLYPHS_9: dict[str, list[str]] = {
    "W": [
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
        "##.#.##",
        "#######",
        "###.###",
        "##...##",
    ],
    "S": [
        ".#####.",
        "#######",
        "##...##",
        "##.....",
        ".#####.",
        ".....##",
        "##...##",
        "#######",
        ".#####.",
    ],
    "H": [
        "##...##",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ],
    "Z": [
        "#######",
        "#######",
        "....###",
        "...###.",
        "..###..",
        ".###...",
        "###....",
        "#######",
        "#######",
    ],
    "N": [
        "##...##",
        "###..##",
        "####.##",
        "#######",
        "##.####",
        "##..###",
        "##...##",
        "##...##",
        "##...##",
    ],
    "R": [
        "######.",
        "#######",
        "##...##",
        "#######",
        "######.",
        "##..##.",
        "##...##",
        "##...##",
        "##...##",
    ],
    "A": [
        "..###..",
        ".#####.",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
    ],
    "G": [
        ".#####.",
        "#######",
        "##.....",
        "##.....",
        "##..###",
        "##..###",
        "##...##",
        "#######",
        ".#####.",
    ],
    "0": [
        ".#####.",
        "#######",
        "##...##",
        "##..###",
        "##.#.##",
        "###..##",
        "##...##",
        "#######",
        ".#####.",
    ],
    "1": [
        "..##..",
        ".###..",
        "####..",
        "..##..",
        "..##..",
        "..##..",
        "..##..",
        "######",
        "######",
    ],
    "2": [
        ".#####.",
        "#######",
        "##...##",
        "....##.",
        "..###..",
        ".###...",
        "##.....",
        "#######",
        "#######",
    ],
    "3": [
        ".#####.",
        "#######",
        "##...##",
        "...###.",
        "...###.",
        ".....##",
        "##...##",
        "#######",
        ".#####.",
    ],
    "4": [
        "....##.",
        "...###.",
        "..####.",
        ".##.##.",
        "##..##.",
        "#######",
        "#######",
        "....##.",
        "....##.",
    ],
    "8": [
        ".#####.",
        "#######",
        "##...##",
        ".#####.",
        ".#####.",
        "##...##",
        "##...##",
        "#######",
        ".#####.",
    ],
    "9": [
        ".#####.",
        "#######",
        "##...##",
        "##...##",
        "#######",
        ".######",
        ".....##",
        "#######",
        ".#####.",
    ],
    "+": [
        "......",
        "..##..",
        "..##..",
        "######",
        "######",
        "..##..",
        "..##..",
        "......",
        "......",
    ],
}


def fmt(n: float) -> str:
    s = f"{n:.1f}"
    return s[:-2] if s.endswith(".0") else s


def pixel_text_path(
    text: str, x: float, y: float, cw: float, ch: float, gap_cols: float = 2.0
) -> tuple[str, float]:
    """Build merged horizontal-run SVG path for 9-row pixel display text."""
    parts: list[str] = []
    cur_x = x
    for idx, ch_char in enumerate(text):
        glyph = GLYPHS_9[ch_char]
        cols = len(glyph[0])
        for r, row in enumerate(glyph):
            c = 0
            while c < cols:
                if row[c] == "#":
                    start = c
                    while c < cols and row[c] == "#":
                        c += 1
                    rx = cur_x + start * cw
                    ry = y + r * ch
                    rw = (c - start) * cw
                    parts.append(f"M{rx:.1f} {ry:.1f}h{rw:.1f}v{ch:.1f}h-{rw:.1f}z")
                else:
                    c += 1
        cur_x += cols * cw
        if idx < len(text) - 1:
            cur_x += gap_cols * cw
    return "".join(parts), cur_x - x


def grid_to_paths(
    grid: list[str],
    palette: dict[str, str],
    ox: float,
    oy: float,
    px: float,
) -> str:
    """Convert a character pixel-art grid into color-grouped crisp SVG <path> elements."""
    by_color: dict[str, list[str]] = {}
    for r, row in enumerate(grid):
        c = 0
        n = len(row)
        while c < n:
            sym = row[c]
            if sym != "." and sym in palette:
                start = c
                while c < n and row[c] == sym:
                    c += 1
                rx = ox + start * px
                ry = oy + r * px
                rw = (c - start) * px
                by_color.setdefault(palette[sym], []).append(
                    f"M{fmt(rx)} {fmt(ry)}h{fmt(rw)}v{fmt(px)}h-{fmt(rw)}z"
                )
            else:
                c += 1
    out = []
    for color, segs in by_color.items():
        out.append(f'<path fill="{color}" d="{"".join(segs)}"/>')
    return '<g shape-rendering="crispEdges">' + "".join(out) + "</g>"


# ---------------------------------------------------------------------------
# Orthogonal Bauhaus Pixel Weaves (6x6 cell grid, horizontal-run merged)
# ---------------------------------------------------------------------------
def weave_svg(
    kind: str, x: int, y: int, w: int, h: int, bg: str, fg: str, cell: int = 6
) -> str:
    """Generate crisp orthogonal pixel weave pattern (plus, cross, tartan, basket)."""
    cols = (w + cell - 1) // cell
    rows = (h + cell - 1) // cell

    def hit(r: int, c: int) -> bool:
        if kind == "plus":
            rm, cm = r % 6, c % 6
            in_a = (rm == 1 and cm in (0, 1, 2)) or (cm == 1 and rm in (0, 1, 2))
            in_b = (rm == 4 and cm in (3, 4, 5)) or (cm == 4 and rm in (3, 4, 5))
            return in_a or in_b
        if kind == "cross":
            return (r % 4 == 1) or (c % 4 == 1)
        if kind == "tartan":
            rm, cm = r % 4, c % 4
            if rm == 0:
                return cm in (2, 3)
            if rm == 1:
                return cm in (1, 2, 3)
            return cm in (0, 1)
        if kind == "basket":
            rm, cm = r % 8, c % 8
            if rm in (0, 2):
                return cm in (0, 1, 2, 3, 4, 6)
            if rm in (1, 3):
                return cm in (4, 6)
            if rm in (4, 6):
                return cm in (0, 2, 4, 5, 6, 7)
            return cm in (0, 2)
        raise ValueError(f"Unknown weave: {kind}")

    segs: list[str] = []
    for r in range(rows):
        ry = y + r * cell
        rh = min(cell, y + h - ry)
        c = 0
        while c < cols:
            if hit(r, c):
                start = c
                while c < cols and hit(r, c):
                    c += 1
                rx = x + start * cell
                rw = min((c - start) * cell, x + w - rx)
                segs.append(f"M{rx} {ry}h{rw}v{rh}h-{rw}z")
            else:
                c += 1
    return (
        f'<g shape-rendering="crispEdges">'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>'
        f'<path fill="{fg}" d="{"".join(segs)}"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 28x28 Bauhaus Pixel Portrait of wshwzn's Real GitHub Avatar
# Exact 5x5 identicon silhouette (##.## / ..... / #.#.# / .###. / #####) in
# authentic Orchid Violet (#BC5CC9) with crisp Bauhaus beveling & blinking eyes
# ---------------------------------------------------------------------------
AVATAR_PALETTE = {
    "K": "#1E1529",  # deep plum-ink outline
    "P": "#BC5CC9",  # exact GitHub avatar orchid violet
    "L": "#E3A6ED",  # crisp top-left highlight bevel
    "D": "#8A3596",  # bottom-right Bauhaus depth shade
    "W": "#FFFFFF",  # crisp eye specular highlight
    "E": "#231230",  # deep iris inside upper blocks
    "G": "#7C3AED",  # electric violet eye glow
    "M": "#F0EAF5",  # soft gallery micro-grid accent
}

# Scale: 5x5 identicon blocks rendered at 4x4 core cells inside 1px outline = 22x22
# Centered at cols 4..23, rows 4..23 (mathematically symmetrical with 1px outline)
def build_wshwzn_avatar_grids() -> tuple[list[str], list[str]]:
    """Build mathematically symmetric 28x28 Bauhaus pixel art of wshwzn's identicon."""
    identicon = [
        "##.##",
        ".....",
        "#.#.#",
        ".###.",
        "#####",
    ]
    # Expand each cell to 4x4 pixels starting at offset (4, 4) -> occupies [4..23] x [4..23]
    filled = [[False] * 28 for _ in range(28)]
    for ir in range(5):
        for ic in range(5):
            if identicon[ir][ic] == "#":
                for dr in range(4):
                    for dc in range(4):
                        filled[4 + ir * 4 + dr][4 + ic * 4 + dc] = True

    def make_grid(blink_closed: bool) -> list[str]:
        g = [["."] * 28 for _ in range(28)]
        # Crisp 1px Bauhaus ink outline around every filled pixel (4-neighbor + corners)
        for r in range(28):
            for c in range(28):
                if filled[r][c]:
                    g[r][c] = "P"
                else:
                    adj = False
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < 28 and 0 <= nc < 28 and filled[nr][nc]:
                                adj = True
                                break
                        if adj:
                            break
                    if adj:
                        g[r][c] = "K"

        # Subtle Bauhaus top-left light bevel & bottom-right shadow inside filled pixels
        for r in range(4, 24):
            for c in range(4, 24):
                if not filled[r][c]:
                    continue
                top_empty = not filled[r - 1][c]
                left_empty = not filled[r][c - 1]
                bot_empty = not filled[r + 1][c]
                right_empty = not filled[r][c + 1]
                if bot_empty or right_empty:
                    g[r][c] = "D"
                if top_empty or left_empty:
                    g[r][c] = "L"

        # Add gentle blinking eyes inside the two upper horizontal blocks (r=4..7, c=4..11 and c=16..23)
        # Left eye centered at c=7..8, r=5..6; Right eye mirrored at c=19..20, r=5..6
        if not blink_closed:
            # Left eye (2x2 crisp pixel eye with white catchlight)
            g[5][7] = "W"
            g[5][8] = "E"
            g[6][7] = "G"
            g[6][8] = "E"
            # Right eye (mirrored catchlight on top-left for consistent lighting)
            g[5][19] = "W"
            g[5][20] = "E"
            g[6][19] = "G"
            g[6][20] = "E"
        else:
            # Soft closed blink bar across middle of upper blocks
            for c in (6, 7, 8, 9, 18, 19, 20, 21):
                g[6][c] = "K"

        return ["".join(row) for row in g]

    return make_grid(False), make_grid(True)


AVATAR_OPEN, AVATAR_CLOSED = build_wshwzn_avatar_grids()
assert len(AVATAR_OPEN) == 28 and all(len(r) == 28 for r in AVATAR_OPEN)
assert len(AVATAR_CLOSED) == 28 and all(len(r) == 28 for r in AVATAR_CLOSED)

# ---------------------------------------------------------------------------
# 16x16 Bespoke Bauhaus Pixel Emblems for wshwzn's 4 Flagship Project Cards
# ---------------------------------------------------------------------------
# 01: chat-demo-cloud — cloud-synced AI chat bubble + server stack
EMBLEM_CHAT_PAL = {
    "W": "#FFFFFF",
    "B": "#5393F5",
    "C": "#38BDF8",
    "K": "#0A0A0A",
}
EMBLEM_CHAT = [
    "................",
    ".....BBBBBB.....",
    "...BBBBBBBBBB...",
    "..BBBBWWWWBBBB..",
    ".BBBBWWWWWWBBBB.",
    ".BBWWCWWCWWCWBB.",
    ".BBBBWWWWWWBBBB.",
    "..BBBBWWWWBBBB..",
    "....BBBBBBBBB...",
    "......BB........",
    "..WWWWWWWWWWWW..",
    "..WCCWWWWWWWW...",
    "................",
    "..WWWWWWWWWWWW..",
    "..WBBWWWWWWWW...",
    "................",
]

# 02: helpdesk-agent — enterprise RAG document index + orchid search node
EMBLEM_RAG_PAL = {
    "W": "#FFFFFF",
    "P": "#D98CE6",
    "V": "#BC5CC9",
    "Y": "#F5B700",
}
EMBLEM_RAG = [
    "................",
    "..WWWWWWWWWW....",
    "..W........W....",
    "..W.PPPPPP.W....",
    "..W........W....",
    "..W.WWWWW..W....",
    "..W.......VVV...",
    "..W.WWWW.VVYVV..",
    "..W......VYYYV..",
    "..W.WW...VVYVV..",
    "..W.......VVVV..",
    "..W........VVVV.",
    "..WWWWWWWW..VVV.",
    ".............VV.",
    "................",
    "................",
]

# 03: voxel-lego-island — 3D LEGO brick with studs + voxel palm & sea wave
EMBLEM_LEGO_PAL = {
    "W": "#FFFFFF",
    "Y": "#F5B700",
    "O": "#DE7E12",
    "G": "#22C98A",
    "C": "#38BDF8",
    "R": "#E45847",
}
EMBLEM_LEGO = [
    ".........GGG....",
    ".......GGGGGGG..",
    "........GGOGG...",
    "..........O.....",
    "...RR....RO.....",
    "..RRRR..RRRR....",
    ".YYYYYYYYYYYYYY.",
    ".YYYYYYYYYYYYYY.",
    ".YYWWYYYYWWYYYY.",
    ".YYYYYYYYYYYYYY.",
    ".OOOOOOOOOOOOOO.",
    ".OOOOOOOOOOOOOO.",
    "................",
    ".CCC..CCCC..CCC.",
    "..CCCCCC..CCCC..",
    "................",
]

# 04: forest-cabin — procedural woodland cabin with warm lantern window & pines
EMBLEM_CABIN_PAL = {
    "W": "#FFFFFF",
    "G": "#22C98A",
    "D": "#15803D",
    "Y": "#F5B700",
    "B": "#C2783A",
    "S": "#94A3B8",
}
EMBLEM_CABIN = [
    "...........SS...",
    "..........S.....",
    "..G......WW.....",
    ".GGG...WWWWWW...",
    ".GGG..WWWWWWWW..",
    "GGGGGWWWWWWWWWW.",
    "..D..WBBBBBBBBW.",
    "..D..WBYYBBYYBW.",
    ".....WBYYBBYYBW.",
    ".....WBBBBBBBBW.",
    ".....WBBBWWBBBW.",
    ".....WBBBWWBBBW.",
    ".....WBBBWWBBBW.",
    ".GGGGGGGGGGGGGG.",
    ".DDDDDDDDDDDDDD.",
    "................",
]

for name, grid in [
    ("chat-demo-cloud", EMBLEM_CHAT),
    ("helpdesk-agent", EMBLEM_RAG),
    ("voxel-lego-island", EMBLEM_LEGO),
    ("forest-cabin", EMBLEM_CABIN),
]:
    assert len(grid) == 16 and all(len(r) == 16 for r in grid), f"Bad emblem: {name}"


# ---------------------------------------------------------------------------
# Theme palettes (Light warm paper & Dark deep slate-ink, Orchid Violet accent)
# ---------------------------------------------------------------------------
THEMES = {
    "light": {
        "bg": "#FAF9F5",
        "card_bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "border": "#0A0A0A",
        "rule_soft": "#D4D4D8",
        "text": "#0A0A0A",
        "text_sub": "#3F3F46",
        "text_muted": "#71717A",
        "hero_weave_bg": "#E3B8EC",
        "hero_weave_fg": "#BC5CC9",
        "portrait_bg": "#FFFDF8",
        "portrait_shadow": "#0A0A0A",
        "btn_primary_bg": "#0A0A0A",
        "btn_primary_fg": "#FFFFFF",
        "btn_primary_dot": "#D98CE6",
        "btn_primary_border": "#0A0A0A",
        "btn_bg": "#FFFFFF",
        "btn_border": "#0A0A0A",
        "accent": "#A33FB0",
    },
    "dark": {
        "bg": "#101115",
        "card_bg": "#101115",
        "surface": "#16181F",
        "border": "#2E313D",
        "rule_soft": "#232631",
        "text": "#F4F4F6",
        "text_sub": "#B4B6C2",
        "text_muted": "#7C8091",
        "hero_weave_bg": "#24162D",
        "hero_weave_fg": "#472559",
        "portrait_bg": "#181A22",
        "portrait_shadow": "#0A0A0A",
        "btn_primary_bg": "#D98CE6",
        "btn_primary_fg": "#0A0A0A",
        "btn_primary_dot": "#0A0A0A",
        "btn_primary_border": "#2E313D",
        "btn_bg": "#14161C",
        "btn_border": "#2E313D",
        "accent": "#D98CE6",
    },
}


# ---------------------------------------------------------------------------
# SVG Builders
# ---------------------------------------------------------------------------
def build_hero(mode: str) -> str:
    t = THEMES[mode]
    mini_mark, _ = pixel_text_path("WSHWZN", 20.0, 11.0, 1.85, 1.6, gap_cols=2.0)
    big_mark, _ = pixel_text_path("WSHWZN", 24.0, 106.0, 10.25, 6.8, gap_cols=2.0)
    right_weave = weave_svg(
        "plus", 589, 37, 256, 193, t["hero_weave_bg"], t["hero_weave_fg"], cell=6
    )

    # Portrait 28x28 at 4px per cell = 112x112 centered horizontally in 142x142 frame (x=646.5..788.5)
    portrait_open = grid_to_paths(AVATAR_OPEN, AVATAR_PALETTE, 662, 68, 4)
    portrait_closed = grid_to_paths(AVATAR_CLOSED, AVATAR_PALETTE, 662, 68, 4)

    # Bottom 4-column metric bar (4 equal columns across 846px)
    metrics = [
        (t["accent"], "04", "Flagship Builds", "AI · RAG · 3D · Full-Stack"),
        ("#2370E8", "09", "Public Repos", "Java · TypeScript · JS · C++"),
        ("#2BA676", "04", "Live Web Demos", "GitHub Pages · Three.js"),
        ("#F5B700", "RAG", "Core Focus", "Spring AI · React · WebGL"),
    ]
    col_starts = [0, 212, 423, 634]
    metric_lines: list[str] = []
    for idx, (dot_color, val, label, sub) in enumerate(metrics):
        cx = col_starts[idx]
        if idx > 0:
            metric_lines.append(
                f'  <line x1="{cx + 0.5}" y1="230.5" x2="{cx + 0.5}" y2="293.5" stroke="{t["border"]}" stroke-width="1"/>'
            )
        pad_x = cx + 16
        metric_lines.append(
            f'  <rect x="{pad_x}" y="242" width="6" height="6" fill="{dot_color}" shape-rendering="crispEdges"/>'
        )
        m_path, m_w = pixel_text_path(val, float(pad_x), 254.0, 2.35, 2.6, gap_cols=1.2)
        metric_lines.append(
            f'  <path fill="{t["text"]}" shape-rendering="crispEdges" d="{m_path}"/>'
        )
        tx = int(round(pad_x + m_w + 10))
        metric_lines.append(
            f'  <text x="{tx}" y="263" font-family=\'{FONT_SANS}\' font-size="11.5" font-weight="700" fill="{t["text"]}">{label}</text>'
        )
        metric_lines.append(
            f'  <text x="{tx}" y="277" font-family=\'{FONT_SANS}\' font-size="10" fill="{t["text_muted"]}">{sub}</text>'
        )

    metrics_block = "\n".join(metric_lines)

    # Top-right profile pill inside x=589..845 (right edge at 830.5, width 130)
    pill_x, pill_w = 700.5, 130

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="294" viewBox="0 0 846 294" role="img" aria-label="wshwzn — Full-Stack AI Systems, Enterprise RAG &amp; Real-Time 3D Web">
  <title>wshwzn — Full-Stack AI Systems &amp; 3D Web Developer</title>
  <style>
    @keyframes avatarBlinkOpen {{
      0%, 92%, 97%, 100% {{ opacity: 1; }}
      93%, 96% {{ opacity: 0; }}
    }}
    @keyframes avatarBlinkClosed {{
      0%, 92%, 97%, 100% {{ opacity: 0; }}
      93%, 96% {{ opacity: 1; }}
    }}
    @keyframes calmCursor {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.15; }}
    }}
    .avatar-open {{ animation: avatarBlinkOpen 5.2s steps(1, end) infinite; }}
    .avatar-closed {{ opacity: 0; animation: avatarBlinkClosed 5.2s steps(1, end) infinite; }}
    .cursor {{ animation: calmCursor 1.4s steps(1, end) infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .avatar-open, .avatar-closed, .cursor {{ animation: none !important; }}
    }}
  </style>

  <!-- Base Poster Surface (0px crisp Swiss corners) -->
  <rect x="0.5" y="0.5" width="845" height="293" fill="{t["bg"]}"/>

  <!-- Right Bauhaus Pixel Weave Field -->
  {right_weave}

  <!-- Structural Grid Rules -->
  <rect x="0.5" y="0.5" width="845" height="293" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="0.5" y1="36.5" x2="845.5" y2="36.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="588.5" y1="36.5" x2="588.5" y2="230.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="0.5" y1="230.5" x2="845.5" y2="230.5" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top Masthead Bar -->
  <path fill="{t["text"]}" shape-rendering="crispEdges" d="{mini_mark}"/>
  <text x="132" y="22.5" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">(full-stack · AI · 3D web)</text>
  <text x="572" y="22.5" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="{t["text_sub"]}">(Java 21 · TS · Three.js)</text>

  <rect x="{pill_x}" y="8.5" width="{pill_w}" height="20" fill="{t["bg"] if mode == "dark" else "#FFFFFF"}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="{int(pill_x + 8.5)}" y="15" width="7" height="7" fill="{t["accent"]}" shape-rendering="crispEdges"/>
  <text x="{int(pill_x + 21.5)}" y="22" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="{t["text"]}">github.com/wshwzn</text>

  <!-- Left Poster Lockup -->
  <text x="24" y="62" font-family='{FONT_SANS}' font-size="14" font-weight="600" fill="{t["text"]}">Full-Stack AI Systems · Enterprise RAG · Real-Time 3D Web</text>
  <text x="24" y="82" font-family='{FONT_SANS}' font-size="13" fill="{t["text_sub"]}">Java 21 · Spring Boot · TypeScript · Three.js  —  Self-hosted apps &amp; WebGL worlds</text>

  <!-- Monumental 9-Row Pixel Display Wordmark -->
  <path fill="{t["text"]}" shape-rendering="crispEdges" d="{big_mark}"/>

  <!-- Crisp Terminal / Bio Box -->
  <rect x="24.5" y="186.5" width="538" height="28" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="36" y="204.5" font-family='{FONT_MONO}' font-size="11.5" fill="{t["text"]}"><tspan fill="{t["accent"]}" font-weight="700">$</tspan> building self-hosted AI chats, RAG backends &amp; 3D worlds</text>
  <rect class="cursor" x="401" y="194" width="7" height="13" fill="{t["text"]}" shape-rendering="crispEdges"/>

  <!-- Framed Bauhaus Pixel Avatar Portrait on Right -->
  <rect x="650" y="62" width="142" height="142" fill="{t["portrait_shadow"]}" shape-rendering="crispEdges"/>
  <rect x="646.5" y="58.5" width="142" height="142" fill="{t["portrait_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <g class="avatar-open">{portrait_open}</g>
  <g class="avatar-closed">{portrait_closed}</g>
  <text x="654" y="194" font-family='{FONT_MONO}' font-size="9.5" fill="{t["text_muted"]}">(@wshwzn)</text>
  <rect x="775" y="187" width="6" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>

  <!-- Bottom 4-Column Metric Bar -->
{metrics_block}
</svg>
"""


def build_button_primary(mode: str, label: str, width: int, aria: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="30" viewBox="0 0 {width} 30" role="img" aria-label="{aria}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" fill="{t["btn_primary_bg"]}" stroke="{t["btn_primary_border"]}" stroke-width="1"/>
  <rect x="11" y="12" width="6" height="6" fill="{t["btn_primary_dot"]}" shape-rendering="crispEdges"/>
  <text x="24" y="19" font-family='{FONT_MONO}' font-size="11.5" font-weight="700" fill="{t["btn_primary_fg"]}">{label} &#8599;</text>
</svg>
"""


def build_button_secondary(
    mode: str, tag: str, label: str, width: int, aria: str
) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="30" viewBox="0 0 {width} 30" role="img" aria-label="{aria}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" fill="{t["btn_bg"]}" stroke="{t["btn_border"]}" stroke-width="1"/>
  <text x="11" y="19" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">({tag}) <tspan font-family='{FONT_SANS}' font-size="12" font-weight="600" fill="{t["text"]}">{label}</tspan></text>
  <text x="{width - 10}" y="19" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">&#8599;</text>
</svg>
"""


def build_section_header(
    mode: str,
    tag: str,
    title: str,
    right_note: str,
    accent: str,
    title_x: int,
) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="34" viewBox="0 0 846 34" role="img" aria-label="{title}">
  <line x1="0" y1="6.5" x2="846" y2="6.5" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="0" y="17" width="7" height="7" fill="{accent}" stroke="{t["border"]}" stroke-width="0.8" shape-rendering="crispEdges"/>
  <text x="15" y="25" font-family='{FONT_MONO}' font-size="11.5" font-weight="600" fill="{t["text_muted"]}">({tag})</text>
  <text x="{title_x}" y="25" font-family='{FONT_SANS}' font-size="14" font-weight="700" fill="{t["text"]}">{title}</text>
  <text x="846" y="25" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">({right_note})</text>
</svg>
"""


def build_card(
    mode: str,
    *,
    title: str,
    category: str,
    pill_w: int,
    link_label: str,
    line1: str,
    line2: str,
    spec: str,
    weave_kind: str,
    weave_light: tuple[str, str],
    weave_dark: tuple[str, str],
    dot_light: str,
    dot_dark: str,
    emblem_grid: list[str],
    emblem_pal: dict[str, str],
) -> str:
    t = THEMES[mode]
    wbg, wfg = weave_light if mode == "light" else weave_dark
    dot = dot_light if mode == "light" else dot_dark
    weave = weave_svg(weave_kind, 1, 1, 415, 54, wbg, wfg, cell=6)
    emblem = grid_to_paths(emblem_grid, emblem_pal, 363.0, 7.0, 2.5)
    aria = f"{title} — {category.split(') ', 1)[-1]}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="417" height="194" viewBox="0 0 417 194" role="img" aria-label="{aria}">
  <title>{aria}</title>
  <rect x="0.5" y="0.5" width="416" height="193" fill="{t["card_bg"]}"/>
  {weave}
  <line x1="0.5" y1="54.5" x2="416.5" y2="54.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="18" y1="154.5" x2="399" y2="154.5" stroke="{t["rule_soft"]}" stroke-width="1"/>
  <rect x="0.5" y="0.5" width="416" height="193" fill="none" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top Left Index Pill on Weave Band -->
  <rect x="16" y="16" width="{pill_w}" height="22" fill="#0A0A0A"/>
  <text x="24" y="30.5" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="#FFFFFF">{category}</text>

  <!-- Top Right Framed 16x16 Bauhaus Pixel Emblem -->
  <rect x="361" y="5" width="44" height="44" fill="#0A0A0A"/>
  {emblem}

  <!-- Project Title & Crisp Two-Line Copy -->
  <text x="18" y="84" font-family='{FONT_SANS}' font-size="20" font-weight="800" letter-spacing="-0.4" fill="{t["text"]}">{title}</text>
  <text x="399" y="82" text-anchor="end" font-family='{FONT_MONO}' font-size="11" font-weight="600" fill="{t["text_sub"]}">{link_label} &#8599;</text>

  <text x="18" y="110" font-family='{FONT_SANS}' font-size="12.5" fill="{t["text_sub"]}">{line1}</text>
  <text x="18" y="129" font-family='{FONT_SANS}' font-size="12.5" fill="{t["text_sub"]}">{line2}</text>

  <!-- Bottom Spec Strip -->
  <rect x="18" y="169" width="6" height="6" fill="{dot}" stroke="#0A0A0A" stroke-width="0.6" shape-rendering="crispEdges"/>
  <text x="31" y="176" font-family='{FONT_MONO}' font-size="10.5" fill="{t["text_muted"]}">{spec}</text>
  <text x="399" y="176" text-anchor="end" font-family='{FONT_MONO}' font-size="12" font-weight="700" fill="{t["text"]}">&#8594;</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    files: dict[str, str] = {}

    for mode in ("light", "dark"):
        t = THEMES[mode]
        files[f"hero-{mode}.svg"] = build_hero(mode)

        files[f"btn-lego-{mode}.svg"] = build_button_primary(
            mode, "Voxel LEGO 3D", 142, "live Voxel LEGO 3D demo"
        )
        files[f"btn-cabin-{mode}.svg"] = build_button_secondary(
            mode, "3d", "Forest Cabin", 144, "3d Forest Cabin live scene"
        )
        files[f"btn-chat-{mode}.svg"] = build_button_secondary(
            mode, "ai", "chat-demo-cloud", 166, "ai chat-demo-cloud repository"
        )
        files[f"btn-github-{mode}.svg"] = build_button_secondary(
            mode, "github", "@wshwzn", 144, "github @wshwzn"
        )

        files[f"sec-work-{mode}.svg"] = build_section_header(
            mode,
            "projects",
            "Selected AI Systems &amp; 3D Web Worlds",
            "04 flagship repos",
            t["accent"],
            94,
        )
        files[f"sec-activity-{mode}.svg"] = build_section_header(
            mode,
            "activity",
            "Contribution Rhythm",
            "auto-updated daily",
            "#2BA676",
            94,
        )

        files[f"card-chat-{mode}.svg"] = build_card(
            mode,
            title="chat-demo-cloud",
            category="(01) Self-Hosted AI Chat",
            pill_w=154,
            link_label="wshwzn/chat-demo-cloud",
            line1="Self-hosted DeepSeek chat-demo with Spring Boot + MySQL",
            line2="cloud sync, attachment API, full-text search &amp; Android APK.",
            spec="TypeScript · React 18 · Spring Boot · MySQL · 1 ★",
            weave_kind="cross",
            weave_light=("#2370E8", "#5393F5"),
            weave_dark=("#1D4ED8", "#3B82F6"),
            dot_light="#2370E8",
            dot_dark="#1D4ED8",
            emblem_grid=EMBLEM_CHAT,
            emblem_pal=EMBLEM_CHAT_PAL,
        )
        files[f"card-helpdesk-{mode}.svg"] = build_card(
            mode,
            title="helpdesk-agent",
            category="(02) Enterprise RAG",
            pill_w=128,
            link_label="wshwzn/helpdesk-agent",
            line1="Enterprise knowledge Q&amp;A backend with hybrid vector search,",
            line2="version-scoped filtering, citation trace &amp; semantic review.",
            spec="Java 21 · Spring Boot 3.5 · Spring AI · ES 9 · MySQL",
            weave_kind="plus",
            weave_light=("#E3B8EC", "#BC5CC9"),
            weave_dark=("#B05CC0", "#8A3B99"),
            dot_light="#BC5CC9",
            dot_dark="#D98CE6",
            emblem_grid=EMBLEM_RAG,
            emblem_pal=EMBLEM_RAG_PAL,
        )
        files[f"card-lego-{mode}.svg"] = build_card(
            mode,
            title="voxel-lego-island",
            category="(03) 3D Voxel Sandbox",
            pill_w=142,
            link_label="Live 3D Demo",
            line1="Open-world 3D Voxel LEGO archipelago with 4 islands, coaster,",
            line2="seaplane &amp; boat controls, physics cannon &amp; brick builder.",
            spec="JavaScript · Three.js · WebGL · GitHub Pages",
            weave_kind="basket",
            weave_light=("#F5B700", "#DE7E12"),
            weave_dark=("#D99B00", "#B45309"),
            dot_light="#F5B700",
            dot_dark="#D99B00",
            emblem_grid=EMBLEM_LEGO,
            emblem_pal=EMBLEM_LEGO_PAL,
        )
        files[f"card-cabin-{mode}.svg"] = build_card(
            mode,
            title="forest-cabin",
            category="(04) Procedural 3D",
            pill_w=124,
            link_label="Live 3D Demo",
            line1="Real-time 3D woodland cabin built purely in code — dusk sky,",
            line2="volumetric mist, fireflies &amp; procedural ambient audio.",
            spec="JavaScript · Three.js · Zero Textures · GitHub Pages",
            weave_kind="tartan",
            weave_light=("#2BA676", "#2370E8"),
            weave_dark=("#1E825C", "#1D4ED8"),
            dot_light="#2BA676",
            dot_dark="#1E825C",
            emblem_grid=EMBLEM_CABIN,
            emblem_pal=EMBLEM_CABIN_PAL,
        )

    for fname, content in files.items():
        # Strict XML validation before writing
        ET.fromstring(content)
        (ASSETS / fname).write_text(content, encoding="utf-8", newline="\n")

    print(f"Generated and XML-validated {len(files)} SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
