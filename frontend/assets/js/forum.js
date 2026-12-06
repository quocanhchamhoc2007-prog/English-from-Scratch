document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("community");
    if (!user) return;

    const listEl = document.getElementById("forum-posts-list");
    const searchEl = document.getElementById("forum-search");
    const filterEl = document.getElementById("forum-filter-level");

    async function loadPosts() {
        listEl.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải bài viết...</div>`;
        try {
            const params = new URLSearchParams();
            if (filterEl.value && filterEl.value !== "ALL") params.set("level_tag", filterEl.value);
            if (searchEl.value.trim()) params.set("search", searchEl.value.trim());

            const res = await API.get(`/forum/posts?${params.toString()}`);
            if (!res.items.length) {
                listEl.innerHTML = `<div class="empty-box">Chưa có bài viết nào phù hợp.</div>`;
                return;
            }

            listEl.innerHTML = res.items
                .map((p) => {
                    const isOwner = p.author.id === user.id || user.role === "ADMIN";
                    return `
                    <div class="card-white" data-post-id="${p.id}">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">
                            <div>
                                <span class="badge badge-blue">${escapeHtml(p.level_tag)}</span>
                                <strong style="margin-left:6px;">${escapeHtml(p.author.username)}</strong>
                                <small class="text-muted"> (${escapeHtml(p.author.current_level)})</small>
                            </div>
                            <small class="text-muted">${new Date(p.created_at).toLocaleString("vi-VN")}</small>
                        </div>
                        <h3 style="margin:8px 0 6px;">${escapeHtml(p.title)}</h3>
                        <p style="white-space:pre-line;margin-bottom:12px;">${escapeHtml(p.content)}</p>
                        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
                            <button type="button" class="btn btn-sm ${p.liked_by_me ? "btn-primary" : "btn-outline"} like-btn" data-id="${p.id}" data-liked="${p.liked_by_me}">
                                ❤️ ${p.likes_count}
                            </button>
                            <button type="button" class="btn btn-sm btn-outline comments-toggle-btn" data-id="${p.id}">
                                💬 Bình luận (${p.comments_count})
                            </button>
                            <button type="button" class="btn btn-sm btn-outline report-btn" data-id="${p.id}">🚩 Báo cáo</button>
                            ${
                                isOwner
                                    ? `<button type="button" class="btn btn-sm btn-outline edit-post-btn" data-id="${p.id}">✏️ Sửa</button>
                                       <button type="button" class="btn btn-sm btn-outline delete-post-btn" data-id="${p.id}">🗑️ Xóa</button>`
                                    : ""
                            }
                        </div>
                        <div id="comments-box-${p.id}" class="hidden" style="margin-top:12px;padding-top:12px;border-top:1px solid var(--border-color);"></div>
                    </div>`;
                })
                .join("");

            bindPostEvents();
        } catch (err) {
            listEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    function bindPostEvents() {
        listEl.querySelectorAll(".like-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const id = btn.dataset.id;
                const liked = btn.dataset.liked === "true";
                try {
                    const r = liked ? await API.delete(`/forum/posts/${id}/like`) : await API.post(`/forum/posts/${id}/like`);
                    btn.dataset.liked = String(r.liked_by_me);
                    btn.className = `btn btn-sm ${r.liked_by_me ? "btn-primary" : "btn-outline"} like-btn`;
                    btn.textContent = `❤️ ${r.likes_count}`;
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });

        listEl.querySelectorAll(".comments-toggle-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const postId = btn.dataset.id;
                const box = document.getElementById(`comments-box-${postId}`);
                box.classList.toggle("hidden");
                if (!box.classList.contains("hidden")) {
                    await loadComments(postId, box);
                }
            });
        });

        listEl.querySelectorAll(".delete-post-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                if (!confirm("Bạn có chắc muốn xóa bài viết này?")) return;
                try {
                    await API.delete(`/forum/posts/${btn.dataset.id}`);
                    showToast("Đã xóa bài viết.", "success");
                    loadPosts();
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });

        listEl.querySelectorAll(".edit-post-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const newTitle = prompt("Nhập tiêu đề mới:");
                if (!newTitle) return;
                const newContent = prompt("Nhập nội dung mới:");
                if (!newContent) return;
                try {
                    await API.put(`/forum/posts/${btn.dataset.id}`, { title: newTitle, content: newContent });
                    showToast("Đã cập nhật bài viết.", "success");
                    loadPosts();
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });

        listEl.querySelectorAll(".report-btn").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const reason = prompt("Lý do báo cáo bài viết vi phạm:");
                if (!reason || reason.trim().length < 3) return;
                try {
                    await API.post("/forum/reports", { post_id: Number(btn.dataset.id), reason: reason.trim() });
                    showToast("Đã gửi báo cáo cho quản trị viên.", "success");
                } catch (err) {
                    showToast(err.message, "error");
                }
            });
        });
    }

    async function loadComments(postId, box) {
        box.innerHTML = `<div class="text-muted">Đang tải bình luận...</div>`;
        try {
            const comments = await API.get(`/forum/posts/${postId}/comments`);
            box.innerHTML = `
                <div style="display:flex;flex-direction:column;gap:8px;margin-bottom:10px;">
                    ${comments
                        .map(
                            (c) => `
                        <div style="padding:8px 10px;background:var(--bg-card);border-radius:8px;display:flex;justify-content:space-between;align-items:center;gap:8px;">
                            <div><strong>${escapeHtml(c.author.username)}:</strong> ${escapeHtml(c.content)}</div>
                            ${
                                c.author.id === user.id || user.role === "ADMIN"
                                    ? `<button type="button" class="btn btn-sm btn-outline del-cmt-btn" data-cid="${c.id}" style="min-height:28px;padding:2px 8px;">✕</button>`
                                    : ""
                            }
                        </div>`
                        )
                        .join("") || '<small class="text-muted">Chưa có bình luận nào.</small>'}
                </div>
                <form class="cmt-form" style="display:flex;gap:8px;">
                    <input type="text" class="form-control cmt-input" placeholder="Viết bình luận..." required>
                    <button type="submit" class="btn btn-secondary btn-sm">Gửi</button>
                </form>
            `;

            box.querySelectorAll(".del-cmt-btn").forEach((b) => {
                b.addEventListener("click", async () => {
                    await API.delete(`/forum/comments/${b.dataset.cid}`);
                    await loadComments(postId, box);
                });
            });
            box.querySelector(".cmt-form").addEventListener("submit", async (e) => {
                e.preventDefault();
                const content = box.querySelector(".cmt-input").value.trim();
                if (!content) return;
                await API.post(`/forum/posts/${postId}/comments`, { content });
                await loadComments(postId, box);
            });
        } catch (err) {
            box.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    document.getElementById("forum-create-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            await API.post("/forum/posts", {
                title: document.getElementById("post-title").value.trim(),
                level_tag: document.getElementById("post-level").value,
                content: document.getElementById("post-content").value.trim(),
            });
            document.getElementById("forum-create-form").reset();
            showToast("Đã đăng bài viết!", "success");
            await loadPosts();
        } catch (err) {
            showToast(err.message, "error");
        }
    });

    document.getElementById("forum-search-btn").addEventListener("click", loadPosts);
    filterEl.addEventListener("change", loadPosts);
    await loadPosts();
});
