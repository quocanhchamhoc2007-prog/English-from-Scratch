document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("vocabulary");
    if (!user) return;

    const topicSelect = document.getElementById("vocab-topic-filter");
    const listGrid = document.getElementById("vocab-list-grid");
    const challengeBox = document.getElementById("listen-fill-box");
    const nextChallengeBtn = document.getElementById("next-challenge-btn");

    let seenIds = [];
    let currentChallenge = null;
    let attemptsLeft = 3;

    try {
        const topics = await API.get("/topics");
        topics.forEach((t) => {
            const opt = document.createElement("option");
            opt.value = t.id;
            opt.textContent = `${t.level_code} – ${t.title_vi} (${t.title})`;
            topicSelect.appendChild(opt);
        });
    } catch (err) {
        showToast(err.message, "error");
    }

    async function loadVocabList() {
        const topicId = topicSelect.value;
        listGrid.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải từ vựng...</div>`;
        try {
            const qs = topicId ? `?topic_id=${topicId}` : "";
            const vocabs = await API.get(`/vocabulary${qs}`);
            if (!vocabs.length) {
                listGrid.innerHTML = `<div class="empty-box">Chưa có từ vựng trong chủ đề này.</div>`;
                return;
            }
            listGrid.innerHTML = vocabs
                .map(
                    (v) => `
                <div class="card-white">
                    <div style="display:flex;gap:12px;align-items:center;">
                        <img src="${escapeHtml(v.image_url)}" alt="${escapeHtml(v.word)}" class="vocab-img">
                        <div style="min-width:0;flex:1;">
                            <div style="font-size:1.15rem;font-weight:800;color:var(--primary-dark);">${escapeHtml(v.word)}</div>
                            <div class="text-muted">${escapeHtml(v.ipa)} • <span class="badge badge-blue">${escapeHtml(v.part_of_speech)}</span></div>
                            <div style="font-weight:700;margin-top:4px;">${escapeHtml(v.meaning_vi)}</div>
                        </div>
                    </div>
                    <div style="display:flex;flex-wrap:wrap;gap:6px;margin:10px 0;">
                        <button type="button" class="btn btn-sm btn-outline v-play" data-word="${escapeHtml(v.word)}" data-url="${escapeHtml(v.audio_url || "")}" data-rate="1.0">🔊 1.0x</button>
                        <button type="button" class="btn btn-sm btn-outline v-play" data-word="${escapeHtml(v.word)}" data-url="${escapeHtml(v.audio_url || "")}" data-rate="0.6">🐢 0.6x</button>
                        <button type="button" class="btn btn-sm ${v.is_known ? "btn-success" : "btn-outline"} v-mark" data-id="${v.id}" data-known="true">${v.is_known ? "✓ Đã thuộc" : "Đánh dấu thuộc"}</button>
                        <button type="button" class="btn btn-sm btn-outline v-mark" data-id="${v.id}" data-known="false">Ôn lại</button>
                    </div>
                    ${
                        v.collocations_json && v.collocations_json.length
                            ? `<div style="margin-bottom:6px;"><small class="text-muted">Collocations: ${v.collocations_json.map(escapeHtml).join(", ")}</small></div>`
                            : ""
                    }
                    ${(v.examples || []).slice(0, 1).map((ex) => `<div style="font-size:0.86rem;background:var(--bg-card);padding:8px;border-radius:8px;"><strong>${escapeHtml(ex.sentence_en)}</strong><div class="text-muted">${escapeHtml(ex.sentence_vi)}</div></div>`).join("")}
                </div>`
                )
                .join("");

            listGrid.querySelectorAll(".v-play").forEach((btn) => {
                btn.addEventListener("click", () => {
                    playAudioSource(btn.dataset.url, parseFloat(btn.dataset.rate), btn.dataset.word);
                });
            });
            listGrid.querySelectorAll(".v-mark").forEach((btn) => {
                btn.addEventListener("click", async () => {
                    try {
                        const res = await API.post(`/vocabulary/${btn.dataset.id}/answer`, {
                            mode: "mark",
                            is_known: btn.dataset.known === "true",
                        });
                        showToast(res.message, res.is_correct ? "success" : "info");
                        loadVocabList();
                    } catch (err) {
                        showToast(err.message, "error");
                    }
                });
            });
        } catch (err) {
            listGrid.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    async function loadListenFillChallenge() {
        const topicId = topicSelect.value;
        challengeBox.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang chuẩn bị thử thách...</div>`;
        try {
            const params = new URLSearchParams();
            if (topicId) params.set("topic_id", topicId);
            if (seenIds.length) params.set("exclude_ids", seenIds.slice(-10).join(","));
            const ch = await API.get(`/vocabulary/listen-fill?${params.toString()}`);
            currentChallenge = ch;
            attemptsLeft = 3;
            seenIds.push(ch.vocabulary_id);

            const slotsHtml = ch.slots
                .map((val, idx) => {
                    if (val === " " || val === "-") {
                        return `<span class="letter-slot separator" data-idx="${idx}" data-fixed="${escapeHtml(val)}">${val === " " ? "•" : "-"}</span>`;
                    }
                    if (val !== null) {
                        return `<input type="text" class="letter-slot hint" value="${escapeHtml(val)}" data-idx="${idx}" readonly>`;
                    }
                    return `<input type="text" class="letter-slot missing" maxlength="1" data-idx="${idx}" aria-label="Chữ cái ${idx + 1}">`;
                })
                .join("");

            challengeBox.innerHTML = `
                <div style="text-align:center;">
                    <div style="margin-bottom:8px;">
                        <span class="badge badge-blue">${escapeHtml(ch.part_of_speech)}</span>
                        <span style="font-weight:700;margin-left:6px;">Gợi ý nghĩa: ${escapeHtml(ch.meaning_vi)}</span>
                    </div>
                    <div style="display:flex;justify-content:center;gap:10px;margin:10px 0;">
                        <button type="button" id="lf-play-normal" class="btn btn-secondary btn-sm">🔊 Nghe phát âm (1.0x)</button>
                        <button type="button" id="lf-play-slow" class="btn btn-outline btn-sm">🐢 Nghe chậm (0.6x)</button>
                    </div>
                    <div id="lf-slots" class="letter-slots">${slotsHtml}</div>
                    <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
                        <button type="button" id="lf-check-btn" class="btn btn-primary">Kiểm tra đáp án</button>
                        <span id="lf-attempts" class="text-muted" style="align-self:center;font-size:0.88rem;">Còn ${attemptsLeft} lần thử</span>
                    </div>
                    <div id="lf-feedback" style="margin-top:14px;"></div>
                </div>
            `;

            // Auto-play audio from backend endpoint (answer is never exposed in HTML!)
            playAudioSource(ch.audio_url, 1.0, null);
            document.getElementById("lf-play-normal").addEventListener("click", () => playAudioSource(ch.audio_url, 1.0, null));
            document.getElementById("lf-play-slow").addEventListener("click", () => playAudioSource(ch.audio_url, 0.6, null));

            const inputs = Array.from(challengeBox.querySelectorAll("input.letter-slot.missing"));
            inputs.forEach((inp, i) => {
                inp.addEventListener("input", () => {
                    inp.value = inp.value.replace(/[^a-zA-Z']/g, "").toUpperCase();
                    if (inp.value && i + 1 < inputs.length) {
                        inputs[i + 1].focus();
                    }
                });
                inp.addEventListener("keydown", (e) => {
                    if (e.key === "Backspace" && !inp.value && i > 0) {
                        inputs[i - 1].focus();
                    } else if (e.key === "Enter") {
                        document.getElementById("lf-check-btn").click();
                    }
                });
            });
            if (inputs.length) inputs[0].focus();

            document.getElementById("lf-check-btn").addEventListener("click", submitListenFill);
        } catch (err) {
            challengeBox.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    async function submitListenFill() {
        if (!currentChallenge) return;
        const slotNodes = Array.from(document.querySelectorAll("#lf-slots .letter-slot"));
        const assembled = slotNodes
            .map((node) => {
                if (node.dataset.fixed !== undefined) return node.dataset.fixed;
                return node.value || "";
            })
            .join("");

        if (assembled.length < currentChallenge.length || slotNodes.some((n) => n.tagName === "INPUT" && !n.value.trim())) {
            showToast("Hãy điền đủ tất cả các ô chữ cái trước khi kiểm tra!", "error");
            return;
        }

        const btn = document.getElementById("lf-check-btn");
        const fb = document.getElementById("lf-feedback");
        btn.disabled = true;
        try {
            const res = await API.post(`/vocabulary/${currentChallenge.vocabulary_id}/answer`, {
                user_input: assembled,
                mode: "listen_fill",
            });

            if (res.is_correct) {
                slotNodes.forEach((n) => {
                    if (n.tagName === "INPUT") n.classList.add("correct");
                });
                playAudioSource(currentChallenge.audio_url, 1.0, res.word);
                setMascotReaction("clap", "Tuyệt vời! Chính xác rồi!");
                fb.innerHTML = `
                    <div class="alert alert-success" style="text-align:left;max-width:560px;margin:0 auto;">
                        <div style="font-size:1.1rem;font-weight:800;">✓ ${escapeHtml(res.word)} ${escapeHtml(res.ipa)} (${escapeHtml(res.part_of_speech)})</div>
                        <div><strong>Nghĩa:</strong> ${escapeHtml(res.meaning_vi)} • <strong>+${res.xp_awarded} XP</strong></div>
                        ${(res.examples || []).slice(0, 1).map((e) => `<div style="margin-top:6px;">Ví dụ: <em>${escapeHtml(e.sentence_en)}</em> — ${escapeHtml(e.sentence_vi)}</div>`).join("")}
                    </div>`;
            } else {
                attemptsLeft -= 1;
                slotNodes.forEach((n) => {
                    if (n.classList.contains("missing")) n.classList.add("wrong");
                });
                setMascotReaction("encourage", "Cố lên! Nghe kỹ lại nhé.");
                document.getElementById("lf-attempts").textContent = `Còn ${Math.max(0, attemptsLeft)} lần thử`;
                if (attemptsLeft <= 0) {
                    fb.innerHTML = `<div class="alert alert-error">Hết lượt thử! Đáp án đúng là: <strong>${escapeHtml(res.word)}</strong> ${escapeHtml(res.ipa)} (${escapeHtml(res.meaning_vi)}). Từ này đã được thêm vào danh sách ôn tập.</div>`;
                } else {
                    btn.disabled = false;
                    fb.innerHTML = `<div class="alert alert-error">Chưa đúng! Hãy nghe lại và sửa các chữ cái chưa chính xác.</div>`;
                }
            }
        } catch (err) {
            btn.disabled = false;
            showToast(err.message, "error");
        }
    }

    topicSelect.addEventListener("change", () => {
        seenIds = [];
        loadVocabList();
        loadListenFillChallenge();
    });
    nextChallengeBtn.addEventListener("click", loadListenFillChallenge);

    await loadVocabList();
    await loadListenFillChallenge();
});
