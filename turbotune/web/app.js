"use strict";

/* ================= metinler ================= */
const T = {
  tr: {
    home: "Ana Sayfa", optimize: "Optimizasyon", games: "Oyunlar", performance: "Performans", live: "Canlı İzleme",
    network: "Ağ", startup: "Başlangıç", overclock: "Overclock", profiles: "Profiller", bios: "BIOS", settings: "Ayarlar",
    loading: "Bilgisayarın taranıyor…", score: "Sistem Puanı", score_hint: "Ayarlanabilir ayarlardan kaçı en iyi durumda",
    apply_all: "Hepsini Etkinleştir", apply_selected: "Seçilenleri Uygula", revert_all: "Hepsini Geri Al", rescan: "Yeniden Tara",
    improvable: n => n ? `${n} ayar iyileştirilebilir. Hepsi yedeklenir, istediğin zaman geri alırsın.` : "Önerilen bütün ayarlar uygulanmış.",
    today: "Bugün", week: "Son 7 gün", streak: "Seri", days: "gün",
    last_session: "Son oturum", no_sessions: "Henüz kayıtlı oyun yok. Bir oyun aç, TurboTune süreyi ve FPS'i kendisi kaydeder.",
    drift: names => `Windows bazı ayarları geri almış: ${names}.`, reapply: "Tekrar Uygula",
    confirm_apply: "Bu ayarlar değişecek", confirm_note: "Hepsi yedeklenir; 'Hepsini Geri Al' ile eski haline döner.",
    irreversible: "Geri alınamaz", cancel: "Vazgeç", apply: "Uygula", ok: "Tamam", nothing: "Seçili ayar yok.",
    applied: "Uygulandı", reverted: "Eski haline döndü",
    restart: "Yeniden başlatınca etkinleşir", logoff: "Oturumu kapatıp açınca etkinleşir",
    playtime_by_game: "Oyun başına süre", daily: "Günlük oyun süresi", library_hint: "Steam, Epic ve Riot kütüphanende bulunanlar",
    sessions: "Oturumlar", before_after: "Önce / Sonra", before: "Ayar öncesi", after: "Ayar sonrası",
    ba_hint: "Ayarları uygulamadan önceki ve sonraki oyunlarındaki ortalama FPS. Her iki tarafta en az bir oturum gerekir.",
    ba_empty: "Karşılaştırma için FPS ölçülmüş oturumlar gerekiyor. Ayarların zaten uygulandıysa: Optimizasyon → Hepsini Geri Al, bir maç oyna, sonra Hepsini Etkinleştir ve bir maç daha oyna.",
    game: "Oyun", date: "Tarih", duration: "Süre", avg_fps: "Ort. FPS", low1: "%1 low", gpu_max: "GPU maks.", tuned: "Ayarlı",
    gpu_temp: "GPU sıcaklığı", gpu_usage: "GPU kullanımı", cpu: "İşlemci", ram: "RAM", vram: "VRAM",
    in_game: g => `${g} oynanıyor`, idle: "Oyun açık değil", fps_now: "Anlık FPS",
    ping_title: "Sunuculara gecikme", ping_run: "Ölç", ping_hint: "TCP bağlantı süresi; oyun içi pinge çok yakındır.",
    unreachable: "ulaşılamadı", dns: "DNS",
    startup_hint: "Bilgisayarla birlikte açılan programlar. Kapatmak açılışı hızlandırır; programı silmez.",
    important: "Önemli", important_warn: name => `${name} önemli bir program (hile koruması, güvenlik ya da sürücü). Kapatmak sorun çıkarabilir. Yine de kapatılsın mı?`,
    oc_unsupported: "Bu ekran kartı için overclock henüz desteklenmiyor (şimdilik AMD Radeon). Windows ayarları yine çalışır.",
    oc_warning: "Overclock ekran kartını fabrika ayarının dışında çalıştırır. AMD'nin kendi otomatik ayarı kullanılır ve güvenli sınırlarda kalır; yine de oyunda donma olursa Fabrika Ayarına Dön'e bas.",
    oc_accept: "Anladım, overclock'u aç", oc_factory: "Fabrika Ayarına Dön",
    oc_now_factory: "Şu an fabrika ayarında", oc_now_tuned: "Şu an ayarlanmış", oc_active: "Aktif ✓", oc_now: "Şu an açık:",
    oc_cool: "Serin", oc_cool_d: "Otomatik undervolt. Daha az ısı ve ses; çoğu zaman daha stabil yüksek hız. İlk deneme için en iyisi.",
    oc_fast: "Hızlı", oc_fast_d: "Otomatik GPU overclock. Çekirdek hızını artırır.",
    oc_memory: "Bellek", oc_memory_d: "Otomatik VRAM overclock. Ekran kartı belleğini hızlandırır.",
    unsupported: "Desteklenmiyor", run: "Uygula",
    profile_hint: "AMD Software'deki grafik, ekran ve renk ayarlarını dosyaya kaydet. Bir şey bozulursa geri yükle ya da arkadaşınla paylaş.",
    profile_save: "Ayarlarımı Kaydet", profile_load: "Profil Yükle", saved: p => `Kaydedildi: ${p}`,
    loaded: "Profil uygulandı.", no_amd: "Bu özellik AMD Radeon ekran kartı gerektirir.",
    bios_hint: "BIOS ayarları Windows'tan değiştirilemez. Aşağıdaki tuş bilgisayarı doğrudan BIOS'a yeniden başlatır; sonra adımları izle.",
    bios_reboot: "BIOS'a Yeniden Başlat", bios_confirm: "Bilgisayar 5 saniye içinde yeniden başlayıp BIOS'a girecek. Açık işlerini kaydettin mi?",
    xmp: "RAM hızı (XMP / EXPO)", sam: "Smart Access Memory / Re-Size BAR", restart_now: "Yeniden Başlat",
    s_gamemode: "Otomatik Oyun Modu", s_gamemode_d: "Oyun açılınca güç planını yükseltir ve aşağıdaki programları kapatır. Oyun bitince güç planı geri döner.",
    s_close: "Oyun açılınca kapatılacak programlar", s_add: "Ekle", s_pick: "Çalışan programlardan seç",
    s_temp: "Sıcaklık uyarısı (°C)", s_temp_d: "Oyun sırasında ekran kartı bu sıcaklığı geçerse bildirim gelir.",
    s_notify: "Oyun bitince özet bildirimi", s_auto: "Windows ile başlat", s_auto_d: "Saatin yanında simge olarak başlar; oyun süren hep kaydedilir.",
    s_auto_dev: "Yalnızca .exe sürümünde çalışır.", s_lang: "Dil", s_data: "Veri klasörü", s_open: "Aç", s_events: "Son olaylar",
    s_saved: "Ayarlar kaydedildi", remove: "Kaldır", error: "Bir hata oldu",
    hours: "sa", minutes: "dk",
  },
  en: {
    home: "Home", optimize: "Optimize", games: "Games", performance: "Performance", live: "Live",
    network: "Network", startup: "Startup", overclock: "Overclock", profiles: "Profiles", bios: "BIOS", settings: "Settings",
    loading: "Scanning your PC…", score: "System Score", score_hint: "How many tunable settings are at their best",
    apply_all: "Enable All", apply_selected: "Apply Selected", revert_all: "Undo All", rescan: "Rescan",
    improvable: n => n ? `${n} settings can be improved. Everything is backed up and can be undone.` : "All recommended settings are applied.",
    today: "Today", week: "Last 7 days", streak: "Streak", days: "days",
    last_session: "Last session", no_sessions: "No games recorded yet. Launch a game and TurboTune records time and FPS by itself.",
    drift: names => `Windows reverted some settings: ${names}.`, reapply: "Apply Again",
    confirm_apply: "These settings will change", confirm_note: "Everything is backed up; 'Undo All' restores it.",
    irreversible: "Cannot be undone", cancel: "Cancel", apply: "Apply", ok: "OK", nothing: "Nothing selected.",
    applied: "Applied", reverted: "Restored",
    restart: "Takes effect after restart", logoff: "Takes effect after sign-out",
    playtime_by_game: "Time per game", daily: "Daily play time", library_hint: "Found in your Steam, Epic and Riot libraries",
    sessions: "Sessions", before_after: "Before / After", before: "Before tuning", after: "After tuning",
    ba_hint: "Average FPS in your games before and after applying the settings. Needs at least one session on each side.",
    ba_empty: "Comparison needs sessions with measured FPS. If your settings are already applied: Optimize → Undo All, play a match, then Enable All and play another.",
    game: "Game", date: "Date", duration: "Duration", avg_fps: "Avg FPS", low1: "1% low", gpu_max: "GPU max", tuned: "Tuned",
    gpu_temp: "GPU temperature", gpu_usage: "GPU usage", cpu: "CPU", ram: "RAM", vram: "VRAM",
    in_game: g => `Playing ${g}`, idle: "No game running", fps_now: "Current FPS",
    ping_title: "Server latency", ping_run: "Measure", ping_hint: "TCP connect time; very close to in-game ping.",
    unreachable: "unreachable", dns: "DNS",
    startup_hint: "Programs that start with Windows. Turning them off speeds up boot; it does not uninstall them.",
    important: "Important", important_warn: name => `${name} is important (anti-cheat, security or driver). Turning it off may cause problems. Turn it off anyway?`,
    oc_unsupported: "Overclocking isn't supported for this graphics card yet (AMD Radeon only for now). Windows settings still work.",
    oc_warning: "Overclocking runs the graphics card beyond factory settings. AMD's own automatic tuning is used and stays within safe limits; if a game freezes, press Reset to Factory.",
    oc_accept: "I understand, unlock overclocking", oc_factory: "Reset to Factory",
    oc_now_factory: "Currently at factory settings", oc_now_tuned: "Currently tuned", oc_active: "Active ✓", oc_now: "Now on:",
    oc_cool: "Cool", oc_cool_d: "Automatic undervolt. Less heat and noise, often steadier high clocks. Best first try.",
    oc_fast: "Fast", oc_fast_d: "Automatic GPU overclock. Raises the core clock.",
    oc_memory: "Memory", oc_memory_d: "Automatic VRAM overclock. Speeds up video memory.",
    unsupported: "Not supported", run: "Apply",
    profile_hint: "Save your AMD Software graphics, display and color settings to a file. Restore it if something breaks, or share it with a friend.",
    profile_save: "Save My Settings", profile_load: "Load Profile", saved: p => `Saved: ${p}`,
    loaded: "Profile applied.", no_amd: "This feature needs an AMD Radeon graphics card.",
    bios_hint: "BIOS settings can't be changed from Windows. The button below restarts straight into the BIOS; then follow the steps.",
    bios_reboot: "Restart into BIOS", bios_confirm: "The PC will restart into the BIOS in 5 seconds. Did you save your work?",
    xmp: "RAM speed (XMP / EXPO)", sam: "Smart Access Memory / Re-Size BAR", restart_now: "Restart",
    s_gamemode: "Automatic Game Mode", s_gamemode_d: "When a game starts, raises the power plan and closes the programs below. The power plan returns when the game ends.",
    s_close: "Programs to close when a game starts", s_add: "Add", s_pick: "Pick from running programs",
    s_temp: "Temperature alert (°C)", s_temp_d: "You get a notification if the GPU passes this during a game.",
    s_notify: "Summary notification after each game", s_auto: "Start with Windows", s_auto_d: "Starts as a tray icon so play time is always recorded.",
    s_auto_dev: "Only works in the .exe build.", s_lang: "Language", s_data: "Data folder", s_open: "Open", s_events: "Recent events",
    s_saved: "Settings saved", remove: "Remove", error: "Something went wrong",
    hours: "h", minutes: "m",
  },
};
let lang = "tr";
const t = (k, ...a) => { const v = (T[lang] || T.tr)[k]; return typeof v === "function" ? v(...a) : (v ?? k); };

