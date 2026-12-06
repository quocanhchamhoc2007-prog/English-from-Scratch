document.addEventListener("DOMContentLoaded", async () => {
    const user = await initAppShell("speed-match");
    if (!user) return;

    const boardEl = document.getElementById("sm-board");
    const timerEl = document.getElementById("sm-timer");
    const matchedCountEl = document.getElementById("sm-matched-count");
    const totalCountEl = document.getElementById("sm-total-count");
    const resultEl = document.getElementById("sm-result");
    const lbEl = document.getElementById("sm-leaderboard");

    let sessionToken = null;
    let totalPairs = 0;
    let selectedEn = null;
    let matchedPairs = [];
    let timerInterval = null;
    let startTime = 0;

    async function loadLeaderboard() {
        try {
            const rows = await API.get("/games/speed-match/leaderboard");
            if (!rows.length) {
                lbEl.innerHTML = `<div class="empty-box">Chưa có kỷ lục nào. Hãy là người đầu tiên!</div>`;
                return;
            }
            lbEl.innerHTML = `
                <div class="table-wrap">
                    <table class="data-table">
                        <thead><tr><th>Hạng</th><th>Người chơi</th><th>Điểm cao nhất</th><th>Thời gian</th></tr></thead>
                        <tbody>
                            ${rows
                                .map(
                                    (r) => `
                                <tr>
                                    <td><strong>#${r.rank}</strong></td>
                                    <td>${escapeHtml(r.username)}</td>
                                    <td><strong>${r.best_score}</strong></td>
                                    <td>${r.best_duration}s</td>
                                </tr>`
                                )
                                .join("")}
                        </tbody>
                    </table>
                </div>`;
        } catch (err) {
            lbEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    async function startGame() {
        if (timerInterval) clearInterval(timerInterval);
        resultEl.innerHTML = "";
        selectedEn = null;
        matchedPairs = [];
        boardEl.innerHTML = `<div class="loading-box"><div class="spinner"></div>Đang tải cặp từ...</div>`;

        try {
            const data = await API.get("/games/speed-match?count=5");
            sessionToken = data.session_token;
            totalPairs = data.total_pairs;
            matchedCountEl.textContent = "0";
            totalCountEl.textContent = String(totalPairs);

            startTime = performance.now();
            timerInterval = setInterval(() => {
                timerEl.textContent = ((performance.now() - startTime) / 1000).toFixed(1);
            }, 100);

            boardEl.innerHTML = `
                <div class="match-col" id="sm-en-col">
                    ${data.english_items
                        .map(
                            (item) => `<button type="button" class="match-tile en-tile" data-id="${item.vocab_id}">${escapeHtml(item.word)}</button>`
                        )
                        .join("")}
                </div>
                <div class="match-col" id="sm-vi-col">
                    ${data.vietnamese_items
                        .map(
                            (item) => `<button type="button" class="match-tile vi-tile" data-meaning="${escapeHtml(item.meaning_vi)}">${escapeHtml(item.meaning_vi)}</button>`
                        )
                        .join("")}
                </div>
            `;

            boardEl.querySelectorAll(".en-tile").forEach((btn) => {
                btn.addEventListener("click", () => {
                    if (btn.classList.contains("matched")) return;
                    boardEl.querySelectorAll(".en-tile").forEach((b) => b.classList.remove("selected"));
                    btn.classList.add("selected");
                    selectedEn = { id: Number(btn.dataset.id), el: btn };
                });
            });

            boardEl.querySelectorAll(".vi-tile").forEach((btn) => {
                btn.addEventListener("click", async () => {
                    if (btn.classList.contains("matched") || !selectedEn) return;
                    const enEl = selectedEn.el;
                    const vocabId = selectedEn.id;
                    const meaning = btn.dataset.meaning;

                    enEl.classList.remove("selected");
                    enEl.classList.add("matched");
                    btn.classList.add("matched");
                    enEl.disabled = true;
                    btn.disabled = true;

                    matchedPairs.push({ vocab_id: vocabId, matched_meaning: meaning });
                    matchedCountEl.textContent = String(matchedPairs.length);
                    selectedEn = null;

                    if (matchedPairs.length === totalPairs) {
                        clearInterval(timerInterval);
                        await submitGame();
                    }
                });
            });
        } catch (err) {
            boardEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    async function submitGame() {
        try {
            const res = await API.post("/games/speed-match/submit", {
                session_token: sessionToken,
                matches: matchedPairs,
            });
            document.getElementById("hdr-xp").textContent = res.total_xp;
            setMascotReaction(res.correct_pairs === res.total_pairs ? "clap" : "encourage", `Speed Match: +${res.xp_awarded} XP!`);
            resultEl.innerHTML = `
                <div class="alert ${res.correct_pairs === res.total_pairs ? "alert-success" : "alert-warning"}">
                    <strong>Kết quả:</strong> Đúng <strong>${res.correct_pairs}/${res.total_pairs}</strong> cặp • Thời gian: <strong>${res.duration_seconds}s</strong> • Điểm: <strong>${res.score}</strong> • Nhận <strong>+${res.xp_awarded} XP</strong> (Kỷ lục cá nhân: ${res.personal_best_score})
                </div>`;
            await loadLeaderboard();
        } catch (err) {
            resultEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
        }
    }

    document.getElementById("sm-restart-btn").addEventListener("click", startGame);
    await loadLeaderboard();
    await startGame();
});
