# ⚡ TurboTune

**Windows için oyun yardımcısı.** Bilgisayarını ayarlar, oyun süreni ve FPS'ini kaydeder, ayarların
gerçekten işe yarayıp yaramadığını sayılarla gösterir. Her değişiklik yedeklenir ve geri alınabilir.

> 🇬🇧 **English:** TurboTune is a Windows gaming companion. It applies safe, reversible tweaks
> (Windows + AMD Software), tracks play time and FPS per game in the background, compares FPS
> before and after tuning, auto-boosts when a game starts, and monitors temperatures live.
> No drivers, no game-file access — safe with anti-cheat systems like Vanguard.

## Özellikler

| Sayfa | Ne yapar |
|---|---|
| **Ana Sayfa** | 0–100 Sistem Puanı göstergesi, bugünkü/haftalık oyun süresi, seri, son oturum |
| **Optimizasyon** | Güç planı, Oyun Modu, GPU zamanlama, Xbox kaydı, fare ivmesi, AMD Anti-Lag / Chill / RSR / FreeSync / VSync… tek tuşla |
| **Oyunlar** | Steam, Epic ve Riot kütüphanen + oyun başına süre + 7 günlük grafik |
| **Performans** | Her oturumun ortalama FPS'i, %1 low'u, GPU sıcaklığı; **Önce / Sonra** karşılaştırması |
| **Canlı İzleme** | GPU sıcaklık/kullanım, CPU, RAM, VRAM ve oyundayken anlık FPS |
| **Ağ** | Sunuculara gecikme testi, DNS seçimi |
| **Başlangıç** | Windows ile açılan programları aç/kapat (önemli olanlar işaretli) |
| **Overclock** | AMD'nin otomatik ayarları: Serin (undervolt), Hızlı, Bellek + Fabrika ayarı |
| **Profiller** | AMD ayarlarını kaydet / yükle / paylaş |
| **BIOS** | Tek tuşla BIOS'a yeniden başlat + anakartına özel XMP ve Re-Size BAR adımları |
| **Ayarlar** | Otomatik Oyun Modu, kapatılacak programlar, sıcaklık uyarısı, Windows ile başlat |

**Arka planda:** Saatin yanındaki simge olarak çalışır. Oyun açılınca algılar, süreyi ve FPS'i kaydeder,
güç planını yükseltir; oyun bitince özet bildirimi gösterir. Ekran kartı çok ısınırsa uyarır. Windows bir
ayarı geri alırsa haber verir. Pazartesileri haftalık özet gelir.

## Güvenlik ve gizlilik

- Hiçbir şey sormadan değişmez; her değişikliğin eski hali yedeklenir, **Hepsini Geri Al** ile döner.
- Veriler sadece bilgisayarında: `%LOCALAPPDATA%\TurboTune\` (data.db, log.txt). İnternete veri gönderilmez.
- Sürücü yüklemez; oyun dosyalarına ve süreçlerine dokunmaz. FPS ölçümü Intel'in imzalı
  [PresentMon](https://github.com/GameTechDev/PresentMon) aracıyla, Windows'un kendi olay kayıtlarından yapılır.
- BIOS'u Windows'tan değiştirmeye çalışmaz; sadece yol gösterir.

## Kurulum

[Releases](../../releases) sayfasından `TurboTune.exe` dosyasını indir ve çalıştır (yönetici izni ister).
Windows 10/11 ve Microsoft Edge WebView2 gerekir (Windows 11'de hazır gelir).
İmzasız olduğu için Windows SmartScreen "Yine de çalıştır" isteyebilir.

## Geliştiriciler için

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q             # birim testleri
python tools/ui_smoke.py        # arayüz duman testi (gizli pencere)
python run.py                   # uygulamayı çalıştır
./build.ps1                     # dist/TurboTune.exe
```

AMD ayarları sürücüyle gelen `amdadlx64.dll` üzerinden [AMD ADLX](https://gpuopen.com/adlx/) ile `ctypes`
kullanılarak yapılır; derleyici gerekmez.

## Lisans

MIT. PresentMon © Intel (MIT, `vendor/PresentMon-LICENSE.txt`). AMD, Radeon, FreeSync ve Adrenalin
AMD'nin ticari markalarıdır; bu proje AMD, Intel veya Riot ile bağlantılı değildir.
