#!/usr/bin/env python3
"""Seslendirme: her sahne ayrı seslendirilir (Supabase 'tts' fonksiyonu -> ElevenLabs, anahtar Vault'ta kalır).
Dönüş: sahne başına {mp3, dur, words:[(kelime, başlangıç_sn)]}."""
import json, os, re, subprocess, unicodedata
import tts_client

DEFAULT_VOICE = "nPczCjzI2devNBz1zQrb"  # Brian (hazır ses, ücretsiz planda çalışır)
LEAD, TAIL, MIN_DUR = 0.2, 0.45, 2.6


def norm(w):
    w = unicodedata.normalize("NFC", w).lower().replace("*", "")
    return re.sub(r"[^\wçğıöşüâîû]", "", w)


def spoken_words(al):
    """karakter hizalamasından kelime başlangıçları"""
    words, cur, start = [], "", None
    for ch, t in zip(al["characters"], al["character_start_times_seconds"]):
        if ch.isspace():
            if cur: words.append((cur, start)); cur = ""
        else:
            if not cur: start = t
            cur += ch
    if cur: words.append((cur, start))
    return words


def match(display, spoken):
    """ekrandaki kelimeleri söylenenlere sırayla eşle; eşleşmeyene bir öncekinin zamanı verilir"""
    out, j, last = [], 0, 0.0
    for w in display:
        n = norm(w)
        for k in range(j, min(j + 4, len(spoken))):
            if norm(spoken[k][0]) == n:
                last = spoken[k][1]; j = k + 1; break
        out.append(last)
    return out


def scene_texts(spec):
    """(ekranda görünen metin, söylenecek metin) çiftleri; son eleman kapanış"""
    out = []
    for sc in spec["scenes"]:
        out.append((sc["text"], sc.get("say") or sc["text"].replace("*", "")))
    nxt = spec.get("outro_next")
    disp = f"Yarın: *{nxt}*" if nxt else "Her gün yeni bir bilgi."
    out.append((disp, f"İçini Gör'ü takip et! Yarın: {nxt}" if nxt else "İçini Gör'ü takip et!"))
    return out


def make(spec, work):
    v = spec.get("voice") or {}
    vid = v.get("voice_id", DEFAULT_VOICE)
    res = []
    for i, (disp, say) in enumerate(scene_texts(spec)):
        mp3 = os.path.join(work, f"vo{i:02d}.mp3"); alj = os.path.join(work, f"vo{i:02d}.json")
        al = tts_client.tts(vid, say, mp3, alj, speed=v.get("speed", 1.05), model_id=v.get("model_id", "eleven_multilingual_v2"), language_code=v.get("language_code", "tr"))
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
        speech_end = max(al["character_end_times_seconds"]) if al["character_end_times_seconds"] else dur
        times = match(disp.split(), spoken_words(al))
        res.append({"mp3": mp3, "dur": round(max(MIN_DUR, LEAD + speech_end + TAIL), 2),
                    "times": [round(LEAD + t, 3) for t in times], "audio_dur": dur})
    return res


def track(res, durs, out_wav, sr=48000):
    """sahne seslerini zaman çizelgesine dizip tek wav yap"""
    import numpy as np
    total = sum(durs); buf = np.zeros(int(total * sr) + sr)
    t = 0.0
    for r, d in zip(res, durs):
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", r["mp3"], "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"])
        x = np.frombuffer(raw, dtype=np.float32)
        i = int((t + LEAD) * sr); buf[i:i + len(x)] += x[:max(0, len(buf) - i)]
        t += d
    buf = buf[:int(total * sr)]
    import wave
    q = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(q.tobytes())
    return out_wav
