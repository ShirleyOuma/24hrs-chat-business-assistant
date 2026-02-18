/**
 * ==============================================
 * Permissions API Service
 * ==============================================
 * Handles all Permission-related API requests.
 *
 * Backend Response Structure:
 * {
 *   status: "success" | "error",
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

/**
 * Base endpoint for permissions
 * Example final URL: /permissions
 */
const PERMISSIONS_BASE = "/permissions";

/**
 * ==============================================
 * Core Permission API Mapping
 * ==============================================
 */
const permissionsApi = {

  /**
   * --------------------------------------------------
   * List Permissions (Paginated)
   * GET /permissions/all?page=1&page_size=20
   * --------------------------------------------------
   *
   * @param {Object} options
   * @param {number} options.page - Page number (default: 1)
   * @param {number} options.page_size - Page size (default: 20)
   *
   * @returns {Promise<Object>} Structured API response
   */
  list: ({ page = 1, page_size = 20 } = {}) =>
    api.get(`${PERMISSIONS_BASE}/all`, { page, page_size }),


  /**
   * --------------------------------------------------
   * Get Permission By ID
   * GET /permissions/?permission_id=<UUID>
   * --------------------------------------------------
   *
   * @param {string} permission_id - UUID of permission
   * @returns {Promise<Object>} Structured API response
   */
  get: (permission_id) =>
    api.get(`${PERMISSIONS_BASE}/`, { permission_id }),


  /**
   * --------------------------------------------------
   * Create Permission
   * POST /permissions/
   * --------------------------------------------------
   *
   * @param {Object} payload - Permission data
   * @returns {Promise<Object>} Structured API response
   */
  create: (payload) =>
    api.post(`${PERMISSIONS_BASE}/`, payload),


  /**
   * --------------------------------------------------
   * Update Permission
   * PUT /permissions/?permission_id=<UUID>
   * --------------------------------------------------
   *
   * @param {string} permission_id - UUID of permission
   * @param {Object} payload - Updated fields
   * @returns {Promise<Object>} Structured API response
   */
  update: (permission_id, payload) =>
    api.put(`${PERMISSIONS_BASE}/`, payload, {
      params: { permission_id }
    }),


  /**
   * --------------------------------------------------
   * Delete Single Permission
   * DELETE /permissions/?permission_id=<UUID>
   * --------------------------------------------------
   *
   * @param {string} permission_id - UUID
   * @returns {Promise<Object>} Structured API response
   */
  delete: (permission_id) =>
    api.delete(`${PERMISSIONS_BASE}/`, { permission_id }),


  /**
   * --------------------------------------------------
   * Delete Multiple Permissions
   * DELETE /permissions/all
   * Body: { ids: [UUID, UUID] }
   * --------------------------------------------------
   *
   * @param {Array<string>} ids - Array of UUIDs
   * @returns {Promise<Object>} Structured API response
   */
  deleteMultiple: (ids) =>
    api.delete(`${PERMISSIONS_BASE}/all`, {}, {
      body: JSON.stringify(ids)
    })
};


/**
 * ==============================================
 * Individual Permission Functions
 * ==============================================
 */

/**
 * List Permissions (paginated)
 * @param {Object} options
 * @param {number} options.page - Page number
 * @param {number} options.page_size - Page size
 * @returns {Promise<Object>} Full API response
 */
async function listPermissions({ page, page_size }) {
  try {
    const response = await permissionsApi.list({ page, page_size });
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Get Permission by ID
 * @param {string} permission_id - UUID
 * @returns {Promise<Object>} Full API response
 */
async function getPermission(permission_id) {
  try {
    const response = await permissionsApi.get(permission_id);
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Create a new Permission
 * @param {Object} payload - Permission data
 * @returns {Promise<Object>} Full API response
 */
async function createPermission(payload) {
  try {
    const response = await permissionsApi.create(payload);
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Update Permission by ID
 * @param {string} permission_id - UUID
 * @param {Object} payload - Updated fields
 * @returns {Promise<Object>} Full API response
 */
async function updatePermission(permission_id, payload) {
  try {
    const response = await permissionsApi.update(permission_id, payload);
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Delete a Permission by ID
 * @param {string} permission_id - UUID
 * @returns {Promise<Object>} Full API response
 */
async function deletePermission(permission_id) {
  try {
    const response = await permissionsApi.deletePermission(permission_id);
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Delete multiple Permissions
 * @param {Array<string>} ids - List of UUIDs
 * @returns {Promise<Object>} Full API response
 */
async function deleteMultiplePermissions(ids = []) {
  try {
    const response = await permissionsApi.deleteMultiple(ids);
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * ==============================================
 * Permissions Function List
 * ==============================================
 * all functions in a single object
 */
const permissionServices = {
  list: listPermissions,
  get: getPermission,
  create: createPermission,
  update: updatePermission,
  delete: deletePermission,
  deleteMultiple: deleteMultiplePermissions
};

