document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("profile");
    if (!user) return;

    document.getElementById("profile-logout-btn").addEventListener("click", logoutUser);

    const root = document.getElementById("profile-root");
    const isOnboarding = new URLSearchParams(window.location.search).get("onboarding") === "1" || !user.onboarding_completed;

    async function loadProfile() {
        try {
            const [profileData, stats, mascots, shopItems, placement] = await Promise.all([
                API.get("/users/me"),
                API.get("/users/me/statistics"),
                API.get("/mascots"),
                API.get("/mascots/items"),
                API.get("/users/me/placement-test"),
            ]);
            const u = profileData.user;
            const g = profileData.learning_goal;

            const onboardingBanner = isOnboarding
                ? `<div class="alert alert-warning">👋 Chào mừng bạn mới! Hãy chọn 1 linh vật đồng hành và thiết lập mục tiêu học tập (hoặc làm bài kiểm tra xếp lớp) để bắt đầu.</div>`
                : "";

            const mascotsHtml = mascots
                .map(
                    (m) => `
                <div class="card-white" style="text-align:center;border:2px solid ${u.mascot_id === m.id ? "var(--primary-blue)" : "var(--border-color)"};">
                    <img src="${escapeHtml(m.avatar_url)}" alt="${escapeHtml(m.name)}" width="84" height="84">
                    <h3 style="margin:8px 0 4px;">${escapeHtml(m.name)}</h3>
                    <p class="text-muted" style="font-size:0.86rem;min-height:42px;">${escapeHtml(m.description)}</p>
                    <button type="button" class="btn btn-sm ${u.mascot_id === m.id ? "btn-success" : "btn-primary"} select-mascot-btn" data-id="${m.id}">
                        ${u.mascot_id === m.id ? "✓ Đang chọn" : "Chọn linh vật"}
                    </button>
                </div>`
                )
                .join("");

            const shopHtml = shopItems
                .map(
                    (it) => `
                <div class="card-white" style="display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
                    <div style="display:flex;gap:12px;align-items:center;">
                        <img src="${escapeHtml(it.image_url)}" alt="${escapeHtml(it.name)}" width="56" height="56">
                        <div>
                            <div style="font-weight:700;">${escapeHtml(it.name)}</div>
                            <span class="badge badge-blue">${escapeHtml(it.item_type)}</span>
                            <span class="badge badge-reward">${it.price_xp} XP</span>
                        </div>
                    </div>
                    <p class="text-muted" style="font-size:0.86rem;margin:0;">${escapeHtml(it.description)}</p>
                    ${
                        it.owned
                            ? `<button type="button" class="btn btn-sm ${it.is_equipped ? "btn-success" : "btn-outline"} equip-item-btn" data-id="${it.id}">${it.is_equipped ? "✓ Đang trang bị (Tháo)" : "Trang bị"}</button>`
                            : `<button type="button" class="btn btn-sm btn-primary buy-item-btn" data-id="${it.id}" ${u.total_xp < it.price_xp ? "disabled" : ""}>${u.total_xp < it.price_xp ? `Thiếu XP (${it.price_xp} XP)` : `Mở khóa (${it.price_xp} XP)`}</button>`
                    }
                </div>`
                )
                .join("");

            const placementHtml = placement.questions
                .map(
                    (q, idx) => `
                <div style="margin-bottom:12px;">
                    <div style="font-weight:600;margin-bottom:6px;">${idx + 1}. ${escapeHtml(q.question)}</div>
                    <div style="display:flex;flex-wrap:wrap;gap:8px;">
                        ${q.options
                            .map(
                                (opt) => `
                            <label style="display:inline-flex;align-items:center;gap:6px;padding:6px 10px;background:var(--bg-main);border:1px solid var(--border-color);border-radius:8px;cursor:pointer;">
                                <input type="radio" name="pl_${q.id}" value="${escapeHtml(opt)}" required> ${escapeHtml(opt)}
                            </label>`
                            )
                            .join("")}
                    </div>
                </div>`
                )
                .join("");

            root.innerHTML = `
                ${onboardingBanner}
                <div class="grid-2" style="margin-bottom:22px;">
                    <div class="card">
                        <h2 style="margin-bottom:12px;">Thông tin tài khoản</h2>
                        <p><strong>Username:</strong> ${escapeHtml(u.username)}</p>
                        <p><strong>Email:</strong> ${escapeHtml(u.email)}</p>
                        <p><strong>Cấp độ:</strong> <span class="badge badge-blue">${escapeHtml(u.current_level)}</span></p>
                        <p><strong>Tổng XP:</strong> <span class="badge badge-reward">${u.total_xp} XP</span> • <strong>Streak:</strong> ${u.current_streak} ngày (Kỷ lục: ${u.longest_streak})</p>
                        <p><strong>Thống kê:</strong> ${stats.completed_lessons} bài học • ${stats.learned_vocabularies} từ vựng • ${stats.total_study_minutes} phút</p>
                        <p class="text-muted"><small>Ngày tham gia: ${new Date(u.created_at).toLocaleDateString("vi-VN")}</small></p>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom:12px;">Cập nhật hồ sơ & Mục tiêu ngày</h2>
                        <form id="profile-update-form">
                            <div class="form-group">
                                <label class="form-label">Username</label>
                                <input type="text" id="prof-username" class="form-control" value="${escapeHtml(u.username)}" required>
                            </div>
                            <div class="grid-2" style="gap:10px;">
                                <div class="form-group">
                                    <label class="form-label">Mục tiêu XP/ngày</label>
                                    <input type="number" id="prof-xp-target" class="form-control" min="10" max="500" value="${g.daily_xp_target}">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Phút học/ngày</label>
                                    <input type="number" id="prof-min-target" class="form-control" min="5" max="240" value="${g.daily_minutes_target}">
                                </div>
                            </div>
                            <button type="submit" class="btn btn-secondary btn-sm">Lưu thay đổi</button>
                        </form>
                    </div>
                </div>

                <div class="card" style="margin-bottom:22px;">
                    <h2 style="margin-bottom:12px;">Chọn Linh vật đồng hành</h2>
                    <div class="grid-3">${mascotsHtml}</div>
                </div>

                <div class="card" style="margin-bottom:22px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
                        <h2 style="margin:0;">🛍️ Cửa hàng Trang phục & Phụ kiện Linh vật</h2>
                        <span class="badge badge-reward">XP khả dụng: ${u.total_xp} XP</span>
                    </div>
                    <div class="grid-3">${shopHtml}</div>
                </div>

                <div class="grid-2">
                    <div class="card">
                        <h2 style="margin-bottom:12px;">📝 Kiểm tra xếp lớp nhanh (A1 → B2)</h2>
                        <form id="placement-form">
                            ${placementHtml}
                            <button type="submit" class="btn btn-primary btn-sm">Nộp bài xếp lớp</button>
                        </form>
                    </div>

                    <div class="card">
                        <h2 style="margin-bottom:12px;">🔒 Đổi mật khẩu</h2>
                        <form id="change-pw-form">
                            <div class="form-group">
                                <label class="form-label">Mật khẩu hiện tại</label>
                                <input type="password" id="pw-current" class="form-control" required>
                            </div>
                            <div class="form-group">
                                <label class="form-label">Mật khẩu mới</label>
                                <input type="password" id="pw-new" class="form-control" minlength="8" required>
                            </div>
                            <div class="form-group">
                                <label class="form-label">Xác nhận mật khẩu mới</label>
                                <input type="password" id="pw-confirm" class="form-control" minlength="8" required>
                            </div>
                            <button type="submit" class="btn btn-outline btn-sm">Cập nhật mật khẩu</button>
                        </form>
                    </div>
                </div>
            `;

            bindEvents();
        } catch (err) {
            root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    function bindEvents() {
        document.querySelectorAll(".select-mascot-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                try {
                    const res = await API.post("/users/me/mascot", {
                        mascot_id: Number(btn.dataset.id),
                        daily_xp_target: Number(document.getElementById("prof-xp-target").value),
                        daily_minutes_target: Number(document.getElementById("prof-min-target").value),
                    });
                    showToast(res.message, "success");
                    if (isOnboarding) {
                        window.location.href = "/pages/dashboard.html";
                        return;
                    }
                    await loadProfile();
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });

        document.querySelectorAll(".buy-item-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                try {
                    const res = await API.post(`/mascots/items/${btn.dataset.id}/purchase`);
                    document.getElementById("hdr-xp").textContent = res.remaining_xp;
                    showToast(res.message, "success");
                    await loadProfile();
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });

        document.querySelectorAll(".equip-item-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                try {
                    const res = await API.post(`/mascots/items/${btn.dataset.id}/equip`);
                    showToast(res.message, "success");
                    await loadProfile();
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });

        document.getElementById("profile-update-form").addEventListener("submit", async (e) => {
            e.preventDefault();
            try {
                const res = await API.put("/users/me", {
                    username: document.getElementById("prof-username").value.trim(),
                    daily_xp_target: Number(document.getElementById("prof-xp-target").value),
                    daily_minutes_target: Number(document.getElementById("prof-min-target").value),
                });
                showToast(res.message, "success");
                await loadProfile();
            } catch (err) {
                showToast(err.message, "error");
            }
        });

        document.getElementById("placement-form").addEventListener("submit", async (e) => {
            e.preventDefault();
            const form = e.target;
            const answers = [];
            for (const el of form.elements) {
                if (el.type === "radio" && el.checked) {
                    answers.push({ question_id: Number(el.name.replace("pl_", "")), answer: el.value });
                }
            }
            try {
                const res = await API.post("/users/me/placement-test", { answers });
                showToast(res.message, "success");
                await loadProfile();
            } catch (err) {
                showToast(err.message, "error");
            }
        });

        document.getElementById("change-pw-form").addEventListener("submit", async (e) => {
            e.preventDefault();
            try {
                const res = await API.put("/auth/change-password", {
                    current_password: document.getElementById("pw-current").value,
                    new_password: document.getElementById("pw-new").value,
                    confirm_password: document.getElementById("pw-confirm").value,
                });
                showToast(res.message, "success");
                e.target.reset();
            } catch (err) {
                showToast(err.message, "error");
            }
        });
    }

    await loadProfile();
});
