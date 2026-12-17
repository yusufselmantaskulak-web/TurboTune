# TurboTune — Tasarım

## Amaç ve neden
Kullanıcı, oyunlarda (özellikle Valorant) FPS'i artıran, bilgisayarın ayarlarını tarayıp
güvenli iyileştirmeler yapan ve GitHub'da herkesin indirebileceği bir Windows aracı istiyor.
Hedef donanım (kullanıcınınki): Ryzen 5 5600, Radeon RX 6600, MSI B550, 32 GB RAM, masaüstü.

## Hedefler (v1)
- Bilgisayarı tarayıp bir kontrol listesi göstermek: her madde "iyi / iyileştirilebilir / bilgi".
- Güvenli Windows ayarlarını tek tuşla düzeltmek.
- Her değişiklikten önce eski değeri yedeklemek; "Geri al" ile hepsini eski haline getirmek.
- BIOS ayarları için yol göstermek (ör. RAM hızı XMP/EXPO açık mı) — değiştirmeden.
- AMD donanım ve sürücü bilgisini göstermek.
- GitHub'a koyulabilecek düzende olmak: README, lisans, tek .exe derlemesi.

## Hedef olmayanlar (v1)
- BIOS'u Windows'tan değiştirmek (MSI izin vermiyor, anakartı bozma riski).
- İşlemci/ekran kartı overclock veya undervolt (ileride ayrı, uyarılı bölüm olabilir).
- Adrenalin ayarlarını AMD ADLX ile değiştirmek (v2: C++ SDK gerekiyor).
- Dahili FPS ölçümü (v2).

## Anti-hedefler (çalışsa bile başarısızlık sayılır)
- Kullanıcıya sormadan bir şey değiştirmek veya silmek.
- Geri alınamayan bir değişiklik. (Tek istisna: geçici dosya silme; ayrı onay ister ve
  "geri alınamaz" diye açıkça yazar.)
- Anti-cheat (Valorant Vanguard) ile sorun çıkaracak herhangi bir şey: sürücü yüklemek,
  oyun dosyalarına veya süreçlerine dokunmak. Araç sadece Windows ayarlarını değiştirir.
- "Sihirli FPS" vaadi: kanıtı olmayan registry ayarları eklemek.

## Yaklaşımlar
1. **Python + Tkinter masaüstü uygulaması, PyInstaller ile tek .exe (SEÇİLDİ)** — kurulu
   Python ile hemen yazılır, test edilir, tek dosya olarak dağıtılır. Görünüm sade.
2. PowerShell betiği — kolay ama arayüz zayıf, GitHub'da daha az etkileyici.
3. C# / WPF — en "yerli" görünüm, ama .NET SDK kurulumu ve daha uzun geliştirme.

## Mimari
- `turbotune/checks/` — her kontrol bir sınıf: `id`, `title`, `category`, `scan()` -> durum,
  `apply()` ve `revert(backup)` (değiştirilebilirse). Kontroller sistemle sadece küçük bir
  `system` katmanı üzerinden konuşur (registry okuma/yazma, komut çalıştırma, WMI sorgusu),
  böylece testlerde sahte sistem verilebilir.
- `turbotune/backup.py` — değiştirilen her değerin eski halini JSON olarak
  `%LOCALAPPDATA%\TurboTune\backup.json` dosyasına yazar.
- `turbotune/gui.py` — Tkinter arayüz: tara, liste, seçilenleri uygula, geri al.
- Yönetici izni: değişiklik gereken kontrollerde uygulama yönetici olarak yeniden başlatmayı önerir.

## v1 kontrolleri
| Kontrol | Tür | Ne yapar |
|---|---|---|
| Güç planı | Değiştirilebilir | Nihai/Yüksek Performans planına geçirir |
| Oyun Modu | Değiştirilebilir | `HKCU\Software\Microsoft\GameBar AutoGameModeEnabled=1` |
| Donanım hızlandırmalı GPU zamanlama (HAGS) | Değiştirilebilir | `HwSchMode=2` (yeniden başlatma gerekir) |
| Xbox Game Bar arka plan kaydı | Değiştirilebilir | `GameDVR_Enabled=0`, `AppCaptureEnabled=0` |
| Pencereli oyun optimizasyonu | Değiştirilebilir | `DirectXUserGlobalSettings SwapEffectUpgradeEnable=1` |
| Fare hassasiyeti artırma (ivme) | Değiştirilebilir | Fare ivmesini kapatır (nişan tutarlılığı) |
| RAM hızı / XMP | Bilgi + BIOS rehberi | Çalışan hız < etiket hızıysa MSI BIOS adımlarını gösterir |
| Arka plan uygulamaları | Bilgi | Çok RAM/CPU kullanan süreçleri listeler |
| AMD sürücü | Bilgi | GPU adı ve sürücü sürümü/tarihi; eskiyse uyarı |
| Geçici dosyalar | Değiştirilebilir | %TEMP% boyutunu gösterir, onayla siler (geri alınamaz, açıkça belirtilir) |

## Güncelleme (aynı gün, kullanıcıyla konuşmadan sonra)
Kullanıcı kararları:
- Bot donanımı **otomatik algılar** (CPU, GPU, ekran, OS, laptop/masaüstü) ve sadece o bilgisayarda
  çalışan seçenekleri gösterir.
- Bot ayarları **rehber yerine kendisi yapar**; yapamadığı tek şey BIOS (Windows'tan güvenle
  değiştirilemez). BIOS için: tek tuşla BIOS'a yeniden başlatma + anakarta özel adımlar.
- **AMD Software ayarları** (Anti-Lag, Chill, Boost, RSR, Enhanced Sync, VSync, FreeSync, renkler)
  bot tarafından okunur/değiştirilir. Kaynak: AMD ADLX, sistemde yüklü `amdadlx64.dll`, Python
  `ctypes` ile vtable üzerinden (derleyici gerekmez). Okuma testi kullanıcının makinesinde başarılı.
- **Overclock isteğe bağlı**: varsayılan kapalı, uyarı ekranı. AMD'nin kendi otomatik ayarları
  kullanılır (Otomatik Undervolt / GPU OC / VRAM OC), geri alma = Fabrika ayarına dön.
- **Ayarlarımı Kaydet / Yükle**: AMD ayarları + renkler JSON profile yazılır, başkası yükleyebilir.
- "Hepsini Etkinleştir" tek tuşu: araştırmada çoğu kaynağın anlaştığı ayarlar (Anti-Lag açık,
  Chill/RSR/Enhanced Sync kapalı, FreeSync açık, VSync "uygulama belirlesin") + Windows ayarları.
  Tartışmalı olanlar (Boost, Görüntü Keskinleştirme) isteğe bağlı, otomatik değil.
- Arayüz: koyu, oyun programı tarzı. Dil: Türkçe + İngilizce.
- WinRing0 vb. eski sürücüler **asla** kullanılmaz (Defender/Vanguard engeller).

Bu sürümde yok (v2): NVIDIA ayarları (nvidia-smi), Ryzen Master ile CPU ayarı, FPS ölçümü.

## Builder'a kalanlar
Arayüz yerleşimi, renkler, dosya adları, test ayrıntıları.
