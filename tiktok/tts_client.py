#!/usr/bin/env python3
"""Supabase 'tts' fonksiyonu istemcisi. ElevenLabs anahtarı Supabase Vault'ta kalır.
python3 tts_client.py usage | voices | shared [arama] | tts <voice_id> "<metin>" cikti.mp3 cikti.json"""
import json, os, sys, base64, urllib.request
URL = "https://vuchrpnttallvaikprtp.supabase.co/functions/v1/tts"
ANON = os.environ.get("SUPABASE_ANON_KEY", "")  # Supabase MCP get_publishable_keys ile alınır; repoya yazılmaz


def call(payload, timeout=180):
    if not ANON: raise SystemExit("SUPABASE_ANON_KEY ortam değişkeni yok (Supabase get_publishable_keys -> legacy anon)")
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {ANON}", "apikey": ANON})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:500]}")


def tts(voice_id, text, mp3, align_json, **kw):
    d = call({"action": "tts", "voice_id": voice_id, "text": text, **kw})
    open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    json.dump(d["alignment"], open(align_json, "w"), ensure_ascii=False)
    return d["alignment"]


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "tts": tts(a[2], a[3], a[4], a[5]); print("ok")
    elif a[1] == "shared": print(json.dumps(call({"action": "shared", "search": a[2] if len(a) > 2 else None}), ensure_ascii=False, indent=1))
    else: print(json.dumps(call({"action": a[1]}), ensure_ascii=False, indent=1))
