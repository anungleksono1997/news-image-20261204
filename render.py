#!/usr/bin/env python3
"""Render the 4 December 2026 world-news front page as news.png.

1024x1024, one dense newspaper page: 13 verified stories from Friday
4 December 2026, each with a source and date. Text is drawn with PIL
and real fonts (no AI image generation), so every line is legible.

Stories were verified against live news pages on 4 Dec 2026:
Reuters, Associated Press, The Guardian, Reserve Bank of India,
IANS, BBC, IOM, Nature, ESA, Xinhua, ABC Nyheter.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 26
CONTENT_W = W - 2 * MARGIN

PAPER = (253, 252, 247)
INK = (17, 17, 17)
MUTED = (85, 85, 85)
RED = (166, 25, 46)
RULE = (17, 17, 17)
LIGHT_RULE = (200, 200, 190)
BAR_RED = (180, 35, 24)
BAR_DARK = (60, 60, 60)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_width, fill=INK, spacing=4):
    """Draw wrapped text; returns the y just below the last line."""
    lines = wrap(draw, text, fnt, max_width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def hrule(draw, y, weight=1, color=RULE):
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=color, width=weight)


def source_line(draw, x, y, text):
    fnt = font(SANS, 11)
    draw.text((x, y), text, font=fnt, fill=MUTED)
    return y + 15


def kicker(draw, x, y, text):
    fnt = font(SANS_BOLD, 13)
    draw.text((x, y), text, font=fnt, fill=RED)
    return y + 19


def medium_story(draw, x, y, width, story):
    """One medium story block; returns y below the block."""
    y = kicker(draw, x, y, story["kicker"])
    y = draw_wrapped(draw, x, y, story["headline"],
                     font(SERIF_BOLD, 21), width, spacing=2)
    y += 2
    y = draw_wrapped(draw, x, y, story["body"],
                     font(SANS, 14), width, spacing=3)
    y += 1
    y = source_line(draw, x, y, story["source"])
    return y


LEAD = {
    "kicker": "INDONESIA — PAPUA",
    "headline": "At least 62 killed in Papua riots, police say",
    "body": ("Police said on Friday that two days of rioting in Papua killed "
             "at least 62 people, injured 69 and forced 11,111 residents to "
             "flee. The unrest followed an attack on a Papuan student "
             "dormitory in Kendari and a hoax claiming 18 students had died."),
    "stats": "62 KILLED  ·  69 INJURED  ·  11,111 DISPLACED — 39 OF THE DEAD IN WAMENA",
    "source": "Source: Reuters — 4 Dec 2026  ·  Status: Confirmed by police",
}

STORIES = [
    {
        "kicker": "UKRAINE — KYIV",
        "headline": "Russia strikes Kyiv shopping mall on third day of raids",
        "body": ("A strike hit the roof of the Oasis mall in Obolon before "
                 "shops opened, killing at least four people there and five "
                 "in Kyiv that day. The National Opera and the German "
                 "embassy were damaged a day earlier."),
        "source": "The Guardian — 4 Dec 2026",
    },
    {
        "kicker": "VENEZUELA — CARACAS",
        "headline": "González returns from exile after 27 months",
        "body": ("Edmundo González, 77, widely recognised as the winner of "
                 "the disputed 2024 election, landed in Caracas on Thursday "
                 "night after more than two years in exile in Spain, greeted "
                 "by crowds and opposition leader María Corina Machado."),
        "source": "Associated Press — 4 Dec 2026",
    },
    {
        "kicker": "INDIA — ECONOMY",
        "headline": "India's central bank raises rates by 50 points to 6%",
        "body": ("The Reserve Bank of India lifted its repo rate to 6.00% on "
                 "Friday — a bigger rise than markets expected — after "
                 "October retail inflation hit 6.09%, above its 6% tolerance "
                 "band. The vote was 5–1."),
        "source": "Reserve Bank of India — 4 Dec 2026",
    },
    {
        "kicker": "TECHNOLOGY — USA",
        "headline": "Nvidia chief admits chips were smuggled to China",
        "body": ("CEO Jensen Huang told a US Senate committee on Thursday "
                 "that computers carrying Nvidia chips were smuggled into "
                 "China, in a bruising three-hour hearing. The panel ordered "
                 "Nvidia to preserve documents from 1 January 2023."),
        "source": "Associated Press — 4 Dec 2026",
    },
    {
        "kicker": "CRYPTO — MARKETS",
        "headline": "Bitcoin falls below $51,000 to a two-year low",
        "body": ("Bitcoin slid about 14% to below $51,000 on Thursday, its "
                 "lowest since August 2024, after US agencies warned that "
                 "AI advances threaten encryption. It is about 60% below its "
                 "October 2025 peak of $126,000."),
        "source": "Associated Press — 4 Dec 2026",
    },
    {
        "kicker": "USA — ENERGY",
        "headline": "Trump signs permitting overhaul, vows Keystone XL done",
        "body": ("President Trump signed the Bipartisan American "
                 "Affordability and Jobs Act on Thursday, capping project "
                 "reviews at 60 days and lawsuits at 150 days, and said the "
                 "long-stalled Keystone XL pipeline “will be completed”."),
        "source": "IANS — 4 Dec 2026 (signed 3 Dec)",
    },
]

BRIEFS = [
    ("SENEGAL — ", "More than 100 migrants feared dead after a boat from "
     "Senegal capsized off Mauritania; 395 were aboard, 171 survived. "
     "(IOM / BBC — 4 Dec)"),
    ("AUSTRALIA — ", "Sydney faces 39°C as the first major bushfire-season "
     "heatwave hits; total fire bans in Greater Sydney. (Reuters — 4 Dec)"),
    ("SPORT — ", "Tiger Woods returns after 867 days away, shooting 77 at "
     "the Hero World Challenge in the Bahamas. (AP — 4 Dec)"),
    ("HONG KONG — ", "Three men found guilty of murdering model Abby Choi "
     "in 2023; all jailed for life. (AP — 4 Dec)"),
    ("CLIMATE — ", "Extreme weather this summer cost the EU €112 billion "
     "in lost output, a study finds. (Nature — 3 Dec)"),
    ("SPACE — ", "ESA's Gaia releases the most complete map of the Milky "
     "Way: light from 2 billion stars. (ESA — 2 Dec)"),
]

# Asian markets, Friday 4 Dec 2026 closes (verified: Xinhua, Reuters, ABC Nyheter)
MARKETS = [
    ("KOSPI", "-5.0%"),
    ("Nikkei 225", "-2.7%"),
    ("TOPIX", "-1.7%"),
]


def draw_markets_chart(draw, x, y, width):
    """Horizontal bar chart of Friday's Asian market falls."""
    title = font(SANS_BOLD, 13)
    draw.text((x, y), "ASIAN MARKETS — FRIDAY", font=title, fill=RED)
    y += 20
    label_fnt = font(SANS_BOLD, 13)
    value_fnt = font(SANS_BOLD, 13)
    max_bar = width - 118
    for name, value in MARKETS:
        pct = float(value.strip("%"))
        bar_w = int(max_bar * abs(pct) / 5.0)
        draw.text((x, y + 5), name, font=label_fnt, fill=INK)
        draw.rectangle([x, y + 22, x + bar_w, y + 22 + 7], fill=BAR_RED)
        draw.text((x + bar_w + 6, y + 5), value, font=value_fnt, fill=BAR_RED)
        y += 31
    note = font(SANS, 10)
    draw.text((x, y + 2), "Closes, Friday 4 Dec. Nikkei 59,944.73.",
              font=note, fill=MUTED)
    draw.text((x, y + 15), "Sources: Xinhua, Reuters, ABC Nyheter.",
              font=note, fill=MUTED)
    return y + 30


