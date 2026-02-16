/**
 * =========================================================
 * TicketAPI
 * =========================================================
 * Vanilla JS client for FastAPI Ticket endpoints.
 *
 * Handles:
 *  - GET
 *  - POST
 *  - PATCH
 *  - Query params
 *  - JSON body
 *  - Authorization header
 *  - Error handling
 *
 * Usage:
 *   const ticketApi = new TicketAPI("/tickets", "Bearer token_here");
 *   await ticketApi.createTicket({...});
 */

class TicketAPI {

    /**
     * @param {string} baseURL - Base route (e.g. "/tickets")
     * @param {string|null} token - Optional Bearer token
     */
    constructor(baseURL, token = null) {
        this.baseURL = baseURL;
        this.token = token;
    }

    /**
     * Set or update auth token
     * @param {string} token
     */
    setToken(token) {
        this.token = token;
    }

    /**
     * Build query string from object
     * @param {Object} params
     * @returns {string}
     * @private
     */
    buildQuery(params = {}) {
        const query = new URLSearchParams();

        Object.entries(params).forEach(([key, value]) => {
            if (value !== undefined && value !== null) {
                query.append(key, value);
            }
        });

        return query.toString() ? `?${query.toString()}` : "";
    }

    /**
     * Core fetch wrapper
     * @param {string} endpoint
     * @param {Object} options
     * @returns {Promise<any>}
     * @private
     */
    async request(endpoint, options = {}) {

        const headers = {
            "Content-Type": "application/json",
            ...(this.token && { "Authorization": this.token }),
            ...options.headers
        };

        const response = await fetch(`${this.baseURL}${endpoint}`, {
            ...options,
            headers
        });

        const data = await response.json().catch(() => null);

        if (!response.ok) {
            throw new Error(data?.message || "API Request Failed");
        }

        return data;
    }

    /* =====================================================
       ENDPOINT METHODS
    ===================================================== */

    /**
     * Create new ticket
     * POST /tickets/new
     * @param {Object} payload
     */
    async createTicket(payload) {
        return this.request("/new", {
            method: "POST",
            body: JSON.stringify(payload)
        });
    }

    /**
     * Update ticket
     * PATCH /tickets/update?ticket_id=UUID
     */
    async updateTicket(ticketId, payload) {
        return this.request(`/update?ticket_id=${ticketId}`, {
            method: "PATCH",
            body: JSON.stringify(payload)
        });
    }

    /**
     * List tickets
     * GET /tickets/list
     */
    async listTickets(params = {}) {
        const query = this.buildQuery(params);
        return this.request(`/list${query}`, {
            method: "GET"
        });
    }

    /**
     * Get ticket by multiple IDs
     * GET /tickets/ids
     */
    async getTicketsByIds(params = {}) {
        const query = this.buildQuery(params);
        return this.request(`/ids${query}`, {
            method: "GET"
        });
    }

    /**
     * Auto assign ticket
     * POST /tickets/auto-assign
     */
    async autoAssign(ticketId) {
        return this.request("/auto-assign", {
            method: "POST",
            body: JSON.stringify({ ticket_id: ticketId })
        });
    }

    /**
     * Assign ticket manually
     * POST /tickets/assign
     */
    async assignTicket(params) {
        const query = this.buildQuery(params);
        return this.request(`/assign${query}`, {
            method: "POST"
        });
    }

    /**
     * Transfer ticket
     * POST /tickets/transfer
     */
    async transferTicket(params) {
        const query = this.buildQuery(params);
        return this.request(`/transfer${query}`, {
            method: "POST"
        });
    }

    /**
     * Update ticket status
     * PATCH /tickets/update-status
     */
    async updateTicketStatus(payload) {
        return this.request("/update-status", {
            method: "PATCH",
            body: JSON.stringify(payload)
        });
    }

    /**
     * Escalate overdue tickets
     * POST /tickets/escalate
     */
    async escalateTickets() {
        return this.request("/escalate", {
            method: "POST"
        });
    }
}
