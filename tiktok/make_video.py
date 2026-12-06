#!/usr/bin/env python3
"""Günlük TikTok bilgi videosu üretici (1080x1920, 30 fps).
Kullanım: python3 make_video.py spec.json cikti.mp4 [--still sahne saniye cikti.jpg]

spec = {
  "category": "bilim" | "teknoloji",
  "topic": "...",
  "figure": "figures/<ad>/figure.html",      # anatomy çizimi; window.__setT(t) + hash beats
  "scenes": [ {"big": "KISA VURGU", "text": "Cümle, *vurgulu* kelimeler yıldızlı.",
               "fig": {...beat parametreleri, örn. "mode":"touch","c":2,"r":1},
               "ding": 1.1 (opsiyonel: sahne içinde zil anı, sn)} ... ],
  "outro_next": "yarınki konu"
}
Akış: süreler hesaplanır -> çizim kare kare filme alınır -> yazılar + çizim birleştirilir ->
özgün müzik/efekt sentezlenir -> mp4.
"""
import json, math, os, random, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(FD + name, size)
F_HOOK = font("InterDisplay-ExtraBold.otf", 76)
F_TXT = font("InterDisplay-SemiBold.otf", 60)
F_CHIP = font("Inter-Bold.otf", 34)
F_SMALL = font("Inter-SemiBold.otf", 40)
BG = (11, 11, 13)
ACCENTS = {"bilim": (64, 224, 208), "teknoloji": (255, 176, 59)}
LEFT, RIGHT = 80, 960
TEXT_TOP, TEXT_BOTTOM = 270, 730
FIG_W, FIG_Y = 960, 760          # çizim kartı: 60..1020 x, 760..~1590
BRAND = json.load(open(os.path.join(HERE, "brand.json")))
F_FIG = font("Inter-Bold.otf", 34)
F_HANDLE = font("Inter-SemiBold.otf", 34)
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if draw.textlength(trial.replace("*", ""), font=fnt) <= width or not cur: cur = trial
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def fit_big(text, maxsize=128):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); size = maxsize
    while size > 56:
        f = font("InterDisplay-Black.otf", size)
        if d.textlength(text, font=f) <= RIGHT - LEFT: return f
        size -= 6
    return f


def durations(spec):
    if spec.get("_vo"):
        return [r["dur"] for r in spec["_vo"]]
    out = []
    for i, sc in enumerate(spec["scenes"]):
        words = len(sc.get("text", "").split())
        out.append(sc.get("duration") or round(max(3.4, words * 0.34 + 1.6), 2))
    out.append(3.4)  # kapanış
    return out


def background(accent):
    glow = Image.new("RGB", (W, H), BG); gd = ImageDraw.Draw(glow)
    for cx, cy, R, kk in [(200, 420, 700, 0.16), (900, 1500, 800, 0.10)]:
        for r in range(R, 0, -25):
            k = (1 - r / R) ** 2 * kk
            gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(int(BG[i] + (accent[i] - BG[i]) * k) for i in range(3)))
    return glow.filter(ImageFilter.GaussianBlur(80))