/* ================= yardımcılar ================= */
const $ = sel => document.querySelector(sel);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtDur = sec => {
  sec = Math.round(sec || 0);
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60);
  return h ? `${h} ${t("hours")} ${m} ${t("minutes")}` : `${m} ${t("minutes")}`;
};
const fmtDate = ts => ts ? new Date(ts * 1000).toLocaleString(lang === "tr" ? "tr-TR" : "en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "—";
const n0 = v => (v === null || v === undefined) ? "—" : Math.round(v);

async function api(name, ...args) {
  try {
    const res = await window.pywebview.api[name](...args);
    if (res && typeof res === "object" && !Array.isArray(res) && res.error) {
      toast(`${t("error")}: ${res.error}`);
      return null;
    }
    return res;
  } catch (e) {
    toast(`${t("error")}: ${e}`);
    return null;
  }
}

let toastTimer;
function toast(text) {
  const el = $("#toast");
  el.textContent = text;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 4500);
}

function modal(title, bodyHtml, actions) {
  return new Promise(resolve => {
    $("#modal-title").textContent = title;
    $("#modal-body").innerHTML = bodyHtml;
    const box = $("#modal-actions");
    box.innerHTML = "";
    actions.forEach(([label, value, cls]) => {
      const b = document.createElement("button");
      b.className = `btn ${cls || ""}`;
      b.textContent = label;
      b.onclick = () => { $("#modal").hidden = true; resolve(value); };
      box.appendChild(b);
    });
    $("#modal").hidden = false;
    box.lastChild?.focus();
  });
}
const confirmBox = (title, html) => modal(title, html, [[t("cancel"), false], [t("ok"), true, "primary"]]);

