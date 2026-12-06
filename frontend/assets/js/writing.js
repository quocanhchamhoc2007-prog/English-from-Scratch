document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("writing");
    if (!user) return;

    const preset = document.getElementById("write-prompt-preset");
    const promptInput = document.getElementById("write-prompt");
    const textInput = document.getElementById("write-text");
    const useProEl = document.getElementById("write-use-pro");
    const evalBtn = document.getElementById("write-eval-btn");
    const resultBox = document.getElementById("write-result");

    preset.addEventListener("change", () => {
        promptInput.value = preset.value;
    });

    evalBtn.addEventListener("click", async () => {
        const prompt = promptInput.value.trim();
        const userText = textInput.value.trim();
        if (!prompt || !userText) {
            showToast("Vui lòng nhập đầy đủ đề bài và bài viết của bạn.", "error");
            return;
        }
        evalBtn.disabled = true;
        resultBox.innerHTML = `<div class="loading-box"><div class="spinner"></div>Gemini đang đánh giá Grammar, Vocabulary, Structure & Natural Expression...</div>`;
        try {
            const r = await API.post("/ai/writing/evaluate", {
                prompt,
                user_text: userText,
                use_pro_model: useProEl.checked,
            });
            setMascotReaction(r.score >= 80 ? "clap" : "encourage", `Bài viết đạt ${r.score}/100!`);
            resultBox.innerHTML = `
                <div class="card-white">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                        <h3 style="margin:0;">Điểm số: ${r.score}/100</h3>
                        <span class="badge badge-reward">+${r.xp_awarded} XP</span>
                    </div>
                    <div style="margin:12px 0;padding:10px;background:var(--bg-card);border-radius:10px;">
                        <div><strong>Bài gốc:</strong> ${escapeHtml(r.original_text)}</div>
                        <div style="margin-top:6px;"><strong>Phiên bản đã sửa:</strong> <span class="text-success" style="font-weight:700;">${escapeHtml(r.corrected_text)}</span></div>
                    </div>
                    <p><strong>Nhận xét & Giải thích tiếng Việt:</strong> ${escapeHtml(r.explanation_vi)}</p>
                    ${
                        r.errors.length
                            ? `<div><strong>Các lỗi cần lưu ý:</strong>${r.errors
                                  .map(
                                      (e) => `
                                <div class="alert alert-warning" style="margin-top:8px;">
                                    <span class="badge badge-error">${escapeHtml(e.category)}</span>
                                    <strong> "${escapeHtml(e.original)}" → "${escapeHtml(e.correction)}"</strong>
                                    <div>${escapeHtml(e.explanation_vi)}</div>
                                </div>`
                                  )
                                  .join("")}</div>`
                            : `<div class="alert alert-success">Không phát hiện lỗi ngữ pháp nghiêm trọng!</div>`
                    }
                    ${
                        r.suggestions.length
                            ? `<div style="margin-top:10px;"><strong>Gợi ý cải thiện:</strong><ul>${r.suggestions
                                  .map((s) => `<li>${escapeHtml(s)}</li>`)
                                  .join("")}</ul></div>`
                            : ""
                    }
                </div>`;
        } catch (err) {
            resultBox.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        } finally {
            evalBtn.disabled = false;
        }
    });
});
