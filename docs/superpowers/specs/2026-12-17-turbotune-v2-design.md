# TurboTune 2.0 — Tasarım

Kullanıcı onayı: "Tamam yaz yani yap. Bana sorma." (2026-12-17). Kullanıcı a) oyun süresi,
b) performans kaydı, c) önce/sonra karşılaştırmasını, benzer uygulamalardaki diğer özellikleri ve
güvenilirliği istedi.

## Amaç
v1'in güvenli ayar aracını, arka planda çalışan bir **oyun yardımcısına** çevirmek: oyunları tanır,
süre ve performans tutar, oyun açılınca otomatik iyileştirme yapar, ayarların işe yaradığını sayılarla gösterir.

## Özellikler
1. **Oyun kütüphanesi**: Steam (libraryfolders.vdf + appmanifest), Epic (Manifests/*.item), Riot
   (RiotClientInstalls / bilinen yollar), Roblox ve bilinen oyun exe listesi. Çalışan süreç, exe adı
   veya kurulum klasörü ile eşleşir.
2. **Oyun süresi**: oturum = oyun süreci açık kaldığı süre (≥ 60 sn). Bugün / 7 gün / toplam, oyun başına, günlük grafik, seri.
3. **Performans kaydı**: oturum başına ortalama FPS ve %1 low (PresentMon 2.6.1, Intel imzalı,
   MIT, exe içine gömülü), GPU sıcaklık ort/maks ve kullanım (AMD ADLX), CPU ve RAM kullanımı (psutil).
4. **Önce / Sonra**: her oturum, o anki "ayarlanmış mı" bilgisiyle (Engine yedeğinde kayıt var mı)
   saklanır. Oyun başına iki grubun ortalama FPS ve %1 low farkı gösterilir.
5. **Otomatik Oyun Modu**: oyun başlayınca güç planı Nihai/Yüksek Performans'a geçer, kullanıcının
   seçtiği programlar kapatılır; oyun bitince güç planı geri döner. Varsayılan: açık, kapatılacak program listesi boş.
6. **Canlı izleme**: 1 sn aralıkla GPU sıcaklık/kullanım/VRAM, CPU, RAM grafiği. Oyunda GPU ≥ eşik
   (varsayılan 85°C) olursa bildirim.
7. **Ağ**: bölge ping testi (TCP bağlantı süresi, yerelleştirmeden bağımsız): Cloudflare, Google,
   AWS Frankfurt/Stockholm/Paris/Bahreyn. DNS seçimi (Cloudflare / Google / otomatik) geri alınabilir.
8. **Başlangıç uygulamaları**: HKCU/HKLM Run girdileri, StartupApproved ile aç/kapat (geri alınabilir).
9. **Sistem Puanı** (0–100): uygulanabilir kontrollerde iyi olanların oranı.
10. **Ayar kayması**: açılışta yedeği olan bir ayar tekrar "iyileştirilebilir" görünüyorsa (Windows
    güncellemesi geri almış) bildirim + "Tekrar uygula".
11. **Haftalık özet** bildirimi (pazartesi ilk açılışta).

## Güvenilirlik
- Veriler `%LOCALAPPDATA%\TurboTune\data.db` (SQLite, WAL). İnternete veri gönderilmez.
- Tek kopya (Windows mutex). Günlük `log.txt` (dönen, 1 MB × 3), yakalanmayan hatalar loglanır.
- AMD çağrıları tek bir kilitle sıraya alınır (izleyici + arayüz aynı anda çağırır).
- Otomatik başlatma: Görev Zamanlayıcı, oturum açılışında, en yüksek yetkiyle (`--tray`), UAC sormaz.
- v1 kuralları geçerli: sürücü yok, oyun dosyalarına/süreçlerine dokunma yok (sadece süreç listesi okunur),
  her ayar yedekli.

## Yaklaşımlar (arayüz)
1. **pywebview + HTML/CSS/JS (SEÇİLDİ)**: Windows 11'deki WebView2 (Edge) ile, grafik ve animasyon
   kolay, tek exe kalır. Chart.js yerel dosya olarak gömülür.
2. Tkinter'de kalmak: grafik/animasyon çok zahmetli, görünüm sınırlı.
3. Electron: 150 MB+, Node gerekir, Python çekirdeği ayrı süreç olur.

## Yapı
- Çekirdek v1 modülleri aynen kalır. Yeni: `db.py`, `games.py`, `fps.py`, `metrics.py`, `tracker.py`,
  `gamemode.py`, `network.py`, `startup.py`, `score.py`, `stats.py`, `service.py` (her şeyi birleştiren
  arka plan servisi), `webapi.py` (JS köprüsü), `tray.py`, `app.py` (giriş), `web/` (arayüz).
- Tkinter arayüzü kaldırılır.

## Hedef olmayanlar
Riot maç istatistikleri (API anahtarı gerekir), oyun içi FPS katmanı (overlay), NVIDIA ayarları, kod imzalama.
