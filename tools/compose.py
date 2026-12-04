#!/usr/bin/env python3
"""
Compose a 1024x1024 infographic from six panel images.
Generates entry.png in repo root.
"""
from PIL import Image, ImageDraw, ImageFont, ImageOps
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PANELS_DIR = os.path.join(ROOT, 'assets', 'panels')
OUT_PATH = os.path.join(ROOT, 'entry.png')

# Colors
BG = '#0B1B33'
AMBER = '#F2A33C'
OFFWHITE = '#F5F1E8'
FOOTER_GRAY = '#A8B8C8'

# Layout constants
CANVAS = (1024, 1024)
TITLE_AREA_H = 160
GRID_TOP = 170
PANEL_GAP = 16
COLUMNS = 3
ROWS = 2
PANEL_WIDTH = (CANVAS[0] - PANEL_GAP * (COLUMNS + 1)) // COLUMNS
PANEL_HEIGHT = 375  # approx as requested
GRID_HEIGHT = ROWS * PANEL_HEIGHT + (ROWS - 1) * PANEL_GAP
GRID_BOTTOM = GRID_TOP + GRID_HEIGHT
FOOTER_H = 80

# Panel labels and headlines in order L->R, top->bottom
PANELS = [
    ('MIDDLE EAST', 'Missile over Riyadh', 'middle-east'),
    ('GAZA', '2,800 tents flooded', 'gaza-flood'),
    ('UKRAINE', 'Peace talks stall', 'ukraine-talks'),
    ('NEPAL', '5,366 dead in floods', 'nepal-flood'),
    ('CLIMATE', 'Record El Niño', 'climate-el-nino'),
    ('TECH', 'Encryption alarm', 'tech-encryption'),
]

# Fonts
FONT_REGULAR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

# Helper: draw text with tracking (letter spacing)
def draw_text_tracked(draw, position, text, font, fill, tracking=0):
    x, y = position
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        bbox = draw.textbbox((0,0), ch, font=font)
        w = bbox[2] - bbox[0]
        x += w + tracking

# Helper: cover crop
def cover_crop(im, target_w, target_h):
    iw, ih = im.size
    target_ratio = target_w / target_h
    im_ratio = iw / ih
    if im_ratio > target_ratio:
        # image too wide -> crop sides
        new_w = int(ih * target_ratio)
        offset = (iw - new_w) // 2
        box = (offset, 0, offset + new_w, ih)
    else:
        # image too tall -> crop top/bottom
        new_h = int(iw / target_ratio)
        offset = (ih - new_h) // 2
        box = (0, offset, iw, offset + new_h)
    return im.crop(box).resize((target_w, target_h), Image.LANCZOS)


