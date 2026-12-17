"""Junta as 4 vistas de cada piloto original numa ficha 1920x1080 (mesmo esquema para todos) e faz o ZIP."""
import os, re, sys, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

V0 = "/home/claude/v0/Assets"
nomes = eval(re.search(r"Nomes = (\{.*?\});", open(f"{V0}/ITM_Personagens/Scripts/ITMElenco.cs").read()).group(1).replace("{", "[").replace("}", "]"))
src = open(f"{V0}/ITM_Jogo/Scripts/ITMSelecaoPersonagem.cs").read()
bloco = src[src.index("Descricoes ="):]
bloco = bloco[:bloco.index("};")]
desc = re.findall(r'"((?:[^"\\]|\\.)*)"', bloco)
F = "assets/fonts/"
ft = ImageFont.truetype(F + "LilitaOne-Regular.ttf", 76)
fd = ImageFont.truetype(F + "Fredoka-Variable.ttf", 32)
fl = ImageFont.truetype(F + "LilitaOne-Regular.ttf", 34)
fs = ImageFont.truetype(F + "Fredoka-Variable.ttf", 22)
VIEWS = [("frente", "FRENTE"), ("tres_quartos", "3/4"), ("lado", "LADO"), ("costas", "COSTAS")]
W, H = 1920, 1080


def fundo():
    g = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(g)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(int(18 + 30 * t), int(70 + 60 * t), int(200 + 40 * t)))
    for i in range(-6, 14):       # faixas diagonais suaves, como nas fichas de referência
        x = i * 180
        d.polygon([(x, 0), (x + 90, 0), (x - 260, H), (x - 350, H)], fill=(int(28), int(92), int(222)))
    return g.filter(ImageFilter.GaussianBlur(2))


os.makedirs("build/fichas/png", exist_ok=True)
ids = [int(a) for a in sys.argv[1:]] or list(range(len(nomes)))
for pid in ids:
    g = fundo()
    d = ImageDraw.Draw(g)
    d.text((60, 30), nomes[pid].upper(), font=ft, fill="white", stroke_width=4, stroke_fill=(10, 30, 90))
    if pid < len(desc):
        d.text((64, 122), desc[pid].replace('\\"', '"'), font=fd, fill=(220, 235, 255))
    d.text((W - 60, 50), f"ITM Kart · piloto {pid + 1:02d}/{len(nomes)}", font=fs, fill=(200, 220, 255), anchor="ra")
    d.text((W - 60, 82), "referência do jogo original (Unity)", font=fs, fill=(200, 220, 255), anchor="ra")
    pw = (W - 100) // 4
    for i, (vn, lab) in enumerate(VIEWS):
        x0 = 50 + i * pw
        im = Image.open(f"build/fichas/raw/{pid}_{vn}.png").convert("RGBA")
        s = min((pw - 20) / im.width, 820 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        px, py = x0 + (pw - im.width) // 2, 200 + (820 - im.height) // 2
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).ellipse((x0 + pw * 0.22, py + im.height - 26, x0 + pw * 0.78, py + im.height + 22), fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        g.paste((10, 30, 110), (0, 0), sh)
        g.paste(im, (px, py), im)
        d.rounded_rectangle((x0 + 20, 1000, x0 + 20 + 24 * len(lab) + 40, 1052), 12, fill=(16, 40, 120))
        d.text((x0 + 40, 1004), lab, font=fl, fill="white")
    slug = re.sub(r"[^A-Za-z0-9]+", "_", nomes[pid].replace("ã", "a").replace("é", "e")).strip("_")
    g.save(f"build/fichas/png/{pid + 1:02d}_{slug}.png", optimize=False)
    print("ok", pid, nomes[pid])
