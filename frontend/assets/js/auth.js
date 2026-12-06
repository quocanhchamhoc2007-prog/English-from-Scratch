document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("login-form");
    const registerForm = document.getElementById("register-form");
    const errorBox = document.getElementById("auth-error");
    const togglePwBtn = document.getElementById("toggle-pw-btn");
    const pwInput = document.getElementById("password");

    if (togglePwBtn && pwInput) {
        togglePwBtn.addEventListener("click", () => {
            const isHidden = pwInput.type === "password";
            pwInput.type = isHidden ? "text" : "password";
            togglePwBtn.textContent = isHidden ? "🙈" : "👁️";
        });
    }

    if (loginForm) {
        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            errorBox.classList.add("hidden");
            const btn = document.getElementById("login-submit");
            btn.disabled = true;
            try {
                const identifier = document.getElementById("identifier").value.trim();
                const password = document.getElementById("password").value;
                const data = await API.post("/auth/login", { identifier, password });
                API.setSession(data);
                if (!data.user.onboarding_completed) {
                    window.location.href = "/pages/profile.html?onboarding=1";
                } else {
                    window.location.href = "/pages/dashboard.html";
                }
            } catch (err) {
                errorBox.textContent = err.message;
                errorBox.classList.remove("hidden");
            } finally {
                btn.disabled = false;
            }
        });
    }

    if (registerForm) {
        registerForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            errorBox.classList.add("hidden");
            const btn = document.getElementById("register-submit");
            btn.disabled = true;
            try {
                const payload = {
                    username: document.getElementById("username").value.trim(),
                    email: document.getElementById("email").value.trim(),
                    password: document.getElementById("password").value,
                    confirm_password: document.getElementById("confirm_password").value,
                };
                if (payload.password !== payload.confirm_password) {
                    throw new Error("Mật khẩu xác nhận không khớp.");
                }
                const data = await API.post("/auth/register", payload);
                API.setSession(data);
                window.location.href = "/pages/profile.html?onboarding=1";
            } catch (err) {
                errorBox.textContent = err.message;
                errorBox.classList.remove("hidden");
            } finally {
                btn.disabled = false;
            }
        });
    }
});
