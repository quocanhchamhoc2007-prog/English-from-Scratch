document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("speaking");
    if (!user) return;

    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recBtn = document.getElementById("speak-record-btn");
    const noteEl = document.getElementById("speech-support-note");
    const expectedEl = document.getElementById("speak-expected");
    const recognizedEl = document.getElementById("speak-recognized");
    const evalBtn = document.getElementById("speak-eval-btn");
    const evalResult = document.getElementById("speak-eval-result");

    if (!SpeechRec) {
        recBtn.disabled = true;
        noteEl.textContent = "Trình duyệt hiện tại không hỗ trợ SpeechRecognition API. Bạn có thể tự nhập câu đã đọc vào ô bên dưới để AI phân tích.";
    } else {
        noteEl.textContent = "Hỗ trợ nhận diện giọng nói Web Speech API (en-US). Lưu ý: đánh giá dựa trên văn bản nhận diện.";
        recBtn.addEventListener("click", () => {
            const rec = new SpeechRec();
            rec.lang = "en-US";
            rec.interimResults = false;
            recBtn.textContent = "⏺️ Đang lắng nghe...";
            rec.onresult = (ev) => {
                recognizedEl.value = ev.results[0][0].transcript;
                recBtn.textContent = "🎙️ Ghi âm lại";
            };
            rec.onerror = () => {
                recBtn.textContent = "🎙️ Bắt đầu nói";
                showToast("Không thu được giọng nói. Vui lòng kiểm tra micro hoặc nhập văn bản.", "error");
            };
            rec.start();
        });
    }

    document.getElementById("speak-play-sample").addEventListener("click", () => speakText(expectedEl.value.trim(), 1.0));
    document.getElementById("speak-play-slow").addEventListener("click", () => speakText(expectedEl.value.trim(), 0.6));

    evalBtn.addEventListener("click", async () => {
        const expected = expectedEl.value.trim();
        const recognized = recognizedEl.value.trim();
        if (!expected || !recognized) {
            showToast("Vui lòng nhập đầy đủ câu mẫu và nội dung nhận diện.", "error");
            return;
        }
        evalBtn.disabled = true;
        evalResult.innerHTML = `<div class="loading-box"><div class="spinner"></div>Gemini đang phân tích câu nói...</div>`;
        try {
            const r = await API.post("/ai/speaking/evaluate", {
                expected_text: expected,
                recognized_text: recognized,
            });
            setMascotReaction(r.score >= 75 ? "clap" : "encourage", `Speaking: ${r.score}/100!`);
            evalResult.innerHTML = `
                <div class="card-white">
                    <strong>Điểm: ${r.score}/100 • Độ khớp: ${r.match_percentage}% • +${r.xp_awarded} XP</strong>
                    <p style="margin:8px 0;">${escapeHtml(r.feedback_vi)}</p>
                    <div><small><strong>Từ bị thiếu:</strong> ${r.missing_words.length ? r.missing_words.map(escapeHtml).join(", ") : "Không có"}</small></div>
                    <div><small><strong>Từ bị thừa:</strong> ${r.extra_words.length ? r.extra_words.map(escapeHtml).join(", ") : "Không có"}</small></div>
                    ${r.grammar_notes.length ? `<div><small><strong>Ngữ pháp:</strong> ${r.grammar_notes.map(escapeHtml).join(" | ")}</small></div>` : ""}
                    ${r.natural_suggestions.length ? `<div><small><strong>Diễn đạt tự nhiên hơn:</strong> ${r.natural_suggestions.map(escapeHtml).join(" | ")}</small></div>` : ""}
                </div>`;
        } catch (err) {
            evalResult.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        } finally {
            evalBtn.disabled = false;
        }
    });

    // AI Conversation Roleplay
    const convHistoryBox = document.getElementById("conv-history");
    const convInput = document.getElementById("conv-input");
    const convSendBtn = document.getElementById("conv-send-btn");
    const history = [];

    convSendBtn.addEventListener("click", async () => {
        const msg = convInput.value.trim();
        if (!msg) return;
        convSendBtn.disabled = true;
        convInput.value = "";
        history.push({ role: "user", content: msg });
        renderChat();

        try {
            const res = await API.post("/ai/conversation", {
                scenario: document.getElementById("conv-scenario").value.trim() || "Daily conversation",
                level: document.getElementById("conv-level").value,
                user_message: msg,
                history: history.slice(0, -1),
            });
            history.push({
                role: "assistant",
                content: res.reply_en,
                vi: res.translation_vi,
                fb: res.feedback_vi,
                tips: res.suggested_replies,
            });
            renderChat();
            speakText(res.reply_en, 1.0);
        } catch (err) {
            showToast(err.message, "error");
        } finally {
            convSendBtn.disabled = false;
        }
    });

    function renderChat() {
        convHistoryBox.innerHTML = history
            .map((m) =>
                m.role === "user"
                    ? `<div style="text-align:right;margin-bottom:8px;"><span class="badge badge-blue">${escapeHtml(m.content)}</span></div>`
                    : `<div style="background:var(--bg-card);padding:10px;border-radius:10px;margin-bottom:10px;">
                            <div><strong>AI:</strong> ${escapeHtml(m.content)}</div>
                            <div class="text-muted" style="font-size:0.84rem;">Dịch: ${escapeHtml(m.vi || "")}</div>
                            <div class="text-success" style="font-size:0.84rem;">Nhận xét: ${escapeHtml(m.fb || "")}</div>
                            ${(m.tips || []).length ? `<div style="margin-top:4px;"><small>Gợi ý đáp lại: ${m.tips.map(escapeHtml).join(" / ")}</small></div>` : ""}
                       </div>`
            )
            .join("");
        convHistoryBox.scrollTop = convHistoryBox.scrollHeight;
    }
});
