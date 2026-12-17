# TurboTune Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Windows'u tarayıp güvenli FPS ayarlarını yedekleyerek uygulayan, geri alınabilen, tek .exe olarak dağıtılan araç.

**Architecture:** Her kontrol küçük bir sınıftır ve sistemle yalnızca `System` arayüzü üzerinden konuşur; testler `FakeSystem` kullanır. `Engine` kontrolleri tarar, uygular, yedekler ve geri alır. Tkinter arayüzü yalnızca `Engine`'i çağırır.

**Tech Stack:** Python 3.13, standart kütüphane (winreg, subprocess, json, tkinter), pytest, PyInstaller.

**Spec:** `docs/superpowers/specs/2026-12-17-turbotune-design.md`

## Global Constraints
- Arayüz dili Türkçe; README Türkçe + kısa İngilizce özet.
- Sürücü yüklemez; oyun dosyalarına/süreçlerine dokunmaz (Vanguard uyumu).
- Kullanıcı onayı olmadan hiçbir şey değişmez; her değişiklik önce yedeklenir.
- Yedek dosyası: `%LOCALAPPDATA%\TurboTune\backup.json`.
- `powercfg` çıktısı yerelleştirilmiştir (Türkçe): isimlere değil GUID ve hex değerlere bakılır.
- Exe her zaman yönetici izni ister (PyInstaller `--uac-admin`).

## Review Focus
1. Kayıt anahtarı hiç yok → tarama hata vermez, "varsayılan" değer kullanılır; geri alınca anahtar silinir (eski hali "yoktu").
2. Aynı ayar iki kez uygulanır → yedek ilk (asıl) değeri korur, üzerine yazmaz.
3. Bozuk/boş yedek dosyası → uygulama çökmez, boş yedek gibi davranır.
4. Bir kontrol tararken hata atar → o satır "Hata" olur, diğerleri taranmaya devam eder.
5. Geçici dosya silerken kilitli dosya → atlanır, silinebilenler silinir, sayı raporlanır.

---

### Task 1: Çekirdek (System, Check, Backup)

**Files:** Create `turbotune/__init__.py`, `turbotune/system.py`, `turbotune/checks/__init__.py`, `turbotune/checks/base.py`, `turbotune/backup.py`, `tests/fakes.py`, `tests/test_backup.py`, `tests/test_registry_check.py`

**Interfaces — Produces:**
- `system.py`: roots `HKCU`, `HKLM` (strings). `class System` with `reg_get(root, path, name) -> object | None`, `reg_set(root, path, name, value, kind: str)` (kind `"dword"`|`"sz"`), `reg_delete(root, path, name)`, `run(args: list[str]) -> str`, `ps_json(script: str) -> object`. `WindowsSystem(System)` real impl. 
- `tests/fakes.py`: `FakeSystem(System)` with `.reg: dict[(root,path,name)] -> (value, kind)`, `.commands: dict[tuple, str]` canned outputs, `.ps: dict[str, object]`, `.ran: list`.
- `base.py`: `Status` enum `GOOD, IMPROVE, INFO, ERROR`; `@dataclass CheckResult(status, detail: str)`; `class Check`: attrs `id, title, category, description, can_apply=False, reversible=True, needs_restart=False, needs_logoff=False`; `scan(sys) -> CheckResult`; `apply(sys) -> dict` (backup data); `revert(sys, backup: dict)`.
- `RegValue(root, path, name, kind, desired, default)` dataclass (`default` = value Windows assumes when missing). `RegistryCheck(Check)` taking `values: list[RegValue]`: GOOD iff every effective value == desired; apply backs up `{"values": [[root,path,name,old_value_or_None,kind], ...]}` then writes; revert writes old values or deletes when None.
- `backup.py`: `BackupStore(path)`; `save(check_id, data)` only if no entry exists; `get(check_id) -> dict|None`; `remove(check_id)`; `ids() -> list[str]`. Corrupt/missing file → empty.

- [ ] Tests: `test_save_keeps_first`, `test_corrupt_file_is_empty`, `test_remove`, `test_registry_missing_uses_default`, `test_registry_apply_then_revert_restores_missing_as_deleted`, `test_registry_apply_backs_up_old_value`.
- [ ] Run, see fail; implement; run `python -m pytest -q` PASS; commit.

### Task 2: Windows ayar kontrolleri

**Files:** Create `turbotune/checks/windows.py`, `tests/test_windows_checks.py`

**Interfaces — Consumes:** Task 1. **Produces:** `GameModeCheck`, `HagsCheck`, `GameDvrCheck`, `WindowedOptCheck`, `MouseAccelCheck`, `PowerPlanCheck`.