function busy(btn, on) {
  if (!btn) return;
  if (on) { btn.dataset.label = btn.innerHTML; btn.innerHTML = `<span class="spinner"></span>`; btn.disabled = true; }
  else { btn.innerHTML = btn.dataset.label || btn.innerHTML; btn.disabled = false; }
}

/* ================= simgeler ================= */
const ICONS = {
  home: '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/>',
  optimize: '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
  games: '<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 11v3M5.5 12.5h3"/><circle cx="16" cy="11.5" r="1"/><circle cx="18" cy="13.5" r="1"/>',
  performance: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  live: '<path d="M2 12h4l3-7 4 14 3-7h6"/>',
  network: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
  startup: '<path d="M12 3v9"/><path d="M6.5 7a8 8 0 1 0 11 0"/>',
  overclock: '<path d="M4 18a8 8 0 1 1 16 0"/><path d="m12 18 4-6"/>',
  profiles: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
  bios: '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
};
const NAV = ["home", "optimize", "games", "performance", "live", "|", "network", "startup", "overclock", "profiles", "bios", "|", "settings"];

/* ================= grafikler (SVG) ================= */
function gaugeSvg(score) {
  // 240° devir saati; 0 = sol alt, 100 = sağ alt
  const cx = 160, cy = 170, r = 132, start = 150, sweep = 240;
  const pt = (deg, rad) => [cx + rad * Math.cos(deg * Math.PI / 180), cy + rad * Math.sin(deg * Math.PI / 180)];
  let ticks = "";
  for (let i = 0; i <= 50; i++) {
    const a = start + sweep * i / 50, major = i % 5 === 0;
    const [x1, y1] = pt(a, r - (major ? 18 : 9)), [x2, y2] = pt(a, r);
    ticks += `<line class="tick${major ? " major" : ""}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>`;
    if (major && i % 10 === 0) { const [tx, ty] = pt(a, r - 34); ticks += `<text x="${tx}" y="${ty + 4}" text-anchor="middle">${i * 2}</text>`; }
  }
  const arc = (a0, a1, rad) => { const [x0, y0] = pt(a0, rad), [x1, y1] = pt(a1, rad); return `M${x0} ${y0} A${rad} ${rad} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`; };
  const color = score >= 85 ? "var(--good)" : score >= 60 ? "var(--amber)" : "var(--warn)";
  return `<svg class="gauge chart" viewBox="0 0 320 250" role="img" aria-label="${t("score")}: ${score}">
    <path d="${arc(start, start + sweep, r + 8)}" stroke="var(--panel-2)" stroke-width="10" fill="none" stroke-linecap="round"/>
    <path d="${arc(start, start + sweep * Math.max(score, 1) / 100, r + 8)}" stroke="${color}" stroke-width="10" fill="none" stroke-linecap="round"/>
    <path d="${arc(start + sweep * 0.85, start + sweep, r - 2)}" stroke="rgba(70,209,140,.35)" stroke-width="4" fill="none"/>
    ${ticks}
    <g class="needle" style="transform: rotate(${-120}deg)" data-target="${-120 + sweep * score / 100}">
      <line x1="${cx}" y1="${cy}" x2="${cx}" y2="${cy - r + 22}" stroke="var(--amber)" stroke-width="4" stroke-linecap="round"/>
    </g>
    <circle cx="${cx}" cy="${cy}" r="11" fill="var(--panel-2)" stroke="var(--amber)" stroke-width="3"/>
  </svg>`;
}

