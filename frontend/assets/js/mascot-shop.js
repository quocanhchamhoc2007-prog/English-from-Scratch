document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("mascot-shop");
    if (!user) return;

    const root = document.getElementById("mascot-shop-root");

    async function loadShop() {
        try {
            const [meData, items] = await Promise.all([
                API.get("/users/me"),
                API.get("/mascots/items"),
            ]);
            const u = meData.user;
            document.getElementById("hdr-xp").textContent = u.total_xp;

            root.innerHTML = `
                <div class="card" style="margin-bottom:20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
                    <div>
                        <h2 style="margin-bottom:4px;">Linh vật của bạn: ${escapeHtml(u.mascot ? u.mascot.name : "Chưa chọn")}</h2>
                        <p class="text-muted" style="margin:0;">Dùng XP tích lũy từ các bài học để mở khóa trang phục và phụ kiện.</p>
                    </div>
                    <span class="badge badge-reward" style="font-size:1rem;padding:8px 16px;">⭐ ${u.total_xp} XP khả dụng</span>
                </div>
                <div class="grid-3">
                    ${items
                        .map(
                            (it) => `
                        <div class="card-white" style="display:flex;flex-direction:column;justify-content:space-between;gap:12px;">
                            <div style="display:flex;gap:12px;align-items:center;">
                                <img src="${escapeHtml(it.image_url)}" alt="${escapeHtml(it.name)}" width="56" height="56">
                                <div>
                                    <div style="font-weight:700;">${escapeHtml(it.name)}</div>
                                    <span class="badge badge-blue">${escapeHtml(it.item_type)}</span>
                                    <span class="badge badge-reward">${it.price_xp} XP</span>
                                </div>
                            </div>
                            <p class="text-muted" style="margin:0;">${escapeHtml(it.description)}</p>
                            ${
                                it.owned
                                    ? `<button type="button" class="btn btn-sm ${it.is_equipped ? "btn-success" : "btn-outline"} shop-equip-btn" data-id="${it.id}">${it.is_equipped ? "✓ Đang trang bị (Tháo)" : "Trang bị"}</button>`
                                    : `<button type="button" class="btn btn-sm btn-primary shop-buy-btn" data-id="${it.id}" ${u.total_xp < it.price_xp ? "disabled" : ""}>${u.total_xp < it.price_xp ? `Thiếu XP (${it.price_xp} XP)` : `Mở khóa (${it.price_xp} XP)`}</button>`
                            }
                        </div>`
                        )
                        .join("")}
                </div>
            `;

            root.querySelectorAll(".shop-buy-btn").forEach((btn) => {
                btn.addEventListener("click", async () => {
                    try {
                        const res = await API.post(`/mascots/items/${btn.dataset.id}/purchase`);
                        showToast(res.message, "success");
                        await loadShop();
                    } catch (err) {
                        showToast(err.message, "error");
                    }
                });
            });

            root.querySelectorAll(".shop-equip-btn").forEach((btn) => {
                btn.addEventListener("click", async () => {
                    try {
                        const res = await API.post(`/mascots/items/${btn.dataset.id}/equip`);
                        showToast(res.message, "success");
                        await loadShop();
                    } catch (err) {
                        showToast(err.message, "error");
                    }
                });
            });
        } catch (err) {
            root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    await loadShop();
});