Values:
- Game Mode: HKCU `Software\Microsoft\GameBar` `AutoGameModeEnabled` dword desired 1 default 1.
- HAGS: HKLM `SYSTEM\CurrentControlSet\Control\GraphicsDrivers` `HwSchMode` dword desired 2 default 1; `needs_restart=True`.
- Game DVR: HKCU `System\GameConfigStore` `GameDVR_Enabled` dword 0 (default 1); HKCU `Software\Microsoft\Windows\CurrentVersion\GameDVR` `AppCaptureEnabled` dword 0 (default 1).
- Mouse accel: HKCU `Control Panel\Mouse` sz `MouseSpeed`="0" (default "1"), `MouseThreshold1`="0" (default "6"), `MouseThreshold2`="0" (default "10"); `needs_logoff=True`.
- Windowed opt: HKCU `Software\Microsoft\DirectX\UserGpuPreferences` sz `DirectXUserGlobalSettings`. Custom check: the string is `key=value;` pairs; GOOD iff contains `SwapEffectUpgradeEnable=1`; apply merges that pair keeping other pairs; backup old string/None.
- Power plan: AC min processor state from `powercfg /query SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMIN` = second-to-last `0x` hex in output; GOOD iff == 100. Active GUID from `powercfg /getactivescheme` (first GUID). Apply: `powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61`, take first GUID in output, `powercfg /setactive <guid>`; backup `{"guid": old}`. Revert `powercfg /setactive old`.

- [ ] Tests per check: scan GOOD/IMPROVE with fake data, apply+revert round trip; `test_windowed_merge_keeps_other_pairs`; `test_power_plan_parses_turkish_output`.
- [ ] Fail → implement → PASS → commit.

### Task 3: Donanım algılama + bilgi kontrolleri

**Files:** Create `turbotune/hardware.py`, `turbotune/checks/info.py`, `tests/test_hardware.py`, `tests/test_info_checks.py`

**Produces:**
- `hardware.detect(sys) -> Hardware` dataclass: `cpu: str`, `cpu_vendor: "AMD"|"Intel"|"?"`, `gpus: list[str]`, `gpu_vendor: "AMD"|"NVIDIA"|"Intel"|"?"` (ilk ayrık kart önceliklidir), `ram_gb: float`, `board: str`, `board_vendor: str`, `is_laptop: bool` (ChassisTypes 8,9,10,14,31,32 → laptop), `os: str`. Tek `ps_json` çağrısı (anahtar: `"TurboTuneHW"`).
- `RamXmpCheck`, `GpuDriverCheck(today)`, `BackgroundAppsCheck`, `TempFilesCheck(temp_dir)` — eski Task 3'teki gibi. `RamXmpCheck` ve SAM rehberi `bios_steps(board_vendor, feature)` fonksiyonundan adım metni alır (MSI, ASUS, Gigabyte, ASRock, diğer). 
- `BiosRebootAction`: `run(["shutdown", "/r", "/fw", "/t", "5"])` — GUI'de onaylı tuş.

- [ ] Tests: `test_detect_amd_desktop`, `test_detect_laptop_nvidia`, `test_ram_xmp_off`, `test_ram_ok`, `test_driver_old`, `test_temp_skips_locked_file`, `test_background_lists_top5`, `test_bios_steps_msi_xmp`.

### Task 4: ADLX köprüsü (AMD)

**Files:** Create `turbotune/amd/__init__.py`, `turbotune/amd/adlx.py`, `tests/test_adlx_live.py` (AMD yoksa skip; sadece OKUR)

**Produces:** `open_amd() -> AmdApi | None` (DLL yok/başlatılamıyorsa None). `AmdApi`:
`gpu_name() -> str`; `get_flag(name) -> bool|None` / `set_flag(name, value: bool)` for names `anti_lag, chill, boost, sharpening, enhanced_sync, frtc, rsr, freesync`; `get_vsync() -> int|None` / `set_vsync(mode)` (0 her zaman kapalı, 1 uygulama belirlesin-kapalı, 2 uygulama belirlesin-açık, 3 her zaman açık); `get_color() -> dict` (hue, saturation, brightness, contrast, temperature) / `set_color(dict)`; `refresh_rate() -> float`; `sam_enabled() -> bool|None`; `tuning_at_factory() -> bool`; `reset_tuning()`; `auto_tuning_support() -> dict[str,bool]` (undervolt, oc_gpu, oc_vram); `start_auto(kind)`; `power_limit() -> (min,max,cur)|None` / `set_power_limit(v)`.
Vtable indeksleri ADLX 1.4 C başlıklarından (spike ile doğrulandı): System{GetGPUs:1, GetDisplaysServices:3, Get3DSettingsServices:7, GetGPUTuningServices:8}; 3DServices{AntiLag:3, Chill:4, Boost:5, Sharpen:6, EnhSync:7, VSync:8, FRTC:9, RSR:14 (GPU parametresi yok)}; flag arayüzleri IsSupported:3, IsEnabled:4, SetEnabled: AntiLag/EnhSync/FreeSync/RSR 5, Chill 8, Boost/Sharpen/FRTC 7; VSync GetMode:5 SetMode:6; DisplayServices{GetDisplays:4, GetFreeSync:9, GetCustomColor:16}; CustomColor Get hue5 sat9 bright13 contrast17 temp21, Set +1; Tuning{IsAtFactory:4, ResetToFactory:5, IsSupportedAutoTuning:6, IsSupportedManualPowerTuning:11, GetAutoTuning:12, GetManualPowerTuning:17}, Tuning1.GetSmartAccessMemory:18.