function barChart(days) {
  const W = 640, H = 190, pad = 28, max = Math.max(3600, ...days.map(d => d.seconds));
  const bw = (W - pad * 2) / days.length;
  const todayIso = days[days.length - 1]?.date;
  let bars = "";
  days.forEach((d, i) => {
    const h = (H - 50) * d.seconds / max, x = pad + i * bw + bw * 0.2, y = H - 28 - h;
    const label = new Date(d.date + "T12:00").toLocaleDateString(lang === "tr" ? "tr-TR" : "en-GB", { weekday: "short" });
    bars += `<rect class="bar${d.date === todayIso ? " today" : ""}" x="${x}" y="${y}" width="${bw * 0.6}" height="${Math.max(h, 2)}" rx="4"><title>${esc(label)}: ${fmtDur(d.seconds)}</title></rect>`;
    bars += `<text x="${x + bw * 0.3}" y="${H - 8}" text-anchor="middle">${esc(label)}</text>`;
    if (d.seconds) bars += `<text x="${x + bw * 0.3}" y="${y - 6}" text-anchor="middle">${(d.seconds / 3600).toFixed(1)}</text>`;
  });
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${t("daily")}"><line class="axis" x1="${pad}" y1="${H - 28}" x2="${W - pad}" y2="${H - 28}"/>${bars}</svg>`;
}

function lineChart(series, height = 200) {
  const W = 700, H = height, pad = 30;
  let out = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img">`;
  [0, 50, 100].forEach(v => { const y = H - pad - (H - pad * 1.6) * v / 100; out += `<line class="axis" x1="${pad}" x2="${W - 6}" y1="${y}" y2="${y}" stroke-dasharray="3 5"/><text x="4" y="${y + 4}">${v}</text>`; });
  series.forEach(s => {
    const pts = s.values.map((v, i) => [pad + (W - pad - 6) * i / 59, H - pad - (H - pad * 1.6) * Math.min(Math.max(v ?? 0, 0), 100) / 100]);
    if (pts.length > 1) out += `<polyline class="spark" stroke="${s.color}" points="${pts.map(p => p.join(",")).join(" ")}"/>`;
  });
  return out + "</svg>";
}

/* ================= sayfalar ================= */
const PAGES = {};
let current = "home";
let liveTimer = null;
let liveHistory = [];

PAGES.home = async el => {
  const o = await api("overview");
  if (!o) return;
  const stats = await api("stats");
  el.innerHTML = `
    <div class="page-head"><div class="grow"><h1>${esc(t("home"))}</h1>
      <p>${esc(o.hardware.cpu)} · ${esc(o.hardware.gpus.join(", "))} · ${o.hardware.ram_gb} GB${o.hardware.refresh ? " · " + o.hardware.refresh + " Hz" : ""}</p></div></div>
    ${o.drift.length ? `<div class="notice warn row" style="margin-bottom:16px"><span class="grow">${esc(t("drift", o.drift.join(", ")))}</span><button class="btn" id="reapply">${t("reapply")}</button></div>` : ""}
    <section class="hero">
      <div class="panel gauge-wrap">
        ${gaugeSvg(o.score)}
        <div class="gauge-label"><div class="num">${o.score}</div><div class="muted small">${t("score")}</div></div>
        <p class="muted small" style="text-align:center;margin:14px auto 6px">${t("score_hint")}</p>
      </div>
      <div class="stack">
        <div class="panel stack">
          <p>${esc(t("improvable", o.improvable))}</p>
          <div class="row">
            <button class="btn primary big" id="apply-all" ${o.improvable ? "" : "disabled"}>${t("apply_all")}</button>
            ${o.has_backup ? `<button class="btn" id="revert-all">${t("revert_all")}</button>` : ""}
          </div>
        </div>
        <div class="facts">
          <div class="fact"><span class="muted small">${t("today")}</span><span class="num">${fmtDur(o.today_sec)}</span></div>
          <div class="fact"><span class="muted small">${t("week")}</span><span class="num">${fmtDur(o.week_sec)}</span></div>
          <div class="fact"><span class="muted small">${t("streak")}</span><span class="num">${o.streak} ${t("days")}</span></div>
        </div>
        <div class="panel">
          <h3>${t("last_session")}</h3>
          ${o.last_session ? `<p style="margin-top:6px"><b>${esc(o.last_session.name)}</b> <span class="muted">${fmtDate(o.last_session.start)}, ${fmtDur(o.last_session.end - o.last_session.start)}</span></p>
            <p class="muted">${o.last_session.avg_fps ? `${n0(o.last_session.avg_fps)} FPS, ${t("low1")} ${n0(o.last_session.low1_fps)}` : ""}${o.last_session.gpu_temp_max ? ` · GPU ${n0(o.last_session.gpu_temp_max)}°C` : ""}</p>`
            : `<p class="muted" style="margin-top:6px">${t("no_sessions")}</p>`}
        </div>
      </div>
    </section>
    <section class="panel" style="margin-top:20px"><h2>${t("daily")}</h2>${stats ? barChart(stats.daily) : ""}</section>`;
  requestAnimationFrame(() => setTimeout(() => {
    const n = el.querySelector(".needle");
    if (n) n.style.transform = `rotate(${n.dataset.target}deg)`;
  }, 60));
  el.querySelector("#apply-all")?.addEventListener("click", e => applyFlow(null, e.target));
  el.querySelector("#revert-all")?.addEventListener("click", e => revertFlow(e.target));
  el.querySelector("#reapply")?.addEventListener("click", async e => { busy(e.target, true); const r = await api("reapply_drift"); busy(e.target, false); if (r) { showMessages(r.messages); render(); } });
};

let lastChecks = [];
async function applyFlow(ids, btn) {
  const checks = lastChecks.length ? lastChecks : (await api("scan")) || [];
  const chosen = ids ? checks.filter(c => ids.includes(c.id)) : checks.filter(c => c.auto && c.can_apply && c.reversible && c.status === "improve");
  if (!chosen.length) { toast(t("nothing")); return; }
  const rev = chosen.filter(c => c.reversible), irr = chosen.filter(c => !c.reversible);
  const html = `<ul>${rev.map(c => `<li>${esc(c.title)}</li>`).join("")}</ul>
    ${irr.length ? `<p class="notice warn" style="margin-top:10px">${t("irreversible")}: ${irr.map(c => esc(c.title)).join(", ")}</p>` : ""}
    <p class="muted small" style="margin-top:10px">${t("confirm_note")}</p>`;
  if (!await confirmBox(t("confirm_apply"), html)) return;
  busy(btn, true);
  const res = await api("apply", chosen.map(c => c.id));
  busy(btn, false);
  if (res) { lastChecks = res.checks; showMessages(res.messages); render(); }
}

