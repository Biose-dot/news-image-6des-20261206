#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summarising the
day's world news: one lead story plus six smaller stories, each with a
headline, facts, a real source and the date 6 December 2026.

PIL only. No network, no downloads.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
PAPER = (253, 248, 236)   # warm newsprint cream
INK = (20, 20, 20)
GREY = (96, 96, 96)
ACCENT = (150, 25, 25)    # deep newspaper red for the kicker

LEAD_HEADLINE = "US F-16 Crashes Near Strait of Hormuz"
LEAD_BODY = (
    "A US F-16 fighter jet crashed near the Strait of Hormuz on Friday, "
    "5 December 2026, and the pilot was rescued by an uncrewed vessel. "
    "The crash followed the US destruction of an Iranian drone laying mines "
    "in the strait on 1 December; Iran claimed three tankers were hit by "
    "mines, pushing oil prices up about 5% on 2 December."
)
LEAD_SOURCE = "Source: US Central Command / Reuters - 6 December 2026"

# (headline, body, source)
STORIES = [
    (
        "Russian Strike on Kyiv Kills Six",
        "A daytime Russian missile and drone attack on Kyiv killed six "
        "people and damaged the British ambassador's residence, "
        "2 December 2026.",
        "Source: Reuters - 6 December 2026",
    ),
    (
        "Nvidia Delays 10-Q",
        "Nvidia delayed its quarterly 10-Q filing and disclosed a material "
        "weakness in financial controls, 5 December 2026.",
        "Source: Bloomberg - 6 December 2026",
    ),
    (
        "Bitcoin Crashes Below $43,000",
        "Bitcoin fell to about $43,250 on 5 December, an intraday low of "
        "$40,833 - down about 30% in three days from $58,935 on "
        "2 December. The Fear & Greed Index stood at 8, extreme fear.",
        "Source: CoinDesk - 6 December 2026",
    ),
    (
        "Trump Names Waltz Press Secretary",
        "President Donald Trump named UN Ambassador Mike Waltz as White "
        "House press secretary, starting 1 January 2027.",
        "Source: Associated Press - 6 December 2026",
    ),
    (
        "Indonesia Unveils $194B Pipeline",
        "Indonesia unveiled a $194 billion investment pipeline at the "
        "inaugural New Asia Forum in Bali.",
        "Source: The Jakarta Post - 6 December 2026",
    ),
    (
        "China Tunnel Fire Kills 26",
        "A truck fire in the Jikeng tunnel in Fujian killed 26 people on "
        "5 December 2026.",
        "Source: Xinhua - 6 December 2026",
    ),
]


def load_font(size, bold=False):
    """DejaVu with fallback to the PIL default bitmap font."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(name, size)
    except Exception:
        try:
            return ImageFont.truetype("DejaVuSans.ttf", size)
        except Exception:
            return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, max_width, fill=INK, spacing=4):
    for line in wrap_text(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + spacing
    return y


def draw_centered(draw, y, text, font, fill=INK):
    w = draw.textlength(text, font=font)
    draw.text(((W - w) / 2, y), text, font=font, fill=fill)
    return y + font.size + 6


def draw_rule(draw, y, thickness=2, x0=None, x1=None):
    x0 = MARGIN if x0 is None else x0
    x1 = W - MARGIN if x1 is None else x1
    draw.line([(x0, y), (x1, y)], fill=INK, width=thickness)
    return y + thickness + 4


def draw_story(draw, x, y, w, headline, body, source):
    head_font = load_font(23, bold=True)
    body_font = load_font(18)
    src_font = load_font(14)
    y = draw_wrapped(draw, x, y, headline, head_font, w, spacing=2)
    y += 4
    y = draw_wrapped(draw, x, y, body, body_font, w, spacing=3)
    y += 4
    y = draw_wrapped(draw, x, y, source, src_font, w, fill=GREY, spacing=2)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Thin frame around the page.
    draw.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)

    # ---- Masthead ----
    y = 30
    y = draw_centered(draw, y, "THE SUNDAY EDITION",
                      load_font(70, bold=True))
    y = draw_centered(draw, y, "Sunday, 6 December 2026  |  World News in One Page",
                      load_font(22))
    y += 4
    y = draw_rule(draw, y, thickness=4)
    y = draw_rule(draw, y, thickness=1)

    # ---- Lead story ----
    y += 6
    y = draw_wrapped(draw, MARGIN, y, "LEAD STORY",
                     load_font(20, bold=True), W - 2 * MARGIN, fill=ACCENT)
    y += 2
    y = draw_wrapped(draw, MARGIN, y, LEAD_HEADLINE,
                     load_font(46, bold=True), W - 2 * MARGIN, spacing=2)
    y += 6
    y = draw_wrapped(draw, MARGIN, y, LEAD_BODY,
                     load_font(22), W - 2 * MARGIN, spacing=4)
    y += 6
    y = draw_wrapped(draw, MARGIN, y, LEAD_SOURCE,
                     load_font(16), W - 2 * MARGIN, fill=GREY, spacing=2)

    # ---- Divider before the grid ----
    y += 8
    y = draw_rule(draw, y, thickness=3)

    # ---- Small stories: 3 columns x 2 rows ----
    content_w = W - 2 * MARGIN
    gutter = 24
    col_w = (content_w - 2 * gutter) // 3
    grid_y = y + 10
    row_h = 228
    for idx, (headline, body, source) in enumerate(STORIES):
        col = idx % 3
        row = idx // 3
        x = MARGIN + col * (col_w + gutter)
        cell_y = grid_y + row * row_h
        if row == 1:
            # horizontal rule between the two rows
            draw.line([(MARGIN, cell_y - 12), (W - MARGIN, cell_y - 12)],
                      fill=GREY, width=1)
        if col > 0:
            # vertical rule between columns
            draw.line([(x - gutter // 2, cell_y),
                       (x - gutter // 2, cell_y + row_h - 28)],
                      fill=GREY, width=1)
        draw_story(draw, x, cell_y, col_w, headline, body, source)

    # ---- Markets strip ----
    mk_y = grid_y + 2 * row_h + 10
    mk_y = draw_rule(draw, mk_y, thickness=2)
    mk_y = draw_wrapped(draw, MARGIN, mk_y, "MARKETS",
                        load_font(18, bold=True), W - 2 * MARGIN, fill=ACCENT)
    mk_y += 2
    mk_y = draw_wrapped(draw, MARGIN, mk_y,
                        "Bitcoin: about $43,250 on 5 December, intraday low "
                        "$40,833 - down about 30% in three days.",
                        load_font(16), W - 2 * MARGIN, spacing=3)
    mk_y = draw_wrapped(draw, MARGIN, mk_y,
                        "Fear & Greed Index: 8 - extreme fear.",
                        load_font(16), W - 2 * MARGIN, spacing=3)
    mk_y = draw_wrapped(draw, MARGIN, mk_y,
                        "Oil: up about 5% on 2 December after Iran claimed "
                        "mines hit three tankers in the Strait of Hormuz.",
                        load_font(16), W - 2 * MARGIN, spacing=3)

    # ---- Footer ----
    footer = "The Sunday Edition  -  Sunday, 6 December 2026"
    f_font = load_font(14)
    fw = draw.textlength(footer, font=f_font)
    draw.text(((W - fw) / 2, H - 34), footer, font=f_font, fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, optimize=True)
    print("wrote", out_path, img.size,
          os.path.getsize(out_path), "bytes")


if __name__ == "__main__":
    main()