def text_layers(sc, idx, accent):
    """Sahnenin büyük vurgu katmanı ve kelime kutuları (bir kez hesaplanır)."""
    hook = idx == 0
    big = sc.get("big", "")
    fbig = fit_big(big) if big else None
    body = F_HOOK if hook else F_TXT
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    lines = wrap(d, sc.get("text", ""), body, RIGHT - LEFT)
    lh = int(body.size * 1.2)
    big_h = int(fbig.size * 1.25) if big else 0
    total = big_h + len(lines) * lh
    y0 = TEXT_TOP + max(0, (TEXT_BOTTOM - TEXT_TOP - total) // 2)
    big_layer = None
    if big:
        big_layer = Image.new("RGBA", (W, big_h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(big_layer)
        bd.text(((W - bd.textlength(big, font=fbig)) / 2, 0), big, font=fbig, fill=accent + (255,))
    words, y = [], y0 + big_h
    for line in lines:
        lw = d.textlength(line.replace("*", ""), font=body)
        x = (W - lw) / 2
        for w in line.split():
            words.append((x, y, w))
            x += d.textlength(w.replace("*", "") + " ", font=body)
        y += lh
    return big_layer, y0, words, body


def chrome(fd, spec, accent, idx, n, t, dur):
    seg = (RIGHT - LEFT - (n - 1) * 10) / n
    for i in range(n):
        x0 = LEFT + i * (seg + 10)
        fd.rounded_rectangle([x0, 120, x0 + seg, 127], 4, fill=(255, 255, 255, 55))
        p = 1 if i < idx else (t / dur if i == idx else 0)
        if p > 0: fd.rounded_rectangle([x0, 120, x0 + seg * min(p, 1), 127], 4, fill=(255, 255, 255, 225))
    chip = spec["category"].upper()
    cw = fd.textlength(chip, font=F_CHIP)
    fd.rounded_rectangle([LEFT, 160, LEFT + cw + 44, 220], 30, fill=accent + (36,), outline=accent + (200,), width=3)
    fd.text((LEFT + 22, 170), chip, font=F_CHIP, fill=accent)
    if spec.get("fig_no"):
        lab = f"{BRAND['series'].upper()} {spec['fig_no']}"
        fd.text((RIGHT - fd.textlength(lab, font=F_FIG), 172), lab, font=F_FIG, fill=(242, 244, 250, 235))


def compose(spec, durs, fig_dir, out_dir, only=None):
    accent = ACCENTS.get(spec["category"], (120, 160, 255))
    base = background(accent)
    scenes = list(spec["scenes"]) + [{"_outro": True, "big": "TAKİP ET",
              "text": (f"Yarın: *{spec['outro_next']}*" if spec.get("outro_next") else "Her gün yeni bir bilgi.")}]
    n = len(scenes); start = 0.0; parts = []
    for idx, sc in enumerate(scenes):
        dur = durs[idx]; nf = int(round(dur * FPS))
        big_layer, y0, words, body = text_layers(sc, idx, accent)
        part = os.path.join(out_dir, f"s{idx:02d}.tmp.mp4")
        proc = None
        if only is None:
            proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                     "-r", str(FPS), "-i", "-"] + ENC + [part], stdin=subprocess.PIPE)
        for f in range(nf):
            t = f / FPS; gt = start + t
            if only is not None and (only[0] != idx or abs(only[1] - t) > 0.5 / FPS): continue
            frame = base.copy()
            # çizim
            gi = min(int(round(gt * FPS)), len(os.listdir(fig_dir)) - 1)
            fig = Image.open(os.path.join(fig_dir, f"f{gi:05d}.jpg")).convert("RGB")
            fig = fig.resize((FIG_W, int(fig.height * FIG_W / fig.width)), Image.LANCZOS)
            frame.paste(fig, ((W - FIG_W) // 2, FIG_Y))
            fd = ImageDraw.Draw(frame, "RGBA")
            chrome(fd, spec, accent, idx, n, t, dur)
            wm = f"{BRAND['name']}  ·  {BRAND['handle']}"
            fd.text(((W - fd.textlength(wm, font=F_HANDLE)) / 2, FIG_Y + fig.height + 22), wm, font=F_HANDLE, fill=(160, 166, 182, 200))
            if sc.get("_outro"):
                k = ease((t - 0.5) / 0.4)
                if k > 0:
                    h = BRAND["handle"]; fh = font("InterDisplay-ExtraBold.otf", 56)
                    fd.text(((W - fd.textlength(h, font=fh)) / 2, TEXT_BOTTOM - 62 + (1 - k) * 16), h, font=fh, fill=(242, 244, 250, int(255 * k)))
            if big_layer is not None:
                k = ease(t / 0.4); s = 0.7 + 0.3 * k
                bl = big_layer.resize((max(1, int(W * s)), max(1, int(big_layer.height * s))), Image.LANCZOS)
                if k < 1: bl.putalpha(bl.getchannel("A").point(lambda v: int(v * k)))
                frame.paste(bl, ((W - bl.width) // 2, y0 + (big_layer.height - bl.height) // 2), bl)
            step = min(0.11, 1.5 / max(1, len(words)))
            vt = spec["_vo"][idx]["times"] if spec.get("_vo") else None
            for i, (x, y, w) in enumerate(words):
                st = (vt[i] - 0.08) if vt and i < len(vt) else (0.2 + i * step)
                k = ease((t - st) / 0.18)
                if k <= 0: continue
                col = accent if "*" in w else (242, 244, 250)
                fd.text((x, y + (1 - k) * 22), w.replace("*", ""), font=body, fill=col + (int(255 * k),))
            if f < 5 and idx > 0:
                frame = Image.blend(Image.blend(base, frame, 0.0), frame, (f + 1) / 5)
            if only is not None:
                return frame
            proc.stdin.write(frame.tobytes())
        if only is not None:
            start += dur; continue
        proc.stdin.close(); assert proc.wait() == 0, f"sahne {idx} kodlanamadı"
        final = part.replace(".tmp.mp4", ".mp4"); os.rename(part, final); parts.append(final)
        start += dur
    return parts


def fig_label(spec):
    return f"{BRAND['series']} {spec['fig_no']}" if spec.get("fig_no") else None


def fig_beats(spec, durs):
    beats, t = [], 0.0
    for sc, d in zip(spec["scenes"], durs):
        b = dict(sc.get("fig", {"mode": "idle"})); b["t0"] = round(t, 3); b["t1"] = round(t + d, 3); beats.append(b); t += d
    last = dict(beats[-1]); last.update({"t0": round(t, 3), "t1": round(t + durs[-1], 3), "mode": last.get("outro_mode", "charge")}); beats.append(last)
    return beats


def film(spec, durs, fig_dir, accent_hex):
    from film_figure import film as film_page
    beats = fig_beats(spec, durs)
    page = os.path.join(HERE, spec["figure"])
    from urllib.parse import quote
    film_page(page, fig_dir, sum(durs), scale=FIG_W / 650, hash_=quote(json.dumps(beats)), accent='#%02x%02x%02x' % accent_hex, fig_label=fig_label(spec))


def render(spec, out):
    accent = ACCENTS.get(spec["category"], (120, 160, 255))
    work = tempfile.mkdtemp(prefix="tt_")
    if spec.get("voice"):
        import voice
        spec["_vo"] = voice.make(spec, work)
    durs = durations(spec)
    fig_dir = os.path.join(work, "fig")
    film(spec, durs, fig_dir, accent)
    parts = compose(spec, durs, fig_dir, work)
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    joined = os.path.join(work, "joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    # ses
    cuts, t = [], 0.0
    dings = []
    for sc, d in zip(spec["scenes"] + [{}], durs):
        cuts.append(round(t, 3))
        if "ding" in sc: dings.append(round(t + sc["ding"], 3))
        t += d
    import zlib
    plan = {"duration": round(t, 3), "cuts": cuts, "dings": dings, "seed": zlib.crc32(spec["topic"].encode()) % 1000}
    if spec.get("_vo"):
        import voice
        plan["voice"] = voice.track(spec["_vo"], durs, os.path.join(work, "voice.wav"))
    json.dump(plan, open(os.path.join(work, "plan.json"), "w"))
    wav = os.path.join(work, "mix.wav")
    subprocess.run([sys.executable, os.path.join(HERE, "soundtrack.py"), os.path.join(work, "plan.json"), wav], check=True,
                   env={**os.environ, "AUDIO_KIT": os.path.join(HERE, "audio")})
    tmp_out = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp_out], check=True)
    os.rename(tmp_out, out)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps({"file": out, "duration_seconds": round(dur), "scenes": durs}))


def still(spec, scene, t, out_jpg):
    spec.pop("voice", None)
    durs = durations(spec)
    accent = ACCENTS.get(spec["category"], (120, 160, 255))
    work = tempfile.mkdtemp(prefix="tts_"); fig_dir = os.path.join(work, "fig"); os.makedirs(fig_dir)
    from film_figure import shoot
    from urllib.parse import quote
    gt = sum(durs[:scene]) + t
    n = int(round(gt * FPS))
    shoot(os.path.join(HERE, spec["figure"]), os.path.join(fig_dir, f"f{n:05d}.jpg"), gt, scale=FIG_W / 650, accent='#%02x%02x%02x' % accent, fig_label=fig_label(spec),
          hash_=quote(json.dumps(fig_beats(spec, durs))))
    fr = compose_single(spec, durs, fig_dir, scene, t, n)
    fr.save(out_jpg, quality=90)


def compose_single(spec, durs, fig_dir, scene, t, n):
    # compose() yalnız istenen kareyi döndürür; çizim karesi n numarasında
    import glob
    src = glob.glob(os.path.join(fig_dir, "*.jpg"))[0]
    for i in range(n + 1):
        dst = os.path.join(fig_dir, f"f{i:05d}.jpg")
        if not os.path.exists(dst): os.symlink(src, dst)
    return compose(spec, durs, fig_dir, fig_dir, only=(scene, t))


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    sys.path.insert(0, HERE)
    if "--still" in sys.argv:
        i = sys.argv.index("--still")
        still(spec, int(sys.argv[i + 1]), float(sys.argv[i + 2]), sys.argv[i + 3])
    else:
        render(spec, sys.argv[2])
