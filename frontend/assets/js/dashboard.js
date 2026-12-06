document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("dashboard");
    if (!user) return;

    const root = document.getElementById("dashboard-root");
    try {
        const data = await API.get("/dashboard");
        const s = data.stats;
        const u = data.user;
        const mascotHtml = u.mascot
            ? `<div style="display:flex;align-items:center;gap:14px;">
                    <img src="${escapeHtml(u.mascot.avatar_url)}" alt="${escapeHtml(u.mascot.name)}" width="64" height="64">
                    <div>
                        <div style="font-weight:800;color:var(--primary-dark);">${escapeHtml(u.mascot.name)}</div>
                        <span class="badge badge-blue">Trạng thái: ${escapeHtml(u.mascot.state)}</span>
                    </div>
               </div>`
            : `<a href="/pages/profile.html?onboarding=1" class="btn btn-sm btn-primary">Chọn linh vật ngay</a>`;

        const streakAlert = data.streak_warning
            ? `<div class="alert alert-warning">⚠️ Chuỗi Streak ${s.current_streak} ngày của bạn cần được duy trì hôm nay! Hãy hoàn thành 1 bài học hoặc Daily Review ngay.</div>`
            : "";

        const continueHtml = data.continue_lesson
            ? `<div class="card-white">
                    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px;">
                        <div>
                            <span class="badge badge-blue">${escapeHtml(data.continue_lesson.level_code)} • ${escapeHtml(data.continue_lesson.topic_title_vi)}</span>
                            <h3 style="margin:8px 0 4px;">${escapeHtml(data.continue_lesson.title)}</h3>
                            <p class="text-muted" style="margin-bottom:8px;">${escapeHtml(data.continue_lesson.description || "")}</p>
                            <div class="progress-track" style="max-width:260px;">
                                <div class="progress-fill" style="width:${data.continue_lesson.completion_percentage}%"></div>
                            </div>
                        </div>
                        <a href="/pages/lesson.html?id=${data.continue_lesson.id}" class="btn btn-primary">Tiếp tục học →</a>
                    </div>
               </div>`
            : `<div class="empty-box">Bạn đã hoàn thành tất cả bài học hiện có!</div>`;

        const levelsHtml = data.levels
            .map(
                (lvl) => `
                <div class="card card-interactive">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <strong style="font-size:1.1rem;color:var(--primary-dark);">${escapeHtml(lvl.code)} – ${escapeHtml(lvl.name)}</strong>
                        <span class="badge ${lvl.is_unlocked ? "badge-success" : "badge-muted"}">${lvl.is_unlocked ? "Đã mở" : "🔒 Khóa"}</span>
                    </div>
                    <p class="text-muted" style="font-size:0.86rem;min-height:40px;">${escapeHtml(lvl.description || "")}</p>
                    <div style="display:flex;justify-content:space-between;font-size:0.84rem;margin-bottom:6px;">
                        <span>${lvl.completed_lessons}/${lvl.total_lessons} bài</span>
                        <strong>${lvl.completion_pct}%</strong>
                    </div>
                    <div class="progress-track"><div class="progress-fill" style="width:${lvl.completion_pct}%"></div></div>
                </div>`
            )
            .join("");

        const recHtml = data.recommended_lessons
            .map(
                (l) => `
                <div class="card-white" style="display:flex;justify-content:space-between;align-items:center;gap:12px;">
                    <div>
                        <span class="badge badge-blue">${escapeHtml(l.level_code)}</span>
                        <div style="font-weight:700;margin-top:4px;">${escapeHtml(l.title)}</div>
                        <small class="text-muted">+${l.xp_reward} XP • ~${l.estimated_minutes} phút</small>
                    </div>
                    <a href="/pages/lesson.html?id=${l.id}" class="btn btn-sm btn-secondary">Học</a>
                </div>`
            )
            .join("");

        const badgesHtml = data.achievements
            .map(
                (b) => `
                <div style="padding:10px;border-radius:12px;border:1px solid var(--border-color);background:${b.unlocked ? "#ECFDF5" : "#F8FAFC"};opacity:${b.unlocked ? 1 : 0.6};">
                    <div style="font-weight:700;font-size:0.88rem;">${b.unlocked ? "🏅" : "🔒"} ${escapeHtml(b.title)}</div>
                    <small class="text-muted">${escapeHtml(b.description)}</small>
                </div>`
            )
            .join("");

        const activityRows = data.recent_activities
            .slice(-7)
            .map(
                (a) => `
                <div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--border-color);font-size:0.88rem;">
                    <span>${escapeHtml(a.activity_date)}</span>
                    <span><strong>+${a.xp_earned} XP</strong> (${a.completed_lessons} bài • ${a.study_minutes} phút)</span>
                </div>`
            )
            .join("");

        const dueReviewHtml =
            data.due_vocab_count > 0
                ? `<div class="alert alert-warning" style="margin-bottom:12px;">Bạn có <strong>${data.due_vocab_count} từ vựng</strong> cần ôn tập hôm nay!</div>
                   <a href="/pages/review.html" class="btn btn-primary btn-sm">Ôn tập Daily Review ngay</a>`
                : `<p class="text-success" style="font-weight:600;">Tuyệt vời! Hôm nay không có từ quá hạn ôn tập.</p>
                   <a href="/pages/vocabulary.html" class="btn btn-outline btn-sm">Luyện Nghe & Điền chữ</a>`;

        const goalPct = Math.min(100, Math.round((s.today_xp / Math.max(1, s.daily_xp_target)) * 100));

        root.innerHTML = `
            ${streakAlert}
            <div class="card" style="margin-bottom:20px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:16px;">
                <div>
                    <h1 class="page-title">Xin chào, ${escapeHtml(u.username)}! 👋</h1>
                    <p class="text-muted" style="margin:4px 0 0;">Trình độ hiện tại: <strong>${escapeHtml(u.current_level)}</strong> • Mục tiêu hôm nay: <strong>${s.today_xp}/${s.daily_xp_target} XP</strong> (${goalPct}%)</p>
                    <div class="progress-track" style="max-width:320px;margin-top:8px;"><div class="progress-fill xp-fill" style="width:${goalPct}%"></div></div>
                </div>
                ${mascotHtml}
            </div>

            <div class="grid-4" style="margin-bottom:22px;">
                <div class="card stat-card"><span class="stat-label">Tổng XP</span><span class="stat-value text-reward">${s.total_xp}</span></div>
                <div class="card stat-card"><span class="stat-label">Chuỗi Streak</span><span class="stat-value text-success">${s.current_streak} ngày</span></div>
                <div class="card stat-card"><span class="stat-label">Bài hoàn thành</span><span class="stat-value">${s.completed_lessons}/${s.total_lessons} (${s.course_completion_pct}%)</span></div>
                <div class="card stat-card"><span class="stat-label">Từ đã học & Thời gian</span><span class="stat-value">${s.learned_vocabularies} từ • ${s.total_study_minutes}p</span></div>
            </div>

            <h2 style="font-size:1.2rem;margin-bottom:12px;">Tiếp tục học</h2>
            <div style="margin-bottom:24px;">${continueHtml}</div>

            <h2 style="font-size:1.2rem;margin-bottom:12px;">Lộ trình A1 → B2</h2>
            <div class="grid-4" style="margin-bottom:24px;">${levelsHtml}</div>

            <div class="grid-2" style="margin-bottom:24px;">
                <div class="card">
                    <h3 style="margin-bottom:12px;">Bài học đề xuất</h3>
                    <div style="display:flex;flex-direction:column;gap:10px;">${recHtml || '<p class="text-muted">Chưa có đề xuất mới.</p>'}</div>
                </div>
                <div class="card">
                    <h3 style="margin-bottom:12px;">Từ vựng cần ôn tập & Lịch 7 ngày</h3>
                    ${dueReviewHtml}
                    <div style="margin-top:16px;">${activityRows}</div>
                </div>
            </div>

            <div class="card">
                <h3 style="margin-bottom:12px;">Huy hiệu thành tích</h3>
                <div class="grid-3">${badgesHtml}</div>
            </div>
        `;
    } catch (err) {
        root.innerHTML = `<div class="alert alert-error">Không thể tải Dashboard: ${escapeHtml(err.message)}</div>`;
    }
});
