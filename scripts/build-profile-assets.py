#!/usr/bin/env python3
"""Builds the banner and buttons that profile/README.md shows, each in a light and a dark variant.

Run it from anywhere after changing their text or colors:

    python3 scripts/build-profile-assets.py

It writes profile/assets/<name>-light.svg and <name>-dark.svg. The README picks the variant that matches the
viewer's theme with <picture>. Only the standard library is used.

The look follows opustock.com (docs/design.md in Opustock/opustock): the "Paper" ground, frosted glass panels over
soft ink-blue light, a light, tightly tracked headline, and the hero's editor window that lists the live apps as
code. The site has no dark theme. The dark variant here sits on GitHub's dark page and borrows the "Ink Night"
colors that docs/design.md keeps on record. GitHub draws SVG text with the viewer's own fonts, so Plus Jakarta Sans
and JetBrains Mono fall back to the system sans and mono. Text inside an SVG doesn't wrap: every line is set by
hand, so keep lines about as long as they are now.

Copy follows the site's rules: English, plain and checkable, no emoji, em dashes, exclamation marks or hype words,
and only what is live.
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "profile" / "assets"

# Light is the site's "Paper" palette. Dark is "Ink Night" (docs/design.md), on GitHub's dark page.
# `hair` is the color of hairlines and soft fills: ink on Paper, white at night.
THEMES = {
    "light": {
        "page": "#f3f4f8", "text": "#0e1120", "text2": "#474d63", "text3": "#575d73", "hair": "#0e1120",
        "line": 0.09, "line2": 0.14, "frame": 0.10, "glass": 0.55, "glass2": 0.7, "glass_edge": 0.9,
        "glass_hi": 0.95, "chip": 0.75, "dots": 0.12, "accent": "#2f45c8", "live": "#0f7340",
        "glow_top": ("#788cff", 0.3), "glow_hero": ("#2f45c8", 0.2, 0.07), "shadow": ("#18205a", 0.28),
        "key": "#2f45c8", "str": "#1f2a6b", "com": "#666c82", "ln": "#a3a8b8",
        "ring": "#0e1120", "cursor": "#2f45c8", "ms_brackets": "#111111", "ms_slash": "#2f45c8",
        "primary": "#0e1120", "primary_text": "#ffffff", "button": "#ffffff", "button_line": 0.14,
    },
    "dark": {
        "page": "#0b0d16", "text": "#eceef6", "text2": "#a6acc2", "text3": "#9097ae", "hair": "#ffffff",
        "line": 0.10, "line2": 0.14, "frame": 0.12, "glass": 0.045, "glass2": 0.06, "glass_edge": 0.10,
        "glass_hi": 0.14, "chip": 0.08, "dots": 0.18, "accent": "#6b7ff0", "live": "#3ecf8e",
        "glow_top": ("#788cff", 0.16), "glow_hero": ("#2f45c8", 0.5, 0.14), "shadow": ("#000000", 0.55),
        "key": "#8d9bff", "str": "#c8cef2", "com": "#9097ae", "ln": "#4d546c",
        "ring": "#ffffff", "cursor": "#6b7ff0", "ms_brackets": "#eceef6", "ms_slash": "#6b7ff0",
        "primary": "#f2f3f8", "primary_text": "#0e1120", "button": "#161b22", "button_line": 0.16,
    },
}

SANS = '"Plus Jakarta Sans",-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'
MONO = '"JetBrains Mono",ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace'
BASE_CSS = (
    f"text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)

# Helvetica/Arial advance widths (1/1000 em): a safe upper bound for the system sans fonts.
_W = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?@", [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584,
          278, 333, 278, 278] + [556] * 10 + [278, 278, 584, 584, 584, 556, 1015]))
_W.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722,
          778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611]))
_W.update(zip("abcdefghijklmnopqrstuvwxyz", [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556,
          556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500]))
_W.update({"·": 278})


def width(text, size, *, bold=False, mono=False, spacing=0.0):
    """Estimated rendered width of a line of text, in SVG units."""
    if mono:
        base = 0.6 * size * len(text)
    else:
        base = sum(_W.get(ch, 556) for ch in text) / 1000 * size * (1.07 if bold else 1.0)
    return base + spacing * len(text)


def svg(w, h, label, body, defs="", css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
        f"<style>{BASE_CSS}{css}</style><defs>{defs}</defs>{body}</svg>\n"
    )


def text(x, y, content, *, size, fill, weight=None, cls=None, spacing=None, anchor=None, extra=""):
    attrs = [f'x="{x:g}"', f'y="{y:g}"', f'font-size="{size:g}"', f'fill="{fill}"']
    if cls:
        attrs.append(f'class="{cls}"')
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if spacing is not None:
        attrs.append(f'letter-spacing="{spacing:g}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if extra:
        attrs.append(extra)
    return f'<text {" ".join(attrs)}>{content}</text>'


# ------------------------------------------------------------------------------------------------- marks


def mark(t, x, y, size):
    """Opustock's mark, "Prompt": an O followed by a cursor (design/logo.svg, a 640-unit square from 192 to 832)."""
    k = size / 640
    return (f'<g transform="translate({x:g} {y:g}) scale({k:.5f}) translate(-192 -192)">'
            f'<circle cx="448" cy="448" r="196" fill="none" stroke="{t["ring"]}" stroke-width="120"/>'
            f'<rect x="656" y="712" width="176" height="120" rx="60" fill="{t["cursor"]}"/></g>')


