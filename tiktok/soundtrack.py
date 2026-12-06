#!/usr/bin/env python3
"""Özgün fon müziği + efektler (video-skilleri/cartoon-3d-short ses kitiyle sentezlenir; lisans derdi yok).
Kullanım: python3 soundtrack.py plan.json cikti.wav
plan: {"duration": s, "cuts": [sahne başlangıçları], "dings": [dokunma anları], "seed": int}
"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.environ.get("AUDIO_KIT", os.path.join(os.path.dirname(__file__), "audio")))
from dsp import SR, ns, rng, place, fades, lp, hp, norm_to, true_peak, make_ir, convolve_st, dbg  # noqa
import instruments as I
import sfx_gen as G

# sakin, merak uyandıran progresyon (Am - F - C - G ve çeşitleri); tohuma göre değişir
PROGS = [
    [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]],
    [[50, 53, 57], [46, 50, 53], [53, 57, 60], [52, 55, 59]],
    [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]],
]


def build(plan):
    dur = plan["duration"]; r = rng(plan.get("seed", 1))
    prog = PROGS[plan.get("seed", 1) % len(PROGS)]
    bpm = 100; beat = 60 / bpm; bar = beat * 4
    N = ns(dur + 1)
    music = np.zeros((2, N)); sfx = np.zeros((2, N))
    nbars = int(dur / bar) + 2
    for b in range(nbars):
        ch = prog[b % 4]; t0 = b * bar
        place(music, I.pad([I.m2f(m) for m in ch], bar, vel=0.22, r=r, att=0.4, rel=0.8, warm=700), t0)
        # 8'lik arpej
        notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
        for i in range(8):
            f = I.m2f(notes[i % 4] + (12 if (b % 2 and i == 7) else 0))
            place(music, I.pluck(f, vel=0.16 if i % 2 else 0.22, r=r, dur=0.7, bright=0.35), t0 + i * beat / 2, 1.0)
        # hafif ritim (ilk sahnede 2. ölçüden sonra)
        if b >= 1:
            for i in range(4):
                place(music, I.brush(vel=0.18 if i % 2 else 0.12, r=r, dur=0.25), t0 + i * beat)
        place(music, I.pluck(I.m2f(ch[0] - 12), vel=0.35, r=r, dur=1.4, bright=0.2), t0)
    music = lp(music, 7000)
    for c in plan.get("cuts", [])[1:]:
        place(sfx, G.whoosh(0.6, r, peak=0.28, f_lo=300, f_hi=2600, tail=0.2), c - 0.3, 0.5)
    for d in plan.get("dings", []):
        place(sfx, I.glock(I.m2f(88), vel=0.5, r=r, dur=1.2), d, 0.6)
        place(sfx, I.glock(I.m2f(95), vel=0.3, r=r, dur=0.9), d + 0.07, 0.4)
    ir = make_ir(1.4, 3)
    music = 0.8 * music + 0.2 * convolve_st(music, ir)[:, :music.shape[1]]
    mix = music * 1.0 + sfx * 0.7
    mix = mix[:, :ns(dur)]
    n = mix.shape[1]; fo = ns(1.2)
    mix[:, n - fo:] *= np.linspace(1, 0, fo)[None, :]
    mix = norm_to(mix, -15.0, "integrated")
    pk = true_peak(mix)  # dBTP
    if pk > -1.0: mix *= dbg(-1.0 - pk)
    return mix


if __name__ == "__main__":
    from dsp import write_wav
    plan = json.load(open(sys.argv[1]))
    write_wav(sys.argv[2], build(plan), bits=16)
    print("wrote", sys.argv[2])
