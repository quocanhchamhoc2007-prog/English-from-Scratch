document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("ai-dictionary");
    if (!user) return;

    const form = document.getElementById("page-dict-form");
    const queryEl = document.getElementById("page-dict-query");
    const dirEl = document.getElementById("page-dict-dir");
    const submitBtn = document.getElementById("page-dict-submit");
    const resultBox = document.getElementById("page-dict-result");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const query = queryEl.value.trim();
        if (!query) return;

        submitBtn.disabled = true;
        resultBox.innerHTML = `<div class="loading-box"><div class="spinner"></div>Gemini AI đang phân tích từ vựng và ngữ cảnh...</div>`;

        try {
            const data = await API.post("/ai/dictionary", { query, direction: dirEl.value });
            const syns = (data.synonyms || []).map((s) => `<span class="badge badge-blue">${escapeHtml(s)}</span>`).join(" ");
            const ants = (data.antonyms || []).map((a) => `<span class="badge badge-muted">${escapeHtml(a)}</span>`).join(" ");
            const examplesHtml = (data.examples || [])
                .map(
                    (ex) => `
                    <div style="padding:10px;background:var(--bg-card);border-radius:10px;margin-top:8px;">
                        <div><strong>${escapeHtml(ex.english)}</strong></div>
                        <div class="text-muted">${escapeHtml(ex.vietnamese)}</div>
                    </div>`
                )
                .join("");

            resultBox.innerHTML = `
                <div class="card-white">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
                        <div>
                            <h2 style="margin:0;color:var(--primary-dark);">${escapeHtml(data.word)}</h2>
                            <span class="text-muted">${escapeHtml(data.pronunciation)}</span>
                        </div>
                        <button type="button" id="page-dict-speak" class="btn btn-sm btn-outline">🔊 Nghe phát âm</button>
                    </div>
                    <div style="margin:10px 0;">
                        <span class="badge badge-reward">${escapeHtml(data.part_of_speech)}</span>
                        <span class="badge badge-success">${escapeHtml(data.tone)}</span>
                    </div>
                    <p style="font-size:1.1rem;font-weight:700;">Nghĩa tiếng Việt: ${escapeHtml(data.translation)}</p>
                    <p class="text-muted">Ngữ cảnh sử dụng: ${escapeHtml(data.context)}</p>
                    ${syns ? `<div style="margin-bottom:8px;"><strong>Từ đồng nghĩa:</strong> ${syns}</div>` : ""}
                    ${ants ? `<div style="margin-bottom:8px;"><strong>Từ trái nghĩa:</strong> ${ants}</div>` : ""}
                    <div><strong>Ví dụ giao tiếp:</strong>${examplesHtml}</div>
                </div>
            `;
            const speakBtn = document.getElementById("page-dict-speak");
            if (speakBtn) speakBtn.addEventListener("click", () => speakText(data.word, 1.0));
        } catch (err) {
            resultBox.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        } finally {
            submitBtn.disabled = false;
        }
    });
});
