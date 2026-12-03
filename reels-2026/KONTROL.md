# Think2Act 2026 Reels: teslim kontrolü

**Dosyalar**
- `out/T2A-2026-reels.mp4`: Reels videosu
- `out/T2A-2026-reels-kapak.jpg`: kapak (yüz + "24.933")

## Teknik ölçümler (ffprobe / ffmpeg ile ölçüldü)

| Ölçüt | İstenen | Çıktı |
|---|---|---|
| Çözünürlük, fps | 1080×1920, 30 | 1080×1920, 30 |
| Süre | 32–36 sn | 35,63 sn (1069 kare) |
| Video | H.264, 12–16 Mbps | H.264 High, ~14,2 Mbps, faststart |
| Ses | AAC 48 kHz, 128–192 kbps | AAC LC 48 kHz stereo, 192k hedef |
| Ses seviyesi | (Reels) | −14,0 LUFS, true peak −2,5 dBTP |
| Kesim sayısı | 19, her biri 1,0–3,0 sn, hepsi farklı | 19 kesim, 1,03–2,73 sn, 19 farklı uzunluk |
| Donuk süre | 0 sn | 0 sn: freezedetect (−60 dB, 0,1 sn) grensiz kopyada hiç donma bulmadı; ardışık iki kare arasındaki en küçük fark 0,087 (hiçbir kare bir öncekinin aynısı değil) |
| İlk kare | dolu, okunur | "Hiçbirimiz 18 yaşında değiliz." + fotoğraf |
| Döngü | son kare ≈ ilk kare | aynı fotoğraf, aynı ölçek (b19'da fotoğraf alttan gelip ilk karedeki ölçeğe tam oturuyor). Fark: son karede başlık yerine logo ve hesap adları var |

**Güvenli alanlar.** Üst %8, alt %22 ve sağ %18'de metin yok. Taşan büyük rakamlar bilerek sol kenardan taşıyor.

## Yasak listesi, madde madde

1. **Başlık üstünde küçük harf aralıklı büyük harf etiket yok.** Etiket yerine cümle kuruldu: "Şubatta Hatay'a gittik." → "Raflar boştu." → "Şimdi değil.". Tek ikincil satırlar ("TÜBİTAK 2204-B", "Prof. Dr.") 58 px, harf aralığı normal; özel isim ve unvan oldukları için oldukları gibi yazıldı.
2. **" · " ayıracı yok.** Hiçbir metinde kullanılmadı.
3. **Hap, rozet, chip yok.** Hiçbir metin kutucuk içinde değil.
4. **Üç eşit istatistik kutusu yan yana yok.** Her sayının kendi karesi var. Tek grafik (b13) 5 farklı boyda bar.
5. **Sayfa sayacı yok.**
6. **"Kaydır" tipi ok yok.**
7. **Tekrarlanan footer yok.** @think2actorg ve think2act.org yalnızca son karede.
8. **Sayaç gibi artan rakam yok.** Rakamlar tek karede tam değerle "çarparak" giriyor (slam + 50 ms tık sesi).
9. **Önce boş çıkıp sonra dolan kutu yok.** Barlar ve çentikler kutu değil, doğrudan çiziliyor; boş çerçeve hiç görünmüyor.
10. **Yuvarlak kare içinde ikon yok.** Hiç ikon yok.
11. **Her kart aynı iskelette değil.** Düzenler: tam ekran fotoğraf + alt metin, sol kenardan taşan dev rakam, üst fotoğraf + turuncu panel, polaroid, bar grafik, çentik (tally), portre + lacivert alan, çizgi + noktalar, akan şehir isimleri, gradyan kapanış.
12. **Simetrik, eşit kenar boşluğu yok.** Metin solda (60 px), sağda en az 190 px boşluk. Dev rakamlar −96…−120 px ile kenardan taşıyor. Başlık yükseklikleri her karede farklı.
13. **Gradyan dolgulu rakam en fazla 1 kez.** Yalnızca b04'teki "3" (rota).
14. **Reklam tipi kapanış cümlesi yok.** Kapanış: "Bir fikir yeter. Gerisini birlikte kurarız."; "Hemen katıl!", "Sen de ol!" gibi çağrı yok.
15. **Uzun tireli (—) cümle yok.** Ekrandaki hiçbir metinde em-dash yok.

## İstenen "insan eli" izleri

- **Ölçek kontrastı ≥ 6×:** en büyük rakam 900 px ("3"), en küçük metin 48 px (damga): 18,75×. Rakam ile gövde metni arası 780/70 ≈ 11×.
- **Kenardan taşan büyük rakam ≥ 2:** 4 kare: "45" (b03), "3" (b04), "21" (b14), "3" (b17).
- **Fotoğrafta yüzlerin yanında, yüzlerin üstünde değil, metin ≥ 1:** b02 ("24.933 öğrenci", çocukların yüzlerinin altında) ve b12.
- **Tam 1 grid kırılması (2–3°):** yalnızca b08'deki polaroid, 2,5°. Damganın 1°'lik eğimi briefteki damga tarifinden geliyor.
- **%2–4 film greni:** ffmpeg `noise=alls=9` (zamansal), yaklaşık %3,5.
- **Kesimler müzik vuruşunda, eşit aralıklı değil:** 160 BPM. Her kesim 16'lık notaya oturuyor, uzunluklar 11…29 onaltılık (her değer bir kez). Her kesimde bas vuruşu + zil; bölüm başlarında riser; rakam girişlerinde 50 ms tık.

## Tipografi ve fotoğraf

- Kahraman rakamlar 780–900 px. Briefteki 380–700 aralığının üstünde, çünkü taşma için daha büyük tutuldu; isterseniz 700'e çekebilirim.
- Başlıklar 155–190 px, en fazla 3 satır. Gövde 66–72 px, en fazla 2 satır. İkincil 56–60 px.
- Her karede en fazla 12 kelime ve tek fikir.
- Fontlar Inter / Inter Display (damga JetBrains Mono); renkler sitenin paleti.
- Fotoğraf süresi yaklaşık %56. Fotoğraf olan sahneler: b01–b03, b06–b12, b05'in üst yarısı, b15 portresi, b19 kapanışı.
- Karartma yalnızca alt %40'ta 0 → %85 gradyan.
- Her fotoğraf %4–7 zoom ya da pan ile hareket ediyor; özneler üst %60'ta.
- Beyaz denge tüm fotoğraflarda gray-world yöntemiyle eşitlendi.
- Kalabalık poz fotoğrafı yalnızca b08'de, polaroid olarak 0,8 sn.

## Yorumlar ve bilinçli sapmalar

- **24.933 öğrenci:** Sitede "25.000+" yazıyor. Brief gerçek sayı istediği için 24.933 kullanıldı.
- **21 webinar:** Briefte 21 geçiyor. Post serisinde 23 toplamı "20+" olarak yazılmıştı. Hangisi doğruysa sayıyı değiştirmek tek satırlık iş.
- **"3 rota" ve "14 ilde sahada":** Briefteki değerler olduğu gibi kullanıldı. Sitede Etap 1–2 için 2 rota ve 11 il görünüyor, kontrol etmenizi öneririm.
- **Başlık metinleri:** Satır genişliğine sığması için bazı başlıklar kısaltıldı ("Hatay'a gittik", "Adana'ya gittik").
- **19. satır:** Brieften bozuk geldi. Gradyan kapanış + "Gerisini birlikte kurarız." olarak yorumlandı. Mentorlerin ödülleri b17'de "Mentorlerimiz kendi projeleriyle kazandı." diye belirtildi.
- **Fotoğraf izinleri:** Drive'da Etap 1–2 "yayınlama" notluydu. Bu etaplar için yalnızca sitede zaten yayımlanmış fotoğraflar kullanıldı. Etap 3 fotoğrafları "izin bekleniyor" durumunda; yayından önce izinleri teyit edin.
- **Prof. Dr. Hasan Mandal:** Fotoğraf, paylaştığınız webinar afişinden kırpıldı.
- **Müzik:** Kodla sentezlenmiş özgün bir parça (`tools/music.py`), telif sorunu yok. Instagram'ın kendi müziğini eklemek isterseniz, uygulamada videonun sesini kısabilirsiniz.

## Yeniden üretmek için

```
python3 tools/prep_photos.py              # src/ → photos/
python3 tools/timeline.py timeline.json   # kesim zamanları
python3 tools/music.py timeline.json music.wav
node tools/render.js "$PWD" video "$PWD/out/T2A-2026-reels.mp4" "$PWD/music.wav"
```
