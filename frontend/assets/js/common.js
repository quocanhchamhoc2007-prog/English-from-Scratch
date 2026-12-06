function escapeHtml(str) {
    if (str === null || str === undefined) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function showToast(message, type = "info") {
    let container = document.getElementById("toast-container");
    if (!container) {
        container = document.createElement("div");
        container.id = "toast-container";
        container.className = "toast-container";
        document.body.appendChild(container);
    }
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
        toast.remove();
    }, 3600);
}

function speakText(text, rate = 1.0) {
    if (!("speechSynthesis" in window)) {
        showToast("Trình duyệt chưa hỗ trợ Web Speech API.", "error");
        return false;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = "en-US";
    utter.rate = rate;
    window.speechSynthesis.speak(utter);
    return true;
}

function playAudioSource(audioUrl, rate = 1.0, fallbackText = null) {
    if (audioUrl) {
        const audio = new Audio(audioUrl);
        audio.playbackRate = rate;
        audio.play().catch(() => {
            if (fallbackText) speakText(fallbackText, rate);
        });
        return;
    }
    if (fallbackText) speakText(fallbackText, rate);
}

function setMascotReaction(state, message) {
    const corner = document.getElementById("mascot-corner");
    if (!corner) return;
    corner.className = `mascot-corner state-${state}`;
    const msgEl = document.getElementById("mascot-corner-msg");
    if (msgEl && message) {
        msgEl.textContent = message;
    }
}

async function logoutUser() {
    try {
        await API.post("/auth/logout", { refresh_token: API.getRefreshToken() });
    } catch {
        // Proceed with local cleanup even if token already expired
    }
    API.clearSession();
    window.location.href = "/login.html";
}

function buildNavItems(role) {
    const items = [
        { key: "dashboard", label: "Dashboard", href: "/pages/dashboard.html", icon: "🏠" },
        { key: "learning-path", label: "Lộ trình A1–B2", href: "/pages/learning-path.html", icon: "🗺️" },
        { key: "vocabulary", label: "Từ vựng & Nghe điền", href: "/pages/vocabulary.html", icon: "🔤" },
        { key: "listening", label: "Luyện Nghe", href: "/pages/listening.html", icon: "🎧" },
        { key: "speaking", label: "Luyện Nói AI", href: "/pages/speaking.html", icon: "🎙️" },
        { key: "writing", label: "Luyện Viết AI", href: "/pages/writing.html", icon: "✍️" },
        { key: "review", label: "Daily Review", href: "/pages/review.html", icon: "🔁" },
        { key: "flashcard", label: "Flashcard 3D", href: "/pages/flashcard.html", icon: "🃏" },
        { key: "speed-match", label: "Speed Match", href: "/pages/speed-match.html", icon: "⚡" },
        { key: "community", label: "Cộng đồng", href: "/pages/community.html", icon: "💬" },
        { key: "leaderboard", label: "Bảng xếp hạng", href: "/pages/leaderboard.html", icon: "🏆" },
        { key: "profile", label: "Hồ sơ & Cửa hàng", href: "/pages/profile.html", icon: "🦉" },
    ];
    if (role === "ADMIN") {
        items.push({ key: "admin", label: "Quản trị Admin", href: "/pages/admin.html", icon: "⚙️" });
    }
    return items;
}

function renderAIFloatingWidget() {
    if (document.getElementById("ai-widget-fab")) return;

    const fab = document.createElement("button");
    fab.id = "ai-widget-fab";
    fab.className = "ai-widget-fab";
    fab.type = "button";
    fab.textContent = "🤖 Từ điển AI";

    const panel = document.createElement("div");
    panel.id = "ai-widget-panel";
    panel.className = "ai-widget-panel hidden";
    panel.innerHTML = `
        <div class="ai-widget-header">
            <strong>🤖 Từ điển AI Gemini</strong>
            <button type="button" id="ai-widget-close" class="btn btn-sm btn-outline" style="min-height:30px;padding:2px 10px;">✕</button>
        </div>
        <div class="ai-widget-body">
            <form id="ai-dict-form">
                <div class="form-group" style="margin-bottom:10px;">
                    <input type="text" id="ai-dict-input" class="form-control" placeholder="Nhập từ/cụm từ Anh hoặc Việt..." required>
                </div>
                <div style="display:flex;gap:8px;margin-bottom:12px;">
                    <select id="ai-dict-dir" class="form-control" style="flex:1;">
                        <option value="auto">Tự động (Anh ↔ Việt)</option>
                        <option value="en_to_vi">Anh → Việt</option>
                        <option value="vi_to_en">Việt → Anh</option>
                    </select>
                    <button type="submit" id="ai-dict-btn" class="btn btn-primary btn-sm">Tra cứu</button>
                </div>
            </form>
            <div id="ai-dict-result"></div>
        </div>
    `;

    document.body.appendChild(fab);
    document.body.appendChild(panel);

    fab.addEventListener("click", () => {
        panel.classList.toggle("hidden");
        if (!panel.classList.contains("hidden")) {
            document.getElementById("ai-dict-input").focus();
        }
    });
    document.getElementById("ai-widget-close").addEventListener("click", () => {
        panel.classList.add("hidden");
    });

    document.getElementById("ai-dict-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const query = document.getElementById("ai-dict-input").value.trim();
        const direction = document.getElementById("ai-dict-dir").value;
        const resultBox = document.getElementById("ai-dict-result");
        const btn = document.getElementById("ai-dict-btn");
        if (!query) return;

        btn.disabled = true;
        resultBox.innerHTML = `<div class="loading-box" style="padding:18px;"><div class="spinner"></div>Đang hỏi Gemini AI...</div>`;

        try {
            const data = await API.post("/ai/dictionary", { query, direction });
            const syns = (data.synonyms || []).map((s) => `<span class="badge badge-blue">${escapeHtml(s)}</span>`).join(" ");
            const ants = (data.antonyms || []).map((a) => `<span class="badge badge-muted">${escapeHtml(a)}</span>`).join(" ");
            const exHtml = (data.examples || [])
                .map(
                    (ex) => `
                    <div style="padding:8px;background:var(--bg-card);border-radius:8px;margin-top:6px;">
                        <div><strong>${escapeHtml(ex.english)}</strong></div>
                        <div class="text-muted" style="font-size:0.86rem;">${escapeHtml(ex.vietnamese)}</div>
                    </div>`
                )
                .join("");

            resultBox.innerHTML = `
                <div class="card-white" style="padding:14px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                        <div>
                            <strong style="font-size:1.15rem;color:var(--primary-dark);">${escapeHtml(data.word)}</strong>
                            <span class="text-muted" style="margin-left:6px;">${escapeHtml(data.pronunciation)}</span>
                        </div>
                        <button type="button" class="btn btn-sm btn-outline" id="ai-dict-speak">🔊</button>
                    </div>
                    <div style="margin:6px 0;">
                        <span class="badge badge-reward">${escapeHtml(data.part_of_speech)}</span>
                        <span class="badge badge-success">${escapeHtml(data.tone)}</span>
                    </div>
                    <p style="font-weight:700;margin:6px 0;">Nghĩa: ${escapeHtml(data.translation)}</p>
                    <p class="text-muted" style="font-size:0.88rem;margin-bottom:8px;">Ngữ cảnh: ${escapeHtml(data.context)}</p>
                    ${syns ? `<div style="margin-bottom:6px;"><small>Đồng nghĩa:</small> ${syns}</div>` : ""}
                    ${ants ? `<div style="margin-bottom:6px;"><small>Trái nghĩa:</small> ${ants}</div>` : ""}
                    <div><small><strong>Ví dụ giao tiếp:</strong></small>${exHtml}</div>
                </div>
            `;
            const spBtn = document.getElementById("ai-dict-speak");
            if (spBtn) spBtn.addEventListener("click", () => speakText(data.word, 1.0));
        } catch (err) {
            resultBox.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        } finally {
            btn.disabled = false;
        }
    });
}

