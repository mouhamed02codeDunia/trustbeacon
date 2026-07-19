"""
Génération de QR Codes pour les Espaces d'avis TrustBeacon.

Deux formats sont proposés :
- generate_qr_code()   : le QR code seul, en haute résolution, pour être
                         intégré librement (facture, emballage, site web...).
- generate_qr_poster() : une affiche A6 prête à imprimer (300 dpi), avec le
                         nom de l'espace, un message d'accroche et le QR code,
                         pensée pour être posée sur un comptoir ou remise
                         avec une carte de visite.
"""
import os
from io import BytesIO

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = os.path.join(os.path.dirname(__file__), 'fonts')
FONT_BOLD = os.path.join(FONT_DIR, 'Outfit-Bold.ttf')
FONT_REGULAR = os.path.join(FONT_DIR, 'Outfit-Regular.ttf')


def generate_qr_code(data, fill_color="#111827", back_color="#FFFFFF", box_size=14, border=2):
    """Génère une image PIL du QR code pur, en haute résolution."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    return img.convert('RGB')


def _fit_text(draw, text, font_path, max_width, max_size, min_size=20):
    """Renvoie la plus grande police (jusqu'à max_size) qui tient dans max_width sur une ligne."""
    size = max_size
    while size > min_size:
        font = ImageFont.truetype(font_path, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(font_path, min_size)


def _wrap_text(draw, text, font, max_width):
    """Découpe un texte en plusieurs lignes pour qu'il tienne dans max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _centered_text(draw, text, font, y, canvas_width, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text(((canvas_width - w) / 2, y), text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def generate_qr_poster(space, url):
    """
    Affiche A6 (1240x1748 px, 300 dpi) prête à imprimer :
    comptoir, carte de visite, facture ou emballage.
    """
    W, H = 1240, 1748
    accent = space.accent_color or "#6366f1"

    canvas = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)

    # --- Bandeau d'en-tête avec le nom de l'espace ---
    header_h = 300
    draw.rectangle([0, 0, W, header_h], fill=accent)
    title_font = _fit_text(draw, space.name, FONT_BOLD, W - 160, 74, 34)
    bbox = draw.textbbox((0, 0), space.name, font=title_font)
    th = bbox[3] - bbox[1]
    draw.text(
        ((W - (bbox[2] - bbox[0])) / 2, (header_h - th) / 2 - bbox[1]),
        space.name, font=title_font, fill="#FFFFFF",
    )

    # --- Message d'accroche ---
    cta_font = ImageFont.truetype(FONT_REGULAR, 40)
    cta_lines = _wrap_text(
        draw, "Scannez ce code et laissez-nous votre avis en quelques secondes !",
        cta_font, W - 160,
    )
    y = header_h + 60
    for line in cta_lines:
        line_h = _centered_text(draw, line, cta_font, y, W, "#111827")
        y += line_h + 18

    # --- QR Code (encadré blanc pour un bon contraste à l'impression) ---
    qr_img = generate_qr_code(url, fill_color="#111827", back_color="#FFFFFF")
    qr_size = 760
    qr_img = qr_img.resize((qr_size, qr_size), Image.LANCZOS)
    qr_x = (W - qr_size) // 2
    qr_y = y + 40
    pad = 30
    draw.rectangle(
        [qr_x - pad, qr_y - pad, qr_x + qr_size + pad, qr_y + qr_size + pad],
        outline="#E5E7EB", width=3, fill="#FFFFFF",
    )
    canvas.paste(qr_img, (qr_x, qr_y))

    # --- Pied de page ---
    footer_y = qr_y + qr_size + pad + 50
    footer_font = ImageFont.truetype(FONT_REGULAR, 30)
    _centered_text(draw, "Propulsé par TrustBeacon", footer_font, footer_y, W, "#9CA3AF")

    return canvas


def image_to_png_bytes(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer
