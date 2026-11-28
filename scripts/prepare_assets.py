import os
import imageio_ffmpeg
import numpy as np
from PIL import Image

REPO_DIR = r"C:\Users\pranjali\OneDrive\Documents\pranjali_profile_studio\pranjalisantani_repo"
ART_OUT = os.path.join(REPO_DIR, "assets", "artwork")
CHECK_OUT = r"C:\Users\pranjali\.gemini\antigravity\brain\e6cec74f-6125-497f-bc8b-ef1be50453a5\scratch\crop_audit"
os.makedirs(ART_OUT, exist_ok=True)
os.makedirs(CHECK_OUT, exist_ok=True)

UPLOAD_DIR = r"C:\Users\pranjali\.gemini\antigravity\brain\e6cec74f-6125-497f-bc8b-ef1be50453a5\.user_uploaded"

# Define (filename, output_name, crop_box_frac (l,t,r,b), max_dim, quality)
ART_SPECS = [
    ("media_1795799036056_e65b366c.jpg", "hero-iron-woman.jpg", (0.0, 0.0, 1.0, 1.0), 640, 86),
    ("media_1795799031790_357c9b00.jpg", "cosmic-lambo.jpg", (0.0, 0.055, 0.92, 0.935), 600, 86),
    ("media_1795799124625_0a5982aa.jpg", "chibi-ironman-flames.jpg", (0.015, 0.015, 0.985, 0.962), 480, 86),
    ("media_1795799045895_6d288df1.jpg", "drift-king.jpg", (0.0, 0.0, 1.0, 1.0), 600, 86),
    ("media_1795799027906_f62eccd4.jpg", "curiosity-duo.jpg", (0.0, 0.0, 1.0, 1.0), 600, 86),
    ("media_1795799042371_4c307321.jpg", "repulsor-beam.jpg", (0.0, 0.0, 1.0, 1.0), 640, 86),
    ("media_1795799116959_83001635.jpg", "green-charger.jpg", (0.0, 0.03, 1.0, 0.98), 520, 86),
    ("media_1795799023785_aa312efa.jpg", "lanyard-badge.jpg", (0.0, 0.0, 1.0, 1.0), 640, 88),
    ("media_1795799122227_83ca7dd7.jpg", "gold-lambo.jpg", (0.0, 0.0, 1.0, 1.0), 500, 86),
    ("media_1795799127043_a835d39d.jpg", "chibi-spiderman.jpg", (0.015, 0.02, 0.985, 0.985), 440, 86),
    ("media_1795799119999_92d2f889.jpg", "bmw-halo.jpg", (0.0, 0.0, 1.0, 1.0), 500, 86),
    ("media_1795799039006_ffdf736b.jpg", "contact-globe.jpg", (0.0, 0.0, 1.0, 1.0), 620, 86),
    ("media_1795799129594_df6bd08f.jpg", "chibi-ironman-embers.jpg", (0.012, 0.03, 0.988, 0.99), 440, 86),
]

for src_name, out_name, (fl, ft, fr, fb), max_d, q in ART_SPECS:
    im = Image.open(os.path.join(UPLOAD_DIR, src_name)).convert("RGB")
    w, h = im.size
    cropped = im.crop((int(w * fl), int(h * ft), int(w * fr), int(h * fb)))
    cropped.thumbnail((max_d, max_d), Image.Resampling.LANCZOS)
    dest = os.path.join(ART_OUT, out_name)
    cropped.save(dest, format="JPEG", quality=q, optimize=True)
    # Save comparison copy for cosmic_lambo, chibi_ironman_flames, chibi_spiderman, chibi_ironman_embers
    if out_name in ("cosmic-lambo.jpg", "chibi-ironman-flames.jpg", "chibi-spiderman.jpg", "chibi-ironman-embers.jpg"):
        cropped.save(os.path.join(CHECK_OUT, out_name))
    print(f"Prepared {out_name:26s}: {cropped.size}, {os.path.getsize(dest)} bytes")

# Test video frame crops (mahalaxmi, sparvyom, tgc)
VIDEO_SPECS = [
    ("mahalaxmi", "media_1795803309415_4dbc87c7.mp4", (0.0, 0.028, 1.0, 1.0)),
    ("tgc", "media_1795803328520_9441cc85.mp4", (0.0, 0.0, 0.985, 0.955)),
    ("sparvyom", "media_1795803328546_a8a111aa.mp4", (0.024, 0.055, 0.976, 0.945)),
]
for label, src_name, (fl, ft, fr, fb) in VIDEO_SPECS:
    reader = imageio_ffmpeg.read_frames(os.path.join(UPLOAD_DIR, src_name))
    hdr = next(reader)
    frames = list(reader)
    w, h = hdr["size"]
    mid = Image.frombytes("RGB", (w, h), frames[len(frames) // 2])
    cropped = mid.crop((int(w * fl), int(h * ft), int(w * fr), int(h * fb)))
    cropped.thumbnail((460, 260), Image.Resampling.LANCZOS)
    chk = os.path.join(CHECK_OUT, f"vid_{label}.jpg")
    cropped.save(chk, quality=78, optimize=True)
    print(f"Video sample {label}: {cropped.size}, {os.path.getsize(chk)} bytes")
