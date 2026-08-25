let activeTicketId = null;
let ws = null;


function sendMessage() {
  const editor = document.getElementById("chatEditor");
  const text = editor.innerText.trim();
  if (!text || !ws || ws.readyState !== WebSocket.OPEN) return;
  ws.send(JSON.stringify({ type: "message", from: "agent", ticket_id: activeTicketId, text }));
  addMessage("agent", text);
  editor.innerText = "";
}

function addMessage(from, text) {
  const chatBox = document.getElementById("ticket-processing-chat");
  if (!chatBox) return;
  const msg = document.createElement("div");
  msg.className = `chat-message ${from === "agent" ? "ai" : "client"}`;
  const label = document.createElement("div");
  label.className = "sender-label";
  label.textContent = from === "agent" ? "Agent" : "Client";
  const bubble = document.createElement("div");
  bubble.className = "chat-bubble";
  bubble.innerText = text;
  msg.appendChild(label);
  msg.appendChild(bubble);
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

function addFileMessage(from, filename, filetype, data, caption) {
  const chatBox = document.getElementById("ticket-processing-chat");
  if (!chatBox) return;
  const msg = document.createElement("div");
  msg.className = `chat-message ${from === "agent" ? "ai" : "client"}`;
  const label = document.createElement("div");
  label.className = "sender-label";
  label.textContent = from === "agent" ? "Agent" : "Client";
  const bubble = document.createElement("div");
  bubble.className = "chat-bubble";
  bubble.style.cssText = "display:flex;flex-direction:column;gap:6px;padding:8px";
  if (filetype && filetype.startsWith("image/")) {
    const img = document.createElement("img");
    img.src = data;
    img.style.cssText = "max-width:100%;max-height:180px;border-radius:6px;display:block";
    bubble.appendChild(img);
  } else {
    const fileDiv = document.createElement("div");
    fileDiv.style.cssText = "display:flex;align-items:center;gap:8px;font-size:12px";
    fileDiv.innerHTML = `<i class="fa fa-file"></i> ${filename}`;
    bubble.appendChild(fileDiv);
  }
  if (caption) {
    const cap = document.createElement("div");
    cap.style.cssText = "font-size:12px;line-height:1.5";
    cap.textContent = caption;
    bubble.appendChild(cap);
  }
  msg.appendChild(label);
  msg.appendChild(bubble);
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

function showTicketInfo(ticketId, ticketData) {
  const strip = document.getElementById("ticketInfoStrip");
  const idEl = document.getElementById("ticketInfoId");
  const chipsEl = document.getElementById("ticketInfoChips");
  if (!strip) return;
  strip.style.display = "flex";
  idEl.textContent = `Ticket ${ticketId.substring(0, 8)}...`;
  chipsEl.innerHTML = "";
  const chips = [
    ticketData?.intent && `intent: ${ticketData.intent}`,
    ticketData?.language && `lang: ${ticketData.language}`,
    ticketData?.priority && `priority: ${ticketData.priority}`,
  ].filter(Boolean);
  chips.forEach(chip => {
    const span = document.createElement("span");
    span.className = "db-chip";
    span.textContent = chip;
    chipsEl.appendChild(span);
  });
}

function openChat(ticketId, agentId, ticketData) {
  const previousTicketId = activeTicketId;
  if (ws) ws.close();
  activeTicketId = ticketId;
  window.activeTicketId = ticketId;
  const chatBox = document.getElementById("ticket-processing-chat");
  if (chatBox && previousTicketId !== ticketId) chatBox.innerHTML = "";
  showTicketInfo(ticketId, ticketData);
  ws = new WebSocket(`${WS_BASE}/ws/ticket/agent/${ticketId}/${agentId}`);
  ws.onopen = () => console.log(`[WS] Agent connected to ticket ${ticketId}`);
  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.type === "system") return;
      if (data.type === "file" && data.data) {
        addFileMessage(data.from || "client", data.filename, data.filetype, data.data, data.caption);
        return;
      }
      if (data.type === "message" && data.text) addMessage(data.from || "client", data.text);
    } catch (e) { console.error("[WS] Failed to parse message:", e); }
  };
  ws.onerror = (e) => console.error("[WS] Error:", e);
  ws.onclose = () => console.log("[WS] Agent connection closed");
  addChatToList(ticketId);
}

async function closeTicket() {
    if (!activeTicketId) return alert('No active ticket to close.');
    if (!confirm('Mark this ticket as resolved and close it?')) return;

    try {
        const res = await fetch(`${API_BASE}/tickets/update-status`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json', ...getAuthHeader() },
            body: JSON.stringify({
                ticket_id: activeTicketId,
                status: 'closed',
                message: 'Resolved by agent.',
                assigned_to: AGENT_ID
            })
        });

        if (res.ok) {
            if (ws) { ws.close(); ws = null; }
            const chatBox = document.getElementById('ticket-processing-chat');
            if (chatBox) chatBox.innerHTML = '<div style="text-align:center;padding:60px;opacity:0.4;font-size:14px">✓ Ticket closed</div>';
            const strip = document.getElementById('ticketInfoStrip');
            if (strip) strip.style.display = 'none';
            const item = document.getElementById(`chat-item-${activeTicketId}`);
            if (item) item.remove();
            activeTicketId = null;
            window.activeTicketId = null;
            loadAllTickets();
        } else {
            alert('Failed to close ticket. Please try again.');
        }
    } catch(e) {
        console.error('closeTicket error:', e);
    }
}