def microstock_mark(t, x, y, size):
    """Microstock AI's ( / ), from that app's own favicon, on the same 640-unit square."""
    k = size / 640
    return (f'<g transform="translate({x:g} {y:g}) scale({k:.5f}) translate(-192 -192)">'
            f'<path fill="{t["ms_brackets"]}" d="M463.71 260.6A256 256 0 0 0 355.82 714.84L389.82 571.72A136 136 0 0 '
            f'1 429.72 403.72Z"/><path fill="{t["ms_brackets"]}" d="M560.29 763.4A256 256 0 0 0 668.18 309.16L634.18 '
            f'452.28A136 136 0 0 1 594.28 620.28Z"/><path fill="{t["ms_slash"]}" d="M528 192h120L496 832H376Z"/></g>')


# The site's line icons, on a 24-unit grid (src/components/Icon.astro).
ICONS = {
    "arrow": '<path d="M7 17 17 7"/><path d="M8 7h9v9"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7.5 8 6 8-6"/>',
    "pin": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
}


def icon(name, x, y, size, color, stroke=2.0):
    """A line icon with its top-left corner at x, y; `stroke` is in the icon's own 24-unit grid, as on the site."""
    k = size / 24
    return (f'<g transform="translate({x:g} {y:g}) scale({k:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{stroke:g}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


# ------------------------------------------------------------------------------------------------- glass


def glass(t, x, y, w, h, r, *, strong=False, shadow=True):
    """A frosted panel: white glass with a bright edge, a highlight along the top and a soft ink-blue shadow."""
    color, opacity = t["shadow"]
    out = ""
    if shadow and h >= 100:  # the site's `0 30px 60px -32px`: shrunk by 32, dropped by 30, blurred
        out += (f'<rect x="{x + 32:g}" y="{y + 62:g}" width="{w - 64:g}" height="{h - 64:g}" rx="{r:g}" '
                f'fill="{color}" fill-opacity="{opacity}" filter="url(#soft)"/>')
    elif shadow:  # a small card gets the same shadow at its own scale
        out += (f'<rect x="{x + 10:g}" y="{y + 14:g}" width="{w - 20:g}" height="{h - 12:g}" rx="{r:g}" '
                f'fill="{color}" fill-opacity="{opacity * 0.8:.2f}" filter="url(#soft-s)"/>')
    out += (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="#fff" '
            f'fill-opacity="{t["glass2"] if strong else t["glass"]}" stroke="#fff" stroke-opacity="{t["glass_edge"]}"/>'
            f'<path d="M{x + r:g} {y + 1.5:g}H{x + w - r:g}" stroke="#fff" stroke-opacity="{t["glass_hi"]}"/>')
    return out


def tile(t, x, y, size, inner):
    """The small rounded square that holds a mark or an icon in a glass card."""
    return (f'<rect x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="{size * 0.3:.1f}" fill="#fff" '
            f'fill-opacity="{t["chip"]}" stroke="{t["hair"]}" stroke-opacity="{t["line"]}"/>' + inner)


def float_card(t, x, y, w, title, meta, glyph, *, live=False):
    """One of the hero's small glass cards: a tile, a title and a mono line under it."""
    h = 48
    dot = (f'<circle cx="{x + 52:g}" cy="{y + 33:g}" r="3" fill="{t["live"]}"/>' if live else "")
    meta_x = x + 60 if live else x + 48
    return (glass(t, x, y, w, h, 14, strong=True)
            + tile(t, x + 10, y + 10, 28, glyph)
            + text(x + 48, y + 22, escape(title), size=13, fill=t["text"], weight=600)
            + dot
            + text(meta_x, y + 37, escape(meta), size=11, fill=t["text3"], cls="mono"))


# ------------------------------------------------------------------------------------------------ banner

# What the editor window shows: the site's apps.ts, built from its list of live products.
CODE = [
    [("// what is live today", "com")],
    [("export const ", "key"), ("apps = [", None)],
    [("  {", None)],
    [("    name: ", None), ('"Microstock AI"', "str"), (",", None)],
    [("    home: ", None), ('"microstock.ai.id"', "str"), (",", None)],
    [("    status: ", None), ('"live"', "live"), (",", None)],
    [("  },", None)],
    [("];", None)],
]


def editor(t, x, y, w):
    """The hero's editor window, apps.ts, ending in the mark's blinking cursor."""
    bar, size, lead, pad = 32, 12.5, 18, 14
    h = bar + pad + lead * len(CODE) + 6
    hair = f'stroke="{t["hair"]}" stroke-opacity="{t["line"]}"'
    out = glass(t, x, y, w, h, 18, strong=True)
    out += f'<path d="M{x:g} {y + bar:g}H{x + w:g}" {hair}/>'
    out += "".join(f'<circle cx="{x + 18 + i * 17:g}" cy="{y + bar / 2:g}" r="5" fill="{t["hair"]}" '
                   f'fill-opacity="{t["dots"]}"/>' for i in range(3))
    out += text(x + 70, y + 20.5, "apps.ts", size=12, fill=t["text2"], cls="mono", weight=500)
    out += text(x + w - 16, y + 20.5, "opustock.com", size=11, fill=t["text3"], cls="mono", anchor="end")
    colors = {"com": t["com"], "key": t["key"], "str": t["str"], "live": t["live"], None: t["text"]}
    for i, tokens in enumerate(CODE):
        base = y + bar + pad + lead * i + 9
        out += text(x + 30, base, str(i + 1), size=11, fill=t["ln"], cls="mono", anchor="end")
        spans = "".join(f'<tspan fill="{colors[kind]}">{escape(part)}</tspan>' for part, kind in tokens)
        out += text(x + 44, base, spans, size=size, fill=t["text"], cls="mono", extra='xml:space="preserve"')
        if i == len(CODE) - 1:
            end = x + 44 + width("".join(part for part, _ in tokens), size, mono=True) + 4
            out += (f'<rect class="blink" x="{end:g}" y="{base - 11:g}" width="7.5" height="14.5" rx="2" '
                    f'fill="{t["cursor"]}"/>')
    return out, h


def banner(t):
    W, H = 1000, 320
    color, top_opacity = t["glow_top"]
    hero_color, hero_a, hero_b = t["glow_hero"]
    defs = (
        '<clipPath id="c"><rect x="8" y="8" width="984" height="304" rx="24"/></clipPath>'
        '<filter id="soft" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="24"/></filter>'
        '<filter id="soft-s" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="7"/></filter>'
        f'<radialGradient id="top" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate(470 -40) scale(720 230)"><stop offset="0" stop-color="{color}" '
        f'stop-opacity="{top_opacity}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="hero" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate(720 210) scale(390 210)"><stop offset="0" stop-color="{hero_color}" '
        f'stop-opacity="{hero_a}"/><stop offset=".62" stop-color="{hero_color}" stop-opacity="{hero_b}"/>'
        f'<stop offset="1" stop-color="{hero_color}" stop-opacity="0"/></radialGradient>'
    )
    ground = (f'<rect x="8" y="8" width="984" height="304" rx="24" fill="{t["page"]}" stroke="{t["hair"]}" '
              f'stroke-opacity="{t["frame"]}"/>'
              '<g clip-path="url(#c)"><rect width="1000" height="320" fill="url(#top)"/>'
              '<rect width="1000" height="320" fill="url(#hero)"/></g>')

    # The header: the sticky glass bar of opustock.com, with the lockup and the site's address as a button.
    label = "opustock.com"
    bw = 16 + width(label, 13.5, bold=True) + 8 + 14 + 14
    bx = 960 - bw
    header = (
        glass(t, 24, 22, 952, 52, 16, shadow=False)
        + mark(t, 42, 34, 28)
        + text(80, 55, "Opustock", size=20, fill=t["text"], weight=600, spacing=-0.7)
        + f'<rect x="{bx:.1f}" y="31" width="{bw:.1f}" height="34" rx="10" fill="{t["primary"]}"/>'
        + text(bx + 16, 52.5, label, size=13.5, fill=t["primary_text"], weight=600)
        + icon("arrow", bx + bw - 28, 41, 14, t["primary_text"], 2.2)
    )

    # The words, on the left: the notice for returning users, the headline in two lines, the lead.
    notice = "The Opustock app is now Microstock AI"
    nw = 28 + width(notice, 12.5, bold=True) + 38  # set at weight 500, which runs wider than the table
    words = (
        glass(t, 40, 96, nw, 28, 14, shadow=False)
        + f'<circle cx="55" cy="110" r="3.5" fill="{t["accent"]}"/>'
        + text(68, 114.5, notice, size=12.5, fill=t["text2"], weight=500)
        + icon("arrow", 40 + nw - 24, 104, 12, t["text2"], 2.2)
        + text(37, 182, "Useful apps,", size=52, fill=t["text"], weight=300, spacing=-2.6)
        + text(37, 238, "built one at a time.", size=52, fill=t["text"], weight=300, spacing=-2.6)
        + text(40, 276, "Focused web apps, each with its own name, address, and account.", size=15,
               fill=t["text2"])
    )

    # The stage, on the right: the editor window, with two of the site's glass cards resting on its edge.
    code, _ = editor(t, 560, 96, 300)
    cards = (
        float_card(t, 790, 118, 172, "Microstock AI", "live", microstock_mark(t, 805, 133, 18), live=True)
        + float_card(t, 790, 236, 172, "Made in Jakarta", "Indonesia", icon("pin", 806, 252, 16, t["text2"], 1.8))
    )

    alt = ("Opustock: useful apps, built one at a time. Focused web apps, each with its own name, address, and "
           "account. Live today: Microstock AI, at microstock.ai.id. Made in Jakarta, Indonesia. opustock.com")
    css = "@keyframes blink{50%{opacity:0}}.blink{animation:blink 1.1s steps(1) infinite}"
    return svg(W, H, alt, ground + header + words + code + cards, defs, css)


# ----------------------------------------------------------------------------------------------- buttons


def button(t, label, *, primary=False, lead_icon=None):
    """The site's button: ink for the main action, glass for the rest, with the arrow or a leading icon."""
    lw = width(label, 15, bold=True)
    icon_w = 16
    bw = 22 + (icon_w + 10 if lead_icon else 0) + lw + (0 if lead_icon else 10 + icon_w) + 22
    W, H = round(bw + 8), 56
    fill, ink = (t["primary"], t["primary_text"]) if primary else (t["button"], t["text"])
    outline = "" if primary else f' stroke="{t["hair"]}" stroke-opacity="{t["button_line"]}"'
    body = f'<rect x="4" y="4" width="{bw:.1f}" height="48" rx="14" fill="{fill}"{outline}/>'
    x = 26
    if lead_icon:
        body += icon(lead_icon, x, 20, icon_w, ink, 1.9)
        x += icon_w + 10
    body += text(x, 33.5, escape(label), size=15, fill=ink, weight=600)
    if not lead_icon:
        body += icon("arrow", x + lw + 10, 20, icon_w, ink, 2.1)
    return svg(W, H, label, body)


ASSETS = {
    "banner": banner,
    "btn-microstock": lambda t: button(t, "Visit Microstock AI", primary=True),
    "btn-website": lambda t: button(t, "opustock.com"),
    "btn-email": lambda t: button(t, "hello@opustock.com", lead_icon="mail"),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, build in ASSETS.items():
        for theme, tokens in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(build(tokens), encoding="utf-8")
    where = OUT.relative_to(Path.cwd()) if OUT.is_relative_to(Path.cwd()) else OUT
    print(f"wrote {len(ASSETS) * len(THEMES)} files to {where}")


if __name__ == "__main__":
    main()
