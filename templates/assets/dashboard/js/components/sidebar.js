class SidebarController {
    constructor() {
        this.sidebar = document.querySelector(".db-sidebar-container");
        this.sidebarColumn = document.querySelector(".db-main-col-1");
        this.mainColumn = document.querySelector(".db-main-col-2");
        this.init();
    }

    init() {
        if (!this.sidebar) return;

        // Use event delegation so dynamically added buttons work
        document.addEventListener("click", (e) => {
            const btn = e.target.closest(".db-collapse-btn");
            if (!btn) return;

            this.toggleSidebar();
        });
    }

    toggleSidebar() {

        if (!this.sidebar) return;
        if (!this.sidebarColumn) return;

        // Toggle Grig Layout  Side Column
        this.sidebarColumn.classList.toggle("db-col");
        this.sidebarColumn.classList.toggle("db-col1");

        // Toggle Grig Layout Main Content Column
        this.mainColumn.classList.toggle("db-col1");
        this.mainColumn.classList.toggle("db-col3");
        
        // Toggle Sidebar Layout 
        this.sidebar.classList.toggle("open-left");
        this.sidebar.classList.toggle("close-left");
    }
    
    collapseSidebar() {
        if (!this.sidebar) return;
    }
    
}

// Instantiate
const sb_ = new SidebarController();
