"""iPhone 18 Pro front frame built around the render's own screen shape.

The render library PNGs carry the display's real continuous-corner alpha. The glass border, aluminium
band and buttons are grown outward from that exact shape (distance field), so every corner stays
concentric with the display, like the real device.
Proportions (Apple specs: 71.9 mm wide body, 402 pt display at 460 ppi = 66.6 mm): each side has
2.65 mm of black glass + metal edge = 4.0% of display width: 2.45% glass border, 1.55% visible metal.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

BORDER, BAND, BTN = 0.0245, 0.0155, 0.0075   # fractions of display width
# metal profile across the visible edge, inner (0) to outer (1): seam, bright chamfer, polished round-over, falloff
PROFILE_T = [0.0, 0.10, 0.22, 0.45, 0.70, 0.88, 1.0]
PROFILE_V = [28, 120, 232, 196, 150, 108, 70]
TINT = np.array([1.0, 1.0, 1.03])  # faint cool cast of silver aluminium


def framed(shot_path, sw):
    shot = Image.open(shot_path).convert('RGBA')
    sh = round(shot.height * sw / shot.width)
    shot = shot.resize((sw, sh), Image.LANCZOS)
    border, band, btn = BORDER * sw, BAND * sw, max(2.0, BTN * sw)
    pad = int(np.ceil(border + band + btn)) + 3
    W, H = sw + 2 * pad, sh + 2 * pad
    inside = np.zeros((H, W), bool)
    inside[pad:pad + sh, pad:pad + sw] = np.asarray(shot.getchannel('A')) > 127
    d = ndimage.distance_transform_edt(~inside)            # px from the display edge, outward
    gy, gx = np.gradient(ndimage.gaussian_filter(d, 1.2))
    n = np.hypot(gx, gy) + 1e-6
    nx, ny = gx / n, gy / n                                 # outward normal
    light = -(nx * -0.55 + ny * -0.83)                     # light from upper left
    out = np.zeros((H, W, 4), float)

    # black glass border (with a whisper of grey at its outer lip)
    a_glass = np.clip(border - d + 0.5, 0, 1)
    out[..., :3] = 6
    out[..., 3] = a_glass * 255

    # aluminium band
    t = np.clip((d - border) / band, 0, 1)
    v = np.interp(t, PROFILE_T, PROFILE_V) + 30 * light * np.sin(np.pi * t)
    metal = np.clip(v[..., None] * TINT, 0, 255)
    a_band = np.clip(border + band - d + 0.5, 0, 1) * np.clip(d - border + 0.5, 0, 1)
    out[..., :3] = out[..., :3] * (1 - a_band[..., None]) + metal * a_band[..., None]
    out[..., 3] = np.maximum(out[..., 3], np.clip(border + band - d + 0.5, 0, 1) * 255)

    # side buttons: action, volume up, volume down (left); side button, camera control (right)
    yy = (np.arange(H)[:, None] - pad) / sh
    xx = np.arange(W)[None, :]
    left, right = xx < pad + sw * 0.5, xx >= pad + sw * 0.5
    zones = [(left, 0.170, 0.043), (left, 0.240, 0.072), (left, 0.330, 0.072),
             (right, 0.268, 0.108), (right, 0.505, 0.058)]
    tb = np.clip((d - border - band) / btn, 0, 1)
    for side, top, ln in zones:
        r = btn  # rounded ends
        inside_y = (yy >= top) & (yy <= top + ln)
        endfade = np.clip(np.minimum((yy - top) * sh, (top + ln - yy) * sh) / r, 0, 1)
        m = side & inside_y & (d > border + band - 1) & (d <= border + band + btn * np.sqrt(endfade) + 0.5)
        a = m * np.clip(border + band + btn * np.sqrt(endfade) - d + 0.5, 0, 1)
        bv = np.interp(tb, [0, 0.3, 0.7, 1], [150, 205, 150, 90]) + 20 * light
        bm = np.clip(bv[..., None] * TINT, 0, 255)
        out[..., :3] = out[..., :3] * (1 - a[..., None]) + bm * a[..., None]
        out[..., 3] = np.maximum(out[..., 3], a * 255)

    im = Image.fromarray(out.astype(np.uint8), 'RGBA')
    im.alpha_composite(shot, (pad, pad))
    # faint glass reflection across the upper display
    a = np.zeros((sh, sw), np.uint8)
    a[: sh // 2] = np.linspace(16, 0, sh // 2).astype(np.uint8)[:, None]
    a = np.minimum(a, np.asarray(shot.getchannel('A')))
    sheen = Image.new('RGBA', (sw, sh), (255, 255, 255, 0))
    sheen.putalpha(Image.fromarray(a))
    im.alpha_composite(sheen, (pad, pad))
    return im


if __name__ == '__main__':
    import sys
    framed(sys.argv[1], int(sys.argv[2])).save(sys.argv[3])
