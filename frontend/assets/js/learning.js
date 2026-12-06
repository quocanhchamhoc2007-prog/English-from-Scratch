document.addEventListener("DOMContentLoaded", async () => {
    const isLessonPage = window.location.pathname.includes("lesson.html");
    const user = await initAppShell(isLessonPage ? "learning-path" : "learning-path");
    if (!user) return;

    if (isLessonPage) {
        await initLessonWorkspace();
    } else {
        await initLearningPath();
    }
});

async function initLearningPath() {
    const tabsEl = document.getElementById("levels-tabs");
    const gridEl = document.getElementById("topics-grid");
    const panelEl = document.getElementById("topic-lessons-panel");

    try {
        const levels = await API.get("/levels");
        let activeLevel = levels.find((l) => l.is_unlocked)?.code || "A1";

        const renderTabs = () => {
            tabsEl.innerHTML = levels
                .map(
                    (lvl) => `
                    <button type="button" class="level-tab ${lvl.code === activeLevel ? "active" : ""} ${lvl.is_unlocked ? "" : "locked"}" data-code="${escapeHtml(lvl.code)}">
                        <span>${lvl.is_unlocked ? "📘" : "🔒"} ${escapeHtml(lvl.code)} – ${escapeHtml(lvl.name)}</span>
                        <span class="badge badge-reward">${lvl.completion_pct}%</span>
                    </button>`
                )
                .join("");

            tabsEl.querySelectorAll(".level-tab").forEach((btn) => {
                btn.addEventListener("click", () => {
                    activeLevel = btn.dataset.code;
                    panelEl.classList.add("hidden");
                    renderTabs();
                    loadTopics(activeLevel);
                });
            });
        };

        const loadTopics = async (code) => {
            gridEl.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải chủ đề ${escapeHtml(code)}...</div>`;
            const topics = await API.get(`/topics?level_code=${encodeURIComponent(code)}`);
            if (!topics.length) {
                gridEl.innerHTML = `<div class="empty-box">Chưa có chủ đề nào ở cấp độ này.</div>`;
                return;
            }
            gridEl.innerHTML = topics
                .map(
                    (t) => `
                    <div class="card card-interactive topic-card ${t.is_unlocked ? "" : "locked"}">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                            <span class="badge badge-blue">Chủ đề #${t.order_index}</span>
                            <span class="badge ${t.is_unlocked ? "badge-success" : "badge-muted"}">${t.is_unlocked ? `${t.completed_lessons}/${t.total_lessons} bài` : "🔒 Chưa mở"}</span>
                        </div>
                        <h3 style="margin-bottom:4px;">${escapeHtml(t.title)}</h3>
                        <p style="font-weight:600;color:var(--primary-blue);margin-bottom:6px;">${escapeHtml(t.title_vi)}</p>
                        <p class="text-muted" style="font-size:0.86rem;min-height:40px;">${escapeHtml(t.description || "")}</p>
                        <div class="progress-track" style="margin-bottom:12px;">
                            <div class="progress-fill" style="width:${t.completion_pct}%"></div>
                        </div>
                        <button type="button" class="btn ${t.is_unlocked ? "btn-secondary" : "btn-outline"} btn-sm view-topic-btn" data-id="${t.id}" ${t.is_unlocked ? "" : "disabled"}>
                            ${t.is_unlocked ? "Xem bài học" : "Hoàn thành cấp trước để mở"}
                        </button>
                    </div>`
                )
                .join("");

            gridEl.querySelectorAll(".view-topic-btn").forEach((btn) => {
                btn.addEventListener("click", () => loadTopicDetail(btn.dataset.id));
            });
        };

        const loadTopicDetail = async (topicId) => {
            panelEl.classList.remove("hidden");
            panelEl.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải danh sách bài học...</div>`;
            const detail = await API.get(`/topics/${topicId}`);
            const t = detail.topic;
            panelEl.innerHTML = `
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px;">
                    <div>
                        <span class="badge badge-blue">${escapeHtml(t.level_code)}</span>
                        <h2 style="margin:6px 0 0;">${escapeHtml(t.title)} – ${escapeHtml(t.title_vi)}</h2>
                    </div>
                    <button type="button" class="btn btn-sm btn-outline" id="close-topic-panel">Đóng</button>
                </div>
                <div style="display:flex;flex-direction:column;gap:10px;">
                    ${detail.lessons
                        .map(
                            (l) => `
                        <div class="card" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;">
                            <div>
                                <div style="font-weight:700;">Bài ${l.order_index}: ${escapeHtml(l.title)}</div>
                                <small class="text-muted">${escapeHtml(l.description || "")} • ~${l.estimated_minutes} phút • +${l.xp_reward} XP</small>
                            </div>
                            <div style="display:flex;align-items:center;gap:8px;">
                                <span class="badge ${l.status === "COMPLETED" ? "badge-success" : "badge-muted"}">${escapeHtml(l.status)}</span>
                                ${
                                    l.is_unlocked
                                        ? `<a href="/pages/lesson.html?id=${l.id}" class="btn btn-sm btn-primary">${l.status === "COMPLETED" ? "Ôn lại" : "Bắt đầu học"}</a>`
                                        : `<button type="button" class="btn btn-sm btn-outline" disabled>🔒 Khóa</button>`
                                }
                            </div>
                        </div>`
                        )
                        .join("")}
                </div>
            `;
            document.getElementById("close-topic-panel").addEventListener("click", () => panelEl.classList.add("hidden"));
            panelEl.scrollIntoView({ behavior: "smooth" });
        };

        renderTabs();
        await loadTopics(activeLevel);
    } catch (err) {
        gridEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    }
}

