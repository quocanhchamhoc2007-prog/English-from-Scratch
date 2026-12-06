document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("admin");
    if (!user) return;

    const root = document.getElementById("admin-root");
    if (user.role !== "ADMIN") {
        root.innerHTML = `<div class="alert alert-error">Truy cập bị từ chối (403 Forbidden). Trang này chỉ dành cho tài khoản ADMIN.</div>`;
        return;
    }

    let activeTab = "users";

    async function renderDashboard() {
        try {
            const stats = await API.get("/admin/dashboard");
            root.innerHTML = `
                <div class="grid-4" style="margin-bottom:20px;">
                    <div class="card stat-card"><span class="stat-label">Tổng người dùng</span><span class="stat-value">${stats.total_users}</span></div>
                    <div class="card stat-card"><span class="stat-label">Hoạt động hôm nay</span><span class="stat-value text-success">${stats.active_users_today}</span></div>
                    <div class="card stat-card"><span class="stat-label">Bài học / Lượt xong</span><span class="stat-value">${stats.total_lessons} / ${stats.total_completions}</span></div>
                    <div class="card stat-card"><span class="stat-label">Báo cáo chờ xử lý</span><span class="stat-value text-error">${stats.pending_reports}</span></div>
                </div>

                <div class="tabs">
                    <button type="button" class="tab-btn ${activeTab === "users" ? "active" : ""}" data-tab="users">👥 Người dùng</button>
                    <button type="button" class="tab-btn ${activeTab === "courses" ? "active" : ""}" data-tab="courses">📚 Chủ đề & Bài học</button>
                    <button type="button" class="tab-btn ${activeTab === "vocab" ? "active" : ""}" data-tab="vocab">🔤 Từ vựng</button>
                    <button type="button" class="tab-btn ${activeTab === "forum" ? "active" : ""}" data-tab="forum">🛡️ Kiểm duyệt Cộng đồng</button>
                </div>

                <div id="admin-tab-body" class="card-white"></div>
            `;

            root.querySelectorAll(".tab-btn").forEach((btn) => {
                btn.addEventListener("click", () => {
                    activeTab = btn.dataset.tab;
                    root.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
                    btn.classList.add("active");
                    loadTabContent();
                });
            });
            await loadTabContent();
        } catch (err) {
            root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    async function loadTabContent() {
        const body = document.getElementById("admin-tab-body");
        body.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải dữ liệu...</div>`;

        try {
            if (activeTab === "users") {
                const users = await API.get("/admin/users");
                body.innerHTML = `
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead><tr><th>ID</th><th>Username</th><th>Email</th><th>Level</th><th>XP</th><th>Role</th><th>Trạng thái</th><th>Thao tác</th></tr></thead>
                            <tbody>
                                ${users
                                    .map(
                                        (u) => `
                                    <tr>
                                        <td>${u.id}</td>
                                        <td><strong>${escapeHtml(u.username)}</strong></td>
                                        <td>${escapeHtml(u.email)}</td>
                                        <td>${escapeHtml(u.current_level)}</td>
                                        <td>${u.total_xp}</td>
                                        <td><span class="badge ${u.role === "ADMIN" ? "badge-reward" : "badge-blue"}">${u.role}</span></td>
                                        <td><span class="badge ${u.is_active ? "badge-success" : "badge-error"}">${u.is_active ? "Hoạt động" : "Đã khóa"}</span></td>
                                        <td>
                                            <button type="button" class="btn btn-sm btn-outline toggle-active-btn" data-id="${u.id}" data-active="${!u.is_active}">${u.is_active ? "Khóa" : "Mở"}</button>
                                            <button type="button" class="btn btn-sm btn-outline toggle-role-btn" data-id="${u.id}" data-role="${u.role === "ADMIN" ? "USER" : "ADMIN"}">${u.role === "ADMIN" ? "Hạ USER" : "Lên ADMIN"}</button>
                                        </td>
                                    </tr>`
                                    )
                                    .join("")}
                            </tbody>
                        </table>
                    </div>`;
                body.querySelectorAll(".toggle-active-btn").forEach((b) => {
                    b.addEventListener("click", async () => {
                        await API.put(`/admin/users/${b.dataset.id}`, { is_active: b.dataset.active === "true" });
                        showToast("Đã cập nhật trạng thái tài khoản.", "success");
                        loadTabContent();
                    });
                });
                body.querySelectorAll(".toggle-role-btn").forEach((b) => {
                    b.addEventListener("click", async () => {
                        await API.put(`/admin/users/${b.dataset.id}`, { role: b.dataset.role });
                        showToast("Đã cập nhật phân quyền.", "success");
                        loadTabContent();
                    });
                });
            } else if (activeTab === "courses") {
                const [topics, lessons] = await Promise.all([API.get("/admin/topics"), API.get("/admin/lessons")]);
                body.innerHTML = `
                    <h3 style="margin-bottom:10px;">Thêm bài học mới</h3>
                    <form id="admin-add-lesson-form" style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:18px;">
                        <select id="adm-l-topic" class="form-control" style="max-width:240px;">
                            ${topics.map((t) => `<option value="${t.id}">${escapeHtml(t.level_code)} - ${escapeHtml(t.title_vi)}</option>`).join("")}
                        </select>
                        <input type="text" id="adm-l-title" class="form-control" style="flex:1;min-width:200px;" placeholder="Tên bài học mới..." required>
                        <input type="number" id="adm-l-xp" class="form-control" style="width:110px;" value="20" min="5" max="200">
                        <button type="submit" class="btn btn-primary btn-sm">+ Tạo bài học</button>
                    </form>
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead><tr><th>ID</th><th>Chủ đề</th><th>Tên bài học</th><th>XP</th><th>Trạng thái</th><th>Thao tác</th></tr></thead>
                            <tbody>
                                ${lessons
                                    .map(
                                        (l) => `
                                    <tr>
                                        <td>${l.id}</td>
                                        <td>${escapeHtml(l.topic_title)}</td>
                                        <td>${escapeHtml(l.title)}</td>
                                        <td>${l.xp_reward}</td>
                                        <td><span class="badge ${l.is_published ? "badge-success" : "badge-muted"}">${l.is_published ? "Xuất bản" : "Ẩn"}</span></td>
                                        <td>
                                            <button type="button" class="btn btn-sm btn-outline adm-toggle-lesson" data-id="${l.id}" data-pub="${!l.is_published}">${l.is_published ? "Ẩn" : "Hiện"}</button>
                                            <button type="button" class="btn btn-sm btn-outline adm-del-lesson" data-id="${l.id}">Xóa</button>
                                        </td>
                                    </tr>`
                                    )
                                    .join("")}
                            </tbody>
                        </table>
                    </div>`;
                document.getElementById("admin-add-lesson-form").addEventListener("submit", async (e) => {
                    e.preventDefault();
                    await API.post("/admin/lessons", {
                        topic_id: Number(document.getElementById("adm-l-topic").value),
                        title: document.getElementById("adm-l-title").value.trim(),
                        xp_reward: Number(document.getElementById("adm-l-xp").value),
                    });
                    showToast("Đã tạo bài học mới!", "success");
                    loadTabContent();
                });
                body.querySelectorAll(".adm-toggle-lesson").forEach((b) => {
                    b.addEventListener("click", async () => {
                        await API.put(`/admin/lessons/${b.dataset.id}`, { is_published: b.dataset.pub === "true" });
                        loadTabContent();
                    });
                });
                body.querySelectorAll(".adm-del-lesson").forEach((b) => {
                    b.addEventListener("click", async () => {
                        if (!confirm("Xóa bài học này?")) return;
                        await API.delete(`/admin/lessons/${b.dataset.id}`);
                        loadTabContent();
                    });
                });
            } else if (activeTab === "vocab") {
                const [topics, vocabs] = await Promise.all([API.get("/admin/topics"), API.get("/admin/vocabulary")]);
                body.innerHTML = `
                    <h3 style="margin-bottom:10px;">Thêm từ vựng mới</h3>
                    <form id="admin-add-vocab-form" class="grid-3" style="gap:10px;margin-bottom:18px;">
                        <select id="adm-v-topic" class="form-control">
                            ${topics.map((t) => `<option value="${t.id}">${escapeHtml(t.level_code)} - ${escapeHtml(t.title_vi)}</option>`).join("")}
                        </select>
                        <input type="text" id="adm-v-word" class="form-control" placeholder="Từ tiếng Anh" required>
                        <input type="text" id="adm-v-ipa" class="form-control" placeholder="Phiên âm IPA" required>
                        <input type="text" id="adm-v-pos" class="form-control" placeholder="Từ loại (Noun/Verb...)" required>
                        <input type="text" id="adm-v-meaning" class="form-control" placeholder="Nghĩa tiếng Việt" required>
                        <button type="submit" class="btn btn-primary btn-sm">+ Thêm từ vựng</button>
                    </form>
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead><tr><th>ID</th><th>Từ</th><th>IPA</th><th>Loại từ</th><th>Nghĩa</th><th>Thao tác</th></tr></thead>
                            <tbody>
                                ${vocabs
                                    .map(
                                        (v) => `
                                    <tr>
                                        <td>${v.id}</td>
                                        <td><strong>${escapeHtml(v.word)}</strong></td>
                                        <td>${escapeHtml(v.ipa)}</td>
                                        <td>${escapeHtml(v.part_of_speech)}</td>
                                        <td>${escapeHtml(v.meaning_vi)}</td>
                                        <td><button type="button" class="btn btn-sm btn-outline adm-del-vocab" data-id="${v.id}">Xóa</button></td>
                                    </tr>`
                                    )
                                    .join("")}
                            </tbody>
                        </table>
                    </div>`;
                document.getElementById("admin-add-vocab-form").addEventListener("submit", async (e) => {
                    e.preventDefault();
                    await API.post("/admin/vocabulary", {
                        topic_id: Number(document.getElementById("adm-v-topic").value),
                        word: document.getElementById("adm-v-word").value.trim(),
                        ipa: document.getElementById("adm-v-ipa").value.trim(),
                        part_of_speech: document.getElementById("adm-v-pos").value.trim(),
                        meaning_vi: document.getElementById("adm-v-meaning").value.trim(),
                    });
                    showToast("Đã thêm từ vựng!", "success");
                    loadTabContent();
                });
                body.querySelectorAll(".adm-del-vocab").forEach((b) => {
                    b.addEventListener("click", async () => {
                        if (!confirm("Xóa từ vựng này?")) return;
                        await API.delete(`/admin/vocabulary/${b.dataset.id}`);
                        loadTabContent();
                    });
                });
            } else if (activeTab === "forum") {
                const [posts, reports] = await Promise.all([API.get("/admin/forum/posts"), API.get("/admin/forum/reports")]);
                body.innerHTML = `
                    <h3>Báo cáo vi phạm (${reports.length})</h3>
                    <div class="table-wrap" style="margin-bottom:20px;">
                        <table class="data-table">
                            <thead><tr><th>ID</th><th>Post/Comment</th><th>Lý do</th><th>Trạng thái</th><th>Xử lý</th></tr></thead>
                            <tbody>
                                ${reports
                                    .map(
                                        (r) => `
                                    <tr>
                                        <td>${r.id}</td>
                                        <td>Post #${r.post_id || "-"} / Cmt #${r.comment_id || "-"}</td>
                                        <td>${escapeHtml(r.reason)}</td>
                                        <td><span class="badge badge-reward">${r.status}</span></td>
                                        <td>
                                            ${
                                                r.status === "PENDING"
                                                    ? `<button type="button" class="btn btn-sm btn-primary adm-resolve" data-id="${r.id}" data-status="RESOLVED">Ẩn & Duyệt</button>
                                                       <button type="button" class="btn btn-sm btn-outline adm-resolve" data-id="${r.id}" data-status="DISMISSED">Bỏ qua</button>`
                                                    : "Đã xử lý"
                                            }
                                        </td>
                                    </tr>`
                                    )
                                    .join("")}
                            </tbody>
                        </table>
                    </div>
                    <h3>Quản lý bài viết (${posts.length})</h3>
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead><tr><th>ID</th><th>Tiêu đề</th><th>Tác giả</th><th>Trạng thái</th><th>Thao tác</th></tr></thead>
                            <tbody>
                                ${posts
                                    .map(
                                        (p) => `
                                    <tr>
                                        <td>${p.id}</td>
                                        <td>${escapeHtml(p.title)}</td>
                                        <td>${escapeHtml(p.author)}</td>
                                        <td><span class="badge ${p.is_hidden ? "badge-error" : "badge-success"}">${p.is_hidden ? "Đã ẩn" : "Hiển thị"}</span></td>
                                        <td><button type="button" class="btn btn-sm btn-outline adm-hide-post" data-id="${p.id}" data-hide="${!p.is_hidden}">${p.is_hidden ? "Hiện lại" : "Ẩn bài"}</button></td>
                                    </tr>`
                                    )
                                    .join("")}
                            </tbody>
                        </table>
                    </div>`;
                body.querySelectorAll(".adm-resolve").forEach((b) => {
                    b.addEventListener("click", async () => {
                        await API.put(`/admin/forum/reports/${b.dataset.id}`, {
                            status: b.dataset.status,
                            hide_target: b.dataset.status === "RESOLVED",
                        });
                        showToast("Đã xử lý báo cáo.", "success");
                        loadTabContent();
                    });
                });
                body.querySelectorAll(".adm-hide-post").forEach((b) => {
                    b.addEventListener("click", async () => {
                        await API.put(`/admin/forum/posts/${b.dataset.id}`, { is_hidden: b.dataset.hide === "true" });
                        loadTabContent();
                    });
                });
            }
        } catch (err) {
            body.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    await renderDashboard();
});
