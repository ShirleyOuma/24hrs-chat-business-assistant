# app/context/navigation.py

NAV_ITEMS = [
    {
        "title": "Dashboard",
        "url": "dashboard.index",
        "icon": "fa fa-home",
    },
    {
        "title": "Accounts",
        "url": "accounts.list",
        "icon": "fa fa-user",
        "children": [
            {"title": "All Accounts", "url": "accounts.list"},
            {"title": "Create Account", "url": "accounts.create"},
        ]
    },
    {
        "title": "Tickets",
        "url": "tickets.list",
        "icon": "fa fa-ticket",
        "children": [
            {"title": "All Tickets", "url": "tickets.list"},
            {"title": "Assign Ticket", "url": "tickets.assign"},
        ]
    },
    {
        "title": "Permissions",
        "url": "permissions.list",
        "icon": "fa fa-lock",
    },
    {
        "title": "Settings",
        "url": "settings.index",
        "icon": "fa fa-cog",
    },
]
