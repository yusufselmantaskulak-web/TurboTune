# TurboTune 2.0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Oyun süresi/performans takibi, önce-sonra, otomatik oyun modu, canlı izleme, ağ, başlangıç uygulamaları ve web arayüzüyle TurboTune 2.0.

**Architecture:** Saf mantık modülleri (stats, fps, games eşleme, score, db) testlerle; sistem dokunan kısımlar `System`/sahte nesnelerle. `Service` arka plan döngüsünü yönetir; `WebApi` JS'e JSON döner; pywebview penceresi `web/` klasörünü gösterir; pystray tepsi simgesi.

**Tech Stack:** Python 3.13, sqlite3, psutil, pywebview (WebView2), pystray, Pillow, PresentMon 2.6.1, Chart.js 4, pytest, PyInstaller.

**Spec:** `docs/superpowers/specs/2026-12-17-turbotune-v2-design.md`

## Global Constraints
- Veri yolu `%LOCALAPPDATA%\TurboTune\` (data.db, log.txt, backup.json). Testler `tmp_path` kullanır.
- Oturum en az 60 sn; daha kısa oturumlar kaydedilmez.
- Sürücü yüklenmez; oyun süreçlerine yazma/enjeksiyon yok. Oyun modu sadece kullanıcının listesindeki programları kapatır.
- AMD çağrıları `AmdApi` içinde tek `threading.RLock` ile sıralanır.
- Arayüz metinleri TR/EN (`i18n.py`), açıklamalar TR.

## Review Focus
1. Oyun çalışırken TurboTune kapanırsa → açık oturum bir sonraki açılışta "son görülme" zamanıyla kapatılır (db'de `end` NULL kalmaz).
2. PresentMon başlatılamazsa (yönetici değil / exe yok) → oturum FPS'siz kaydedilir, hata yok.
3. Aynı anda iki oyun açıksa → ilk algılanan oyun takip edilir, ikincisi ilki kapanınca başlar.
4. Steam kütüphane dosyası yok/bozuksa → kütüphane boş döner, çökme yok.
5. Tek frame süresi listesi boşsa → fps_stats None döner.

---

### Task 1: db + stats + fps hesapları
**Files:** `turbotune/db.py`, `turbotune/stats.py`, `turbotune/fps.py`; tests `tests/test_db.py`, `tests/test_stats.py`, `tests/test_fps.py`
**Produces:**
- `Database(path)`: `start_session(game_id, name, start, tuned) -> int`, `touch(session_id, now)` (last_seen), `end_session(session_id, end, metrics: dict)`, `close_dangling()` (end = last_seen), `sessions(since=None) -> list[dict]`, `get_setting(key, default)`, `set_setting(key, value)` (JSON), `log_event(kind, text)`, `events(limit)`. Oturum alanları: id, game_id, name, start, end, last_seen, tuned, avg_fps, low1_fps, gpu_temp_avg, gpu_temp_max, gpu_usage_avg, cpu_usage_avg, ram_usage_avg.
- `fps.fps_stats(frame_ms: list[float]) -> dict|None` → `{"avg": 1000/mean, "low1": 1000/mean(en yavaş %1)}`; `parse_presentmon_line(header, line) -> float|None` ("FrameTime" veya "MsBetweenPresents" sütunu); `FpsCapture(exe_path, process_name)` start()/stop()->list[float] (alt süreç, stdout okuyan iş parçacığı; başlatılamazsa boş liste).
- `stats.summary(sessions, now) -> dict`: today_sec, week_sec, total_sec, streak_days, per_game [{game_id,name,seconds,sessions,last}], daily [{date, seconds}] (son 7 gün); `stats.before_after(sessions) -> list` oyun başına {name, before:{avg,low1,n}, after:{...}, gain_pct}.
- [ ] Tests: `test_session_lifecycle`, `test_close_dangling_uses_last_seen`, `test_settings_json`, `test_fps_stats_basic`, `test_fps_stats_empty`, `test_parse_presentmon_columns`, `test_summary_today_week_streak`, `test_summary_per_game_sorted`, `test_before_after_gain`.

### Task 2: oyun algılama
**Files:** `turbotune/games.py`, `tests/test_games.py`
**Produces:** `KNOWN_GAMES` ({exe_lower: (id, name)}: VALORANT-Win64-Shipping.exe, League of Legends.exe, cs2.exe, RobloxPlayerBeta.exe, FortniteClient-Win64-Shipping.exe, r5apex.exe, Minecraft.Windows.exe/javaw.exe değil, GTA5.exe, RocketLeague.exe, Overwatch.exe, dota2.exe, eldenring.exe...); `steam_library(steam_root) -> list[Game]`, `epic_library(manifest_dir)`, `scan_library() -> list[Game]`; `Game(id, name, install_dir, source)`; `match_process(exe_name, exe_path, library) -> Game|None` (önce KNOWN_GAMES, sonra kurulum klasörü öneki; Steam'in kendi exe'leri ve launcher'lar hariç: steam.exe, steamwebhelper.exe, EpicGamesLauncher.exe, RiotClientServices.exe, UnrealCEFSubProcess.exe, CrashReportClient.exe).
- [ ] Tests: `test_known_game_by_exe`, `test_steam_library_parses_vdf_and_manifest` (tmp klasör), `test_match_by_install_dir`, `test_launchers_ignored`, `test_missing_steam_is_empty`.

### Task 3: metrikler + tracker + oyun modu
**Files:** `turbotune/metrics.py`, `turbotune/tracker.py`, `turbotune/gamemode.py`, `turbotune/amd/adlx.py` (metrics + RLock), tests `tests/test_tracker.py`, `tests/test_gamemode.py`
**Produces:**
- `AmdApi.gpu_metrics() -> dict` {gpu_usage, gpu_temp, gpu_hotspot, vram_mb, gpu_clock} (perf services idx 9 → GetCurrentGPUMetrics 18; metrics usage4 d, clock5 i, temp7 d, hotspot8 d, vram12 i). Tüm public metotlar `self._lock` ile.
- `metrics.sample(api) -> dict` (+ cpu_usage, ram_usage psutil).
- `Tracker(db, detect_fn, sample_fn, fps_factory, is_tuned_fn, clock, on_start, on_end)`: `tick()` — süreçleri `detect_fn()` ile kontrol eder, oturum başlatır/bitirir, örnek biriktirir; `stop()` açık oturumu kapatır. Oturum < 60 sn ise silinir.
- `GameMode(system, db)`: `on_game_start(game)` güç planını kaydedip yüksek performansa alır, `close_list` ayarındaki süreçleri kapatır (psutil terminate); `on_game_end()` güç planını geri yükler.
- [ ] Tests: `test_tracker_records_session_with_metrics`, `test_tracker_short_session_dropped`, `test_tracker_second_game_waits`, `test_tracker_fps_failure_ok`, `test_gamemode_restores_power_plan`, `test_gamemode_closes_only_listed`.

### Task 4: ağ, başlangıç, puan
**Files:** `turbotune/network.py`, `turbotune/startup.py`, `turbotune/score.py`, tests.
**Produces:** `ping_targets() -> list[{name, host, port}]`; `tcp_ping(host, port, tries=3, timeout=2) -> float|None` ms; `DnsCheck(system)` (Check, auto=False, reversible; scan: aktif adaptörün DNS'i; apply Cloudflare 1.1.1.1/1.0.0.1; revert önceki liste veya DHCP). `startup.list_items(system) -> [{name, command, scope, enabled}]`, `set_enabled(system, item, enabled)` (StartupApproved\Run ikili değer: 02.. açık, 03.. kapalı). `score.system_score(results, checks) -> int`.
- [ ] Tests: `test_tcp_ping_local_server`, `test_tcp_ping_unreachable_none`, `test_startup_list_and_toggle` (FakeSystem; reg_enum eklenir), `test_score`.

### Task 5: Service + WebApi + tepsi + otomatik başlatma + log/tek kopya
**Files:** `turbotune/service.py`, `turbotune/webapi.py`, `turbotune/tray.py`, `turbotune/autostart.py`, `turbotune/app.py`, `run.py`
**Produces:** `Service.start()` (iş parçacığında 5 sn'de bir `tracker.tick()`, kayma kontrolü, sıcaklık uyarısı, haftalık özet); `WebApi` metotları: `overview()`, `scan()`, `apply(ids)`, `apply_all()`, `revert_all()`, `games()`, `stats()`, `sessions()`, `before_after()`, `live()`, `ping()`, `dns_options()`, `startup_items()`, `toggle_startup(name, scope, enabled)`, `oc_state()`, `oc_apply(profile)`, `oc_reset()`, `profile_save()`, `profile_load()`, `bios_info()`, `bios_reboot()`, `settings()`, `save_settings(dict)`, `set_lang(lang)`. `autostart.enable(exe)/disable()/is_enabled()` (schtasks). Tek kopya: mutex `Local\TurboTuneMutex`.
- [ ] Tests: `test_webapi_overview_json_serializable` (sahte servislerle), `test_autostart_commands` (FakeSystem).

### Task 6: Web arayüzü
**Files:** `turbotune/web/index.html`, `app.css`, `app.js`, `vendor/chart.umd.min.js`
- Sayfalar: Ana Sayfa (puan halkası, bugün/hafta süre, son oturum, Hepsini Etkinleştir), Optimizasyon, Oyunlar (kütüphane + süre çubukları + 7 gün grafiği), Performans (oturum tablosu + önce/sonra), Canlı (4 grafik), Ağ (ping + DNS), Başlangıç, Overclock, Profiller, BIOS, Ayarlar.
- Renkler v1 ile aynı (#0f1115 / #ff4655).
- [ ] Smoke: pencere açılır, her sayfa JS hatası olmadan çizilir (`webview` `evaluate_js` ile sayfa sayfa gezilir), ekran görüntüleri.

### Task 7: Paketleme + README
- `build.ps1`: `--add-data turbotune/web;turbotune/web --add-binary PresentMon.exe;.`, `--uac-admin --onefile --windowed`, ikon.
- README v2 özellikleri. Exe oluşur.