async function revertFlow(btn) {
  busy(btn, true);
  const res = await api("revert_all");
  busy(btn, false);
  if (res) { lastChecks = res.checks; showMessages(res.messages); render(); }
}

function showMessages(messages) {
  if (!messages?.length) return;
  modal(t("applied"), `<ul>${messages.map(m => `<li><b>${esc(m.title)}</b>: ${esc(m.text)}</li>`).join("")}</ul>`, [[t("ok"), true, "primary"]]);
}

PAGES.optimize = async el => {
  el.innerHTML = `<div class="page-head"><h1 class="grow">${t("optimize")}</h1>
    <button class="btn" id="rescan">${t("rescan")}</button>
    <button class="btn" id="revert">${t("revert_all")}</button>
    <button class="btn" id="apply-sel">${t("apply_selected")}</button>
    <button class="btn primary" id="apply-all">${t("apply_all")}</button></div><div id="list"><div class="empty"><span class="spinner"></span></div></div>`;
  const draw = checks => {
    lastChecks = checks;
    const cats = {};
    checks.forEach(c => (cats[c.category] = cats[c.category] || []).push(c));
    const mark = { good: "✓", improve: "!", info: "i", error: "×" };
    el.querySelector("#list").innerHTML = Object.entries(cats).map(([cat, list]) => `
      <h2 class="cat-title">${esc(cat)}</h2>
      ${list.map(c => {
        const selectable = c.can_apply && (c.status === "improve" || c.status === "info");
        const pre = c.status === "improve" && c.auto && c.reversible;
        const notes = c.status === "good" ? [] : [c.needs_restart ? t("restart") : "", c.needs_logoff ? t("logoff") : "", !c.reversible ? t("irreversible") : ""].filter(Boolean);
        return `<div class="check">
          <span class="dot ${c.status}" aria-label="${c.status}">${mark[c.status]}</span>
          <div><h3>${esc(c.title)}</h3><p>${esc(c.detail)}</p>${notes.length ? `<p class="small">${notes.map(esc).join(" · ")}</p>` : ""}</div>
          ${selectable ? `<input type="checkbox" class="toggle" data-id="${esc(c.id)}" ${pre ? "checked" : ""} aria-label="${esc(c.title)}">` : "<span></span>"}
        </div>`;
      }).join("")}`).join("");
  };
  const checks = await api("scan");
  if (checks) draw(checks);
  el.querySelector("#rescan").onclick = async e => { busy(e.target, true); const c = await api("scan", true); busy(e.target, false); if (c) draw(c); };
  el.querySelector("#revert").onclick = e => revertFlow(e.target);
  el.querySelector("#apply-all").onclick = e => applyFlow(null, e.target);
  el.querySelector("#apply-sel").onclick = e => applyFlow([...el.querySelectorAll(".toggle:checked")].map(x => x.dataset.id), e.target);
};

PAGES.games = async el => {
  const [games, stats] = await Promise.all([api("games"), api("stats")]);
  if (!games || !stats) return;
  const max = Math.max(1, ...games.map(g => g.seconds));
  el.innerHTML = `<div class="page-head"><div class="grow"><h1>${t("games")}</h1><p>${t("library_hint")}</p></div></div>
    <div class="facts" style="margin-bottom:18px">
      <div class="fact"><span class="muted small">${t("today")}</span><span class="num">${fmtDur(stats.today_sec)}</span></div>
      <div class="fact"><span class="muted small">${t("week")}</span><span class="num">${fmtDur(stats.week_sec)}</span></div>
      <div class="fact"><span class="muted small">${t("streak")}</span><span class="num">${stats.streak_days} ${t("days")}</span></div>
    </div>
    <div class="grid-2">
      <section class="panel"><h2>${t("playtime_by_game")}</h2>
        ${games.length ? games.map(g => `<div class="hbar"><div><b>${esc(g.name)}</b><div class="muted small">${esc(g.source || "")}${g.last ? " · " + fmtDate(g.last) : ""}</div></div>
          <div class="track"><div class="fill" style="width:${g.seconds ? Math.max(2, 100 * g.seconds / max) : 0}%"></div></div>
          <div class="num" style="text-align:right">${g.seconds ? fmtDur(g.seconds) : "—"}</div></div>`).join("") : `<div class="empty">${t("no_sessions")}</div>`}
      </section>
      <section class="panel"><h2>${t("daily")}</h2>${barChart(stats.daily)}</section>
    </div>`;
};

