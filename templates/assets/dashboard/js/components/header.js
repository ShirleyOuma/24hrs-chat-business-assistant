class HeaderNavController {
    constructor() {
        this.sidebar = document.querySelector(".db-sidebar-container");
        this.init();
    }
    init() {
        if (!this.sidebar) return;
    }
    func() {
        if (!this.sidebar) return;
    }
}

// Use window property to avoid redeclaration errors
if (typeof window.headerNavController === 'undefined') {
    window.headerNavController = new HeaderNavController();
}