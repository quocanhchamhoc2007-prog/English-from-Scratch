document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("leaderboard");
    if (!user) return;

    let activeType = "xp";
    const periodEl = document.getElementById("lb-period");
    const myRankEl = document.getElementById("lb-my-rank");
    const tableRoot = document.getElementById("lb-table-root");
    const tabXp = document.getElementById("tab-xp");
    const tabStreak = document.getElementById("tab-streak");

    async function loadBoard() {
        tableRoot.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải bảng xếp hạng...</div>`;
        try {
            const url = activeType === "xp" ? `/leaderboard/xp?period=${periodEl.value}` : `/leaderboard/streak`;
            const data = await API.get(url);
            const unit = activeType === "xp" ? "XP" : "ngày";

            if (data.current_user_rank) {
                const me = data.current_user_rank;
                myRankEl.innerHTML = `<div class="alert alert-success" style="margin:0;">Vị trí hiện tại của bạn: <strong>Hạng #${me.rank} / ${data.total_users}</strong> • <strong>${me.value} ${unit}</strong></div>`;
            }

            if (!data.entries.length) {
                tableRoot.innerHTML = `<div class="empty-box">Chưa có dữ liệu xếp hạng.</div>`;
                return;
            }

            tableRoot.innerHTML = `
                <div class="table-wrap">
                    <table class="data-table">
                        <thead>
                            <tr><th>Hạng</th><th>Thành viên</th><th>Linh vật</th><th>Cấp độ</th><th>${activeType === "xp" ? "XP" : "Streak"}</th></tr>
                        </thead>
                        <tbody>
                            ${data.entries
                                .map(
                                    (e) => `
                                <tr style="${e.is_current_user ? "background:#ECFDF5;font-weight:700;" : ""}">
                                    <td>#${e.rank}</td>
                                    <td>${escapeHtml(e.username)} ${e.is_current_user ? '<span class="badge badge-success">Bạn</span>' : ""}</td>
                                    <td>${escapeHtml(e.mascot_name || "Chưa chọn")}</td>
                                    <td><span class="badge badge-blue">${escapeHtml(e.current_level)}</span></td>
                                    <td><strong>${e.value} ${unit}</strong></td>
                                </tr>`
                                )
                                .join("")}
                        </tbody>
                    </table>
                </div>`;
        } catch (err) {
            tableRoot.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    tabXp.addEventListener("click", () => {
        activeType = "xp";
        tabXp.classList.add("active");
        tabStreak.classList.remove("active");
        periodEl.classList.remove("hidden");
        loadBoard();
    });
    tabStreak.addEventListener("click", () => {
        activeType = "streak";
        tabStreak.classList.add("active");
        tabXp.classList.remove("active");
        periodEl.classList.add("hidden");
        loadBoard();
    });
    periodEl.addEventListener("change", loadBoard);

    await loadBoard();
});
