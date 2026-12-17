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

### Task 3: Bilgi kontrolleri (RAM/XMP, AMD sürücü, arka plan, geçici dosyalar)

**Files:** Create `turbotune/checks/info.py`, `tests/test_info_checks.py`

**Produces:**
- `RamXmpCheck`: `ps_json` of `Win32_PhysicalMemory | Select Speed,ConfiguredClockSpeed`. IMPROVE if any configured < speed, detail includes MSI BIOS steps ("DEL ile BIOS → OC → A-XMP / Extended Memory Profile → Profile 1 → F10"); else INFO/GOOD with "RAM X MHz'de çalışıyor. Kutusunda daha yüksek yazıyorsa XMP'yi aç."
- `GpuDriverCheck(today: date)`: `Win32_VideoController Name,DriverVersion,DriverDate`; IMPROVE if driver date older than 180 days, else GOOD; detail names GPU + version.
- `BackgroundAppsCheck`: top 5 processes by working set (MB) excluding System/Idle; INFO with list.
- `TempFilesCheck(temp_dir)`: scan sums file sizes; IMPROVE if > 500 MB else GOOD; `can_apply=True, reversible=False`; apply deletes files/dirs, skipping errors, returns `{"deleted": n, "skipped": m, "freed_mb": x}`.

- [ ] Tests: `test_ram_xmp_off`, `test_ram_ok`, `test_driver_old`, `test_temp_skips_locked_file` (fake a failing delete via a patched `os.remove`), `test_background_lists_top5`.
- [ ] Fail → implement → PASS → commit.

### Task 4: Engine

**Files:** Create `turbotune/engine.py`, `tests/test_engine.py`

**Produces:** `default_checks() -> list[Check]`; `Engine(system, checks, store)`; `scan_all() -> dict[id, CheckResult]` (exceptions → `ERROR` with message); `apply(ids) -> dict[id, str]` messages (saves backup only for reversible checks, via `store.save`); `revert_all() -> dict[id, str]` (reverts each stored id then `store.remove`); `has_backup() -> bool`.

- [ ] Tests: `test_scan_error_isolated`, `test_apply_twice_keeps_original_backup`, `test_revert_all_clears_store`.
- [ ] Fail → implement → PASS → commit.

### Task 5: Arayüz, paketleme, README

**Files:** Create `turbotune/gui.py`, `turbotune/__main__.py`, `build.ps1`, `README.md`, `LICENSE` (MIT), `.gitignore`, `requirements-dev.txt`

- GUI: başlık + donanım özeti; ttk.Treeview sütunları Durum / Ayar / Açıklama, kategoriye göre gruplu; durum ikonları ✅ ⚠️ ℹ️ ❌; uygulanabilir IMPROVE satırları önceden seçili; butonlar "Tara", "Seçilenleri Uygula", "Hepsini Geri Al"; uygulama öncesi onay penceresi (geri alınamayanlar ayrıca belirtilir); yeniden başlatma/oturum kapatma gerekenler sonuçta söylenir. Tarama arka plan iş parçacığında.
- `build.ps1`: `python -m PyInstaller --onefile --windowed --uac-admin --name TurboTune turbotune/__main__.py`.
- [ ] Smoke: `python -c "import turbotune.gui"`; build exe; exe dosyası `dist/TurboTune.exe` oluşur. Commit.