def draw_bitcoin_chart(draw, x, y, width):
    """Two bars: Bitcoin's October 2025 peak vs Friday's price."""
    title = font(SANS_BOLD, 13)
    draw.text((x, y), "BITCOIN — FROM PEAK TO FRIDAY", font=title, fill=RED)
    y += 20
    label_fnt = font(SANS_BOLD, 12)
    max_bar = width - 90
    draw.text((x, y + 4), "Oct 2025 peak", font=label_fnt, fill=INK)
    draw.rectangle([x, y + 20, x + max_bar, y + 20 + 7], fill=BAR_DARK)
    draw.text((x + max_bar + 6, y + 4), "$126,000", font=label_fnt, fill=INK)
    y += 33
    draw.text((x, y + 4), "Friday", font=label_fnt, fill=INK)
    bar_w = int(max_bar * 51000 / 126000)
    draw.rectangle([x, y + 20, x + bar_w, y + 20 + 7], fill=BAR_RED)
    draw.text((x + bar_w + 6, y + 4), "~$51,000", font=label_fnt, fill=BAR_RED)
    y += 33
    note = font(SANS, 10)
    draw.text((x, y + 2), "Down about 60% from the peak. Source: AP, 4 Dec.",
              font=note, fill=MUTED)
    return y + 16


