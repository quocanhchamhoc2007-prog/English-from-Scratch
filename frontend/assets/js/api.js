const API = {
    baseUrl: "/api",

    getAccessToken() {
        return localStorage.getItem("ecp_access_token");
    },

    getRefreshToken() {
        return localStorage.getItem("ecp_refresh_token");
    },

    setSession(data) {
        if (data.access_token) localStorage.setItem("ecp_access_token", data.access_token);
        if (data.refresh_token) localStorage.setItem("ecp_refresh_token", data.refresh_token);
        if (data.user) localStorage.setItem("ecp_user", JSON.stringify(data.user));
    },

    clearSession() {
        localStorage.removeItem("ecp_access_token");
        localStorage.removeItem("ecp_refresh_token");
        localStorage.removeItem("ecp_user");
    },

    getCachedUser() {
        try {
            const raw = localStorage.getItem("ecp_user");
            return raw ? JSON.parse(raw) : null;
        } catch {
            return null;
        }
    },

    async refreshSession() {
        const refreshToken = this.getRefreshToken();
        if (!refreshToken) return false;
        try {
            const resp = await fetch(`${this.baseUrl}/auth/refresh`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ refresh_token: refreshToken }),
            });
            if (!resp.ok) {
                this.clearSession();
                return false;
            }
            const data = await resp.json();
            this.setSession(data);
            return true;
        } catch {
            return false;
        }
    },

    async request(path, options = {}, retry = true) {
        const headers = new Headers(options.headers || {});
        if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
            headers.set("Content-Type", "application/json");
        }
        const token = this.getAccessToken();
        if (token) {
            headers.set("Authorization", `Bearer ${token}`);
        }

        const resp = await fetch(`${this.baseUrl}${path}`, {
            ...options,
            headers,
        });

        if (resp.status === 401 && retry && this.getRefreshToken() && !path.startsWith("/auth/login")) {
            const refreshed = await this.refreshSession();
            if (refreshed) {
                return this.request(path, options, false);
            }
            window.location.href = "/login.html";
            throw new Error("Phiên đăng nhập đã hết hạn.");
        }

        const contentType = resp.headers.get("content-type") || "";
        const data = contentType.includes("application/json") ? await resp.json() : await resp.text();

        if (!resp.ok) {
            let msg =
                (data && data.error && data.error.message) ||
                (data && data.detail) ||
                `Lỗi máy chủ (${resp.status})`;
            if (data && data.error && Array.isArray(data.error.details) && data.error.details.length) {
                const detailText = data.error.details
                    .map((d) => `${d.field ? d.field.replace("body.", "") + ": " : ""}${d.message}`)
                    .join("; ");
                msg = `${msg} (${detailText})`;
            }
            const err = new Error(msg);
            err.status = resp.status;
            err.payload = data;
            throw err;
        }
        return data;
    },

    get(path) {
        return this.request(path, { method: "GET" });
    },

    post(path, body) {
        return this.request(path, {
            method: "POST",
            body: body !== undefined ? JSON.stringify(body) : undefined,
        });
    },

    put(path, body) {
        return this.request(path, {
            method: "PUT",
            body: body !== undefined ? JSON.stringify(body) : undefined,
        });
    },

    delete(path) {
        return this.request(path, { method: "DELETE" });
    },
};

window.API = API;
