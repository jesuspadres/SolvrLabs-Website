"""Tidy the bottom of Recharge home renders so no half-hidden card shows around the floating tab bar.
python3 clean_bottom.py <in.png|webp> <out.png> home|detail
Coordinates are for the 600x1304 iphone18pro renders; they scale with width.
home:   ends the last card cleanly above the tab bar, removes the card peeking below it, keeps the tab bar.
detail: removes only the row peeking below the tab bar.
sheet:  no tab bar; removes the section peeking at the very bottom.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw

src, dst, kind = sys.argv[1:4]
im = Image.open(src).convert('RGBA')
k = im.width / 600
S = lambda v: round(v * k)
o = np.array(im).astype(float)
a = o.copy()
H, W = a.shape[:2]
cream = np.array([246, 241, 231], float)

def mask_round(box, r):
    m = Image.new('L', (W * 3, H * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle([v * 3 for v in box], r * 3, fill=255)
    return np.asarray(m.resize((W, H), Image.LANCZOS)).astype(float) / 255

tab = np.maximum(mask_round((S(30), S(1182), S(466), S(1273)), S(45.5)),
                 mask_round((S(474), S(1182), S(570), S(1273)), S(46)))
top = {'home': S(1140), 'detail': S(1273), 'sheet': S(1238)}[kind]
if kind == 'sheet':
    tab = tab * 0
region = np.zeros((H, W)); region[top:] = 1

if kind == 'home':
    pink = o[S(1132), S(30), :3]
    card = mask_round((S(24), S(1000), S(575), S(1172)), S(26))
    fill = np.where(card[..., None] > 0, cream * (1 - card[..., None]) + pink * card[..., None], cream)
    # keep the character on the right, cut cleanly by the card's own edge
    keep = np.zeros((H, W), bool)
    keep[S(1140):S(1180), S(458):S(572)] = True
    keep &= card > 0.5
    pill = np.array([220, 207, 188], float)
    keep &= np.abs(o[..., :3] - pill).sum(-1) > 36   # drop the slide button's tip, keep the character
else:
    fill = np.broadcast_to(cream, (H, W, 3))
    keep = np.zeros((H, W), bool)

w = region * (1 - tab) * (~keep)
a[..., :3] = o[..., :3] * (1 - w[..., None]) + fill * w[..., None]

# home indicator
hi = mask_round((S(193), S(1283), S(407), S(1289)), S(3))
hi = hi * (1 - tab)
a[..., :3] = a[..., :3] * (1 - hi[..., None]) + np.array([24, 24, 24]) * hi[..., None]
a[..., 3] = o[..., 3]
Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA').save(dst)
