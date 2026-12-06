document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("listening");
    if (!user) return;

    const selectEl = document.getElementById("listen-lesson-select");
    const root = document.getElementById("listening-page-root");

    try {
        const topics = await API.get("/topics");
        const unlockedTopics = topics.filter((t) => t.is_unlocked);
        let lessonOptions = [];
        for (const t of unlockedTopics.slice(0, 12)) {
            const detail = await API.get(`/topics/${t.id}`);
            detail.lessons.forEach((l) => {
                if (l.is_unlocked) {
                    lessonOptions.push({ id: l.id, label: `${t.level_code} • ${t.title_vi}: ${l.title}` });
                }
            });
        }

        if (!lessonOptions.length) {
            root.innerHTML = `<div class="empty-box">Chưa có bài học nào được mở khóa.</div>`;
            return;
        }

        selectEl.innerHTML = lessonOptions
            .map((opt) => `<option value="${opt.id}">${escapeHtml(opt.label)}</option>`)
            .join("");

        async function loadLessonListening(lessonId) {
            root.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải câu hỏi Listening...</div>`;
            try {
                const detail = await API.get(`/lessons/${lessonId}`);
                const qs = detail.questions_by_skill.LISTENING || [];
                if (!qs.length) {
                    root.innerHTML = `<div class="empty-box">Bài học này chưa có câu hỏi Listening. Hãy chọn bài khác ở danh sách trên.</div>`;
                    return;
                }

                root.innerHTML = `
                    <form id="listening-quiz-form" style="display:flex;flex-direction:column;gap:14px;">
                        ${qs
                            .map(
                                (q, idx) => `
                            <div class="card">
                                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px;">
                                    <span class="badge badge-blue">Câu ${idx + 1} • ${escapeHtml(q.question_type)}</span>
                                    <div style="display:flex;gap:8px;">
                                        <button type="button" class="btn btn-sm btn-outline ls-play" data-qid="${q.id}" data-rate="1.0">🔊 Nghe 1.0x</button>
                                        <button type="button" class="btn btn-sm btn-outline ls-play" data-qid="${q.id}" data-rate="0.7">🐢 Nghe 0.7x</button>
                                    </div>
                                </div>
                                <p style="font-weight:600;margin-bottom:10px;">${escapeHtml(q.question_content.replace(/"[^"]+"/g, '"[🎧 Bấm Nghe để nghe đoạn hội thoại/câu]"'))}</p>
                                ${
                                    q.options_json && q.options_json.length
                                        ? q.options_json
                                              .map(
                                                  (opt) => `
                                            <label style="display:flex;align-items:center;gap:8px;padding:10px;background:var(--bg-main);border-radius:10px;margin-bottom:6px;cursor:pointer;">
                                                <input type="radio" name="lq_${q.id}" value="${escapeHtml(opt)}" required>
                                                <span>${escapeHtml(opt)}</span>
                                            </label>`
                                              )
                                              .join("")
                                        : `<input type="text" class="form-control" name="lq_${q.id}" placeholder="Điền từ còn thiếu..." required>`
                                }
                            </div>`
                            )
                            .join("")}
                        <button type="submit" class="btn btn-primary">Nộp bài & Xem Transcript chi tiết</button>
                    </form>
                    <div id="listening-quiz-result" style="margin-top:18px;"></div>
                `;

                root.querySelectorAll(".ls-play").forEach((btn) => {
                    btn.addEventListener("click", () => {
                        const qid = btn.dataset.qid;
                        const rate = parseFloat(btn.dataset.rate);
                        const q = qs.find((item) => String(item.id) === String(qid));
                        const spoken = q ? (q.question_content.match(/"([^"]+)"/)?.[1] || q.question_content) : "";
                        playAudioSource(`/api/questions/${qid}/audio`, rate, spoken);
                    });
                });

                document.getElementById("listening-quiz-form").addEventListener("submit", async (e) => {
                    e.preventDefault();
                    const form = e.target;
                    const answers = qs.map((q) => ({
                        question_id: q.id,
                        answer: form.elements[`lq_${q.id}`].value.trim(),
                    }));
                    try {
                        const res = await API.post("/quiz/submit", {
                            lesson_id: Number(lessonId),
                            quiz_type: "LISTENING",
                            answers,
                        });
                        setMascotReaction(res.score >= 60 ? "clap" : "encourage", `Listening: ${res.score}%!`);
                        document.getElementById("listening-quiz-result").innerHTML = `
                            <div class="card-white">
                                <h3>Kết quả: ${res.correct_answers}/${res.total_questions} câu đúng (${res.score}%) • +${res.xp_awarded} XP</h3>
                                ${res.reviews
                                    .map(
                                        (r) => `
                                    <div class="alert ${r.is_correct ? "alert-success" : "alert-error"}" style="margin-top:10px;">
                                        <div><strong>Transcript:</strong> ${escapeHtml(r.question_content)}</div>
                                        <div>Đáp án của bạn: <strong>${escapeHtml(r.user_answer)}</strong> | Đúng: <strong>${escapeHtml(r.correct_answer)}</strong></div>
                                        ${r.explanation ? `<div><small>${escapeHtml(r.explanation)}</small></div>` : ""}
                                    </div>`
                                    )
                                    .join("")}
                            </div>`;
                    } catch (err) {
                        showToast(err.message, "error");
                    }
                });
            } catch (err) {
                root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
            }
        }

        selectEl.addEventListener("change", () => loadLessonListening(selectEl.value));
        await loadLessonListening(selectEl.value);
    } catch (err) {
        root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    }
});
