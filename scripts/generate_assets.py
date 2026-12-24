#!/usr/bin/env python3
"""Gera assets visuais estáticos do Klughub Codex:
- assets/og-image.png (1200x630) — cartão Open Graph / Twitter Card
- assets/icon-192.png (192x192) — ícone PWA / Apple Touch Icon
- assets/icon-512.png (512x512) — ícone PWA grande
- assets/icon.svg — ícone vetorial
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT_SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
FONT_SERIF_REG = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_SANS_SEMI = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def draw_codex_mark(draw: ImageDraw.ImageDraw, x: int, y: int, size: int) -> None:
    s = size / 40.0
    r = int(round(9 * s))
    pad = int(round(2 * s))
    draw.rounded_rectangle(
        [x + pad, y + pad, x + size - pad, y + size - pad],
        radius=r,
        fill="#2b4f7c",
        outline="#deb05e",
        width=max(2, int(round(1.2 * s))),
    )
    lw = max(2, int(round(1.9 * s)))
    # Página esquerda
    left_pts = [
        (x + 11.5 * s, y + 11.5 * s),
        (x + 19.6 * s, y + 11.5 * s),
        (x + 21.8 * s, y + 13.8 * s),
        (x + 21.8 * s, y + 28.5 * s),
        (x + 19.6 * s, y + 27.0 * s),
        (x + 11.5 * s, y + 27.0 * s),
    ]
    draw.polygon(left_pts, outline="#faf8f3", width=lw)
    # Página direita
    right_pts = [
        (x + 28.5 * s, y + 11.5 * s),
        (x + 21.2 * s, y + 11.5 * s),
        (x + 20.0 * s, y + 13.8 * s),
        (x + 20.0 * s, y + 28.5 * s),
        (x + 21.6 * s, y + 27.0 * s),
        (x + 28.5 * s, y + 27.0 * s),
    ]
    draw.polygon(right_pts, outline="#deb05e", width=lw)
    # Ponto central dourado
    cx, cy = x + 20 * s, y + 19.6 * s
    cr = 2.4 * s
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill="#deb05e")


def generate_icon_png(size: int, out_path: Path) -> None:
    # Supersampling 2x para traço liso
    big = size * 2
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw_codex_mark(draw, 0, 0, big)
    img = img.resize((size, size), Image.Resampling.LANCZOS)
    img.save(out_path, "PNG", optimize=True)


def generate_og_image(out_path: Path) -> None:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), "#132238")
    draw = ImageDraw.Draw(img)

    # Gradiente editorial suave do azul-noite ao índigo profundo
    c1 = (19, 34, 56)   # #132238
    c2 = (36, 66, 107)  # #24426b
    for row in range(h):
        t = row / max(h - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(0, row), (w, row)], fill=(r, g, b))

    # Luz radial sutil atrás do emblema à direita
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for rad in range(380, 20, -18):
        alpha = int(12 * (1 - rad / 380))
        gdraw.ellipse([980 - rad, 240 - rad, 980 + rad, 240 + rad], fill=(222, 176, 94, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Moldura dourada editorial
    draw.rounded_rectangle([28, 28, w - 28, h - 28], radius=20, outline="#deb05e", width=2)
    draw.rounded_rectangle([38, 38, w - 38, h - 38], radius=14, outline="#3a5984", width=1)

    # Fontes
    f_eyebrow = ImageFont.truetype(FONT_MONO, 20)
    f_title = ImageFont.truetype(FONT_SERIF_BOLD, 80)
    f_subtitle = ImageFont.truetype(FONT_SERIF_REG, 32)
    f_desc = ImageFont.truetype(FONT_SANS_SEMI, 23)
    f_pill = ImageFont.truetype(FONT_MONO, 17)
    f_greek = ImageFont.truetype(FONT_SERIF_REG, 22)

    # Emblema + eyebrow
    draw_codex_mark(draw, 84, 90, 92)
    draw.text((198, 108), "EDIÇÃO III  ·  PLATÃO, NIETZSCHE & BERGSON  ·  @KLUGHUB", font=f_eyebrow, fill="#deb05e")
    draw.text((198, 140), "Πλάτων  ·  Amor Fati  ·  Durée & Élan Vital", font=f_greek, fill="#9cb5d4")

    # Título principal
    draw.text((84, 218), "Klughub Codex", font=f_title, fill="#faf8f3")

    # Subtítulo
    draw.text((84, 328), "Wiki Moderna e Didática de Filosofia", font=f_subtitle, fill="#e4dfd4")

    # Descrição curta
    draw.text(
        (84, 392),
        "Clássicos em domínio público no original (Grego Antigo, Alemão e Francês),\n"
        "tradução integral comentada por IA em PT-BR e diagramas interativos.",
        font=f_desc,
        fill="#a9bdd6",
        spacing=10,
    )

    # Faixa inferior de destaques
    pills = ["13 OBRAS INTEGRAIS", "GRC · DE · FR", "12 DIAGRAMAS", "50 CONCEITOS"]
    px = 84
    py = 492
    for label in pills:
        bbox = draw.textbbox((0, 0), label, font=f_pill)
        tw = bbox[2] - bbox[0]
        pw = tw + 30
        draw.rounded_rectangle([px, py, px + pw, py + 38], radius=19, fill="#1d3657", outline="#4a6f9f", width=1)
        draw.text((px + 15, py + 9), label, font=f_pill, fill="#faf8f3")
        px += pw + 14

    # Rodapé separado com URL (sem colisão com os chips)
    url_txt = "gguillaux.github.io/klughub-codex"
    ub = draw.textbbox((0, 0), url_txt, font=f_pill)
    draw.text((w - 84 - (ub[2] - ub[0]), 546), url_txt, font=f_pill, fill="#deb05e")

    img.save(out_path, "PNG", optimize=True)


def generate_icon_svg(out_path: Path) -> None:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">\n'
        '  <rect x="2" y="2" width="36" height="36" rx="9" fill="#2b4f7c"/>\n'
        '  <path d="M12 11h8.5c2 0 3.5 1.3 3.5 3.1V29c-.9-.9-2.2-1.4-3.6-1.4H12V11Z" fill="none" stroke="#faf8f3" stroke-width="2" stroke-linejoin="round"/>\n'
        '  <path d="M28 11h-4c-1.8 0-3.2 1.2-3.2 3.1V29c.8-.9 2-1.4 3.4-1.4H28V11Z" fill="none" stroke="#deb05e" stroke-width="2" stroke-linejoin="round"/>\n'
        '  <circle cx="20" cy="20" r="2.2" fill="#deb05e"/>\n'
        '</svg>\n'
    )
    out_path.write_text(svg, encoding="utf-8")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    generate_icon_svg(ASSETS / "icon.svg")
    generate_icon_png(192, ASSETS / "icon-192.png")
    generate_icon_png(512, ASSETS / "icon-512.png")
    generate_og_image(ASSETS / "og-image.png")
    print("✓ Assets gerados em assets/: icon.svg, icon-192.png, icon-512.png, og-image.png")


if __name__ == "__main__":
    main()
