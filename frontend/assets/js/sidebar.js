window.NAV_ITEMS = [
    { key: "dashboard", label: "Dashboard", href: "/pages/dashboard.html", icon: "🏠", group: "learn" },
    { key: "learning-path", label: "Lộ trình học", href: "/pages/learning-path.html", icon: "🗺️", group: "learn" },
    { key: "vocabulary", label: "Từ vựng", href: "/pages/vocabulary.html", icon: "🔤", group: "learn" },
    { key: "listening", label: "Luyện nghe", href: "/pages/listening.html", icon: "🎧", group: "learn" },
    { key: "speaking", label: "Luyện nói", href: "/pages/speaking.html", icon: "🎙️", group: "learn" },
    { key: "writing", label: "Luyện viết", href: "/pages/writing.html", icon: "✍️", group: "learn" },
    { key: "review", label: "Ôn tập", href: "/pages/review.html", icon: "🔁", group: "practice" },
    { key: "flashcard", label: "Flashcard", href: "/pages/flashcard.html", icon: "🃏", group: "practice" },
    { key: "speed-match", label: "Mini-game", href: "/pages/speed-match.html", icon: "⚡", group: "practice" },
    { key: "ai-dictionary", label: "Từ điển AI", href: "/pages/ai-dictionary.html", icon: "🤖", group: "practice" },
    { key: "community", label: "Cộng đồng", href: "/pages/community.html", icon: "💬", group: "social" },
    { key: "leaderboard", label: "Bảng xếp hạng", href: "/pages/leaderboard.html", icon: "🏆", group: "social" },
    { key: "profile", label: "Hồ sơ cá nhân", href: "/pages/profile.html", icon: "👤", group: "account" },
    { key: "mascot-shop", label: "Cửa hàng linh vật", href: "/pages/mascot-shop.html", icon: "🦉", group: "account" },
];

window.renderAppSidebar = function renderAppSidebar(user, activeKey) {
    const sidebar = document.getElementById("app-sidebar");
    if (!sidebar || !user) return;

    const items = [...window.NAV_ITEMS];
    if (user.role === "ADMIN") {
        items.push({ key: "admin", label: "Quản trị Admin", href: "/pages/admin.html", icon: "⚙️", group: "account" });
    }

    sidebar.innerHTML = `
        <div class="sidebar-section-title">Điều hướng học tập</div>
        <ul class="nav-list">
            ${items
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
            <li>
                <button type="button" id="sidebar-logout-btn" class="nav-link nav-link-logout">
                    <span>🚪</span>
                    <span>Đăng xuất</span>
                </button>
            </li>
        </ul>
    `;

    const sideLogout = document.getElementById("sidebar-logout-btn");
    if (sideLogout) sideLogout.addEventListener("click", logoutUser);

    let backdrop = document.getElementById("sidebar-backdrop");
    if (!backdrop) {
        backdrop = document.createElement("div");
        backdrop.id = "sidebar-backdrop";
        backdrop.className = "sidebar-backdrop";
        document.body.appendChild(backdrop);
    }

    const toggleBtn = document.getElementById("menu-toggle-btn");
    if (toggleBtn) {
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
};
