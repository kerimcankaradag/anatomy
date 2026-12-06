#!/usr/bin/env python3
"""anatomy çizim sayfasını (.iso-plate kartı) kare kare filme alır.
Sayfa window.__setT(saniye) tanımlar; zaman çizelgesi location.hash içinde JSON beats olarak verilir.
Chrome: /usr/bin/google-chrome (yoksa Playwright'ın kendi Chromium'u)."""
import os, json, shutil
from playwright.sync_api import sync_playwright

FPS = 30
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None


def _open(p, page, scale, hash_, accent=None, fig_label=None):
    b = p.chromium.launch(executable_path=CHROME) if CHROME else p.chromium.launch()
    pg = b.new_page(viewport={"width": 690, "height": 1000}, device_scale_factor=scale)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + os.path.abspath(page) + "#" + hash_)
    pg.wait_for_function("typeof window.__setT === 'function'")
    if fig_label: pg.evaluate(f"document.querySelector('[data-corner=\\'fig\\']').textContent = {json.dumps(fig_label)}")
    if accent: pg.evaluate(f"document.body.style.setProperty('--anatomy-lit', '{accent}')")
    if errs: raise RuntimeError("sayfa hatası: " + errs[0])
    return b, pg, pg.locator(".iso-plate").first


def film(page, out_dir, seconds, scale=1.5, hash_="", accent=None, fig_label=None):
    os.makedirs(out_dir, exist_ok=True)
    n = int(round(seconds * FPS))
    with sync_playwright() as p:
        b, pg, el = _open(p, page, scale, hash_, accent, fig_label)
        for i in range(n):
            pg.evaluate(f"window.__setT({i / FPS})")
            el.screenshot(path=os.path.join(out_dir, f"f{i:05d}.jpg"), type="jpeg", quality=92)
        b.close()
    return n


def shoot(page, out_jpg, t, scale=1.5, hash_="", accent=None, fig_label=None):
    with sync_playwright() as p:
        b, pg, el = _open(p, page, scale, hash_, accent, fig_label)
        pg.evaluate(f"window.__setT({t})")
        el.screenshot(path=out_jpg, type="jpeg", quality=92)
        b.close()