PAGES.performance = async el => {
  const [ba, sessions] = await Promise.all([api("before_after"), api("sessions", 100)]);
  if (!ba || !sessions) return;
  const side = (label, g) => `<div class="side"><div class="muted small">${label}</div>${g ? `<div class="meter-big num">${n0(g.avg)}</div><div class="muted small">FPS · ${t("low1")} ${n0(g.low1)} · ${g.n}×</div>` : `<div class="meter-big num">—</div>`}</div>`;
  el.innerHTML = `<div class="page-head"><h1 class="grow">${t("performance")}</h1></div>
    <section class="panel" style="margin-bottom:18px"><h2>${t("before_after")}</h2><p class="muted" style="margin-bottom:14px">${t("ba_hint")}</p>
      ${ba.length ? `<div class="stack">${ba.map(r => `<div><h3 style="margin-bottom:8px">${esc(r.name)}</h3><div class="compare">
        ${side(t("before"), r.before)}
        <div class="num ${r.gain_pct > 0 ? "delta up" : r.gain_pct < 0 ? "delta down" : "muted"}" style="font-size:22px">${r.gain_pct === null ? "→" : (r.gain_pct > 0 ? "+" : "") + r.gain_pct + "%"}</div>
        ${side(t("after"), r.after)}</div></div>`).join("")}</div>` : `<div class="empty">${t("ba_empty")}</div>`}
    </section>
    <section class="panel"><h2>${t("sessions")}</h2>
      ${sessions.length ? `<table><thead><tr><th>${t("date")}</th><th>${t("game")}</th><th class="num">${t("duration")}</th><th class="num">${t("avg_fps")}</th><th class="num">${t("low1")}</th><th class="num">${t("gpu_max")}</th><th>${t("tuned")}</th></tr></thead><tbody>
        ${sessions.map(s => `<tr><td>${fmtDate(s.start)}</td><td>${esc(s.name)}</td><td class="num">${fmtDur(s.end - s.start)}</td><td class="num">${n0(s.avg_fps)}</td><td class="num">${n0(s.low1_fps)}</td><td class="num">${s.gpu_temp_max ? n0(s.gpu_temp_max) + "°C" : "—"}</td><td>${s.tuned ? "✓" : ""}</td></tr>`).join("")}
      </tbody></table>` : `<div class="empty">${t("no_sessions")}</div>`}
    </section>`;
};

PAGES.live = async el => {
  el.innerHTML = `<div class="page-head"><h1 class="grow">${t("live")}</h1><span id="live-game" class="muted"></span></div>
    <div class="grid-3" id="meters"></div>
    <section class="panel" style="margin-top:18px"><div id="live-chart"></div>
      <div class="row small" style="margin-top:8px"><span style="color:var(--amber)">● ${t("gpu_temp")}</span><span style="color:var(--data)">● ${t("gpu_usage")}</span><span style="color:var(--good)">● ${t("cpu")}</span><span style="color:var(--muted)">● ${t("ram")}</span></div>
    </section>`;
  const tick = async () => {
    if (current !== "live") return;
    const d = await api("live");
    if (!d) return;
    liveHistory.push(d);
    liveHistory = liveHistory.slice(-60);
    const meter = (label, v, unit, warn) => `<div class="panel"><div class="muted small">${label}</div><div class="meter-big num" style="${warn ? "color:var(--warn)" : ""}">${v === null || v === undefined ? "—" : Math.round(v)}<span class="small muted"> ${unit}</span></div></div>`;
    el.querySelector("#meters").innerHTML =
      (d.game ? meter(t("fps_now"), d.game.fps, "FPS") : "") +
      meter(t("gpu_temp"), d.gpu_temp, "°C", d.gpu_temp >= 85) + meter(t("gpu_usage"), d.gpu_usage, "%") +
      meter(t("cpu"), d.cpu_usage, "%") + meter(t("ram"), d.ram_usage, "%") + meter(t("vram"), d.vram_mb, "MB");
    el.querySelector("#live-game").textContent = d.game ? `${t("in_game", d.game.game)} · ${fmtDur(d.game.seconds)}` : t("idle");
    el.querySelector("#live-chart").innerHTML = lineChart([
      { color: "var(--muted)", values: liveHistory.map(x => x.ram_usage) },
      { color: "var(--good)", values: liveHistory.map(x => x.cpu_usage) },
      { color: "var(--data)", values: liveHistory.map(x => x.gpu_usage) },
      { color: "var(--amber)", values: liveHistory.map(x => x.gpu_temp) },
    ], 230);
  };
  await tick();
  liveTimer = setInterval(tick, 1000);
};

PAGES.network = async el => {
  const checks = (await api("scan")) || [];
  const dns = checks.find(c => c.id === "dns");
  el.innerHTML = `<div class="page-head"><h1 class="grow">${t("network")}</h1></div>
    <section class="panel"><div class="row"><h2 class="grow" style="margin:0">${t("ping_title")}</h2><button class="btn primary" id="ping">${t("ping_run")}</button></div>
      <p class="muted small" style="margin:6px 0 12px">${t("ping_hint")}</p><div id="ping-out"></div></section>
    ${dns ? `<section class="panel" style="margin-top:18px"><h2>${t("dns")}</h2><p class="muted">${esc(dns.detail)}</p>
      <div class="row" style="margin-top:12px">${dns.status !== "good" ? `<button class="btn primary" id="dns-apply">Cloudflare 1.1.1.1</button>` : ""}</div></section>` : ""}`;
  const run = async btn => {
    busy(btn, true);
    const res = await api("ping");
    busy(btn, false);
    if (!res) return;
    const max = Math.max(100, ...res.map(r => r.ms || 0));
    el.querySelector("#ping-out").innerHTML = res.map(r => `<div class="hbar"><b>${esc(r.name)}</b>
      <div class="track"><div class="fill" style="width:${r.ms ? 100 * r.ms / max : 0}%;background:${r.ms === null ? "var(--line)" : r.ms < 40 ? "var(--good)" : r.ms < 80 ? "var(--amber)" : "var(--warn)"}"></div></div>
      <div class="num" style="text-align:right">${r.ms === null ? t("unreachable") : Math.round(r.ms) + " ms"}</div></div>`).join("");
  };
  el.querySelector("#ping").onclick = e => run(e.target);
  el.querySelector("#dns-apply")?.addEventListener("click", e => applyFlow(["dns"], e.target));
  run(el.querySelector("#ping"));
};

