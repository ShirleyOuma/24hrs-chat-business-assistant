/**
 * Fetch JSON data with query params
 * @param {string} url - Base API endpoint
 * @param {Object} params - Query parameters
 * @param {RequestInit} options - fetch options
 */
async function apiFetchWithParams(url, params = {}, options = {}) {
  const query = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      query.append(key, value);
    }
  });

  const fullUrl = query.toString()
    ? `${url}?${query.toString()}`
    : url;

  const res = await fetch(fullUrl, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!res.ok) {
    throw new Error(`API error ${res.status}`);
  }

  return res.json();
}

/**
 * Get Authorization header from localStorage
 * Returns { Authorization: "Bearer ..." } or null if not logged in
 */
function getAuthHeader() {
  const sessionStr = localStorage.getItem("tokens");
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


/**
 * Generic API fetch helper with:
 * - Auth header
 * - JSON handling
 * - Optional query params
 */
async function apiFetch_w_params(url, options = {}) {
  const {
    params,
    headers: customHeaders,
    ...fetchOptions
  } = options;

  // Build query string if params exist
  if (params && typeof params === "object") {
    const query = new URLSearchParams();

    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        query.append(key, value);
      }
    });

    const qs = query.toString();
    if (qs) {
      url += (url.includes("?") ? "&" : "?") + qs;
    }
  }

  // Auth header (may be null)
  const authHeaders = getAuthHeader() || {};

  fetchOptions.headers = {
    "Content-Type": "application/json",
    ...customHeaders,
    ...authHeaders,
  };

  const res = await fetch(url, fetchOptions);

  if (!res.ok) {
    const errorText = await res.text().catch(() => "");
    throw new Error(`API Error ${res.status}: ${errorText}`);
  }

  // Handle empty responses (204 etc.)
  if (res.status === 204) return null;

  return res.json();
}


// =====================
// CONFIG
// =====================
const API_BASE = "http://localhost:8000/chatbot/api/v1";
const WS_BASE = "ws://127.0.0.1:8000/chatbot/api/v1";

const { session, userData } = getSession();

const AGENT_ID = session.user_id ? session.user_id : null;


console.log({ session, userData });
console.log(session.user_id);

let activeTicketId = null;
let ws = null;

// =====================
// LOAD TICKETS (REST)
// =====================

async function loadTickets({sort_by, sort_order}) {

  const baseUrl = "/tickets/ids";
 
  const params ={sort_by, sort_order}
  
  const tickets = apiFetchWithParams(baseUrl, params)

  const container = document.getElementById("ticketList");
  container.innerHTML = "";

  tickets.data.forEach(t => {
    const div = document.createElement("div");
    div.className = "item";
    div.innerText = `🎫 ${t.id}\n${t.intent} (${t.priority})`;
    div.onclick = () => selectTicket(t.id);
    container.appendChild(div);
  });
}

async function loadAGenTickets({agent_id, sort_by, sort_order}) {
  
  const baseUrl = "/tickets/ids";
 
  const params ={agent_id, sort_by, sort_order}
  
  const tickets = apiFetchWithParams(baseUrl, params)

  const container = document.getElementById("chatList");
  container.innerHTML = "";
   
  if(tickets){
    
    const div = document.createElement("div");
    
    div.className = "item-empty";
    div.innerText = `🎫 0 Tickets`;
    div.onclick = () => initChat(t.id);

    return   container.appendChild(div);
    
  }
   
  if(tickets){
    return tickets.data.forEach(t => {
      const div = document.createElement("div");
      div.className = "item active";
      div.innerText = `🎫 ${t.id}\n${t.intent} (${t.priority})`;
      div.onclick = () => initChat(t.id);
      container.appendChild(div);
    });
  }
}

// =====================
// SELECT TICKET
// =====================
async function selectTicket(ticketId) {

  options = {}

  const headers = getAuthHeader() || {};

  options.headers = { ...options.headers, ...headers, "Content-Type": "application/json" };

  // Assign ticket
  const res = await fetch(`${API_BASE}/tickets/assign-agent`, {
    method: "POST",
    headers: headers,
    body: JSON.stringify({ agent_id: AGENT_ID, ticket_id: ticketId })
  });

  console.log("[RES: ", res);

  await loadAGenTickets({ agent_id:AGENT_ID, sort_by: "created_at", sort_order: "asc"})

  openChat(ticketId, AGENT_ID);
}

// =====================
// OPEN CHAT (WS)
// =====================
function openChat(ticketId, agentId) {
  if (ws) ws.close();

  activeTicketId = ticketId;
  document.getElementById("messages").innerHTML = "";

  ws = new WebSocket(`${WS_BASE}/ws/ticket/agent/${ticketId}/${agentId}`);

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    addMessage(data.from, data.text);
  };

  ws.onclose = () => {
    console.log("WS closed");
  };

  addChatToList(ticketId);
}

// =====================
// CHAT LIST
// =====================
function addChatToList(ticketId) {
  const list = document.getElementById("chatList");

  const div = document.createElement("div");
  div.className = "item active";
  div.innerText = `💬 ${ticketId}`;
  div.onclick = () => openChat(ticketId, AGENT_ID);

  list.appendChild(div);
}

function initChat(ticketId) {
  openChat(ticketId, AGENT_ID);
}

// function initChat(ticketId) {
//       openChat(ticketId);
// }

// =====================
// SEND MESSAGE
// =====================
function sendMessage() {
  const input = document.getElementById("text");
  const text = input.value.trim();
  if (!text || !ws) return;

  ws.send(JSON.stringify({
    type: "message",
    from: "agent",
    ticket_id: activeTicketId,
    text
  }));

  addMessage("agent", text);
  input.value = "";
}

// =====================
// RENDER MESSAGE
// =====================
function addMessage(from, text) {
  const msg = document.createElement("div");
  msg.className = `msg ${from}`;
  msg.innerText = `${from}: ${text}`;
  document.getElementById("messages").appendChild(msg);
}

// =====================
// INIT
// =====================
loadTickets({ sort_order: "asc"});
loadAGenTickets({ agent_id:AGENT_ID, sort_by: "created_at", sort_order: "asc"})