- [ ] Live test (read-only): `test_live_reads_flags` — `open_amd()` döner, `get_flag("anti_lag")` bool'dur, `get_color()["temperature"] > 0`.

### Task 5: AMD kontrolleri + overclock profilleri

**Files:** Create `turbotune/checks/amd.py`, `tests/fake_amd.py`, `tests/test_amd_checks.py`

**Produces:** `amd_checks(api) -> list[Check]`: `AmdFlagCheck(flag, desired, title, description, auto=True)` for anti_lag→True, chill→False, rsr→False, enhanced_sync→False, freesync→True; `boost`, `sharpening` `auto=False` (INFO, elle seçilebilir); `VSyncCheck` desired 1; `SamCheck` (INFO + BIOS rehberi). Check sınıflarına `auto: bool` niteliği eklenir (Windows kontrolleri True). Kontroller `sys` yerine kurucuda verilen `api`'yi kullanır.
`OC_PROFILES = {"cool": ["undervolt"], "light": ["oc_gpu"], "medium": ["oc_gpu","oc_vram","power_max"]}`; `apply_oc(api, profile)`, `reset_oc(api)`.

- [ ] Tests: `test_flag_roundtrip`, `test_unsupported_flag_is_info`, `test_vsync_roundtrip`, `test_oc_medium_sets_power_max`, `test_reset_oc`.

### Task 6: Profil kaydet/yükle

**Files:** Create `turbotune/profile.py`, `tests/test_profile.py`
**Produces:** `snapshot(api) -> dict` (`{"format":1,"gpu":name,"flags":{...},"vsync":int,"color":{...}}`, desteklenmeyenler atlanır); `apply_profile(api, data) -> list[str]` (uyarılar: farklı GPU, desteklenmeyen ayar); `save(path, data)`, `load(path) -> dict` (bozuk dosya → `ValueError` Türkçe mesaj).
- [ ] Tests: `test_snapshot_roundtrip`, `test_load_corrupt_raises`, `test_apply_warns_other_gpu`.

### Task 7: Engine

**Files:** Create `turbotune/engine.py`, `tests/test_engine.py`
**Produces:** `Engine(system, checks, store)`; `scan_all()`, `apply(ids)`, `apply_auto()` (auto=True ve IMPROVE olanlar), `revert_all()`, `has_backup()`; `build_checks(system, hw, api) -> list[Check]` (AMD yoksa AMD kontrolleri yok).
- [ ] Tests: `test_scan_error_isolated`, `test_apply_twice_keeps_original_backup`, `test_revert_all_clears_store`, `test_apply_auto_skips_manual`.

### Task 8: Koyu arayüz, i18n, paketleme, README

**Files:** Create `turbotune/i18n.py`, `turbotune/gui.py`, `turbotune/__main__.py`, `build.ps1`, `README.md`, `LICENSE` (MIT), `requirements-dev.txt`
- Sekmeler: Genel Bakış (donanım), Optimizasyon (liste + "Hepsini Etkinleştir" + "Geri Al"), Overclock (uyarı onayı, profiller Serin/Hafif/Orta/Fabrika; AMD değilse "bu kart için yakında"), Profiller (Kaydet/Yükle), BIOS (BIOS'a yeniden başlat + adımlar).
- Renkler: arka plan #0f1115, panel #181b22, vurgu #ff4655, metin #e8e8e8.
- `build.ps1`: `python -m PyInstaller --onefile --windowed --uac-admin --name TurboTune turbotune/__main__.py`.
- [ ] Smoke: `python -c "import turbotune.gui"`; build; `dist/TurboTune.exe` var.
