#!/usr/bin/env python3
"""TikTok kapağı (1080x1920). Profil ızgarası ortadaki 3:4 alanı (y≈240-1680) gösterir; her şey o alanda.
Kullanım: python3 cover.py specs/<gün>.json "<çıktı>.png"
spec.cover_title (yoksa topic) kullanılır; *yıldızlı* kelimeler vurgu renginde. Çizim, ilk sahnedeki dokunma anından alınır."""
import json, os, sys, tempfile
from urllib.parse import quote
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_video as M
from film_figure import shoot


def cover(spec, out):
    accent = M.ACCENTS.get(spec["category"], (120, 160, 255))
    spec = dict(spec); spec.pop("voice", None)
    durs = M.durations(spec)
    t = spec.get("cover_t", 1.4)
    tmp = os.path.join(tempfile.mkdtemp(), "fig.jpg")
    shoot(os.path.join(M.HERE, spec["figure"]), tmp, t, scale=M.FIG_W / 650, hash_=quote(json.dumps(M.fig_beats(spec, durs))),
          accent="#%02x%02x%02x" % accent, fig_label=M.fig_label(spec))
    img = M.background(accent)
    fig = Image.open(tmp).convert("RGB")
    fig = fig.resize((M.FIG_W, int(fig.height * M.FIG_W / fig.width)), Image.LANCZOS)
    fy = 1680 - fig.height - 70
    img.paste(fig, ((M.W - M.FIG_W) // 2, fy))
    d = ImageDraw.Draw(img, "RGBA")
    # üst: seri numarası ve kategori
    lab = f"{M.BRAND['series'].upper()} {spec.get('fig_no', '')}".strip()
    fl = M.font("InterDisplay-Black.otf", 64)
    d.text((M.LEFT, 290), lab, font=fl, fill=(242, 244, 250))
    chip = spec["category"].upper(); cw = d.textlength(chip, font=M.F_CHIP)
    x1 = M.RIGHT - cw - 44
    d.rounded_rectangle([x1, 296, M.RIGHT, 356], 30, fill=accent + (36,), outline=accent + (200,), width=3)
    d.text((x1 + 22, 306), chip, font=M.F_CHIP, fill=accent)
    # başlık
    title = spec.get("cover_title") or spec["topic"]
    size = 104
    while size > 60:
        ft = M.font("InterDisplay-Black.otf", size)
        lines = M.wrap(d, title, ft, M.RIGHT - M.LEFT)
        if len(lines) <= 3 and (len(lines) * size * 1.08) <= fy - 420 - 30: break
        size -= 6
    y = 420
    for line in lines:
        x = M.LEFT
        for w in line.split():
            col = accent if "*" in w else (246, 247, 250)
            d.text((x, y), w.replace("*", ""), font=ft, fill=col)
            x += d.textlength(w.replace("*", "") + " ", font=ft)
        y += int(size * 1.08)
    # alt: marka
    wm = f"{M.BRAND['name']}  ·  {M.BRAND['handle']}"
    d.text(((M.W - d.textlength(wm, font=M.F_HANDLE)) / 2, 1680 - 52), wm, font=M.F_HANDLE, fill=(170, 176, 192))
    img.save(out)
    return out


if __name__ == "__main__":
    print(cover(json.load(open(sys.argv[1])), sys.argv[2]))
