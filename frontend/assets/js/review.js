document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("review");
    if (!user) return;

    const root = document.getElementById("daily-review-root");
    try {
        const data = await API.get("/review/daily");
        if (!data.items.length) {
            root.innerHTML = `
                <div class="card" style="text-align:center;max-width:560px;margin:0 auto;">
                    <h2>🎉 Hoàn thành xuất sắc!</h2>
                    <p>${escapeHtml(data.message)}</p>
                    <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:16px;">
                        <a href="/pages/learning-path.html" class="btn btn-primary">Bắt đầu bài học mới</a>
                        <a href="/pages/flashcard.html" class="btn btn-outline">Ôn tập Flashcard 3D</a>
                    </div>
                </div>`;
            return;
        }

        root.innerHTML = `
            <div class="card" style="margin-bottom:18px;">
                <p style="margin:0;">📅 Ngày ôn tập: <strong>${escapeHtml(data.date)}</strong> • Số từ đến hạn: <strong>${data.due_count} từ</strong> (ưu tiên từ hay sai trước).</p>
            </div>
            <form id="daily-review-form" style="display:flex;flex-direction:column;gap:14px;">
                ${data.items
                    .map(
                        (v, idx) => `
                    <div class="card-white">
                        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                            <div>
                                <span class="badge badge-blue">#${idx + 1} • Mức thành thạo ${v.mastery_level}/5</span>
                                ${v.wrong_count > 0 ? `<span class="badge badge-error">Sai ${v.wrong_count} lần</span>` : ""}
                            </div>
                            <button type="button" class="btn btn-sm btn-outline dr-play" data-word="${escapeHtml(v.word)}" data-url="${escapeHtml(v.audio_url || "")}">🔊 Nghe phát âm</button>
                        </div>
                        <div style="margin:10px 0;">
                            <strong>Nghĩa tiếng Việt:</strong> ${escapeHtml(v.meaning_vi)} (${escapeHtml(v.part_of_speech)})
                        </div>
                        <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
                            <input type="text" class="form-control" style="max-width:300px;" name="word_${v.id}" placeholder="Gõ lại từ tiếng Anh (hoặc bỏ trống để chọn Đã thuộc)">
                            <label style="display:flex;align-items:center;gap:6px;cursor:pointer;">
                                <input type="checkbox" name="known_${v.id}" checked> Đã thuộc từ này
                            </label>
                        </div>
                    </div>`
                    )
                    .join("")}
                <button type="submit" class="btn btn-primary">Nộp bài Daily Review (+10 XP)</button>
            </form>
            <div id="daily-review-result" style="margin-top:18px;"></div>
        `;

        root.querySelectorAll(".dr-play").forEach((b) => {
            b.addEventListener("click", () => playAudioSource(b.dataset.url, 1.0, b.dataset.word));
        });

        document.getElementById("daily-review-form").addEventListener("submit", async (e) => {
            e.preventDefault();
            const form = e.target;
            const items = data.items.map((v) => {
                const textVal = form.elements[`word_${v.id}`].value.trim();
                if (textVal) {
                    return { vocabulary_id: v.id, user_input: textVal };
                }
                return { vocabulary_id: v.id, is_known: form.elements[`known_${v.id}`].checked };
            });

            try {
                const res = await API.post("/review/daily/submit", { items });
                setMascotReaction("happy", `Đã ôn ${res.total_reviewed} từ! +${res.xp_awarded} XP`);
                document.getElementById("daily-review-result").innerHTML = `
                    <div class="alert alert-success">
                        🎉 Hoàn thành Daily Review: <strong>${res.correct_count}/${res.total_reviewed} từ đạt</strong> • Nhận <strong>+${res.xp_awarded} XP</strong>. Lịch lặp lại ngắt quãng (1, 2, 4, 7, 14, 30 ngày) đã được cập nhật!
                    </div>`;
            } catch (err) {
                showToast(err.message, "error");
            }
        });
    } catch (err) {
        root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    }
});
