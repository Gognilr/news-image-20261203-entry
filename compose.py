#!/usr/bin/env python3
"""Compose the 3 December 2026 world-news front page (1024x1024) for
make.fun competition news-image-20261203.

Newsprint front page: masthead, a generated woodcut-style hero panel of
the Great Hall of the People at dusk with the Chinese and North Korean
flags, a two-line headline on the day's lead story, four tagged stories
and a briefs footer. Every story is an event that happened, or was first
reported, on Thursday 3 December 2026. The hero art was generated for
this entry; all words on the page are set here, from the day's verified
reporting, so no headline or deck is left to a picture model's invention.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 44
PAPER = (247, 243, 233)
INK = (20, 20, 22)
NAVY = (18, 38, 70)
RED = (176, 32, 32)
RULE = (118, 108, 92)

HERE = os.path.dirname(os.path.abspath(__file__))


def font(name, size):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/noto/{name}", size)


TITLE = font("NotoSerif-Bold.ttf", 54)
DATE = font("NotoSans-Bold.ttf", 28)
HEADLINE = font("NotoSerif-Bold.ttf", 35)
CAPTION = font("NotoSans-Regular.ttf", 19)
TAG = font("NotoSans-Bold.ttf", 19)
STORY = font("NotoSerif-Bold.ttf", 25)
DECK = font("NotoSans-Regular.ttf", 19)
FOOT = font("NotoSans-Regular.ttf", 18)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns the lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centred(draw, text, fnt, y, fill):
    draw.text(((W - draw.textlength(text, font=fnt)) / 2, y), text, font=fnt, fill=fill)


def main():
    page = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(page)
    draw.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    draw.rectangle([18, 18, W - 19, H - 19], outline=RULE, width=1)

    y = 30
    centred(draw, "THE WORLD IN ONE DAY", TITLE, y, NAVY)
    y += 66
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=3)
    y += 9
    centred(draw, "THURSDAY, 3 DECEMBER 2026", DATE, y, RED)
    y += 40
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 12

    # Hero: the generated Great Hall at dusk, cropped to a wide band and
    # scaled to the page's column width.
    hero = Image.open(os.path.join(HERE, "hero.png")).convert("RGB")
    hw, hh = hero.size
    band_h = int(hw * 310 / 936)  # keep the same aspect as the 936x310 slot
    top = (hh - band_h) // 2
    hero = hero.crop((0, top, hw, top + band_h)).resize((936, 310), Image.LANCZOS)
    page.paste(hero, (MARGIN, y))
    draw.rectangle([MARGIN, y, MARGIN + 936 - 1, y + 310 - 1], outline=INK, width=2)
    y += 310 + 8
    centred(
        draw,
        "KIM JONG UN IN BEIJING \u2014 Xi pledges China's \u201csteadfast support\u201d",
        CAPTION,
        y,
        INK,
    )
    y += 28
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 12

    for line in ["KIM JONG UN IN BEIJING:", "FIRST STATE VISIT TO CHINA IN 15 YEARS"]:
        centred(draw, line, HEADLINE, y, INK)
        y += 44
    y += 4
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 12

    stories = [
        (
            "WASHINGTON",
            "Senate passes bill to force release of the Epstein files",
            "The bill lets states and victims sue for the files; it now goes to President Trump.",
        ),
        (
            "CALIFORNIA",
            "Winter storm brings life-threatening floods and mudslides",
            "Southern California is deluged as a powerful storm sweeps the coast.",
        ),
        (
            "NEW DELHI",
            "India passes Delimitation Bill, expanding parliament to 850",
            "The Lok Sabha approves a 33% quota for women in the larger parliament.",
        ),
        (
            "LONDON",
            "Brent crude tops $96 on Strait of Hormuz shipping fears",
            "Oil climbs as traders worry over shipping through the strait.",
        ),
    ]
    for tag, head, deck in stories:
        chip = draw.textlength(tag, font=TAG) + 18
        draw.rectangle([MARGIN, y, MARGIN + chip, y + 27], fill=NAVY)
        draw.text((MARGIN + 9, y + 3), tag, font=TAG, fill=PAPER)
        draw.text((MARGIN + chip + 12, y + 1), head, font=STORY, fill=INK)
        y += 30
        for line in wrap(draw, deck, DECK, W - 2 * MARGIN - 24):
            draw.text((MARGIN + 24, y), line, font=DECK, fill=INK)
            y += 23
        y += 10

    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 10
    briefs = (
        "Also today: a migrant boat sinks off Mauritania, 224 dead; Trump authorizes "
        "US military aid to Syria; November was the first month more than 2\u00b0C above "
        "the pre-industrial level; the Pentagon says China recently tested a space "
        "weapon; a UN report finds evidence of war crimes in the Israel\u2013Hezbollah "
        "Lebanon conflict."
    )
    for line in wrap(draw, briefs, FOOT, W - 2 * MARGIN):
        draw.text((MARGIN, y), line, font=FOOT, fill=INK)
        y += 23

    if y > H - 30:
        raise SystemExit(f"layout overflow: content ends at y={y}")

    out = os.path.join(HERE, "entry.png")
    page.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes, content ends y={y})")


if __name__ == "__main__":
    main()