async function initLessonWorkspace() {
    const root = document.getElementById("lesson-root");
    const params = new URLSearchParams(window.location.search);
    const lessonId = params.get("id") || "1";

    try {
        await API.post(`/lessons/${lessonId}/start`);
        const data = await API.get(`/lessons/${lessonId}`);
        const l = data.lesson;

        const vocabCards = data.vocabularies
            .map(
                (v) => `
                <div class="card-white">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
                        <img src="${escapeHtml(v.image_url)}" alt="${escapeHtml(v.word)}" class="vocab-img">
                        <div style="flex:1;min-width:0;">
                            <div style="font-size:1.15rem;font-weight:800;color:var(--primary-dark);">${escapeHtml(v.word)}</div>
                            <div class="text-muted">${escapeHtml(v.ipa)} • <span class="badge badge-blue">${escapeHtml(v.part_of_speech)}</span></div>
                            <div style="font-weight:700;margin-top:4px;">${escapeHtml(v.meaning_vi)}</div>
                        </div>
                    </div>
                    <div style="display:flex;gap:8px;margin:10px 0;">
                        <button type="button" class="btn btn-sm btn-outline speak-vocab-btn" data-word="${escapeHtml(v.word)}" data-url="${escapeHtml(v.audio_url || "")}" data-rate="1.0">🔊 1.0x</button>
                        <button type="button" class="btn btn-sm btn-outline speak-vocab-btn" data-word="${escapeHtml(v.word)}" data-url="${escapeHtml(v.audio_url || "")}" data-rate="0.6">🐢 0.6x</button>
                    </div>
                    ${(v.examples || []).map((ex) => `<div style="font-size:0.88rem;background:var(--bg-card);padding:8px;border-radius:8px;margin-top:6px;"><div><strong>${escapeHtml(ex.sentence_en)}</strong></div><div class="text-muted">${escapeHtml(ex.sentence_vi)}</div></div>`).join("")}
                </div>`
            )
            .join("");

        const listeningQs = data.questions_by_skill.LISTENING || [];
        const speakingQs = data.questions_by_skill.SPEAKING || [];
        const writingQs = data.questions_by_skill.WRITING || [];

        root.innerHTML = `
            <div class="page-header">
                <div>
                    <a href="/pages/learning-path.html" style="font-size:0.9rem;">← Quay lại Lộ trình</a>
                    <h1 class="page-title" style="margin-top:6px;">${escapeHtml(l.title)}</h1>
                    <span class="badge badge-blue">${escapeHtml(data.level_code)} • ${escapeHtml(data.topic_title_vi)}</span>
                    <span class="badge badge-reward">+${l.xp_reward} XP</span>
                </div>
                <button type="button" id="complete-lesson-btn" class="btn btn-success">✓ Hoàn thành bài học (+${l.xp_reward} XP)</button>
            </div>
            <div id="lesson-complete-banner"></div>

            <div class="tabs">
                <button type="button" class="tab-btn active" data-tab="tab-vocab">1. Vocabulary (${data.vocabularies.length})</button>
                <button type="button" class="tab-btn" data-tab="tab-listen">2. Listening (${listeningQs.length})</button>
                <button type="button" class="tab-btn" data-tab="tab-speak">3. Speaking (${speakingQs.length})</button>
                <button type="button" class="tab-btn" data-tab="tab-write">4. Writing (${writingQs.length})</button>
            </div>

            <div id="tab-vocab" class="tab-pane">
                <div class="vocab-grid">${vocabCards || '<div class="empty-box">Chưa có từ vựng cho bài này.</div>'}</div>
            </div>

            <div id="tab-listen" class="tab-pane hidden">
                <div id="listening-section"></div>
            </div>

            <div id="tab-speak" class="tab-pane hidden">
                <div id="speaking-section"></div>
            </div>

            <div id="tab-write" class="tab-pane hidden">
                <div id="writing-section"></div>
            </div>
        `;

        // Tab switching
        root.querySelectorAll(".tab-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                root.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
                root.querySelectorAll(".tab-pane").forEach((p) => p.classList.add("hidden"));
                btn.classList.add("active");
                document.getElementById(btn.dataset.tab).classList.remove("hidden");
            });
        });

        // Audio buttons
        root.querySelectorAll(".speak-vocab-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                playAudioSource(btn.dataset.url, parseFloat(btn.dataset.rate), btn.dataset.word);
            });
        });

        renderLessonListening(l.id, listeningQs);
        renderLessonSpeaking(l.id, speakingQs);
        renderLessonWriting(l.id, writingQs);

        document.getElementById("complete-lesson-btn").addEventListener("click", async () => {
            const btn = document.getElementById("complete-lesson-btn");
            btn.disabled = true;
            try {
                const res = await API.post(`/lessons/${l.id}/complete`, {
                    study_minutes: l.estimated_minutes || 10,
                    completion_percentage: 100,
                });
                document.getElementById("hdr-xp").textContent = res.total_xp;
                document.getElementById("hdr-streak").textContent = res.current_streak;
                setMascotReaction("happy", "Xuất sắc! Bạn đã hoàn thành bài học!");
                document.getElementById("lesson-complete-banner").innerHTML = `
                    <div class="alert alert-success">
                        🎉 ${escapeHtml(res.message)}
                        ${res.next_level_unlocked ? `<strong> Đã mở khóa cấp độ ${escapeHtml(res.next_level_unlocked)}!</strong>` : ""}
                        ${res.newly_unlocked_achievements.length ? `<div>🏅 Huy hiệu mới: ${res.newly_unlocked_achievements.map(escapeHtml).join(", ")}</div>` : ""}
                    </div>`;
                showToast(res.message, "success");
            } catch (err) {
                showToast(err.message, "error");
            } finally {
                btn.disabled = false;
            }
        });
    } catch (err) {
        root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    }
}

