from models import Ticket


def format_ticket_update(ticket: Ticket) -> str:
    status_messages = {
        "open": "📨 Your ticket has been opened.",
        "assigned": f"👤 Assigned to {ticket.assigned_to}.",
        "in_progress": "🛠️ A support agent is working on your issue.",
        "resolved": "✅ Your issue has been resolved.",
        "closed": "🔒 Your ticket has been closed.",
    }

    base = status_messages.get(ticket.status, "🔔 Ticket update")

    if ticket.last_message:
        base += f"\n💬 Agent message: {ticket.last_message}"

    base += f"\n🎫 Ticket ID: {ticket.id}"
    return base
