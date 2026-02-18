
/**
 * Tickets
 * Accounts
 * Users
 * Analytics
 * Settings
 * 
 */

// <!-- Business Logic -->


// const {
//     assign,
//     transfer,
//     updateStatus,
//     list,
//     getById,
//     getByIds
// } = ticketServices

//   list(
    
//   )

class NotificationsController {
    constructor() {
        this.sidebar = document.querySelector(".db-sidebar-container");
        this.init();
    }

    init() {
        if (!this.sidebar) return;
    };

    accounts() {
        if (!this.sidebar) return;
    };

    users() {
        if (!this.sidebar) return;
    };

    trackers() {
        if (!this.sidebar) return;
    };

    roles() {
        if (!this.sidebar) return;
    };

    permissions() {
        if (!this.sidebar) return;
    };
    
    errorHandler(){
        if (!this.sidebar) return;
    };

}

// Instantiate
const sb = new NotificationsController();