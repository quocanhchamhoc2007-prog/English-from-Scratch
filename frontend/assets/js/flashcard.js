document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("flashcard");
    if (!user) return;

    const modeSelect = document.getElementById("fc-mode-select");
    const root = document.getElementById("flashcard-root");
    let cards = [];
    let index = 0;

    async function loadCards() {
        root.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải Flashcard...</div>`;
        try {
            cards = await API.get(modeSelect.value === "review" ? "/flashcards/review" : "/flashcards");
            index = 0;
            renderCard();
        } catch (err) {
            root.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    function renderCard() {
        if (!cards.length) {
            root.innerHTML = `<div class="empty-box">Không còn thẻ nào trong danh sách này!</div>`;
            return;
        }
        const c = cards[index];
        const ex = (c.examples && c.examples[0]) || null;

        root.innerHTML = `
            <div style="text-align:center;margin-bottom:12px;">
                <span class="badge badge-blue">Thẻ ${index + 1} / ${cards.length}</span>
                <span class="badge badge-muted">Nhấn vào thẻ để lật 3D</span>
            </div>
            <div class="flashcard-stage">
                <div id="fc-inner" class="flashcard-inner">
                    <div class="flashcard-face">
                        <div style="font-size:2rem;font-weight:800;color:var(--primary-dark);">${escapeHtml(c.word)}</div>
                        <div class="text-muted" style="font-size:1.1rem;margin:8px 0 16px;">${escapeHtml(c.ipa)}</div>
                        <button type="button" id="fc-speak-btn" class="btn btn-sm btn-outline">🔊 Nghe phát âm</button>
                    </div>
                    <div class="flashcard-face flashcard-back">
                        <span class="badge badge-reward" style="margin-bottom:8px;">${escapeHtml(c.part_of_speech)}</span>
                        <div style="font-size:1.6rem;font-weight:800;color:var(--primary-blue);">${escapeHtml(c.meaning_vi)}</div>
                        ${
                            ex
                                ? `<div style="margin-top:14px;padding:10px;background:var(--bg-card);border-radius:10px;width:100%;">
                                    <div><strong>${escapeHtml(ex.sentence_en)}</strong></div>
                                    <div class="text-muted" style="font-size:0.88rem;">${escapeHtml(ex.sentence_vi)}</div>
                                   </div>`
                                : ""
                        }
                    </div>
                </div>
            </div>
            <div style="display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin-top:20px;">
                <button type="button" id="fc-unknown-btn" class="btn btn-outline">✗ Chưa thuộc (Ôn lại)</button>
                <button type="button" id="fc-known-btn" class="btn btn-success">✓ Đã thuộc</button>
            </div>
        `;

        const inner = document.getElementById("fc-inner");
        inner.addEventListener("click", (e) => {
            if (e.target.id === "fc-speak-btn") return;
            inner.classList.toggle("flipped");
        });
        document.getElementById("fc-speak-btn").addEventListener("click", (e) => {
            e.stopPropagation();
            playAudioSource(c.audio_url, 1.0, c.word);
        });

        const mark = async (known) => {
            try {
                await API.post(`/flashcards/${c.id}/mark`, { known });
                setMascotReaction(known ? "clap" : "encourage", known ? "Tuyệt! Đã ghi nhớ." : "Đã đưa vào danh sách ôn tập.");
                index = (index + 1) % cards.length;
                renderCard();
            } catch (err) {
                showToast(err.message, "error");
            }
        };
        document.getElementById("fc-unknown-btn").addEventListener("click", () => mark(false));
        document.getElementById("fc-known-btn").addEventListener("click", () => mark(true));
    }

    modeSelect.addEventListener("change", loadCards);
    await loadCards();
});
