from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path('static/images')
out.mkdir(parents=True, exist_ok=True)

images = [
    ('hero-1400.jpg', (1400, 900), 'Hero Image 1400w'),
    ('hero-800.jpg', (800, 600), 'Hero Image 800w'),
    ('hero-640.jpg', (640, 426), 'Hero Image 640w'),
    ('og-default.jpg', (1200, 630), 'Epinmi Akoko OG'),
]

for name, size, text in images:
    path = out / name
    if path.exists():
        print(f'Skipped existing {path}')
        continue

    img = Image.new('RGB', size, (43, 33, 22))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('arial.ttf', min(64, size[0] // 15))
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([0, size[1] - th - 40, size[0], size[1]], fill=(0, 0, 0, 127))
    draw.text(((size[0] - tw) / 2, size[1] - th - 20), text, fill=(255, 222, 89), font=font)
    img.save(path, quality=85)
    print(f'Created {path}')
