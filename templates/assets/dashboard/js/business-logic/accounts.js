const BASE_URL = API_BASE;

// await api.post("/api/posts", { title: "Test", content: "Body" });
// await api.put("/api/posts/5", { title: "Replace" });
// await api.patch("/api/posts/5", { published: true });
// await api.delete("/api/posts/5");

// ==============================================
// API Services
// ==============================================
const accountsApi = {
  getAccount: (account_id) =>
    api.get("/accounts/get", { account_id }),

  getAccounts: (filters = {}) =>
    api.get("/accounts/get-all", filters),

  updateAccount: (account_id, payload) =>
    api.put("/accounts/update", payload, {
      params: { account_id } // if needed
    }),

  clearAccount: (account_id) =>
    api.delete("/accounts/clear", { account_id }),

  deleteAccount: (account_id) =>
    api.delete("/accounts/del", { account_id })
};


/**
 * Get Account by ID
 */
async function getAccount(account_id) {
  try {
    const response = await accountsApi.getAccount(account_id);

    console.log(response.status);        // "success"
    console.log(response.message);       // "Accounts retrieved successfully"
    console.log(response.data);          // actual accounts list
    console.log(response.pagination);    // pagination object

  } catch (err) {
    console.error(err.response);       // full structured error
  }
  
}

/**
 * Update Account
 */
async function updateAccount(account_id, payload) {
  try {
    const response = await accountsApi.updateAccount(account_id, payload);

    console.log(response.status);        // "success"
    console.log(response.message);       // "Accounts retrieved successfully"
    console.log(response.data);          // actual accounts list
    console.log(response.pagination);    // pagination object

  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Clear Account
 */
async function clearAccount(account_id) {
  try {
    const response = await accountsApi.clearAccount(account_id);

    console.log(response.status);        // "success"
    console.log(response.message);       // "Accounts retrieved successfully"
    console.log(response.data);          // actual accounts list
    console.log(response.pagination);    // pagination object

  } catch (err) {
    console.error(err.response);       // full structured error
  }
}

/**
 * Delete Account
 * @param {string} account_id - Base API endpoint
 * @return {}
 */

async function deleteAccount(account_id) {

  try {
    const response = await accountsApi.clearAccount(account_id);
    return response;
  } catch (err) {
    console.error(err.response);       // full structured error
  }

}


/**
 * Account Services List
 */
const accountServices = {
  get: () => getAccount (account_id),
  put: () => updateAccount(account_id, payload),
  get: () => clearAccount(account_id),
  get: () => deleteAccount(account_id)

}