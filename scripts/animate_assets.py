"""Synthesize transparent multi-frame animations for characters and cars from clean RGBA cutouts."""

import base64
import io
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART_DIR = os.path.join(REPO_DIR, "assets", "artwork")
CUTOUT_DIR = os.path.join(REPO_DIR, "assets", "cutouts")
ANIM_DIR = os.path.join(REPO_DIR, "assets", "animated")
AUDIT_DIR = r"C:\Users\pranjali\.gemini\antigravity\brain\e6cec74f-6125-497f-bc8b-ef1be50453a5\scratch\anim_contact"
os.makedirs(ANIM_DIR, exist_ok=True)
os.makedirs(AUDIT_DIR, exist_ok=True)

NUM_FRAMES = 14


def load_cutout(name: str, target_w: int, pad_frac=(0.0, 0.0, 0.0, 0.0)) -> Image.Image:
    """Load transparent RGBA cutout, scale to target_w, and expand canvas with transparent padding."""
    im = Image.open(os.path.join(CUTOUT_DIR, f"{name}.png")).convert("RGBA")
    w, h = im.size
    if w != target_w:
        th = max(1, int(round(h * (target_w / w))))
        im = im.resize((target_w, th), Image.Resampling.LANCZOS)
    pw, ph = im.size
    pl = int(round(pw * pad_frac[0]))
    pt = int(round(ph * pad_frac[1]))
    pr = int(round(pw * pad_frac[2]))
    pb = int(round(ph * pad_frac[3]))
    if pl or pt or pr or pb:
        canvas = Image.new("RGBA", (pw + pl + pr, ph + pt + pb), (0, 0, 0, 0))
        canvas.paste(im, (pl, pt), im)
        return canvas
    return im


def load_art(name: str, target_w: int) -> Image.Image:
    im = Image.open(os.path.join(ART_DIR, name)).convert("RGBA")
    w, h = im.size
    if w != target_w:
        th = max(1, int(round(h * (target_w / w))))
        im = im.resize((target_w, th), Image.Resampling.LANCZOS)
    return im


def spin_elliptical_wheel(arr_rgba: np.ndarray, cx_f: float, cy_f: float, rx_f: float, ry_f: float, angle_rad: float) -> np.ndarray:
    """Rotate opaque wheel pixels smoothly inside a feathered elliptical tire region."""
    h, w, _ = arr_rgba.shape
    cx, cy = cx_f * w, cy_f * h
    rx, ry = max(4.0, rx_f * w), max(4.0, ry_f * h)

    y_idx, x_idx = np.ogrid[:h, :w]
    dx = (x_idx - cx) / rx
    dy = (y_idx - cy) / ry
    r2 = dx * dx + dy * dy
    mask = r2 <= 1.0
    if not np.any(mask):
        return arr_rgba

    r = np.sqrt(np.clip(r2, 0.0, 2.0))
    blend = np.clip((1.0 - r) / 0.22, 0.0, 1.0)

    cos_a = math.cos(-angle_rad)
    sin_a = math.sin(-angle_rad)
    src_dx = dx * cos_a - dy * sin_a
    src_dy = dx * sin_a + dy * cos_a
    src_x = np.clip(np.rint(cx + src_dx * rx).astype(int), 0, w - 1)
    src_y = np.clip(np.rint(cy + src_dy * ry).astype(int), 0, h - 1)

    out = arr_rgba.copy()
    alpha_mask = (arr_rgba[:, :, 3] > 30) & mask
    b = blend[alpha_mask, None]
    orig_px = arr_rgba[alpha_mask, :3].astype(np.float32)
    rot_px = arr_rgba[src_y[alpha_mask], src_x[alpha_mask], :3].astype(np.float32)
    out[alpha_mask, :3] = np.clip(orig_px * (1.0 - b) + rot_px * b, 0, 255).astype(np.uint8)
    return out


