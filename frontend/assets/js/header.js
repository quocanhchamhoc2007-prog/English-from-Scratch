window.renderAppHeader = function renderAppHeader(user) {
    const header = document.getElementById("app-header");
    if (!header || !user) return;

    header.innerHTML = `
        <div class="header-left">
            <button type="button" class="menu-toggle-btn" id="menu-toggle-btn" aria-label="Mở menu điều hướng">☰</button>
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
            <button type="button" id="hdr-logout-btn" class="btn btn-sm btn-outline" style="min-height:36px;color:#fff;border-color:rgba(255,255,255,0.3);background:transparent;">Đăng xuất</button>
        </div>
    `;

    const logoutBtn = document.getElementById("hdr-logout-btn");
    if (logoutBtn) logoutBtn.addEventListener("click", logoutUser);
};
