window.renderBreadcrumb = function renderBreadcrumb(activeKey) {
    const main = document.querySelector(".app-main");
    if (!main || activeKey === "dashboard") return;
    if (document.getElementById("page-breadcrumb")) return;

    const item = (window.NAV_ITEMS || []).find((i) => i.key === activeKey);
    const label = item ? item.label : activeKey === "admin" ? "Quản trị Admin" : "Chi tiết";

    const bar = document.createElement("nav");
    bar.id = "page-breadcrumb";
    bar.className = "breadcrumb-bar";
    bar.setAttribute("aria-label", "Breadcrumb");
    bar.innerHTML = `
        <div class="breadcrumb-links">
            <a href="/pages/dashboard.html">Dashboard</a>
            <span>/</span>
            <strong>${escapeHtml(label)}</strong>
        </div>
        <a href="/pages/dashboard.html" class="btn btn-sm btn-outline" style="min-height:34px;">← Quay lại Dashboard</a>
    `;
    main.insertBefore(bar, main.firstChild);
};
