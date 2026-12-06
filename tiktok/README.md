# Günlük TikTok bilgi videosu

Her gün 1 adet 9:16 bilgi videosu (bilim veya teknoloji, Türkçe, ~30-40 sn).
Videonun ortasında, konuyu gerçek bir makine olarak anlatan hareketli bir **anatomy** çizimi bulunur.
Üstünde sahne sahne yazılar, altında da **video-skilleri / cartoon-3d-short** ses kitiyle sentezlenen
özgün müzik ve efektler (lisans sorunu yok) yer alır. Kayıtlar Supabase'de tutulur.

## Marka ve seri
- Sayfanın adı **İçini Gör**, kullanıcı adı **@icinigor** (`brand.json`). Kullanıcı adı değişirse yalnızca `brand.json` dosyası güncellenir.
- Her video bir seri numarası alır: **Fig. N**. N = veritabanındaki en büyük `fig_no` + 1. İlk video Fig. 1'dir (2026-12-06). Spec dosyasında `"fig_no": N` alanı bulunur.
- Videoda sağ üstte "FIG. N", çizim kartının köşesinde "Fig. N", çizimin altında "İçini Gör · @icinigor" yazar. Kapanışta kullanıcı adı büyük harflerle görünür ve sesli videolarda "İçini Gör'ü takip et!" denir.
- Dosya adı: `<YYYY-MM-DD> Fig N <Konu>.mp4`. Sesli videolarda sona ` (sesli)` eklenir.

## Klasörler
| Yol | Ne |
|---|---|
| `make_video.py` | Ana üretici: `python3 make_video.py specs/<gün>.json "<çıktı>.mp4"`. Tek kare önizleme için `--still <sahne> <sn> out.jpg` |
| `film_figure.py` | Çizim sayfasını headless Chrome ile kare kare filme alır (`window.__setT(t)` kullanır) |
| `soundtrack.py` + `audio/` | Fon müziği (pad + pluck arpej + brush), sahne geçişlerinde whoosh, dokunma anlarında glock |
| `figures/<ad>/build.mjs` | Konuya özel anatomy çizimi. `node tiktok/figures/<ad>/build.mjs` komutu `figure.html` yazar |
| `specs/<tarih>-<konu>.json` | Günün senaryosu |

## Çizim sözleşmesi (her yeni figür buna uyar)
- Repo kökündeki `SKILL.md` (anatomy) kurallarına göre bir **Figure** (40-80 parça) çizilir: gerçek bir nesne, ince parçalar, tek vurgu (`lit`).
- `figures/touchscreen/build.mjs` örnek alınır: aynı taban plakası, `plateHtml` kartı (Fig 1 / başlık / ipucu / canlı okuma) ve `pageHtml`.
- Sayfa `window.__setT(saniye)` fonksiyonunu tanımlar. Zaman çizelgesi `location.hash` içinde JSON `beats` dizisi olarak gelir:
  `[{t0, t1, mode, ...}]`. Her sahnenin `fig` alanı tek bir beat olur. `mode` adlarını ve parametrelerini figür kendisi belirler.
- Vurgu rengini dışarıdan `--anatomy-lit` değişkeni verir: bilim için turkuaz, teknoloji için turuncu.
- Kart genişliği 650 px'tir. Video bu kartı 960 px'e ölçekler.

## Spec alanları
`date, category (bilim|teknoloji), topic, figure, scenes[{big, text, fig, ding?}], outro_next, caption, hashtags[]`
- 1. sahne **kanca**dır: şaşırtıcı tek cümle. Ardından 4-5 açıklama sahnesi gelir, en sonda da bir "vay" bilgisi.
- `text` içindeki `*kelime*` vurgu rengiyle yazılır. Sahne başına en fazla 2 cümle, toplamda 30-40 sn.
- Bilgiler önce web'de doğrulanır. Sayılar kaynağa dayanır.
- `outro_next` = yarının konusu. Ertesi gün bu konu kullanılır.

## Kapak
- `python3 cover.py specs/<gün>.json "/home/claude/out/<YYYY-MM-DD> Fig N Kapak.png"` komutu 1080x1920 boyutunda bir kapak yapar. İçerik, profil ızgarasında görünen orta 3:4 alanda kalır.
- Spec'e `cover_title` eklenir: kısa, merak uyandıran, en fazla 3 satır. Vurgulanacak kelimeler `*yıldızlı*` yazılır. Örnek: "Dokunmatik ekran parmağını *nasıl* *bulur?*"

## Seslendirme (3 günde 1)
- Kural: `(bugün - 2026-12-06) gün sayısı % 3 == 0` olan günler sesli olur (6, 9, 12, 15 Aralık ...). Kullanıcı bunun dışında bir gün sesli isterse o gün de sesli yapılır.
- Sesli günde spec'e `"voice": {"voice_id": "nPczCjzI2devNBz1zQrb", "name": "Brian", "speed": 1.05}` eklenir. Gerisini `make_video.py` yapar:
  her sahne ayrı seslendirilir, sahne süreleri sese göre ayarlanır, kelimeler söylendikleri anda belirir, müzik konuşma sırasında kısılır ve ses seviyesi -14 LUFS'a çekilir.
- Seslendirme her zaman Türkçedir: `language_code` "tr". Model `voice.model_id` alanından okunur.
- Bir sahnede ekrandaki metinden farklı bir şey söylenecekse o sahneye `"say": "..."` alanı eklenir.
- Ses, Supabase'deki `tts` Edge Function üzerinden üretilir (`tts_client.py`). ElevenLabs anahtarı Vault'ta (`elevenlabs_api_key`) durur. **Anahtar asla okunmaz ve yazdırılmaz.**
- `tts_client.py` için `SUPABASE_ANON_KEY` ortam değişkeni gerekir. Bu değer her çalıştırmada Supabase MCP `get_publishable_keys` aracıyla alınır (legacy anon). **Repoya yazılmaz.**
- Fonksiyonun sınırları: istek başına 1500 karakter, 24 saatte en fazla 30 çağrı ve 20.000 karakter.
- Ücretsiz ElevenLabs planında yalnızca hazır sesler kullanılabilir (kütüphane sesleri, örneğin Atakan, ücretli plan ister).
- Gereken ağ izinleri: `api.elevenlabs.io` ve `vuchrpnttallvaikprtp.supabase.co`.

## Veritabanı (Supabase proje `vuchrpnttallvaikprtp`, tablo `public.tiktok_videos`)
`video_date (unique), category, topic, hook, script, caption, hashtags[], duration_seconds, file_name, status (hazir|paylasildi|atlandi), posted_at, views, likes, notes, voiced, voice_name`
- Yeni konu seçmeden önce eski konulara bakılır: `select topic from tiktok_videos order by video_date desc`. Aynı konu tekrar edilmez.
- Dünkü kaydın `notes` alanındaki "sıradaki:" konusu bugünün konusudur.

## Gereken
Python 3 + Pillow + numpy + scipy + playwright, Node 20+, ffmpeg, Google Chrome, Inter yazı tipi (`/usr/share/fonts/opentype/inter/`).
