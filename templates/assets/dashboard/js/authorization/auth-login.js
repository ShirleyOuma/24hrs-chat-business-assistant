
class AuthManager {

    constructor(config) {

        this.apiBase = window.API_BASE;
        this.loginRedirect =  window.API_BASE+"/assistant/admin/dash";
        this.refreshEndpoint = "/auth/refresh";

        this.accessTokenKey = "access_token";
        this.refreshTokenKey = "refresh_token";

        this.isRefreshing = false;
        this.refreshSubscribers = [];

        this.init();
    }

    /* ================================
       INIT
    ================================= */

    init() {
        this.interceptFetch();
    }

    /* ================================
       TOKEN STORAGE
    ================================= */

    get accessToken() {
        return localStorage.getItem(this.accessTokenKey);
    }

    get refreshToken() {
        return localStorage.getItem(this.refreshTokenKey);
    }

    setTokens(access, refresh) {
        localStorage.setItem(this.accessTokenKey, access);
        localStorage.setItem(this.refreshTokenKey, refresh);
    }

    clearTokens() {
        localStorage.removeItem(this.accessTokenKey);
        localStorage.removeItem(this.refreshTokenKey);
    }

    isAuthenticated() {
        return !!this.accessToken;
    }

    /* ================================
       LOGIN
    ================================= */

    async login(email, password) {

        const res = await fetch(`${this.apiBase}/auth/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.detail || "Login failed");
        }

        const tokens = data.data.tokens;
        const user = data.data.user;

        this.setTokens(tokens.access_token, tokens.refresh_token);

        // Store agent info for use across dashboard
        if (user) {
            localStorage.setItem("agent_id", user.id);
            localStorage.setItem("agent_email", user.email);
            localStorage.setItem("agent_name", user.user_name || user.email);
        }

        window.location.href = this.loginRedirect;
    }

    /* ================================
       LOGOUT
    ================================= */

    logout() {
        this.clearTokens();
        window.location.href = "/login";
    }

    /* ================================
       TOKEN REFRESH
    ================================= */

    async refreshAccessToken() {

        if (this.isRefreshing) {
            return new Promise(resolve => {
                this.refreshSubscribers.push(resolve);
            });
        }

        this.isRefreshing = true;

        try {
            const res = await fetch(`${this.apiBase}${this.refreshEndpoint}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ refresh_token: this.refreshToken })
            });

            const data = await res.json();

            if (!res.ok) {
                this.logout();
                throw new Error("Refresh failed");
            }

            const newAccess = data.data.access_token;
            this.setTokens(newAccess, this.refreshToken);

            this.refreshSubscribers.forEach(cb => cb(newAccess));
            this.refreshSubscribers = [];

            return newAccess;

        } finally {
            this.isRefreshing = false;
        }
    }

    /* ================================
       GLOBAL FETCH INTERCEPTOR
    ================================= */

    interceptFetch() {

        const originalFetch = window.fetch.bind(window);

        window.fetch = async (url, options = {}) => {

            options.headers = options.headers || {};

            if (this.accessToken) {
                options.headers["Authorization"] = `Bearer ${this.accessToken}`;
            }

            let response = await originalFetch(url, options);

            // If access token expired
            if (response.status === 401 && this.refreshToken) {

                try {
                    const newAccess = await this.refreshAccessToken();

                    options.headers["Authorization"] = `Bearer ${newAccess}`;
                    response = await originalFetch(url, options);

                } catch (err) {
                    this.logout();
                }
            }

            return response;
        };
    }
}


new AuthManager()