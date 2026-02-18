
const baseUrl = `http://127.0.0.1:8000/chatbot/api/v1/`
const loginRedirect = `${baseUrl}api/v1/dash/chat`

/**
 * Get Authorization header from localStorage
 * Returns { Authorization: "Bearer ..." } or null if not logged in
 */
function getAuthHeader() {
  const sessionStr = localStorage.getItem("session");
  if (!sessionStr) return null;

  try {
    const session = JSON.parse(sessionStr);
    const accessToken = session.tokens?.access_token;
    if (!accessToken) return null;

    return {
      Authorization: `Bearer ${accessToken}`
    };
  } catch (err) {
    console.error("Invalid session in localStorage", err);
    return null;
  }
}


/**
 * Example wrapper for fetch API using auth header
 */
async function apiFetch(url, options = {}) {
  const headers = getAuthHeader() || {};
  options.headers = { ...options.headers, ...headers, "Content-Type": "application/json" };

  const res = await fetch(url, options);
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}


async function authorizePage() {
  const headers = getAuthHeader();
  if (!headers) {
    window.location.href = "/login";
    return;
  }

  try {
    await apiFetch("http://localhost:8000/chatbot/api/v1/auth/me");
    document.getElementById("app").style.display = "block";
  } catch (err) {
    console.error("Unauthorized", err);
    localStorage.removeItem("session");
    window.location.href = "/login";
  }
}

authorizePage();