PAGES.startup = async el => {
  const items = await api("startup_items");
  if (!items) return;
  el.innerHTML = `<div class="page-head"><div class="grow"><h1>${t("startup")}</h1><p>${t("startup_hint")}</p></div></div>
    <div>${items.map((it, i) => `<div class="check"><span class="dot ${it.enabled ? "good" : "error"}">${it.enabled ? "✓" : "–"}</span>
      <div><h3>${esc(it.name)} ${it.important ? `<span class="tag lock">${t("important")}</span>` : ""}</h3><p class="small">${esc(it.command)}</p></div>
      <input type="checkbox" class="toggle" data-i="${i}" ${it.enabled ? "checked" : ""} aria-label="${esc(it.name)}"></div>`).join("")}</div>`;
  el.querySelectorAll(".toggle").forEach(box => box.addEventListener("change", async () => {
    const it = items[+box.dataset.i];
    if (!box.checked && it.important && !await confirmBox(it.name, `<p>${esc(t("important_warn", it.name))}</p>`)) { box.checked = true; return; }
    const res = await api("toggle_startup", it.name, it.scope, box.checked);
    if (res) { toast(`${it.name}: ${box.checked ? "✓" : "–"}`); render(); }
  }));
};

let ocUnlocked = false;
PAGES.overclock = async el => {
  const s = await api("oc_state");
  if (!s) return;
  if (!s.supported) { el.innerHTML = `<div class="page-head"><h1>${t("overclock")}</h1></div><div class="empty">${t("oc_unsupported")}</div>`; return; }
  if (s.active) ocUnlocked = true;
  const kinds = { cool: "undervolt", fast: "oc_gpu", memory: "oc_vram" };
  el.innerHTML = `<div class="page-head"><h1 class="grow">${t("overclock")}</h1><span class="tag ${s.active ? "good" : s.at_factory ? "" : "lock"}">${s.active ? t("oc_now") + " " + t("oc_" + s.active) : s.at_factory ? t("oc_now_factory") : t("oc_now_tuned")}</span></div>
    <p class="notice" style="margin-bottom:18px">${t("oc_warning")}</p>
    ${!ocUnlocked ? `<button class="btn primary" id="unlock">${t("oc_accept")}</button>` : `
      ${Object.entries(kinds).map(([p, k]) => `<div class="choice ${s.active === p ? "active" : ""}"><div class="grow"><h3>${t("oc_" + p)}</h3><p class="muted small">${t("oc_" + p + "_d")}</p></div>
        ${s.active === p ? `<span class="tag good">${t("oc_active")}</span>` : s.support[k] ? `<button class="btn primary" data-p="${p}">${t("run")}</button>` : `<span class="tag">${t("unsupported")}</span>`}</div>`).join("")}
      <div class="row" style="margin-top:16px"><button class="btn danger" id="factory">${t("oc_factory")}</button></div>`}`;
  el.querySelector("#unlock")?.addEventListener("click", () => { ocUnlocked = true; render(); });
  el.querySelectorAll("[data-p]").forEach(b => b.addEventListener("click", async () => {
    if (!await confirmBox(t("oc_" + b.dataset.p), `<p>${t("oc_warning")}</p>`)) return;
    busy(b, true); const r = await api("oc_apply", b.dataset.p); busy(b, false);
    if (r) { toast(t("applied")); render(); }
  }));
  el.querySelector("#factory")?.addEventListener("click", async e => { busy(e.target, true); const r = await api("oc_reset"); busy(e.target, false); if (r) { toast(t("reverted")); render(); } });
};

PAGES.profiles = async el => {
  const o = await api("overview");
  el.innerHTML = `<div class="page-head"><h1>${t("profiles")}</h1></div>
    ${o && o.amd ? `<section class="panel"><p class="muted">${t("profile_hint")}</p>
      <div class="row" style="margin-top:16px"><button class="btn primary" id="save">${t("profile_save")}</button><button class="btn" id="load">${t("profile_load")}</button></div></section>`
      : `<div class="empty">${t("no_amd")}</div>`}`;
  el.querySelector("#save")?.addEventListener("click", async () => { const r = await api("profile_save"); if (r?.path) toast(t("saved", r.path)); });
  el.querySelector("#load")?.addEventListener("click", async () => {
    const r = await api("profile_load");
    if (r?.path) modal(t("loaded"), `<p class="muted small">${esc(r.backup)}</p>${r.warnings.length ? `<ul>${r.warnings.map(w => `<li>${esc(w)}</li>`).join("")}</ul>` : ""}`, [[t("ok"), true, "primary"]]);
  });
};

PAGES.bios = async el => {
  const b = await api("bios_info");
  if (!b) return;
  const mark = { good: "✓", improve: "!", info: "i", error: "×" };
  el.innerHTML = `<div class="page-head"><div class="grow"><h1>${t("bios")}</h1><p>${esc(b.board)}</p></div></div>
    <p class="muted" style="margin-bottom:16px">${t("bios_hint")}</p>
    ${b.items.map(i => `<div class="check"><span class="dot ${i.status}">${mark[i.status]}</span><div><h3>${t(i.key)}</h3>
      <p>${esc(i.detail)}</p><p class="small" style="color:var(--text);margin-top:6px">${esc(i.steps)}</p></div><span></span></div>`).join("")}
    <button class="btn primary" id="reboot" style="margin-top:14px">${t("bios_reboot")}</button>`;
  el.querySelector("#reboot").onclick = async () => {
    if (await modal(t("bios_reboot"), `<p>${t("bios_confirm")}</p>`, [[t("cancel"), false], [t("restart_now"), true, "danger"]])) api("bios_reboot");
  };
};

