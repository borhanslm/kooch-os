# Renders three original wallpapers (no third-party images): silk, dawn lake, green hills.
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
W, H = 1920, 1080
S = 2  # supersampling for clean edges
w, h = W * S, H * S
X, Y = np.meshgrid(np.linspace(0, 16 / 9, w, dtype=np.float32), np.linspace(0, 1, h, dtype=np.float32))
rng = np.random.default_rng(7)
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
def ramp(t, stops):
    t = np.clip(t, 0, 1); p = [s[0] for s in stops]; c = np.array([hexc(s[1]) for s in stops])
    return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1).astype(np.float32)
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def save(img, name):
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    a = np.asarray(im, np.float32) + rng.normal(0, 1.1, (H, W, 1))  # light grain hides banding
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out / name, quality=90, optimize=True)
def noise1(x, seed, octaves=6, base=1.5, gain=.5):
    r = np.random.default_rng(seed); y = np.zeros_like(x); amp = 1; f = base
    for _ in range(octaves):
        g = r.uniform(-1, 1, 400); p = x * f + r.uniform(0, 50); i = np.floor(p).astype(int); u = p - i; u = u * u * (3 - 2 * u)
        y += amp * (g[i % 400] * (1 - u) + g[(i + 1) % 400] * u); amp *= gain; f *= 2
    return y

# 1. Silk: broad folds of light cloth
u = X * .86 + Y * .5; v = Y * .9 - X * .42
f = v * 3.1 + .55 * np.sin(u * 2.3 + .6) + .22 * np.sin(u * 4.1 + v * 2.2)
hgt = np.sin(f * 2.1) * .5 + .24 * np.sin(f * 4.4 + u * 1.6) + .08 * np.sin(f * 9 + u * 3)
gy, gx = np.gradient(hgt, 1 / h, (16 / 9) / w)
nrm = np.sqrt(gx ** 2 + gy ** 2 + 34)
light = (gx * -.55 + gy * -.62 + 5.8 * .56) / nrm
base = ramp(X / (16 / 9) * .62 + (1 - Y) * .38 + hgt * .10, [(0, '#5f86e8'), (.3, '#8db4f7'), (.52, '#c9dcfb'), (.72, '#f3dfe6'), (1, '#ffc9ad')])
sh = np.clip((light.max() - light) / (light.max() - light.min()), 0, 1) ** 1.5
img = mix(base * 1.04, base ** 1.5 * (.55 + .45 * hexc('#7f95f5')), sh * .62)  # coloured shade, never grey
img = img + .10 * np.clip(light - .62, 0, 1)[..., None]
save(img, 'silk.jpg')

# 2. Dawn: mountains above still water
hz = .64
sky = ramp(Y / hz, [(0, '#0e1a3a'), (.35, '#26386b'), (.62, '#6b5b95'), (.82, '#d98a8b'), (1, '#ffcf9c')])
sun = np.exp(-(((X - 1.12) / .55) ** 2 + ((Y - hz) / .30) ** 2)); sky = sky + sun[..., None] * hexc('#ffb37a') * .42
stars = np.zeros((h, w), np.float32)
for _ in range(230):
    sx, sy = rng.integers(0, w - 4), int(rng.beta(1, 2.6) * h * .38); stars[sy:sy + 2, sx:sx + 2] = rng.uniform(.25, .9)
sky += stars[..., None] * np.clip(1 - Y / .40, 0, 1)[..., None]
land = sky.copy(); x1 = X[0]
for seed, top, amp, b, col, haze in [(3, .47, .075, 1.6, '#7d6f9f', .50), (11, .515, .070, 2.1, '#51527f', .34), (23, .56, .055, 2.6, '#2f365f', .20), (31, .605, .030, 4.2, '#161d3c', .05)]:
    n = noise1(x1, seed, 8, b); ridge = top - amp * (n - n.mean()) / n.std() * .62
    d = Y - ridge[None, :]; m = np.clip(d * h / 2, 0, 1)
    c = hexc(col)[None, None] * np.ones_like(sky); c = mix(c, np.ones_like(sky) * hexc('#f0a58e'), np.clip(d / (hz - top + .02), 0, 1) ** 1.6 * haze)
    land = mix(land, c, m)
iy = np.arange(h); hp = int(hz * h); refl = land.copy()
depth = np.arange(h - hp)
for k in depth:
    src = max(hp - 1 - int(k * 1.06), 0); wob = (np.sin(k * .16 + 11 * np.sin(k * .021)) * (1 + k * .012)).astype(int) if hasattr(k, 'astype') else 0
    refl[hp + k] = np.roll(land[src], int(wob), axis=0)
water = np.clip((Y - hz) / (1 - hz), 0, 1)
refl = np.where((Y >= hz)[..., None], mix(refl * .80, np.ones_like(sky) * hexc('#0c1530'), water ** .9 * .72), refl)
blur = np.asarray(Image.fromarray((np.clip(refl, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
refl = np.where((Y >= hz)[..., None], blur, refl)
mist = np.exp(-((Y - hz) / .016) ** 2) * .34
save(mix(refl, np.ones_like(sky) * hexc('#ffd9b8'), mist), 'dawn.jpg')

# 3. Hills: rolling green fields under a clear morning sky
sky = ramp(Y / .62, [(0, '#4f9fdc'), (.5, '#9fd0f0'), (1, '#f3f6e9')])
img = sky
for i, (base_y, a1, f1, p1, a2, f2, p2, top, bot) in enumerate([
    (.50, .034, 2.6, .4, .012, 6.1, 1.2, '#a9cdb9', '#8fbf9f'), (.56, .055, 2.0, 2.3, .010, 5.2, .3, '#9ccb7f', '#6fae68'),
    (.66, .080, 1.7, 4.4, .012, 4.4, 2.0, '#8ac45c', '#4c9550'), (.82, .095, 1.45, 1.1, .010, 3.7, .9, '#79bb4b', '#2f7d48')]):
    ridge = base_y - a1 * np.sin(x1 * f1 + p1) - a2 * np.sin(x1 * f2 + p2)
    slope = np.gradient(ridge, x1)
    d = Y - ridge[None, :]; m = np.clip(d * h / 2, 0, 1)
    c = ramp(np.clip(d / .26, 0, 1), [(0, top), (1, bot)])
    shade = .5 + .5 * np.tanh(slope[None, :] * 5.5 + d * 2.2)
    c = c * (1.10 - .26 * shade[..., None]); c = c + np.exp(-(d / .012) ** 2)[..., None] * hexc('#f4f3b0') * .16
    if i > 1:
        rows = np.sin((d * (95 - i * 14) + .55 * np.sin(X * 2.2 + i)) * 2 * np.pi / 1.9); c = c * (1 + .022 * rows[..., None] * np.clip(d / .05, 0, 1)[..., None])
    img = mix(img, c, m)
save(img, 'hills.jpg')
print([(p.name, p.stat().st_size // 1024) for p in out.glob('*.jpg')])
