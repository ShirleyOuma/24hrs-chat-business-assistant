
function getSession() {
  const sessionStr = localStorage.getItem("session");
  if (!sessionStr) return null;

  try {

    const res = JSON.parse(sessionStr);

    const session = res["session"]
    const userData = res["user"]


    return { session, userData };

  } catch (err) {
    console.error("Invalid session in localStorage", err);
    return null;
  }
}


// =====================
// CONFIG
// =====================
const API_BASE = "http://localhost:8000/chatbot/api/v1";
const WS_BASE = "ws://127.0.0.1:8000/chatbot/api/v1";

// const { session, userData } = getSession();

// const AGENT_ID = session.user_id ? session.user_id : null;