function renderLessonListening(lessonId, questions) {
    const box = document.getElementById("listening-section");
    if (!questions.length) {
        box.innerHTML = `<div class="empty-box">Chưa có câu hỏi Listening cho bài này.</div>`;
        return;
    }
    box.innerHTML = `
        <form id="lesson-listen-form" style="display:flex;flex-direction:column;gap:14px;">
            ${questions
                .map(
                    (q, idx) => `
                <div class="card">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px;">
                        <strong>Câu ${idx + 1} (${escapeHtml(q.question_type)})</strong>
                        <div style="display:flex;gap:6px;">
                            <button type="button" class="btn btn-sm btn-outline q-play-btn" data-qid="${q.id}" data-rate="1.0">🔊 Nghe 1.0x</button>
                            <button type="button" class="btn btn-sm btn-outline q-play-btn" data-qid="${q.id}" data-rate="0.7">🐢 Nghe chậm</button>
                        </div>
                    </div>
                    <p style="margin-bottom:10px;">${escapeHtml(q.question_content.replace(/"[^"]+"/g, '"[🎧 Bấm Nghe để nghe nội dung]"'))}</p>
                    ${
                        q.options_json && q.options_json.length
                            ? q.options_json
                                  .map(
                                      (opt) => `
                                <label style="display:flex;align-items:center;gap:8px;padding:8px;background:var(--bg-main);border-radius:8px;margin-bottom:6px;cursor:pointer;">
                                    <input type="radio" name="q_${q.id}" value="${escapeHtml(opt)}" required>
                                    <span>${escapeHtml(opt)}</span>
                                </label>`
                                  )
                                  .join("")
                            : `<input type="text" class="form-control" name="q_${q.id}" placeholder="Nhập từ còn thiếu..." required>`
                    }
                </div>`
                )
                .join("")}
            <button type="submit" class="btn btn-primary">Nộp bài Listening & Xem Transcript</button>
        </form>
        <div id="lesson-listen-result" style="margin-top:16px;"></div>
    `;

    box.querySelectorAll(".q-play-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            const qid = btn.dataset.qid;
            const rate = parseFloat(btn.dataset.rate);
            const q = questions.find((item) => String(item.id) === String(qid));
            const spoken = q ? (q.question_content.match(/"([^"]+)"/)?.[1] || q.question_content) : "";
            playAudioSource(`/api/questions/${qid}/audio`, rate, spoken);
        });
    });

    document.getElementById("lesson-listen-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const form = e.target;
        const answers = questions.map((q) => {
            const field = form.elements[`q_${q.id}`];
            return { question_id: q.id, answer: field ? field.value.trim() : "" };
        });
        try {
            const res = await API.post("/quiz/submit", { lesson_id: lessonId, quiz_type: "LISTENING", answers });
            setMascotReaction(res.score >= 60 ? "clap" : "encourage", `Bạn đạt ${res.score}% bài Listening!`);
            document.getElementById("lesson-listen-result").innerHTML = `
                <div class="card-white">
                    <h3>Kết quả: ${res.correct_answers}/${res.total_questions} câu đúng (${res.score}%) • +${res.xp_awarded} XP</h3>
                    ${res.reviews
                        .map(
                            (r) => `
                        <div class="alert ${r.is_correct ? "alert-success" : "alert-error"}" style="margin-top:10px;">
                            <div><strong>Transcript / Câu hỏi:</strong> ${escapeHtml(r.question_content)}</div>
                            <div>Bạn chọn: <strong>${escapeHtml(r.user_answer)}</strong> | Đáp án đúng: <strong>${escapeHtml(r.correct_answer)}</strong></div>
                            ${r.explanation ? `<div><small>Giải thích: ${escapeHtml(r.explanation)}</small></div>` : ""}
                        </div>`
                        )
                        .join("")}
                </div>`;
        } catch (err) {
            showToast(err.message, "error");
        }
    });
}

