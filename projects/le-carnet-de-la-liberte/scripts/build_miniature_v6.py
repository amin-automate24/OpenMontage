#!/usr/bin/env python3
"""Miniature YouTube 1280×720 à partir d'un PHOTOGRAMME RÉEL d'un master (aucune génération IA, aucun élément ajouté hors du titre). Refuse d'écraser.
Usage : build_miniature_v6.py [master.mp4] [temps_s] [dossier_sortie]
Défaut : master FINAL (flux vidéo = CINÉMA v5), t = 146,20 s (image 3655, plan SH24 : Amina écrit à la lampe). Pour refaire à partir de la v6 : passer son chemin."""
import sys, subprocess, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = Path(__file__).resolve().parent.parent
MASTER = Path(sys.argv[1]) if len(sys.argv) > 1 else R/"deliverables/FINAL_CINEMA/LE_CARNET_DE_LA_LIBERTE_CINEMA_FINAL_1080p.mp4"
T = float(sys.argv[2]) if len(sys.argv) > 2 else 146.20
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else R/"exports/KIT_YOUTUBE_CINEMA_V6"; (OUT/"_sources").mkdir(parents=True, exist_ok=True)
RAW = OUT/f"_sources/photogramme_{T:.2f}s_brut_1920x1080.png"; JPG = OUT/"LE_CARNET_DE_LA_LIBERTE_MINIATURE_YOUTUBE_1280x720.jpg"
assert not RAW.exists() and not JPG.exists(), "refus d'écraser"
subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(T),"-i",str(MASTER),"-frames:v","1",str(RAW)], check=True)
im = Image.open(RAW).convert("RGB"); assert im.size == (1920, 1080), im.size
W, H = im.size; FONT = str(R/"assets/fonts/ofl/cinzel-latin-700-normal.woff")        # Cinzel, licence OFL (police du générique)
GOLD_TOP, GOLD_BOT, EDGE = (252, 226, 150), (207, 150, 62), (34, 20, 12)
font = lambda s: ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
# 1) étalonnage léger (courbe en S douce + vignettage) et voile sombre côté gauche pour la lisibilité du titre
a = np.asarray(im, np.float32)/255; a = a*a*(3-2*a)*0.30 + a*0.70
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/(W*0.62))**2 + ((yy-H/2)/(H*0.66))**2); a *= (1-0.20*np.clip(r-0.45, 0, 1)**1.6*1.9)[..., None]
x = np.linspace(0, 1, W); g = (np.clip(1-x/0.58, 0, 1)**1.7*0.52)[None, :]*np.ones((H, 1)); gt = (np.clip(1-np.linspace(0, 1, H)/0.5, 0, 1)**2*0.16)[:, None]*np.ones((1, W)); a *= (1-np.maximum(g, gt))[..., None]
base = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert("RGBA")
# 2) titre : 3 lignes en Cinzel or, contour sombre et ombre douce, filet doré
def mask(text, size, sp, stroke=0):
    f = font(size); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); ws = [d0.textlength(c, font=f) for c in text]; tw = int(sum(ws)+sp*(len(text)-1))+2*stroke+8; th = int(size*1.25)+2*stroke
    m = Image.new("L", (tw, th), 0); d = ImageDraw.Draw(m); xx_ = stroke+4
    for c, w in zip(text, ws): d.text((xx_, stroke+size*0.05), c, font=f, fill=255, stroke_width=stroke, anchor="la"); xx_ += w+sp
    return m, tw, th
LINES = [("LE CARNET", 100, 5), ("DE LA", 64, 6), ("LIBERTÉ", 138, 6)]; X0, Y0 = 92, 96; cy = Y0; layers = []
for text, size, sp in LINES:
    fill, tw, th = mask(text, size, sp); stroke = max(3, size//26); edge, _, _ = mask(text, size, sp, stroke=stroke); layers.append((fill, edge, X0, cy, tw, th, stroke)); cy += int(size*1.02)
for fill, edge, ox, oy, tw, th, st in layers:
    sh = Image.new("L", (W, H), 0); sh.paste(edge, (ox, oy)); sh = sh.filter(ImageFilter.GaussianBlur(13)); base.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (7, 9), sh.point(lambda v: int(v*0.8)))
for fill, edge, ox, oy, tw, th, st in layers:
    ew, eh = edge.size                                                    # le masque de contour est plus grand de 2×trait ; le remplissage y est décalé de (trait, trait)
    base.paste(Image.new("RGBA", (ew, eh), EDGE+(255,)), (ox, oy), edge)
    gr = np.linspace(0, 1, eh)[:, None, None]; col = np.array(GOLD_TOP)*(1-gr)+np.array(GOLD_BOT)*gr; gimg = Image.fromarray(np.broadcast_to(col, (eh, ew, 3)).astype(np.uint8)).convert("RGBA")
    m2 = Image.new("L", (ew, eh), 0); m2.paste(fill, (st, st)); base.paste(gimg, (ox, oy), m2)
x_right = max(l[2]+l[4] for l in layers); y_bot = layers[-1][3]+layers[-1][5]; d = ImageDraw.Draw(base); ry = y_bot+8; rw = int((x_right-X0)*0.92)
d.line([(X0, ry), (X0+rw, ry)], fill=GOLD_BOT+(235,), width=4); cx = X0+rw//2; d.polygon([(cx, ry-11), (cx+11, ry), (cx, ry+11), (cx-11, ry)], fill=GOLD_TOP+(255,))
out = base.convert("RGB").resize((1280, 720), Image.LANCZOS); out.save(JPG, quality=93, subsampling=0, optimize=True)
bbox = (X0, Y0, x_right, ry+11)
print("photogramme", RAW.name, "| source", MASTER.name, "| image n°", round(T*25), "| boîte du titre (1920×1080) :", bbox, "| JPEG", JPG.stat().st_size, "octets (< 2 Mo :", JPG.stat().st_size < 2*1024*1024, ")")
print("sha256 JPEG", hashlib.sha256(JPG.read_bytes()).hexdigest())
