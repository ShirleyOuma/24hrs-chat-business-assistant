/**
 * ==============================================
 * Router / Navigation Context for Jinja2 Themes
 * ==============================================
 * Supports:
 *  - Nested menu items (children)
 *  - Active route highlighting
 *  - Context-aware navigation
 *
 * Usage:
 *  const router = new Router([
 *    { name: "Home", path: "/", icon: "fa-home" },
 *    { name: "Accounts", path: "/accounts", icon: "fa-users", children: [
 *      { name: "All Accounts", path: "/accounts/all" },
 *      { name: "Create Account", path: "/accounts/create" }
 *    ]},
 *  ]);
 *  router.init();
 */


/**
 * Navigation Item Type
 * @typedef {Object} NavItem
 * @property {string} name - Display name
 * @property {string} path - URL path
 * @property {string} [icon] - Optional font-awesome icon
 * @property {Array<NavItem>} [children] - Nested menu items
 */

class Router {
  /**
   * @param {Array<NavItem>} routes
   * @param {string} activeClass - CSS class for active menu
   * @param {string} containerSelector - DOM container to render menu
   */
  constructor(routes = [], activeClass = "active", containerSelector = "#nav") {
    this.routes = routes;
    this.activeClass = activeClass;
    this.container = document.querySelector(containerSelector);
    this.currentPath = window.location.pathname;
  }

  /**
   * Initialize the router
   */
  init() {
    console.log(this.container);

    if (!this.container) return;
    this.renderMenu(this.routes, this.container);
    this.setActiveLink(this.currentPath);
    this.bindEvents();
  }

  /**
   * Handles Collapse
   */
  collapse(target) {
    // Add 'active' to the child dropdown of the clicked menu
    const childDropdown = target.querySelector(".sb-nav-dropdown");

    if (childDropdown) {
      if (childDropdown.classList.contains("active")) {
        childDropdown.classList.remove("active");
      } else {
        childDropdown.classList.add("active");
      }
    }
  }

  /**
   * Render menu recursively
   * @param {Array<NavItem>} routes
   * @param {HTMLElement} container
   */
  renderMenu(routes, container) {

    routes.forEach((route) => {

      // MAIN LINK
      const link = document.createElement("a");
      link.classList.add("db-sidebar-nav");

      if (!route.children) { link.href = route.path };

      /*
       * ======================
       * TOP NAV SECTION
       * ======================
       */
      const nav = document.createElement("div");
      nav.classList.add("sb-nav");

      // Icon
      const iconWrapper = document.createElement("div");
      iconWrapper.classList.add("sb-nav-icon");
      iconWrapper.innerHTML = `<i class="fa ${route.icon || ''}"></i>`;

      // Text
      const text = document.createElement("div");
      text.classList.add("sb-nav-text");
      text.textContent = route.name;



      nav.appendChild(iconWrapper);
      nav.appendChild(text);

      // Counter
      if (route.counter) {
        const counter = document.createElement("div");
        counter.classList.add("db-pill", "pill-xs");
        counter.textContent = route.count || 0;
        nav.appendChild(counter);
      }

      link.appendChild(nav);

      /*
       * ======================
       * DROPDOWN (IF CHILDREN)
       * ======================
       */
      if (route.children && route.children.length > 0) {

        const dropdown = document.createElement("div");
        dropdown.classList.add("sb-nav-dropdown", "db-collapse");

        const ul = document.createElement("ul");
        ul.classList.add("sb-nav-dropdown-list-menu");

        route.children.forEach((child) => {

          const li = document.createElement("li");
          li.classList.add("sb-nav-dropdown-list-item");

          if (child.counter) {

            li.innerHTML = `
            <div class="sb-list-icon">
                <i class="fa ${child.icon || ''}"></i>
            </div>
            <div class="sb-list-text">${child.name}</div>
            <div class="sb-nav-counter">${child.count || 0}</div>
          `;

          } else {

            li.innerHTML = `
            <div class="sb-list-icon">
                <i class="fa ${child.icon || ''}"></i>
            </div>
            <div class="sb-list-text">${child.name}</div>
          `;

          };


          ul.appendChild(li);
        });

        dropdown.appendChild(ul);
        link.appendChild(dropdown);
      }

      container.appendChild(link);
    });
  }


  /**
   * Set active link based on current URL
   * @param {string} path
   */
  setActiveLink(path) {
    const links = this.container.querySelectorAll("a");
    links.forEach((link) => {
      if (link.pathname === path) {
        link.classList.add(this.activeClass);
        // Open parent menu
        const parentLi = link.closest(".has-children");
        if (parentLi) parentLi.classList.add("open");
      }
    });
  }

  /**
   * Bind click events for dynamic navigation
   */
  bindEvents() {
    this.container.addEventListener("click", (e) => {
      const target = e.target.closest("a");
      if (!target) return;

      e.preventDefault();
      const path = target.getAttribute("href");

      // Update URL without reload
      window.history.pushState({}, "", (path));
      this.currentPath = path;

      // Update active link
      this.container.querySelectorAll("a").forEach((link) => link.classList.remove(this.activeClass));
      target.classList.add(this.activeClass);

      // Optional: trigger callback for route change
      if (this.onRouteChange) this.onRouteChange(join(path));
    });

    // Handle browser back/forward buttons
    window.addEventListener("popstate", () => {
      this.currentPath = window.location.pathname;
      this.setActiveLink(this.currentPath);
      if (this.onRouteChange) this.onRouteChange(this.currentPath);
    });
  }

  /**
   * Optional route change callback
   * @param {Function} callback
   */
  onRouteChangeCallback(callback) {
    this.onRouteChange = callback;
  }
}


const basePath = "chatbot/api/v1/assistant/admin/dash"

const navRoutes = [
  { name: "Dashboard", path: "/", icon: "fa-dashboard" },
  { name: "Tickets", counter: true, path: `/tickets`, icon: "fa-ticket" },
  {
    name: "Accounts", path: "/accounts", icon: "fa-briefcase", children: [
      { name: "All Accounts", path: "/accounts/all", icon: "fa-plus" },
      { name: "Create Account", path: "/accounts/create", icon: "fa-plus" },
    ]
  },
  {
    name: "users", path: "/users", icon: "fa-users", children: [
      { name: "add", path: "/users/all", icon: "fa-plus" },
      { name: "list", path: "/users/create", icon: "fa-plus" }
    ]
  },
  {
    name: "analytics", path: "/analytics", icon: "fa-area-chart", children: [
      { name: "add", path: "/users/all", icon: "fa-plus" },
      { name: "list", path: "/users/create", icon: "fa-plus" }
    ]
  },
  {
    name: "Settings", path: "/settings", icon: "fa-cog", children: [
      { name: "llm", path: "/users/all", icon: "fa-plus" },
      { name: "intents", path: "/users/create", icon: "fa-plus" },
      { name: "database", path: "/users/create", icon: "fa-plus" },
      { name: "appearance", path: "/users/create", icon: "fa-plus" }
    ]
  }
];

const router = new Router(navRoutes, "active", "#db-sidebar-menu-1");

router.init();

// // Optional: handle route changes dynamically
// router.onRouteChangeCallback((path) => {
//   console.log("Route changed to:", path);
//   // e.g., fetch content via AJAX for the current route
// });


// HANDLE COLAPSE 
const _nav_menu_items = document.querySelectorAll(".db-sidebar-nav");

_nav_menu_items.forEach(item => {
  item.addEventListener("click", () => {
       router.collapse(item)
  });
});