function renderLessonSpeaking(lessonId, questions) {
    const box = document.getElementById("speaking-section");
    if (!questions.length) {
        box.innerHTML = `<div class="empty-box">Chưa có bài tập Speaking cho bài này.</div>`;
        return;
    }
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    box.innerHTML = questions
        .map(
            (q, idx) => `
        <div class="card" style="margin-bottom:14px;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                <strong>Bài nói ${idx + 1} (${escapeHtml(q.question_type)})</strong>
                <button type="button" class="btn btn-sm btn-outline sp-sample-btn" data-text="${escapeHtml(q.correct_answer || q.question_content)}">🔊 Nghe mẫu</button>
            </div>
            <p style="font-size:1.05rem;font-weight:700;margin:10px 0;">${escapeHtml(q.question_content)}</p>
            <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
                <button type="button" class="btn btn-sm btn-primary sp-rec-btn" data-qid="${q.id}" ${SpeechRec ? "" : "disabled"}>🎙️ Ghi âm giọng nói</button>
                ${SpeechRec ? "" : '<span class="badge badge-reward">Trình duyệt không hỗ trợ mic — hãy nhập câu bạn đọc vào ô dưới</span>'}
            </div>
            <textarea id="sp-text-${q.id}" class="form-control" rows="2" placeholder="Văn bản nhận diện giọng nói hoặc câu bạn đã đọc..."></textarea>
            <button type="button" class="btn btn-secondary btn-sm sp-eval-btn" data-qid="${q.id}" data-expected="${escapeHtml(q.correct_answer || q.question_content)}" style="margin-top:10px;">🤖 Gửi Gemini đánh giá</button>
            <div id="sp-result-${q.id}" style="margin-top:10px;"></div>
        </div>`
        )
        .join("");

    box.querySelectorAll(".sp-sample-btn").forEach((b) => {
        b.addEventListener("click", () => speakText(b.dataset.text, 0.95));
    });
    box.querySelectorAll(".sp-rec-btn").forEach((b) => {
        b.addEventListener("click", () => {
            const rec = new SpeechRec();
            rec.lang = "en-US";
            rec.interimResults = false;
            b.textContent = "⏺️ Đang nghe...";
            rec.onresult = (ev) => {
                document.getElementById(`sp-text-${b.dataset.qid}`).value = ev.results[0][0].transcript;
                b.textContent = "🎙️ Ghi âm lại";
            };
            rec.onerror = () => {
                b.textContent = "🎙️ Ghi âm giọng nói";
                showToast("Không nhận diện được giọng nói, bạn có thể nhập tay.", "error");
            };
            rec.start();
        });
    });
    box.querySelectorAll(".sp-eval-btn").forEach((b) => {
        b.addEventListener("click", async () => {
            const qid = Number(b.dataset.qid);
            const recognized = document.getElementById(`sp-text-${qid}`).value.trim();
            const resBox = document.getElementById(`sp-result-${qid}`);
            if (!recognized) {
                showToast("Vui lòng ghi âm hoặc nhập câu trả lời trước.", "error");
                return;
            }
            b.disabled = true;
            resBox.innerHTML = `<div class="loading-box"><div class="spinner"></div>Gemini đang phân tích bài nói...</div>`;
            try {
                const r = await API.post("/ai/speaking/evaluate", {
                    expected_text: b.dataset.expected,
                    recognized_text: recognized,
                    lesson_id: lessonId,
                    question_id: qid,
                });
                setMascotReaction(r.score >= 70 ? "clap" : "encourage", `Điểm nói: ${r.score}/100!`);
                resBox.innerHTML = `
                    <div class="card-white">
                        <strong>Điểm: ${r.score}/100 • Khớp: ${r.match_percentage}% • +${r.xp_awarded} XP</strong>
                        <p style="margin:8px 0;">${escapeHtml(r.feedback_vi)}</p>
                        ${r.missing_words.length ? `<div><small>Từ bị thiếu: ${r.missing_words.map(escapeHtml).join(", ")}</small></div>` : ""}
                        ${r.extra_words.length ? `<div><small>Từ bị thừa: ${r.extra_words.map(escapeHtml).join(", ")}</small></div>` : ""}
                        ${r.natural_suggestions.length ? `<div><small>Gợi ý tự nhiên hơn: ${r.natural_suggestions.map(escapeHtml).join(" | ")}</small></div>` : ""}
                    </div>`;
            } catch (err) {
                resBox.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
            } finally {
                b.disabled = false;
            }
        });
    });
}