def main():
    # Create base
    canvas = Image.new('RGBA', CANVAS, BG)
    draw = ImageDraw.Draw(canvas)

    # Load fonts
    font_top_small = load_font(FONT_REGULAR, 22)
    font_title = load_font(FONT_BOLD, 96)
    font_panel_area = load_font(FONT_REGULAR, 16)
    font_panel_head = load_font(FONT_BOLD, 30)
    font_footer = load_font(FONT_REGULAR, 22)

    # Draw top small line with tracking
    small_text = 'THE WORLD IN ONE PICTURE'
    # measure width with tracking
    def measure_tracked(text, font, tracking=0):
        total = 0
        for ch in text:
            bbox = draw.textbbox((0,0), ch, font=font)
            w = bbox[2] - bbox[0]
            total += w + tracking
        return total - tracking if text else 0
    w_total = measure_tracked(small_text, font_top_small, tracking=2)
    x0 = (CANVAS[0] - w_total) // 2
    draw_text_tracked(draw, (x0, 18), small_text, font_top_small, AMBER, tracking=2)

    # Draw big title
    title_text = '4 DECEMBER 2026'
    bbox_t = draw.textbbox((0,0), title_text, font=font_title)
    w_t = bbox_t[2] - bbox_t[0]
    x_t = (CANVAS[0] - w_t) // 2
    draw.text((x_t, 50), title_text, font=font_title, fill=OFFWHITE)

    # Prepare grid positions
    positions = []
    start_x = PANEL_GAP
    y = GRID_TOP
    for r in range(ROWS):
        x = start_x
        for c in range(COLUMNS):
            positions.append((x, y, PANEL_WIDTH, PANEL_HEIGHT))
            x += PANEL_WIDTH + PANEL_GAP
        y += PANEL_HEIGHT + PANEL_GAP

    # Load and draw panels
    for idx, (area, headline, fname) in enumerate(PANELS):
        px, py, pw, ph = positions[idx]
        img_path = os.path.join(PANELS_DIR, fname + os.path.splitext(fname)[1] if False else os.path.join(PANELS_DIR, fname))
        # There might be different extensions; try common ones
        candidates = [os.path.join(PANELS_DIR, fname + ext) for ext in ('.jpg', '.jpeg', '.png')]
        img_found = None
        for p in candidates:
            if os.path.exists(p):
                img_found = p
                break
        if img_found is None:
            # fallback: try any file starting with name
            for entry in os.listdir(PANELS_DIR):
                if entry.startswith(fname):
                    img_found = os.path.join(PANELS_DIR, entry)
                    break
        if img_found is None:
            # placeholder
            panel = Image.new('RGB', (pw, ph), '#333333')
        else:
            im = Image.open(img_found).convert('RGB')
            panel = cover_crop(im, pw, ph)
        canvas.paste(panel, (px, py))

        # Draw bottom translucent band on panel
        band_h = int(ph * 0.22)
        band_y = py + ph - band_h
        band = Image.new('RGBA', (pw, band_h), (4, 7, 12, 180))
        canvas.paste(band, (px, band_y), band)
        band_draw = ImageDraw.Draw(canvas)

        # Draw area (amber) with adaptive size so it doesn't overflow
        area_text = area.upper()
        at_x = px + 10
        at_y = band_y + 6
        # try sizes from 16 down to 10
        area_font = None
        for size in range(16, 9, -1):
            f = load_font(FONT_REGULAR, size)
            # measure tracked length roughly by summing char lengths + tracking
            total = 0
            for ch in area_text:
                total += band_draw.textlength(ch, font=f)
                total += 1  # tracking
            total -= 1
            if total <= (pw - 20):
                area_font = f
                break
        if area_font is None:
            area_font = load_font(FONT_REGULAR, 10)
        draw_text_tracked(band_draw, (at_x, at_y), area_text, font=area_font, fill=AMBER, tracking=1)

        # Draw headline with adaptive font size (start 30 down to 18) to avoid overflow
        max_w = pw - 20
        chosen_head_font = None
        chosen_hh_h = None
        for size in range(30, 17, -1):
            f = load_font(FONT_BOLD, size)
            # measure rendered length using textlength; if fits, pick it
            if band_draw.textlength(headline, font=f) <= max_w:
                chosen_head_font = f
                bbox_h = band_draw.textbbox((0,0), headline, font=f)
                chosen_hh_h = bbox_h[3] - bbox_h[1]
                break
        if chosen_head_font is None:
            # need to wrap into two lines; choose minimal font 18
            chosen_head_font = load_font(FONT_BOLD, 18)
            bbox_h = band_draw.textbbox((0,0), 'Ay', font=chosen_head_font)
            chosen_hh_h = bbox_h[3] - bbox_h[1]
            # simple wrap into two lines that fit
            words = headline.split()
            lines = []
            line = ''
            for w in words:
                test = (line + ' ' + w).strip()
                if band_draw.textlength(test, font=chosen_head_font) <= max_w:
                    line = test
                else:
                    if line:
                        lines.append(line)
                    line = w
            if line:
                lines.append(line)
        else:
            lines = [headline]

        hh_x = px + 10
        hh_y = at_y + 18  # spacing under area
        for i, l in enumerate(lines[:2]):
            band_draw.text((hh_x, hh_y + i * (chosen_hh_h + 2)), l, font=chosen_head_font, fill='white')

    # Footer band
    footer_y = CANVAS[1] - FOOTER_H
    footer = Image.new('RGBA', (CANVAS[0], FOOTER_H), (11, 27, 51, 255))
    # Slightly darker than background for contrast
    canvas.paste(footer, (0, footer_y))
    fdraw = ImageDraw.Draw(canvas)
    footer_text = 'ALSO TODAY: Nvidia chip smuggling · Vatican abuse report · Venezuela $22bn quake bill'
    bbox_f = fdraw.textbbox((0,0), footer_text, font=font_footer)
    ft_w = bbox_f[2] - bbox_f[0]
    ft_h = bbox_f[3] - bbox_f[1]
    fx = (CANVAS[0] - ft_w) // 2
    fy = footer_y + (FOOTER_H - ft_h) // 2
    fdraw.text((fx, fy), footer_text, font=font_footer, fill=FOOTER_GRAY)

    # Save with optimization and possibly quantize to meet 1 MiB
    # Try saving optimized first, then quantize if too large
    tmp_path = OUT_PATH
    canvas_rgb = canvas.convert('RGB')
    canvas_rgb.save(tmp_path, format='PNG', optimize=True)
    size = os.path.getsize(tmp_path)
    if size > 1024*1024:
        # Quantize to reduce size
        q = canvas_rgb.quantize(colors=256, method=Image.MEDIANCUT)
        q.save(tmp_path, format='PNG', optimize=True)
        size = os.path.getsize(tmp_path)
    # If still too big, further reduce colors
    colors = 192
    while size > 1024*1024 and colors >= 32:
        q = canvas_rgb.quantize(colors=colors, method=Image.MEDIANCUT)
        q.save(tmp_path, format='PNG', optimize=True)
        size = os.path.getsize(tmp_path)
        colors = int(colors * 0.75)
    # Final fallback: resize down slightly (but keep 1024 requirement - spec insists 1024x1024)

    print(f'Wrote {tmp_path} ({size} bytes)')

if __name__ == '__main__':
    main()
