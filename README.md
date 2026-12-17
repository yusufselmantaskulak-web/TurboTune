# ⚡ TurboTune

**Windows için güvenli FPS ve gecikme optimizasyon aracı.** Bilgisayarını tarar, donanımını algılar,
oyunlar için en iyi ayarları tek tuşla uygular. Her değişiklik yedeklenir ve geri alınabilir.

> 🇬🇧 **English:** TurboTune scans your Windows PC, detects your hardware and applies safe,
> reversible gaming tweaks with one click: Windows settings, AMD Software (Adrenalin) settings,
> optional AMD auto-overclocking, and a "save my settings" profile you can share. No drivers are
> installed and no game files are touched, so it is safe with anti-cheat systems like Vanguard.

## Ne yapar?

| Bölüm | Neler var |
|---|---|
| **Genel Bakış** | İşlemci, ekran kartı, RAM, anakart, ekran Hz'i otomatik algılanır |
| **Optimizasyon** | Güç planı, Oyun Modu, GPU zamanlama, Xbox arka plan kaydı, pencereli oyun iyileştirmesi, fare ivmesi, geçici dosyalar, sürücü yaşı |
| **AMD Software** | Anti-Lag, Chill, Radeon Super Resolution, Enhanced Sync, FreeSync, VSync, Boost, Görüntü Keskinleştirme |
| **Overclock** *(isteğe bağlı)* | AMD'nin kendi otomatik ayarları: Undervolt, GPU OC, VRAM OC + Fabrika Ayarına Dön |
| **Profiller** | AMD ayarlarını ve renkleri dosyaya kaydet, geri yükle, arkadaşınla paylaş |
| **BIOS** | Tek tuşla BIOS'a yeniden başlat + anakartına özel XMP ve Re-Size BAR adımları |

**⚡ Hepsini Etkinleştir** tuşu sadece çoğu kaynağın üzerinde anlaştığı güvenli ayarları uygular.
Tartışmalı olanlar (Radeon Boost, keskinleştirme) isteğe bağlıdır.

## Güvenlik

- Hiçbir şey sormadan değişmez; uygulamadan önce liste gösterilir.
- Her değişikliğin eski hali `%LOCALAPPDATA%\TurboTune\backup.json` dosyasına yazılır, **Hepsini Geri Al** ile döner.
- Tek istisna geçici dosya silmedir; ayrıca uyarılır.
- **Sürücü yüklemez**, WinRing0 gibi eski sürücüleri kullanmaz, oyun dosyalarına dokunmaz.
- BIOS ayarlarını Windows'tan değiştirmeye çalışmaz (anakartı bozabilir); sadece yol gösterir.

## Kurulum

[Releases](../../releases) sayfasından `TurboTune.exe` dosyasını indir ve çalıştır.
Yönetici izni ister, çünkü güç planı ve GPU zamanlama gibi ayarlar bunu gerektirir.

## Destek

| Donanım | Durum |
|---|---|
| Windows 10 / 11 | ✅ Tüm Windows ayarları |
| AMD Radeon (RX 5000 ve üstü) | ✅ AMD Software ayarları + overclock |
| NVIDIA / Intel ekran kartı | ✅ Windows ayarları · ⏳ kart ayarları yakında |
| Laptop | ✅ Algılanır |

## Geliştiriciler için

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q          # testler
python run.py                # uygulamayı çalıştır
./build.ps1                  # dist/TurboTune.exe üretir
```

AMD ayarları, sürücüyle gelen `amdadlx64.dll` üzerinden [AMD ADLX](https://gpuopen.com/adlx/)
ile `ctypes` kullanılarak yapılır; derleyici gerekmez.

## Lisans

MIT. AMD, Radeon, FreeSync ve Adrenalin AMD'nin ticari markalarıdır; bu proje AMD ile bağlantılı değildir.
