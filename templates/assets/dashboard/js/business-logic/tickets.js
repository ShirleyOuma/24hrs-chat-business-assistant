/**
 * ==============================================
 * Ticket Services API
 * ==============================================
 * Handles all Ticket-related API requests.
 *
 * Backend Response Structure:
 * {
 *   status: "success" | "warning" | "error",
 *   message: string,
 *   data: any,
 *   status_code: number,
 *   pagination?: {
 *     page: number,
 *     page_size: number,
 *     total: number,
 *     total_pages: number
 *   }
 * }
 *
 * All functions return the FULL structured response.
 * Errors throw with error.response containing backend response.
 */
const TICKETS_BASE = "/tickets";

/**
 * ==============================================
 * Tickets API Service
 * ==============================================
 * Handles all Ticket-related API requests.
 *
 * Backend Response Structure:
 * {
 *   status: "success" | "warning" | "error",
 *   message: string,
 *   data: any,
 *   status_code: number,
 * }
 *
 * All functions return the FULL structured response.
 * Errors throw with error.response containing backend response.
 */

/**
 * ==============================================
 * Core Ticket API Mapping
 * ==============================================
 */
const ticketsApi = {

  /**
   * --------------------------------------------------
   * Assign a ticket to the least-loaded available agent
   * POST /tickets/assign
   * --------------------------------------------------
   *
   * @param {Object} params - Ticket assignment params
   * @returns {Promise<Object>} Structured API response
   */
  assign: (params) =>
    api.post(`${TICKETS_BASE}/assign`, params),


  /**
   * --------------------------------------------------
   * Transfer a ticket to another agent
   * POST /tickets/transfer
   * --------------------------------------------------
   *
   * @param {Object} params - Ticket transfer params
   * @returns {Promise<Object>} Structured API response
   */
  transfer: (params) =>
    api.post(`${TICKETS_BASE}/transfer`, params),


  /**
   * --------------------------------------------------
   * Update ticket status
   * PATCH /tickets/update-status
   * --------------------------------------------------
   *
   * @param {Object} body - Ticket status update payload
   * @param {string} body.ticket_id - ID of ticket
   * @param {string} body.status - New status
   * @param {string} [body.message] - Optional message
   * @param {string} [body.assigned_to] - Optional agent assignment
   * @returns {Promise<Object>} Structured API response
   */
  updateStatus: (body) =>
    api.patch(`${TICKETS_BASE}/update-status`, body),


  /**
   * --------------------------------------------------
   * List tickets with filters and sorting
   * GET /tickets/list
   * --------------------------------------------------
   *
   * @param {Object} filters - Optional filters
   * @param {string} [filters.intent]
   * @param {string} [filters.priority]
   * @param {string} [filters.language]
   * @param {string} [filters.assigned_to]
   * @param {string} [filters.sort_by="created_at"]
   * @param {string} [filters.sort_order="desc"]
   * @returns {Promise<Object>} Structured API response
   */
  list: (filters = {}) =>
    api.get(`${TICKETS_BASE}/list`, filters),


  /**
   * --------------------------------------------------
   * Get tickets by a single ID
   * GET /tickets/id
   * --------------------------------------------------
   *
   * @param {Object} filters - Optional filters (same as list)
   * @returns {Promise<Object>} Structured API response
   */
  getById: (filters = {}) =>
    api.get(`${TICKETS_BASE}/id`, filters),


  /**
   * --------------------------------------------------
   * Get tickets by multiple IDs
   * GET /tickets/ids
   * --------------------------------------------------
   *
   * @param {Object} params - Ticket query params for multiple IDs
   * @returns {Promise<Object>} Structured API response
   */
  getByIds: (params = {}) =>
    api.get(`${TICKETS_BASE}/ids`, params)
};


/**
 * ==============================================
 * Individual Ticket Functions
 * ==============================================
 */

/**
 * Assign the least-loaded available agent to a ticket
 * POST /tickets/assign
 * 
 * @param {Object} params - Ticket assignment parameters
 * @returns {Promise<Object>} Full API response with assigned ticket
 */
function assignTicket(params) {
  try {
    return ticketsApi.assign(params);
  } catch (err) {
    console.error(err.response);
    throw err;
  }
}

/**
 * Transfer a ticket to another least-loaded agent
 * POST /tickets/transfer
 * 
 * @param {Object} params - Ticket assignment/transfer parameters
 * @returns {Promise<Object>} Full API response with transfer result
 */
function transferTicket(params) {
  try {
    return ticketsApi.transferTicket(params);
  } catch (err) {
    console.error(err.response);
    throw err;
  }
}

/**
 * Update ticket status and notify the user
 * PATCH /tickets/update-status
 * 
 * @param {Object} body - Ticket update payload
 * @param {string} body.ticket_id - UUID of the ticket
 * @param {string} body.status - New status (e.g., "open", "closed")
 * @param {string} [body.message] - Optional message to notify user
 * @param {string} [body.assigned_to] - Optional reassignment
 * @returns {Promise<Object>} Full API response with updated ticket
 */
function updateTicketStatus(body) {
  try {
    return ticketsApi.updateStatus(body);
  } catch (err) {
    console.error(err.response);
    throw err;
  }
}

/**
 * List tickets with optional filters and sorting
 * GET /tickets/list
 * 
 * @param {Object} filters - Optional query filters
 * @param {string} [filters.intent] - Filter by intent
 * @param {string} [filters.priority] - Filter by priority
 * @param {string} [filters.language] - Filter by language
 * @param {string} [filters.assigned_to] - Filter by agent
 * @param {string} [filters.sort_by="created_at"] - Field to sort
 * @param {string} [filters.sort_order="desc"] - "asc" or "desc"
 * @returns {Promise<Object>} Full API response with ticket list
 */
function listTickets(filters = {}) {
  try {
    return ticketsApi.list(filters);
  } catch (err) {
    console.error(err.response);
    throw err;
  }
}

/**
 * Get tickets by a single ticket ID
 * GET /tickets/id
 * 
 * @param {Object} filters - Optional query filters (same as list)
 * @returns {Promise<Object>} Full API response
 */
function getTicketsById(filters = {}) {
  try {
    return ticketsApi.getById(params);
  } catch (err) {
    console.error(err.response);
    throw err;
  }
}

/**
 * Get tickets by multiple IDs or agent parameters
 * GET /tickets/ids
 * 
 * @param {Object} params - TicketQueryParams_agent parameters
 * @returns {Promise<Object>} Full API response
 */
function getTicketsByIds(params = {}) {
  try {
    return ticketsApi.getByIds(params);
  } catch (err) {
    throw err;
  }
}

/**
 * ==============================================
 * Ticket Services List
 * ==============================================
 *  all functions in a single object for easy import
 */
const ticketServices = {
  assign: assignTicket,
  transfer: transferTicket,
  updateStatus: updateTicketStatus,
  list: listTickets,
  getById: getTicketsById,
  getByIds: getTicketsByIds
};

document.addEventListener("DOMContentLoaded", async () =>  {
  ticketServices.assign({intent:"billing"})
})