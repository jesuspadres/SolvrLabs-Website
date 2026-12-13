"""Recharge blog headers: real app screenshots in iPhone frames on a soft backdrop.

python3 compose.py <spec.json> <shots_dir> <out_dir>
Writes <slug>.png (1200x630), <slug>-1200.webp, <slug>-2400.webp per header.
"""
import json, sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2400, 1260
SS = 3  # supersample for masks


def hex2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def gradient(stops, angle_deg):
    """Linear gradient with stops [(pos, hex), ...]."""
    a = math.radians(angle_deg)
    xs, ys = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, H / W, H))
    t = xs * math.cos(a) + ys * math.sin(a)
    t = (t - t.min()) / (t.max() - t.min())
    pos = [s[0] for s in stops]
    cols = np.array([hex2rgb(s[1]) for s in stops], dtype=float)
    out = np.zeros((H, W, 3))
    for c in range(3):
        out[..., c] = np.interp(t, pos, cols[:, c])
    return Image.fromarray(out.astype(np.uint8), 'RGB').convert('RGBA')


def blob(canvas, cx, cy, r, color, alpha, blur):
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rgb = hex2rgb(color)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb + (int(255 * alpha),))
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(canvas, layer)


def disc(canvas, d):
    """Crisp anti-aliased circle (filled, or a ring when 'stroke' is set)."""
    cx, cy, r = d['x'] * W, d['y'] * H, d['r'] * W
    m = Image.new('L', (W // 2, H // 2), 0)  # draw at 1/2 then 3x for AA without huge memory
    k = 0.5 * SS
    big = Image.new('L', (int(W * k), int(H * k)), 0)
    dr = ImageDraw.Draw(big)
    box = [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]
    if d.get('stroke'):
        dr.ellipse(box, outline=255, width=int(d['stroke'] * k))
    else:
        dr.ellipse(box, fill=255)
    mask = big.resize((W, H), Image.LANCZOS).point(lambda v: int(v * d['alpha']))
    layer = Image.new('RGBA', canvas.size, hex2rgb(d['color']) + (0,))
    layer.putalpha(mask)
    return Image.alpha_composite(canvas, layer)


def rounded_mask(size, radius):
    w, h = size
    m = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius * SS, fill=255)
    return m.resize((w, h), Image.LANCZOS)


from iphone import framed


def phone(shot_path, screen_w):
    """Real screen inside an iPhone 18 Pro front frame (see iphone.py)."""
    return framed(shot_path, screen_w)


def place(canvas, ph, cx, top, angle, shadow=0.24, shadow_color='#1d264e'):
    if angle:
        ph = ph.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = round(cx - ph.width / 2)
    y = round(top)
    # soft shadow from the phone's own alpha
    a = ph.getchannel('A')
    for blur, dy, op in ((70, 60, shadow), (18, 14, shadow * 0.6)):
        sh = Image.new('RGBA', ph.size, hex2rgb(shadow_color) + (0,))
        sh.putalpha(a.point(lambda v, op=op: int(v * op)))
        pad = blur * 3
        big = Image.new('RGBA', (ph.width + 2 * pad, ph.height + 2 * pad), (0, 0, 0, 0))
        big.alpha_composite(sh, (pad, pad))
        big = big.filter(ImageFilter.GaussianBlur(blur))
        canvas = paste_clip(canvas, big, x - pad, y + dy - pad)
    canvas = paste_clip(canvas, ph, x, y)
    return canvas


def paste_clip(canvas, im, x, y):
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    layer.paste(im, (x, y), im)
    return Image.alpha_composite(canvas, layer)



def clay(canvas, c, clay_dir, shadow_color, shadow):
    im = Image.open(os.path.join(clay_dir, c['img'])).convert('RGBA')
    if c.get('flip'):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    h = round(c['h'] * H)
    w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    x = round(c['x'] * W - w / 2)
    y = round(c['bottom'] * H - h)
    sc = hex2rgb(shadow_color)
    # contact shadow: flat ellipse under the feet
    cw, ch = w * c.get('foot', 0.7), h * 0.07
    cx, cy = x + w / 2 + c.get('foot_dx', 0) * w, y + h - ch * 0.35
    layer = Image.new('RGBA', canvas.size, sc + (0,))
    m = Image.new('L', canvas.size, 0)
    ImageDraw.Draw(m).ellipse([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], fill=int(255 * min(1, shadow * 1.8)))
    layer.putalpha(m.filter(ImageFilter.GaussianBlur(ch * 0.45)))
    canvas = Image.alpha_composite(canvas, layer)
    # soft cast shadow from the cut-out itself
    sh = Image.new('RGBA', im.size, sc + (0,))
    sh.putalpha(im.getchannel('A').point(lambda v: int(v * shadow * 0.8)))
    pad = 90
    big = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(34))
    canvas = paste_clip(canvas, big, x - pad + 18, y - pad + 30)
    return paste_clip(canvas, im, x, y)


def build(spec, shots_dir, clay_dir=None):
    bg = spec['backdrop']
    c = gradient([tuple(s) for s in bg['stops']], bg.get('angle', 0))
    for d in bg.get('discs', []):
        c = disc(c, d)
    for b in bg.get('blobs', []):
        c = blob(c, b['x'] * W, b['y'] * H, b['r'] * W, b['color'], b['alpha'], b.get('blur', 120))
    # grain so big gradients don't band
    noise = np.random.default_rng(7).normal(0, 2.2, (H, W, 1))
    arr = np.array(c).astype(float)
    arr[..., :3] = np.clip(arr[..., :3] + noise, 0, 255)
    c = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    for p in spec['phones']:  # back to front
        ph = phone(os.path.join(shots_dir, p['shot']), round(p['w'] * W))
        c = place(c, ph, p['x'] * W, p['top'] * H, p.get('angle', 0),
                  bg.get('shadow', 0.24), bg.get('shadow_color', '#1d264e'))
    for cl in spec.get('clay', []):
        c = clay(c, cl, clay_dir, bg.get('shadow_color', '#1d264e'), bg.get('shadow', 0.24))
    return c.convert('RGB')


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    shots, out = sys.argv[2], sys.argv[3]
    clay_dir = os.environ.get('CLAY_DIR', 'clay/cut')
    os.makedirs(out, exist_ok=True)
    only = sys.argv[4:]
    for s in specs:
        if only and s['slug'] not in only:
            continue
        im = build(s, shots, clay_dir)
        im.save(os.path.join(out, f"{s['slug']}-2400.webp"), quality=90, method=6)
        small = im.resize((1200, 630), Image.LANCZOS)
        small.save(os.path.join(out, f"{s['slug']}-1200.webp"), quality=88, method=6)
        small.save(os.path.join(out, f"{s['slug']}.png"), optimize=True)
        print('made', s['slug'])