def add_glow_orb(layer: Image.Image, cx_f: float, cy_f: float, r_f: float, color: tuple, intensity: float) -> Image.Image:
    w, h = layer.size
    cx, cy = int(cx_f * w), int(cy_f * h)
    rad = max(4, int(r_f * min(w, h)))
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k, a_mul in [(1.0, 0.16), (0.62, 0.35), (0.32, 0.65), (0.14, 0.9)]:
        rk = max(2, int(rad * k))
        a = int(np.clip(255 * intensity * a_mul, 0, 240))
        d.ellipse([cx - rk, cy - rk, cx + rk, cy + rk], fill=(color[0], color[1], color[2], a))
    ov = ov.filter(ImageFilter.GaussianBlur(radius=max(2, rad // 5)))
    return Image.alpha_composite(layer, ov)


def draw_smoke_puffs(w: int, h: int, phase: float, region: tuple, color: tuple, dir_x: float = -1.0, count: int = 12) -> Image.Image:
    x0_f, y0_f, x1_f, y1_f = region
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rng = np.random.default_rng(42)
    seeds = [(rng.random(), rng.random(), 0.06 + rng.random() * 0.08, 0.22 + rng.random() * 0.24) for _ in range(count)]
    for sx, sy, rad_f, max_a in seeds:
        t = (sx + phase * (1.0 if dir_x > 0 else -1.0)) % 1.0
        px = int((x0_f + t * (x1_f - x0_f)) * w)
        py = int((y0_f + sy * (y1_f - y0_f) - 0.05 * math.sin(t * math.pi)) * h)
        rad = int(rad_f * min(w, h) * (0.75 + 0.5 * math.sin(t * math.pi)))
        fade = math.sin(t * math.pi)
        a = int(np.clip(255 * max_a * fade, 0, 145))
        d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=(color[0], color[1], color[2], a))
    return ov.filter(ImageFilter.GaussianBlur(radius=max(5, min(w, h) // 16)))


def draw_lightning(w: int, h: int, phase: float, x0_f: float, y0_f: float, x1_f: float, y1_f: float, color: tuple, seed: int) -> Image.Image:
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pulse = max(0.0, math.sin(phase * math.pi * 4.0 + seed))
    if pulse < 0.25:
        return ov
    d = ImageDraw.Draw(ov)
    rng = np.random.default_rng(seed + int(phase * 8))
    pts = []
    segs = 8
    for i in range(segs + 1):
        u = i / segs
        jx = (rng.random() - 0.5) * 0.05 * w if 0 < i < segs else 0
        jy = (rng.random() - 0.5) * 0.06 * h if 0 < i < segs else 0
        pts.append((x0_f * w + u * (x1_f - x0_f) * w + jx, y0_f * h + u * (y1_f - y0_f) * h + jy))
    d.line(pts, fill=(color[0], color[1], color[2], int(145 * pulse)), width=2)
    d.line(pts, fill=(240, 252, 255, int(235 * pulse)), width=1)
    return ov.filter(ImageFilter.GaussianBlur(radius=0.45))


def transform_rgba(base: Image.Image, scale_x: float, scale_y: float, tilt_deg: float, shift_y: int) -> Image.Image:
    """Apply smooth transform directly on transparent RGBA image (no rectangular edge clipping)."""
    bw, bh = base.size
    sw = max(4, int(round(bw * scale_x)))
    sh = max(4, int(round(bh * scale_y)))
    scaled = base.resize((sw, sh), Image.Resampling.LANCZOS)
    rotated = scaled.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=False, fillcolor=(0, 0, 0, 0))
    canvas = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    px = (bw - sw) // 2
    py = (bh - sh) // 2 + shift_y
    canvas.paste(rotated, (px, py), rotated)
    return canvas


def encode_png_rgba(im_rgba: Image.Image, colors: int = 224) -> str:
    """Encode transparent RGBA image as quantized indexed PNG with multi-level alpha tRNS table."""
    q = im_rgba.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    buf = io.BytesIO()
    q.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def encode_jpeg(im_rgba: Image.Image, quality: int = 76) -> str:
    rgb = im_rgba.convert("RGB")
    buf = io.BytesIO()
    rgb.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_cosmic_lambo(w: int = 360) -> list[str]:
    base = load_cutout("cosmic-lambo", w, pad_frac=(0.02, 0.16, 0.02, 0.04))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        arr = np.array(base)
        angle = p * 2.0 * math.pi
        arr = spin_elliptical_wheel(arr, 0.471, 0.725, 0.068, 0.185, angle)
        arr = spin_elliptical_wheel(arr, 0.925, 0.65, 0.04, 0.155, angle)
        dy = int(round(1.5 * math.sin(p * 2 * math.pi)))
        im = transform_rgba(Image.fromarray(arr, "RGBA"), 1.0, 1.0, 0.0, dy)

        bolt1 = draw_lightning(bw, bh, p, 0.35, 0.04, 0.68, 0.22, (56, 189, 248), 11)
        bolt2 = draw_lightning(bw, bh, (p + 0.38) % 1.0, 0.56, 0.05, 0.88, 0.24, (192, 132, 252), 23)
        im = Image.alpha_composite(im, bolt1)
        im = Image.alpha_composite(im, bolt2)
        hl_i = 0.5 + 0.4 * math.sin(p * 2 * math.pi)
        im = add_glow_orb(im, 0.275, 0.55 + dy / bh, 0.09, (56, 189, 248), hl_i)
        frames.append(encode_png_rgba(im))
    return frames


def build_chibi_ironman_flames(w: int = 165) -> list[str]:
    base = load_cutout("chibi-ironman-flames", w, pad_frac=(0.14, 0.10, 0.14, 0.06))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        dy = int(round(-5.0 * abs(math.sin(p * 2 * math.pi))))
        tilt = 2.6 * math.sin(p * 2 * math.pi)
        canvas = transform_rgba(base, 1.0, 1.0 + 0.02 * math.cos(p * 4 * math.pi), tilt, dy)

        sparks = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(sparks)
        rng = np.random.default_rng(77)
        for _ in range(14):
            sx = 0.15 + rng.random() * 0.7
            t = (0.55 + rng.random() * 0.4 - p * 0.75) % 1.0
            px = int((sx + 0.03 * math.sin(p * 2 * math.pi + sx * 10)) * bw)
            py = int(t * bh)
            r = 2
            a = int(210 * math.sin(t * math.pi))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(253, 224, 71, max(0, a)))
        canvas = Image.alpha_composite(canvas, sparks)

        glow = 0.5 + 0.45 * math.sin(p * 2 * math.pi)
        canvas = add_glow_orb(canvas, 0.49, 0.655 + dy / bh, 0.09, (56, 189, 248), glow)
        canvas = add_glow_orb(canvas, 0.77, 0.665 + dy / bh, 0.12, (0, 229, 255), glow)
        frames.append(encode_png_rgba(canvas))
    return frames


def build_drift_king(w: int = 350) -> list[str]:
    base = load_cutout("drift-king", w, pad_frac=(0.10, 0.10, 0.03, 0.06))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        arr = np.array(base)
        angle = p * 2.0 * math.pi * 2.0
        arr = spin_elliptical_wheel(arr, 0.211, 0.612, 0.036, 0.135, angle)
        arr = spin_elliptical_wheel(arr, 0.553, 0.668, 0.028, 0.145, angle)
        dy = int(round(1.5 * math.sin(p * 4 * math.pi)))
        im = transform_rgba(Image.fromarray(arr, "RGBA"), 1.0, 1.0, 0.0, dy)

        smoke = draw_smoke_puffs(bw, bh, p, (0.02, 0.36, 0.26, 0.76), (251, 191, 120), dir_x=-1.0, count=10)
        # Put smoke softly behind/overlapping rear rim cleanly
        im = Image.alpha_composite(smoke, im)
        hl_i = 0.55 + 0.4 * math.sin(p * 2 * math.pi)
        im = add_glow_orb(im, 0.76, 0.50 + dy / bh, 0.09, (224, 242, 254), hl_i)
        im = add_glow_orb(im, 0.915, 0.48 + dy / bh, 0.07, (224, 242, 254), hl_i * 0.85)
        frames.append(encode_png_rgba(im))
    return frames


def build_green_charger(w: int = 340) -> list[str]:
    base = load_cutout("green-charger", w, pad_frac=(0.03, 0.08, 0.05, 0.05))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        arr = np.array(base)
        arr = spin_elliptical_wheel(arr, 0.422, 0.725, 0.044, 0.165, p * 2 * math.pi)
        dy = int(round(1.2 * math.sin(p * 4 * math.pi)))
        im = transform_rgba(Image.fromarray(arr, "RGBA"), 1.0, 1.0, 0.0, dy)

        smoke = draw_smoke_puffs(bw, bh, p, (0.48, 0.25, 0.96, 0.76), (74, 222, 128), dir_x=1.0, count=12)
        im = Image.alpha_composite(im, smoke)
        hl_i = 0.55 + 0.4 * math.sin(p * 2 * math.pi)
        im = add_glow_orb(im, 0.115, 0.54 + dy / bh, 0.09, (220, 252, 231), hl_i)
        im = add_glow_orb(im, 0.295, 0.545 + dy / bh, 0.12, (220, 252, 231), hl_i)
        frames.append(encode_png_rgba(im))
    return frames


def build_gold_lambo(w: int = 270) -> list[str]:
    base = load_cutout("gold-lambo", w, pad_frac=(0.03, 0.08, 0.03, 0.06))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        arr = np.array(base)
        angle = p * 2.0 * math.pi
        arr = spin_elliptical_wheel(arr, 0.65, 0.63, 0.064, 0.22, angle)
        arr = spin_elliptical_wheel(arr, 0.915, 0.59, 0.04, 0.19, angle)
        dy = int(round(1.2 * math.sin(p * 4 * math.pi)))
        im = transform_rgba(Image.fromarray(arr, "RGBA"), 1.0, 1.0, 0.0, dy)

        # Falling subtle golden rain sparkles
        rain = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(rain)
        rng = np.random.default_rng(19)
        for _ in range(18):
            rx = rng.random()
            t = (rng.random() + p) % 1.0
            x_px = int((rx - t * 0.08) * bw) % bw
            y_px = int(t * bh)
            d.line([(x_px, y_px), (x_px - 3, y_px + 10)], fill=(253, 230, 138, 125), width=1)
        im = Image.alpha_composite(im, rain)
        hl_i = 0.5 + 0.45 * math.sin(p * 2 * math.pi)
        im = add_glow_orb(im, 0.48, 0.47 + dy / bh, 0.12, (254, 243, 199), hl_i)
        im = add_glow_orb(im, 0.075, 0.53 + dy / bh, 0.10, (254, 243, 199), hl_i * 0.9)
        frames.append(encode_png_rgba(im))
    return frames


def build_bmw_halo(w: int = 290) -> list[str]:
    base = load_cutout("bmw-halo", w, pad_frac=(0.03, 0.06, 0.03, 0.05))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        arr = np.array(base)
        arr = spin_elliptical_wheel(arr, 0.695, 0.70, 0.064, 0.21, p * 2 * math.pi)
        dy = int(round(1.2 * math.sin(p * 4 * math.pi)))
        im = transform_rgba(Image.fromarray(arr, "RGBA"), 1.0, 1.0, 0.0, dy)

        violet_i = 0.45 + 0.5 * max(0.0, math.sin(p * 2 * math.pi))
        cyan_i = 0.45 + 0.5 * max(0.0, math.sin(p * 2 * math.pi + math.pi * 0.6))
        im = add_glow_orb(im, 0.085, 0.45 + dy / bh, 0.10, (192, 132, 252), violet_i)
        im = add_glow_orb(im, 0.085, 0.49 + dy / bh, 0.09, (0, 229, 255), cyan_i)
        im = add_glow_orb(im, 0.525, 0.45 + dy / bh, 0.13, (192, 132, 252), violet_i)
        im = add_glow_orb(im, 0.52, 0.49 + dy / bh, 0.12, (0, 229, 255), cyan_i)
        frames.append(encode_png_rgba(im))
    return frames


def build_chibi_spiderman(w: int = 138) -> list[str]:
    # Generous left-top transparent pad so silk web shoots cleanly beyond silhouette
    base = load_cutout("chibi-spiderman", w, pad_frac=(0.24, 0.08, 0.06, 0.06))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        dy = int(round(-4.5 * abs(math.sin(p * 2 * math.pi))))
        tilt = 2.4 * math.sin(p * 2 * math.pi)
        scale_y = 1.0 + 0.02 * math.cos(p * 4 * math.pi)
        canvas = transform_rgba(base, 1.0, scale_y, tilt, dy)

        web_ov = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(web_ov)
        shoot = 0.08 + 0.22 * max(0.0, math.sin(p * 2 * math.pi))
        # Hand on padded image sits around (0.28, 0.55)
        hx, hy = int(0.26 * bw), int((0.55 + dy / bh) * bh)
        tx = max(3, int((0.26 - shoot) * bw))
        ty = max(3, int((0.55 - shoot * 0.65) * bh))
        d.line([(hx, hy), (tx, ty)], fill=(224, 242, 254, 225), width=2)
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(56, 189, 248, 240))
        canvas = Image.alpha_composite(canvas, web_ov)

        eye_i = 0.28 + 0.35 * max(0.0, math.sin(p * 2 * math.pi))
        canvas = add_glow_orb(canvas, 0.485, 0.368 + dy / bh, 0.07, (240, 249, 255), eye_i)
        canvas = add_glow_orb(canvas, 0.769, 0.368 + dy / bh, 0.07, (240, 249, 255), eye_i)
        frames.append(encode_png_rgba(canvas))
    return frames


def build_chibi_ironman_embers(w: int = 128) -> list[str]:
    base = load_cutout("chibi-ironman-embers", w, pad_frac=(0.14, 0.12, 0.14, 0.04))
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        dy = int(round(-4.0 * math.sin(p * 2 * math.pi)))
        tilt = 2.0 * math.sin(p * 2 * math.pi)
        canvas = transform_rgba(base, 1.0, 1.0, tilt, dy)

        embers = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(embers)
        rng = np.random.default_rng(105)
        for _ in range(18):
            ex = 0.12 + rng.random() * 0.76
            t = (rng.random() - p * 0.9) % 1.0
            px = int((ex + 0.03 * math.sin(p * 2 * math.pi + ex * 8)) * bw)
            py = int(t * bh)
            r = 2
            a = int(225 * math.sin(t * math.pi))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(251, 146, 60, max(0, a)))
        canvas = Image.alpha_composite(canvas, embers)

        glow = 0.5 + 0.45 * math.sin(p * 2 * math.pi)
        canvas = add_glow_orb(canvas, 0.473, 0.483 + dy / bh, 0.07, (56, 189, 248), glow)
        canvas = add_glow_orb(canvas, 0.652, 0.478 + dy / bh, 0.10, (0, 229, 255), glow)
        frames.append(encode_png_rgba(canvas))
    return frames


def build_repulsor_beam_frames(w: int = 440, quality: int = 76) -> list[str]:
    base = load_art("repulsor-beam.jpg", w)
    bw, bh = base.size
    frames = []
    for f in range(NUM_FRAMES):
        p = f / NUM_FRAMES
        im = base.copy()
        fx = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        palm_x, palm_y = int(0.64 * bw), int(0.53 * bh)

        for k in range(2):
            u = (p + k * 0.5) % 1.0
            rx = int(palm_x + u * (bw * 0.34))
            ry_rad = int(12 + u * 26)
            rx_rad = max(3, int(ry_rad * 0.35))
            a = int(180 * (1.0 - u))
            d.ellipse([rx - rx_rad, palm_y - ry_rad, rx + rx_rad, palm_y + ry_rad], outline=(0, 229, 255, a), width=2)

        im = Image.alpha_composite(im, fx.filter(ImageFilter.GaussianBlur(radius=0.8)))
        bolt1 = draw_lightning(bw, bh, p, 0.64, 0.53, 0.99, 0.49, (0, 229, 255), 31)
        bolt2 = draw_lightning(bw, bh, (p + 0.45) % 1.0, 0.64, 0.53, 0.99, 0.57, (125, 211, 252), 57)
        im = Image.alpha_composite(im, bolt1)
        im = Image.alpha_composite(im, bolt2)
        glow = 0.55 + 0.4 * math.sin(p * 2 * math.pi)
        im = add_glow_orb(im, 0.64, 0.53, 0.18, (0, 229, 255), glow)
        im = add_glow_orb(im, 0.265, 0.64, 0.11, (56, 189, 248), glow * 0.65)
        frames.append(encode_jpeg(im, quality))
    return frames


def save_contact_sheet(name: str, b64_list: list[str]):
    sample_indices = [0, 4, 8, 12]
    ims = []
    for idx in sample_indices:
        raw = base64.b64decode(b64_list[idx].split(",", 1)[1])
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        # Composite onto #0D1117 so transparent cutout preview matches GitHub dark canvas
        bg = Image.new("RGB", im.size, (13, 17, 23))
        bg.paste(im, (0, 0), im)
        ims.append(bg)
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 2, h * 2), (13, 17, 23))
    sheet.paste(ims[0], (0, 0))
    sheet.paste(ims[1], (w, 0))
    sheet.paste(ims[2], (0, h))
    sheet.paste(ims[3], (w, h))
    sheet.save(os.path.join(AUDIT_DIR, f"{name}_contact.jpg"), quality=88)


def main():
    builders = {
        "cosmic_lambo": (build_cosmic_lambo, 2.8),
        "chibi_ironman_flames": (build_chibi_ironman_flames, 2.2),
        "drift_king": (build_drift_king, 2.4),
        "green_charger": (build_green_charger, 2.6),
        "gold_lambo": (build_gold_lambo, 2.4),
        "bmw_halo": (build_bmw_halo, 2.6),
        "chibi_spiderman": (build_chibi_spiderman, 2.2),
        "chibi_ironman_embers": (build_chibi_ironman_embers, 2.2),
        "repulsor_beam": (build_repulsor_beam_frames, 2.2),
    }

    for key, (fn, dur_s) in builders.items():
        frames = fn()
        payload = {"key": key, "dur_s": dur_s, "count": len(frames), "frames": frames}
        out_json = os.path.join(ANIM_DIR, f"{key}.json")
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        save_contact_sheet(key, frames)
        print(f"Synthesized {key:22s}: {len(frames)} frames, dur={dur_s}s, file={os.path.getsize(out_json):,} bytes")


if __name__ == "__main__":
    main()
