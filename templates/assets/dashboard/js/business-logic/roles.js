/**
 * ==============================================
 * Roles API Service
 * ==============================================
 *
 * Handles all Roles-related API requests.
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

const ROLES_BASE = "/roles";

/**
 * ----------------------------------------------
 * List Roles (paginated)
 * GET /roles/all?page=1&page_size=20
 * ----------------------------------------------
 *
 * @param {Object} options
 * @param {number} options.page - Page number (default: 1)
 * @param {number} options.page_size - Page size (default: 20)
 * @returns {Promise<Object>} Full API response
 */
  function listRoles({ page = 1, page_size = 20 } = {}) {
  try {
    return  api.get(`${ROLES_BASE}/all`, { page, page_size });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Get Role by ID
 * GET /roles/?role_id=<UUID>
 * ----------------------------------------------
 *
 * @param {string} role_id - UUID of the role
 * @returns {Promise<Object>} Full API response
 */
  function getRole(role_id) {
  try {
    return  api.get(`${ROLES_BASE}/`, { role_id });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Create a new Role
 * POST /roles/
 * ----------------------------------------------
 *
 * @param {Object} payload - Role data
 * @returns {Promise<Object>} Full API response
 */
  function createRole(payload) {
  try {
    return  api.post(`${ROLES_BASE}/`, payload);
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Update a Role by ID
 * PUT /roles/?role_id=<UUID>
 * ----------------------------------------------
 *
 * @param {string} role_id - UUID of the role
 * @param {Object} payload - Updated role fields
 * @returns {Promise<Object>} Full API response
 */
  function updateRole(role_id, payload) {
  try {
    return  api.put(`${ROLES_BASE}/`, payload, { params: { role_id } });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Delete a Role by ID
 * DELETE /roles/?role_id=<UUID>
 * ----------------------------------------------
 *
 * @param {string} role_id - UUID of the role
 * @returns {Promise<Object>} Full API response
 */
  function deleteRole(role_id) {
  try {
    return  api.delete(`${ROLES_BASE}/`, { role_id });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * List Permissions assigned to a Role
 * GET /roles/permissions?role_id=<UUID>
 * ----------------------------------------------
 *
 * @param {string} role_id - UUID of the role
 * @returns {Promise<Object>} Full API response
 */
  function listRolePermissions(role_id) {
  try {
    return  api.get(`${ROLES_BASE}/permissions`, { role_id });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * List Roles by Permission
 * GET /roles/by-permission?permission_id=<UUID>
 * ----------------------------------------------
 *
 * @param {string} permission_id - UUID of the permission
 * @returns {Promise<Object>} Full API response
 */
  function listRolesByPermission(permission_id) {
  try {
    return  api.get(`${ROLES_BASE}/by-permission`, { permission_id });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Assign Permissions to a Role
 * POST /roles/permissions
 * ----------------------------------------------
 *
 * @param {Object} payload - { role_id: string, permission_ids: Array<string> }
 * @returns {Promise<Object>} Full API response
 */
  function assignPermissionsToRole(payload) {
  try {
    return  api.post(`${ROLES_BASE}/permissions`, payload);
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Replace Permissions for a Role
 * PUT /roles/permissions
 * ----------------------------------------------
 *
 * @param {string} role_id - UUID of the role
 * @param {Object} payload - { role_id: string, permission_ids: Array<string> }
 * @returns {Promise<Object>} Full API response
 */
  function replaceRolePermissions(role_id, payload) {
  try {
    return  api.put(`${ROLES_BASE}/permissions`, payload, { params: { role_id } });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ----------------------------------------------
 * Clear Permissions for a Role
 * DELETE /roles/permissions?role_id=<UUID>
 * ----------------------------------------------
 *
 * @param {string} role_id - UUID of the role
 * @returns {Promise<Object>} Full API response
 */
  function clearRolePermissions(role_id) {
  try {
    return  api.delete(`${ROLES_BASE}/permissions`, { role_id });
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ==============================================
 * Roles Function List
 * ==============================================
 *
 *  all functions in a single object for easy import
 */
const roleServices = {
  list: listRoles,
  get: getRole,
  create: createRole,
  update: updateRole,
  delete: deleteRole,
  listPermissions: listRolePermissions,
  listByPermission: listRolesByPermission,
  assignPermissions: assignPermissionsToRole,
  replacePermissions: replaceRolePermissions,
  clearPermissions: clearRolePermissions
};



// List roles (paginated)
const roles = roleServices.list({ page: 1, page_size: 10 });

// Get a single role


// Create a new role
 roleServices.create({ name: "Manager", description: "Manager role" });

// Update a role
 roleServices.update("uuid-role", { description: "Updated description" });

// Delete a role
 roleServices.delete("uuid-role");

// List permissions assigned to a role
const perms =  roleServices.listPermissions("uuid-role");

// Assign permissions to a role
 roleServices.assignPermissions({
  role_id: "uuid-role",
  permission_ids: ["uuid-perm1", "uuid-perm2"]
});

// Replace role permissions
 roleServices.replacePermissions("uuid-role", {
  role_id: "uuid-role",
  permission_ids: ["uuid-perm3"]
});

// Clear role permissions
 roleServices.clearPermissions("uuid-role");

// List roles by a permission
const rolesWithPerm =  roleServices.listByPermission("uuid-perm1");


/**
 * ==============================================
 * Roles API Functions
 * ==============================================
 * Handles all requests to /roles endpoints.
 *
 * Returns full structured API responses:
 * {
 *   status: "success" | "error",
 *   message: string,
 *   data: any,
 *   status_code: number,
 *   pagination?: {...}
 * }
 *
 * Errors throw with `error.response` containing backend response.
 */


/**
 * ----------------------------------------------
 * Individual Role Functions
 * ----------------------------------------------
 */

/**
 * List Roles (paginated)
 */
 function listRoles({ page, page_size }) {
  try {
    const response =  roleServices.list({ page, page_size } );
    return response
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Get Role by ID
 */
 function getRole(role_id) {
  try {
    const response =  roleServices.get(role_id);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Create a new Role
 */
 function createRole(payload) {
  try {
    const response =  roleServices.create(payload);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Update Role by ID
 */
 function updateRole(role_id, payload) {
  try {
    const response =  roleServices.update(role_id, payload);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Delete Role by ID
 */
 function deleteRole(role_id) {
  try {
    const response =  roleServices.update(role_id);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * List Permissions assigned to a Role
 */
 function listRolePermissions(role_id) {
  try {
    const response =  roleServices.list(role_id);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * List Roles by Permission
 */
 function listRolesByPermission(permission_id) {
  try {
    const response =  roleServices.listByPermission(role_id);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Assign Permissions to a Role
 */
 function assignPermissionsToRole(payload) {
  try {
    const response =  roleServices.assignPermissions(payload);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Replace Permissions for a Role
 */
 function replaceRolePermissions(role_id, payload) {
  try {
    const response =  roleServices.replacePermissions(role_id, payload);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * Clear Permissions for a Role
 * DELETE /roles/permissions?role_id=<UUID>
 */
 function clearRolePermissions(role_id) {
  try {
    const response =  roleServices.clearPermissions(role_id);
    return response;
  } catch (err) {
    console.error(err);
    throw err;
  }
}

/**
 * ==============================================
 * Role Services Object
 * ==============================================
 * Group all functions for easy import and usage
 */
const rolesServices = {
  list: listRoles,
  get: getRole,
  create: createRole,
  update: updateRole,
  delete: deleteRole,
  listPermissions: listRolePermissions,
  listByPermission: listRolesByPermission,
  assignPermissions: assignPermissionsToRole,
  replacePermissions: replaceRolePermissions,
  clearPermissions: clearRolePermissions
};