async function initAppShell(activeKey) {
    if (!API.getAccessToken()) {
        window.location.href = "/login.html";
        return null;
    }

    let user;
    try {
        user = await API.get("/auth/me");
        localStorage.setItem("ecp_user", JSON.stringify(user));
    } catch {
        API.clearSession();
        window.location.href = "/login.html";
        return null;
    }

    // Redirect new users without mascot to profile onboarding (except when already on profile)
    if (!user.onboarding_completed && activeKey !== "profile") {
        window.location.href = "/pages/profile.html?onboarding=1";
        return null;
    }

    const header = document.getElementById("app-header");
    if (header) {
        header.innerHTML = `
            <div class="header-left">
                <button type="button" class="menu-toggle-btn" id="menu-toggle-btn" aria-label="Mở menu">☰</button>
                <a href="/pages/dashboard.html" class="brand-logo">
                    <span class="brand-badge">EN</span>
                    <span class="brand-text">English AI Platform</span>
                </a>
            </div>
            <div class="header-stats">
                <span class="header-pill xp" title="Tổng XP">⭐ <span id="hdr-xp">${user.total_xp}</span> XP</span>
                <span class="header-pill streak" title="Chuỗi ngày học">🔥 <span id="hdr-streak">${user.current_streak}</span> ngày</span>
                <span class="header-pill hide-sm" title="Cấp độ hiện tại">🎯 ${escapeHtml(user.current_level)}</span>
                <a href="/pages/profile.html" class="header-pill hide-sm" style="text-decoration:none;">👤 ${escapeHtml(user.username)}</a>
                <button type="button" id="hdr-logout-btn" class="btn btn-sm btn-outline" style="min-height:36px;color:#fff;border-color:rgba(255,255,255,0.3);background:transparent;">Thoát</button>
            </div>
        `;
    }

    const sidebar = document.getElementById("app-sidebar");
    if (sidebar) {
        const navItems = buildNavItems(user.role);
        sidebar.innerHTML = `
            <div class="sidebar-section-title">Học tập & Rèn luyện</div>
            <ul class="nav-list">
                ${navItems
                    .map(
                        (item) => `
                    <li>
                        <a href="${item.href}" class="nav-link ${item.key === activeKey ? "active" : ""}">
                            <span>${item.icon}</span>
                            <span>${escapeHtml(item.label)}</span>
                        </a>
                    </li>`
                    )
                    .join("")}
            </ul>
        `;
    }

    // Mobile drawer backdrop
    let backdrop = document.getElementById("sidebar-backdrop");
    if (!backdrop) {
        backdrop = document.createElement("div");
        backdrop.id = "sidebar-backdrop";
        backdrop.className = "sidebar-backdrop";
        document.body.appendChild(backdrop);
    }

    const toggleBtn = document.getElementById("menu-toggle-btn");
    if (toggleBtn && sidebar) {
        const closeMenu = () => {
            sidebar.classList.remove("open");
            backdrop.classList.remove("open");
        };
        toggleBtn.addEventListener("click", () => {
            sidebar.classList.toggle("open");
            backdrop.classList.toggle("open");
        });
        backdrop.addEventListener("click", closeMenu);
    }

    const logoutBtn = document.getElementById("hdr-logout-btn");
    if (logoutBtn) logoutBtn.addEventListener("click", logoutUser);

    // Mascot companion widget on desktop
    if (user.mascot && !document.getElementById("mascot-corner")) {
        const corner = document.createElement("div");
        corner.id = "mascot-corner";
        corner.className = "mascot-corner state-normal";
        corner.innerHTML = `
            <div class="mascot-avatar-box">
                <img src="${escapeHtml(user.mascot.avatar_url)}" alt="${escapeHtml(user.mascot.name)}" width="48" height="48">
            </div>
            <div style="min-width:0;">
                <div style="font-weight:700;font-size:0.84rem;color:var(--primary-dark);">${escapeHtml(user.mascot.name)}</div>
                <div id="mascot-corner-msg" class="text-muted" style="font-size:0.76rem;line-height:1.3;">Sẵn sàng học cùng bạn!</div>
            </div>
        `;
        document.body.appendChild(corner);
    }

    renderAIFloatingWidget();
    return user;
}

window.escapeHtml = escapeHtml;
window.showToast = showToast;
window.speakText = speakText;
window.playAudioSource = playAudioSource;
window.setMascotReaction = setMascotReaction;
window.initAppShell = initAppShell;
window.logoutUser = logoutUser;