PAGES.settings = async el => {
  const s = await api("settings");
  if (!s) return;
  let closeList = [...s.close_list];
  const draw = () => {
    el.innerHTML = `<div class="page-head"><h1>${t("settings")}</h1></div><div class="stack">
      <section class="panel"><div class="row"><div class="grow"><h3>${t("s_gamemode")}</h3><p class="muted small">${t("s_gamemode_d")}</p></div>
        <input type="checkbox" class="toggle" id="gm" ${s.game_mode ? "checked" : ""} aria-label="${t("s_gamemode")}"></div>
        <h3 style="margin-top:16px">${t("s_close")}</h3>
        <div class="row" style="margin-top:8px">${closeList.map((n, i) => `<span class="tag">${esc(n)} <button class="chip" data-rm="${i}" aria-label="${t("remove")}">×</button></span>`).join("") || `<span class="muted small">—</span>`}</div>
        <div class="row" style="margin-top:10px"><button class="btn" id="pick">${t("s_pick")}</button></div>
      </section>
      <section class="panel"><div class="row"><div class="grow"><h3>${t("s_temp")}</h3><p class="muted small">${t("s_temp_d")}</p></div>
        <input type="number" id="temp" min="60" max="105" value="${s.temp_alert}"></div></section>
      <section class="panel"><div class="row"><h3 class="grow">${t("s_notify")}</h3><input type="checkbox" class="toggle" id="notify" ${s.notify_session ? "checked" : ""}></div></section>
      <section class="panel"><div class="row"><div class="grow"><h3>${t("s_auto")}</h3><p class="muted small">${s.frozen ? t("s_auto_d") : t("s_auto_dev")}</p></div>
        <input type="checkbox" class="toggle" id="auto" ${s.autostart ? "checked" : ""} ${s.frozen ? "" : "disabled"}></div></section>
      <section class="panel"><div class="row"><h3 class="grow">${t("s_data")}</h3><span class="muted small">${esc(s.data_dir)}</span><button class="btn" id="open">${t("s_open")}</button></div></section>
      <section class="panel"><h3>${t("s_events")}</h3>${s.events.length ? `<table><tbody>${s.events.map(e => `<tr><td class="muted">${fmtDate(e.ts)}</td><td>${esc(e.text)}</td></tr>`).join("")}</tbody></table>` : `<p class="muted">—</p>`}</section>
    </div>`;
    const save = async extra => { const r = await api("save_settings", Object.assign({ game_mode: el.querySelector("#gm").checked, close_list: closeList, temp_alert: +el.querySelector("#temp").value, notify_session: el.querySelector("#notify").checked }, extra || {})); if (r) { Object.assign(s, r); toast(t("s_saved")); } };
    el.querySelectorAll("#gm, #temp, #notify").forEach(x => x.addEventListener("change", () => save()));
    el.querySelector("#auto").addEventListener("change", e => save({ autostart: e.target.checked }));
    el.querySelectorAll("[data-rm]").forEach(b => b.addEventListener("click", () => { closeList.splice(+b.dataset.rm, 1); save().then(draw); }));
    el.querySelector("#open").onclick = () => api("open_data_dir");
    el.querySelector("#pick").onclick = async () => {
      const procs = (await api("processes")) || [];
      const html = `<div class="stack" style="max-height:50vh;overflow:auto">${procs.map((p, i) => `<label class="row"><input type="checkbox" data-pi="${i}" ${closeList.includes(p.name) ? "checked" : ""}> <span class="grow">${esc(p.name)}</span><span class="muted small">${p.mb} MB</span></label>`).join("")}</div>`;
      if (await modal(t("s_pick"), html, [[t("cancel"), false], [t("s_add"), true, "primary"]])) {
        const picked = [...document.querySelectorAll("[data-pi]:checked")].map(x => procs[+x.dataset.pi].name);
        closeList = [...new Set([...closeList.filter(n => !procs.some(p => p.name === n)), ...picked])];
        await save(); draw();
      }
    };
  };
  draw();
};

/* ================= iskelet ================= */
function drawNav() {
  $("#nav").innerHTML = NAV.map(k => k === "|" ? '<div class="nav-sep"></div>' :
    `<button class="nav-btn" data-page="${k}" ${k === current ? 'aria-current="page"' : ""}><svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[k]}</svg><span>${t(k)}</span></button>`).join("");
  document.querySelectorAll(".nav-btn").forEach(b => b.onclick = () => go(b.dataset.page));
  $("#lang-btn").textContent = lang === "tr" ? "EN" : "TR";
}

async function render() {
  clearInterval(liveTimer);
  drawNav();
  const el = $("#page");
  if (!el.innerHTML) el.innerHTML = `<div class="empty"><span class="spinner"></span> ${t("loading")}</div>`;
  try { await PAGES[current](el); } catch (e) { el.innerHTML = `<div class="empty">${t("error")}: ${esc(e)}</div>`; }
}

function go(page) {
  current = page;
  $("#page").innerHTML = "";
  $("#page").focus();
  render();
}

async function updateStrip() {
  const d = await window.pywebview.api.live().catch(() => null);
  if (!d || d.error) return;
  const parts = [];
  if (d.game) parts.push(`<span class="live-dot"></span><span><b>${esc(d.game.game)}</b> ${fmtDur(d.game.seconds)}${d.game.fps ? ` · <b>${d.game.fps}</b> FPS` : ""}</span>`);
  else parts.push(`<span>${t("idle")}</span>`);
  if (d.gpu_temp !== null) parts.push(`<span>GPU <b>${Math.round(d.gpu_temp)}°C</b> · ${Math.round(d.gpu_usage ?? 0)}%</span>`);
  parts.push(`<span>${t("cpu")} <b>${Math.round(d.cpu_usage)}%</b></span><span>${t("ram")} <b>${Math.round(d.ram_usage)}%</b></span>`);
  $("#strip").innerHTML = parts.join("");
}

$("#lang-btn").addEventListener("click", async () => {
  lang = lang === "tr" ? "en" : "tr";
  document.documentElement.lang = lang;
  await api("save_settings", { lang });
  render();
});

window.addEventListener("pywebviewready", async () => {
  $("#page").innerHTML = `<div class="empty"><span class="spinner"></span> ${t("loading")}</div>`;
  const s = await api("settings");
  if (s?.lang) { lang = s.lang; document.documentElement.lang = lang; }
  const o = await api("overview");
  if (o) $("#version").textContent = "v" + o.version;
  render();
  updateStrip();
  setInterval(updateStrip, 3000);
});
