"""
Génération de l'image statique du Badge de confiance
(ex: "⭐ 4,9/5 basé sur 248 avis"), à utiliser là où un iframe n'est
pas possible : signature d'e-mail, PDF, réseaux sociaux, impression...
"""
import math
from PIL import Image, ImageDraw, ImageFont

from .qr_utils import FONT_BOLD, FONT_REGULAR

GOLD = (245, 158, 11, 255)
EMPTY_STAR = (226, 232, 240, 255)
DARK_TEXT = (15, 23, 42, 255)
GRAY_TEXT = (100, 116, 139, 255)
LIGHT_BORDER = (226, 232, 240, 255)
BRAND_GRAY = (148, 163, 184, 255)


def _star_points(size):
    """Calcule les 10 points d'une étoile à 5 branches centrée dans un carré `size`."""
    cx = cy = size / 2
    outer_r = size / 2
    inner_r = outer_r * 0.38
    points = []
    for i in range(10):
        angle = math.pi / 2 + i * math.pi / 5
        r = outer_r if i % 2 == 0 else inner_r
        points.append((cx + r * math.cos(angle), cy - r * math.sin(angle)))
    return points


def _draw_star(size, fill_ratio):
    """Étoile RGBA de `size`x`size`, remplie de gauche à droite selon fill_ratio (0.0 à 1.0)."""
    margin = 2
    pts = [(x + margin, y + margin) for x, y in _star_points(size - margin * 2)]

    star_mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(star_mask).polygon(pts, fill=255)

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    empty_layer = Image.new("RGBA", (size, size), EMPTY_STAR)
    empty_layer.putalpha(star_mask)
    img = Image.alpha_composite(img, empty_layer)

    if fill_ratio > 0:
        rect_mask = Image.new("L", (size, size), 0)
        fill_w = round(size * min(1.0, fill_ratio))
        ImageDraw.Draw(rect_mask).rectangle([0, 0, fill_w, size], fill=255)
        combined_alpha = Image.composite(star_mask, Image.new("L", (size, size), 0), rect_mask)
        fill_layer = Image.new("RGBA", (size, size), GOLD)
        fill_layer.putalpha(combined_alpha)
        img = Image.alpha_composite(img, fill_layer)

    return img


def generate_badge_image(avg_rating, count):
    """
    Génère l'image du badge de confiance (640x200px) :
    étoiles, note moyenne et nombre d'avis, avec la mention TrustBeacon.
    """
    W, H = 640, 200
    canvas = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, W - 1, H - 1], outline=LIGHT_BORDER, width=2)

    pad = 28
    star_size = 34
    gap = 6

    full_stars = int(avg_rating)
    remainder = avg_rating - full_stars

    x, y = pad, pad
    for i in range(5):
        if i < full_stars:
            ratio = 1.0
        elif i == full_stars:
            ratio = remainder
        else:
            ratio = 0.0
        star_img = _draw_star(star_size, ratio)
        canvas.paste(star_img, (x, y), star_img)
        x += star_size + gap

    text_y = y + star_size + 10

    if count > 0:
        rating_font = ImageFont.truetype(FONT_BOLD, 46)
        rating_text = f"{avg_rating:.1f}".replace('.', ',') + "/5"
        draw.text((pad, text_y), rating_text, font=rating_font, fill=DARK_TEXT)
        bbox = draw.textbbox((0, 0), rating_text, font=rating_font)
        sub_y = text_y + (bbox[3] - bbox[1]) + 8
        sub_text = f"basé sur {count} avis" if count > 1 else "basé sur 1 avis"
    else:
        rating_font = ImageFont.truetype(FONT_BOLD, 34)
        draw.text((pad, text_y), "Nouveau", font=rating_font, fill=DARK_TEXT)
        bbox = draw.textbbox((0, 0), "Nouveau", font=rating_font)
        sub_y = text_y + (bbox[3] - bbox[1]) + 8
        sub_text = "Soyez le premier à laisser un avis"

    sub_font = ImageFont.truetype(FONT_REGULAR, 24)
    draw.text((pad, sub_y), sub_text, font=sub_font, fill=GRAY_TEXT)

    # Mention de la marque, en bas à droite
    brand_font = ImageFont.truetype(FONT_REGULAR, 18)
    brand_text = "TrustBeacon"
    bbox_b = draw.textbbox((0, 0), brand_text, font=brand_font)
    bw, bh = bbox_b[2] - bbox_b[0], bbox_b[3] - bbox_b[1]
    draw.text((W - pad - bw, H - pad - bh), brand_text, font=brand_font, fill=BRAND_GRAY)

    return canvas