function renderLessonWriting(lessonId, questions) {
    const box = document.getElementById("writing-section");
    if (!questions.length) {
        box.innerHTML = `<div class="empty-box">Chưa có bài tập Writing cho bài này.</div>`;
        return;
    }
    box.innerHTML = questions
        .map(
            (q, idx) => `
        <div class="card" style="margin-bottom:14px;">
            <strong>Bài viết ${idx + 1} (${escapeHtml(q.question_type)})</strong>
            <p style="margin:8px 0;font-weight:600;">${escapeHtml(q.question_content)}</p>
            <textarea id="wr-text-${q.id}" class="form-control" rows="3" placeholder="Viết câu trả lời tiếng Anh của bạn tại đây..."></textarea>
            <button type="button" class="btn btn-primary btn-sm wr-eval-btn" data-qid="${q.id}" data-prompt="${escapeHtml(q.question_content)}" style="margin-top:10px;">🤖 Chấm bài với Gemini</button>
            <div id="wr-result-${q.id}" style="margin-top:10px;"></div>
        </div>`
        )
        .join("");

    box.querySelectorAll(".wr-eval-btn").forEach((b) => {
        b.addEventListener("click", async () => {
            const qid = Number(b.dataset.qid);
            const userText = document.getElementById(`wr-text-${qid}`).value.trim();
            const resBox = document.getElementById(`wr-result-${qid}`);
            if (!userText) {
                showToast("Vui lòng nhập bài viết trước khi chấm.", "error");
                return;
            }
            b.disabled = true;
            resBox.innerHTML = `<div class="loading-box"><div class="spinner"></div>Gemini đang chấm bài viết...</div>`;
            try {
                const r = await API.post("/ai/writing/evaluate", {
                    prompt: b.dataset.prompt,
                    user_text: userText,
                    lesson_id: lessonId,
                    question_id: qid,
                });
                setMascotReaction(r.score >= 70 ? "clap" : "encourage", `Điểm viết: ${r.score}/100!`);
                resBox.innerHTML = `
                    <div class="card-white">
                        <strong>Điểm: ${r.score}/100 • +${r.xp_awarded} XP</strong>
                        <p style="margin:8px 0;"><strong>Phiên bản chuẩn hơn:</strong> <span class="text-success">${escapeHtml(r.corrected_text)}</span></p>
                        <p>${escapeHtml(r.explanation_vi)}</p>
                        ${r.errors.map((e) => `<div class="alert alert-warning" style="margin:6px 0;"><strong>${escapeHtml(e.category)}:</strong> "${escapeHtml(e.original)}" → "${escapeHtml(e.correction)}" — ${escapeHtml(e.explanation_vi)}</div>`).join("")}
                    </div>`;
            } catch (err) {
                resBox.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
            } finally {
                b.disabled = false;
            }
        });
    });
}
