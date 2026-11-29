"""Graphics helpers: thumbnails, chapter cards, subtitle overlays (Noto Sans KR/CJK Bold)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import textwrap, os

FONT_B = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FONT_K = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
KR_INDEX = 1  # Noto Sans CJK KR face inside the .ttc (same glyphs as Noto Sans KR)
YELLOW = (255, 229, 0)
NAVY = (18, 38, 74)

LANG = 'ko'
def font(size, black=False):
    path = FONT_K if black else FONT_B
    if LANG in ('jp', 'en', 'de'):
        return ImageFont.truetype(path, size, index=0)  # Noto Sans CJK JP face (also used for Latin text)
    for idx in (KR_INDEX, 0):
        try:
            f = ImageFont.truetype(path, size, index=idx)
            if 'KR' in ' '.join(f.getname()) or idx == 0:
                return f
        except Exception:
            pass
    return ImageFont.truetype(path, size)

def cover(im, W, H):
    return ImageOps.fit(im.convert('RGB'), (W, H), Image.LANCZOS, centering=(0.5, 0.45))

def wrap_px(draw, text, fnt, maxw):
    lines = []
    for para in text.split('\n'):
        cur = ''
        for ch in para:
            t = cur + ch
            if draw.textlength(t, font=fnt) <= maxw:
                cur = t
            else:
                # break at last space if possible
                if ' ' in cur:
                    head, tail = cur.rsplit(' ', 1)
                    lines.append(head); cur = tail + ch
                else:
                    lines.append(cur); cur = ch
        lines.append(cur)
    return [l.strip() for l in lines if l.strip()]

_MD = ImageDraw.Draw(Image.new('RGB', (8, 8)))
NOBREAK_BEFORE = set('、。，．,.!?！？」』）)ーぁぃぅぇぉっゃゅょァィゥェォッャュョ%')

def _breaks(text):
    if LANG == 'jp':
        return [i for i in range(1, len(text)) if text[i] not in NOBREAK_BEFORE]
    return [i for i, c in enumerate(text) if c == ' ']

def _cls(c):
    o = ord(c)
    if 0x3041 <= o <= 0x309F: return 'h'
    if 0x30A0 <= o <= 0x30FF: return 'k'
    if 0x4E00 <= o <= 0x9FFF or c in '々〆': return 'K'
    if c.isdigit() or c in ',.%': return 'd'
    return 'o'

def _jp_cost(text, i):
    """Penalty (fraction of width) for breaking a Japanese line before text[i]: favour breaks after a particle or comma."""
    p, n = text[i - 1], text[i]
    if p in '、，,」）)': return 0.0
    a, b = _cls(p), _cls(n)
    if a == 'h' and b in 'Kkdo': return 0.02
    if a == 'h' and b == 'h':
        return 0.06 if p in 'はがをにでともへや' else 0.14
    if a == 'K' and b == 'h': return 0.18
    if a == b: return 0.25
    return 0.08

def balanced_lines(text, f, maxw):
    """One line if it fits; otherwise the 2-line split with the most even widths. None if 2 lines cannot fit."""
    text = text.strip()
    if _MD.textlength(text, font=f) <= maxw: return [text]
    best = None
    for i in _breaks(text):
        a, b = text[:i].strip(), text[i:].strip()
        if not a or not b: continue
        wa, wb = _MD.textlength(a, font=f), _MD.textlength(b, font=f)
        pen = max(wa, wb) - (maxw * 0.02 if a[-1] in '、,，;' else 0)
        if LANG == 'jp': pen += maxw * _jp_cost(text, i)
        if best is None or pen < best[0]: best = (pen, [a, b], max(wa, wb))
    if best and best[2] <= maxw: return best[1]
    return None

def subtitle_png(text, W, H, path, size=None, bottom_ratio=0.10, maxw_ratio=0.86, cx_ratio=0.5):
    """Yellow #FFE500 Noto Sans Bold on 80% black box, transparent elsewhere; 1-2 balanced lines."""
    size = size or max(64, int(min(W, H) * 0.07))
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = font(size)
    lines = balanced_lines(text, f, int(W * maxw_ratio)) or wrap_px(d, text, f, int(W * maxw_ratio))[:3]
    lh = int(size * 1.32)
    bw = max(d.textlength(l, font=f) for l in lines) + size * 1.2
    bh = lh * len(lines) + size * 0.7
    x0 = W * cx_ratio - bw / 2; y0 = H - H * bottom_ratio - bh
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(size * 0.35), fill=(0, 0, 0, 204))
    y = y0 + size * 0.3
    for l in lines:
        tw = d.textlength(l, font=f)
        d.text((W * cx_ratio - tw / 2, y), l, font=f, fill=YELLOW + (255,), stroke_width=max(2, size // 40), stroke_fill=(0, 0, 0, 255))
        y += lh
    img.save(path)

def card_png(text, W, H, path, kicker='', vertical=False, top=0.06, left=0.05, maxw=0.78, scale=0.068):
    """Chapter title card inside platform safe zone: white panel, navy title, dark body."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    base = int(min(W, H) * scale)
    fk = font(int(base * 0.55)); ft = font(base, black=True); fb = font(int(base * 0.8))
    pad = int(base * 0.6); inner = int(W * maxw) - pad * 2
    items = []
    for i, para in enumerate(text.split('\n')):
        f = ft if i == 0 else fb
        for l in wrap_px(d, para, f, inner):
            items.append((l, f, int((base if i == 0 else base * 0.8) * 1.35), i == 0))
    x0 = int(W * left); y0 = int(H * top)
    bw = max([d.textlength(l, font=f) for l, f, _, _ in items] + [d.textlength(kicker, font=fk) if kicker else 0]) + pad * 2
    bh = sum(h for _, _, h, _ in items) + pad * 2 + (int(base * 0.85) if kicker else 0)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(base * 0.3), fill=(255, 255, 255, 240))
    d.rectangle([x0, y0, x0 + int(base * 0.16), y0 + bh], fill=YELLOW + (255,))
    y = y0 + pad
    if kicker:
        d.text((x0 + pad, y), kicker, font=fk, fill=(200, 30, 30, 255)); y += int(base * 0.85)
    for l, f, h, title in items:
        d.text((x0 + pad, y), l, font=f, fill=(NAVY if title else (25, 25, 25)) + (255,)); y += h
    img.save(path)

def brand_png(W, H, path, label='ISSUE LENS · EP14'):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    s = int(min(W, H) * 0.024); f = font(s)
    tw = d.textlength(label, font=f)
    x = W - tw - s * 2.2; y = s * 1.2
    d.rounded_rectangle([x - s * 0.6, y - s * 0.35, x + tw + s * 0.6, y + s * 1.45], radius=s // 2, fill=(18, 38, 74, 210))
    d.text((x, y), label, font=f, fill=(255, 255, 255, 255))
    img.save(path)

def thumbnail(bg_path, W, H, out, kicker, line1, line2, badge, accent=YELLOW, layout='landscape', platform=''):
    bg = cover(Image.open(bg_path), W, H)
    bg = ImageEnhance.Brightness(bg).enhance(1.05)
    img = bg.convert('RGBA'); d = ImageDraw.Draw(img)
    base = int(min(W, H) * (0.115 if layout == 'landscape' else (0.095 if layout == 'portrait' else 0.1)))
    f1 = font(base, black=True); f2 = font(int(base * 1.1), black=True)
    fk = font(int(base * 0.36)); fb = font(int(base * 0.42), black=True)
    maxw = int(W * (0.62 if layout == 'landscape' else (0.70 if layout == 'portrait' else 0.82)))
    l1 = wrap_px(d, line1, f1, maxw); l2 = wrap_px(d, line2, f2, maxw)
    # panel
    if layout == 'landscape':
        px0, py0 = int(W * 0.04), int(H * 0.16)
    elif layout == 'portrait':
        px0, py0 = int(W * 0.06), int(H * 0.22)
    else:
        px0, py0 = int(W * 0.06), int(H * 0.46)
    lh1 = int(base * 1.25); lh2 = int(base * 1.35)
    pw = max([d.textlength(l, font=f1) for l in l1] + [d.textlength(l, font=f2) for l in l2]) + base * 0.9
    ph = int(base * 0.6) + lh1 * len(l1) + lh2 * len(l2) + int(base * 0.4)
    d.rounded_rectangle([px0, py0 - int(base * 0.62), px0 + d.textlength(kicker, font=fk) + base * 0.6, py0 - int(base * 0.08)], radius=int(base * 0.12), fill=(200, 30, 30, 255))
    d.text((px0 + base * 0.3, py0 - int(base * 0.58)), kicker, font=fk, fill=(255, 255, 255, 255))
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=int(base * 0.2), fill=(0, 0, 0, 190))
    y = py0 + int(base * 0.3)
    for l in l1:
        d.text((px0 + base * 0.45, y), l, font=f1, fill=(255, 255, 255, 255)); y += lh1
    for l in l2:
        d.text((px0 + base * 0.45, y), l, font=f2, fill=accent + (255,)); y += lh2
    # badge
    bw = d.textlength(badge, font=fb) + base * 0.8
    bx = px0; by = py0 + ph + int(base * 0.35)
    d.rounded_rectangle([bx, by, bx + bw, by + int(base * 0.78)], radius=int(base * 0.39), fill=accent + (255,))
    d.text((bx + base * 0.4, by + base * 0.1), badge, font=fb, fill=(15, 15, 15, 255))
    if False and platform:
        fp = font(int(base * 0.3))
        tw = d.textlength(platform, font=fp)
        d.rounded_rectangle([W - tw - base * 1.0, H - base * 0.95, W - base * 0.4, H - base * 0.4], radius=int(base * 0.2), fill=(255, 255, 255, 230))
        d.text((W - tw - base * 0.7, H - base * 0.93), platform, font=fp, fill=(18, 38, 74, 255))
    img.convert('RGB').save(out, quality=92)
