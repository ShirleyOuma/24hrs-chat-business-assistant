let ws = null;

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
// OPEN CHAT (WS)
// =====================
function openChat(ticketId, agentId) {
  if (ws) ws.close();

  activeTicketId = ticketId;
  document.getElementById("ticket-processing-chat").innerHTML = "";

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