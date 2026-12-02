# Think2Act 2026 Wrapped

Instagram carousel (12 slayt, 1080×1350, 4:5). Veriler think2act.org/tr sitesinden alındı (Aralık 2026).

- `posts/01.png` … `posts/12.png`: paylaşıma hazır görseller (sırayla yükleyin)
- `caption.txt`: önerilen gönderi açıklaması
- `wrapped.html`: kaynak tasarım; düzenleyip Playwright ile yeniden PNG'ye çevrilebilir
- `assets/`: logo ve sitedeki Cemre saha fotoğrafları

## Hareketli versiyon (video carousel)

- `videos/01.mp4` … `videos/12.mp4`: her slaytın 5–6,5 sn'lik animasyonlu hali (1080×1350, 30 fps, sessiz). Instagram'da carousel'e bu sırayla yükleyin, müziği Instagram'dan ekleyin.
- `videos/onizleme-tumu.mp4`: tüm slaytlar art arda, sadece kontrol için.
- `anim.js`: animasyonlar. Tarayıcıda `wrapped.html#play` açınca canlı oynar.
- Yeniden üretmek için: `node tools/render-videos.js "$PWD"` ve `node tools/render-png.js "$PWD"` (Playwright + ffmpeg gerekir).