def draw_briefs(draw, x, y, width):
    """Compact one-line briefs with bold lead-ins."""
    title = font(SANS_BOLD, 13)
    draw.text((x, y), "IN BRIEF", font=title, fill=RED)
    y += 20
    bold_fnt = font(SANS_BOLD, 12)
    reg_fnt = font(SANS, 12)
    for lead_in, text in BRIEFS:
        lines = wrap(draw, lead_in + text, reg_fnt, width)
        for i, line in enumerate(lines):
            if i == 0:
                lead_w = draw.textlength(lead_in, font=bold_fnt)
                draw.text((x, y), lead_in, font=bold_fnt, fill=INK)
                draw.text((x + lead_w, y), line[len(lead_in):],
                          font=reg_fnt, fill=INK)
            else:
                draw.text((x, y), line, font=reg_fnt, fill=INK)
            y += 17
        y += 5
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- Masthead ---
    y = 14
    date_fnt = font(SANS_BOLD, 12)
    draw.text((MARGIN, y + 16), "FRIDAY, 4 DECEMBER 2026",
              font=date_fnt, fill=INK)
    right = "13 STORIES  ·  ALL SOURCED"
    draw.text((W - MARGIN - draw.textlength(right, font=date_fnt), y + 16),
              right, font=date_fnt, fill=INK)
    title_fnt = font(SERIF_BOLD, 47)
    title = "THE WORLD IN ONE PAGE"
    tw = draw.textlength(title, font=title_fnt)
    draw.text(((W - tw) / 2, y + 30), title, font=title_fnt, fill=INK)
    hrule(draw, 96, weight=3)
    hrule(draw, 100, weight=1)

    # --- Lead story ---
    y = 110
    y = kicker(draw, MARGIN, y, LEAD["kicker"])
    y = draw_wrapped(draw, MARGIN, y, LEAD["headline"],
                     font(SERIF_BOLD, 32), CONTENT_W, spacing=2)
    y += 3
    y = draw_wrapped(draw, MARGIN, y, LEAD["body"],
                     font(SANS, 14), CONTENT_W, spacing=3)
    y += 2
    stats_fnt = font(SANS_BOLD, 13)
    draw.text((MARGIN, y), LEAD["stats"], font=stats_fnt, fill=RED)
    y += 20
    y = source_line(draw, MARGIN, y, LEAD["source"])
    hrule(draw, y + 4, weight=1, color=LIGHT_RULE)
    y += 14

    # --- Medium stories: three rows of two columns, dynamic rows ---
    col_w = (CONTENT_W - 24) // 2
    col2_x = MARGIN + col_w + 24
    for row in range(3):
        left = STORIES[row * 2]
        right = STORIES[row * 2 + 1]
        end_left = medium_story(draw, MARGIN, y, col_w, left)
        end_right = medium_story(draw, col2_x, y, col_w, right)
        y = max(end_left, end_right)
        hrule(draw, y + 4, weight=1, color=LIGHT_RULE)
        y += 18

    # --- Bottom band: charts (left) + briefs (right) ---
    band_y = y
    chart_w = 320
    chart_end = draw_markets_chart(draw, MARGIN, band_y, chart_w)
    chart_end = draw_bitcoin_chart(draw, MARGIN, chart_end + 8, chart_w)
    brief_x = MARGIN + chart_w + 24
    brief_w = W - MARGIN - brief_x
    briefs_end = draw_briefs(draw, brief_x, band_y, brief_w)
    band_end = max(chart_end, briefs_end)
    print("band starts y=%d, ends y=%d (footer rule at 986)" % (band_y, band_end))

    # --- Footer ---
    hrule(draw, 986, weight=1)
    foot = font(SANS, 10)
    footer = ("Sources: Reuters · Associated Press · The Guardian · Reserve Bank of "
              "India · IANS · BBC · IOM · Nature · ESA · Xinhua — Compiled Friday "
              "4 December 2026. Stories dated 4 Dec 2026 unless noted.")
    draw.text((MARGIN, 994), footer, font=foot, fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "news.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("saved %s (%d bytes, %dx%d)" % (out, size, W, H))


if __name__ == "__main__":
    main()
