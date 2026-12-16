"""Gera print.png, demo.gif e logo.svg do ARA 269 (PIL, offline).

O print reflete a UI real: roxo profundo, lima neon, cartões de projeto.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
FUNDO, ROXO, LIMA, TEXTO, SUAVE = "#150a2e", "#8b5cf6", "#b6f09c", "#f4f0ff", "#b9a8e8"


def fonte(tamanho, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for nome in nomes:
        if os.path.exists(nome):
            return ImageFont.truetype(nome, tamanho)
    return ImageFont.load_default()


def cena(largura, altura, progresso=1.0):
    img = Image.new("RGB", (largura, altura), FUNDO)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([largura * .55, -altura * .45, largura * 1.25, altura * .35],
              fill=(76, 29, 149, 160))
    d.ellipse([-largura * .25, altura * .65, largura * .35, altura * 1.3],
              fill=(54, 83, 20, 130))
    m = int(largura * .045)
    d.rounded_rectangle([m, m, m + 64, m + 64], 18, fill=ROXO)
    d.text((m + 12, m + 16), "269", font=fonte(26, True), fill="#1c0b3d")
    d.text((m + 84, m + 2), "Jovens em Rede", font=fonte(34, True), fill=TEXTO)
    d.text((m + 84, m + 44), "projetos, estudo e protagonismo juvenil",
           font=fonte(17), fill=SUAVE)
    for i, rotulo in enumerate(["todas", "território", "criação digital", "estudo"]):
        x = largura - m - 460 + i * 118
        cor = LIMA if i == 0 else (139, 92, 246, 60)
        d.rounded_rectangle([x, m + 8, x + 106, m + 46], 19, fill=cor)
        d.text((x + 12, m + 17), rotulo[:13], font=fonte(14, i == 0),
               fill="#1c0b3d" if i == 0 else TEXTO)
    y = m + 100
    d.rounded_rectangle([m, y, largura * .52, y + 170], 24,
                        fill=(255, 255, 255, 16), outline=(182, 240, 156, 90))
    d.text((m + 26, y + 20), "PROTAGONISMO MÉDIO", font=fonte(14, True), fill=SUAVE)
    d.text((m + 26, y + 44), f"{65.7 * progresso:.1f}", font=fonte(76, True), fill=LIMA)
    kpis = [("6", "projetos"), ("99", "jovens"), ("145h", "de estudo"), ("3", "em movimento")]
    for i, (valor, rotulo) in enumerate(kpis):
        x = largura * .55 + (i % 2) * (largura * .215)
        yy = y + (i // 2) * 90
        d.rounded_rectangle([x, yy, x + largura * .20, yy + 80], 20,
                            fill=(255, 255, 255, 14))
        d.text((x + 18, yy + 10), valor, font=fonte(32, True), fill=TEXTO)
        d.text((x + 18, yy + 50), rotulo, font=fonte(14), fill=SUAVE)
    projetos = [("Mutirão da Praça", 1.0, "87.4"), ("Clube de Robótica", .80, "78.0"),
                ("Horta da Escola", .75, "76.3"), ("Time de Futsal Misto", .78, "70.6"),
                ("Círculo de Leitura", .40, "45.4"), ("Rádio do Bairro", .33, "36.7")]
    y += 205
    cw = (largura - 2 * m - 32) / 3
    for i, (nome, frac, nota) in enumerate(projetos):
        x = m + (i % 3) * (cw + 16)
        yy = y + (i // 3) * 150
        d.rounded_rectangle([x, yy, x + cw, yy + 134], 22,
                            fill=(139, 92, 246, 52), outline=(255, 255, 255, 36))
        d.text((x + 20, yy + 16), nome, font=fonte(19, True), fill=TEXTO)
        d.rounded_rectangle([x + 20, yy + 58, x + cw - 20, yy + 72], 7, fill="#2a1a52")
        d.rounded_rectangle([x + 20, yy + 58, x + 20 + (cw - 40) * frac * progresso,
                             yy + 72], 7, fill=LIMA)
        d.text((x + 20, yy + 86), f"protagonismo {nota}", font=fonte(15), fill=SUAVE)
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena(1280, 800).save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(800, 500, p / 11) for p in range(12)]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    logo = ('<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" '
            'viewBox="0 0 160 160"><defs><linearGradient id="g" x1="0" y1="0" '
            'x2="1" y2="1"><stop offset="0" stop-color="#8b5cf6"/>'
            '<stop offset="1" stop-color="#b6f09c"/></linearGradient></defs>'
            '<rect width="160" height="160" rx="38" fill="url(#g)"/>'
            '<circle cx="52" cy="58" r="15" fill="#1c0b3d"/>'
            '<circle cx="108" cy="58" r="15" fill="#1c0b3d" opacity=".65"/>'
            '<circle cx="80" cy="104" r="15" fill="#1c0b3d" opacity=".85"/>'
            '<path d="M52 58 L108 58 L80 104 Z" stroke="#1c0b3d" '
            'stroke-width="6" fill="none" opacity=".5"/></svg>\n')
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo)
    print("assets gerados: print.png, demo.gif, logo.svg")


if __name__ == "__main__":
    main()
