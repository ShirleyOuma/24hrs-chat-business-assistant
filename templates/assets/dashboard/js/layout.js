/**
 * ============================================
 * BreakpointListener Utility
 * ============================================
 * 
 * Listens for:
 *  - Window load
 *  - Window resize
 * 
 * Detects active breakpoint based on max-width
 * and triggers registered callbacks only when
 * the breakpoint actually changes.
 * 
 * Also provides layout + component resizing helpers.
 * 
 * Usage:
 *  const bp = new BreakpointListener({...});
 *  bp.addListener((breakpoint) => { ... });
 */

class BreakpointListener {

    /**
     * Creates a new BreakpointListener instance.
     *
     * @param {Object<string, number>} breakpoints
     * Object where:
     *  - key = breakpoint name
     *  - value = max-width in pixels
     *
     * Example:
     * {
     *   lg: 1200,
     *   md: 900,
     *   sm: 700,
     *   xs: 500
     * }
     */
    constructor(breakpoints) {

        /** @type {Object<string, number>} */
        this.breakpoints = breakpoints;

        /** @type {string|null} */
        this.currentBreakpoint = null;

        /** @type {Function[]} */
        this.listeners = [];

        // Layout elements
        this.layoutRightColumn = document.querySelector(".db-main-col-2");
        this.layoutLeftColumn = document.querySelector(".db-main-col-1");
        this.sidebar = document.querySelector(".db-sidebar-container");
        this.collapseBtns = document.querySelectorAll(".db-collapse-btn");

        // Bind context
        this.handleResize = this.handleResize.bind(this);
        this.handleLoad = this.handleLoad.bind(this);

        // Attach listeners
        window.addEventListener("load", this.handleLoad);
        window.addEventListener("resize", this.handleResize);
    }

    /**
     * Registers a callback function.
     * The callback fires when breakpoint changes.
     *
     * @param {Function} callback
     * Receives current breakpoint as argument.
     */
    addListener(callback) {
        if (typeof callback === "function") {
            this.listeners.push(callback);
        }
    }

    /**
     * Executes when window fully loads.
     * Ensures layout is correctly initialized.
     *
     * @private
     */
    handleLoad() {
        this.updateBreakpoint();
        this.executeListeners();
    }

    /**
     * Executes on window resize.
     * Only triggers listeners if breakpoint changed.
     *
     * @private
     */
    handleResize() {
        const oldBreakpoint = this.currentBreakpoint;

        this.updateBreakpoint();

        if (oldBreakpoint !== this.currentBreakpoint) {
            this.executeListeners();
        }
    }

    /**
     * Determines active breakpoint based on window width.
     *
     * @private
     */
    updateBreakpoint() {

        const width = window.innerWidth;
        let matched = null;

        // Sort breakpoints from smallest to largest
        const sorted = Object.entries(this.breakpoints)
            .sort((a, b) => a[1] - b[1]);

        for (const [name, maxWidth] of sorted) {
            if (width <= maxWidth) {
                matched = name;
                break;
            }
        }

        // If none matched, it's larger than largest breakpoint
        this.currentBreakpoint = matched || "xl";
    }

    /**
     * Executes all registered listeners.
     *
     * @private
     */
    executeListeners() {
        this.listeners.forEach(cb => cb(this.currentBreakpoint));
    }

    /**
     * Adjusts grid layout based on breakpoint.
     *
     * @param {string} bp - Current breakpoint
     */
    resizeLayout(bp) {

        if (!this.layoutLeftColumn || !this.layoutRightColumn) return;

        if (["xs", "sm", "md"].includes(bp)) {

            // Remove sidebar grid column
            this.layoutLeftColumn.classList.remove("db-col", "db-col1");

            // Expand main column
            this.layoutRightColumn.classList.remove("db-col2");
            this.layoutRightColumn.classList.add("db-col1");

            // Fix sidebar overlay
            this.sidebar?.classList.add("db-sidebar-fixed", "left", "close-left");

        } else {

            // Restore sidebar column
            this.layoutLeftColumn.classList.add("db-col", "db-col1");

            // Restore main content grid
            this.layoutRightColumn.classList.remove("db-col1");
            this.layoutRightColumn.classList.add("db-col2");

            // Restore sidebar
            this.sidebar?.classList.remove("db-sidebar-fixed", "left", "close-left");
        }
    }

    /**
     * Shows or hides header/sidebar collapse buttons
     * depending on breakpoint.
     *
     * @param {string} bp - Current breakpoint
     */
    hideShowComponents(bp) {

        if (!this.collapseBtns.length) return;

        const isMobile = ["xs", "sm", "md"].includes(bp);

        this.collapseBtns.forEach(btn => {
            btn.classList.toggle("d-none", !isMobile);
            btn.setAttribute("aria-disabled", String(!isMobile));
        });
    }

    /**
     * Returns current breakpoint.
     *
     * @returns {string|null}
     */
    getCurrentBreakpoint() {
        return this.currentBreakpoint;
    }
}


/* ============================================
   USAGE
============================================ */

const breakpoints = {
    lg: 1200,
    md: 900,
    sm: 700,
    xs: 500
};

const bpListener = new BreakpointListener(breakpoints);

// Register layout handler
bpListener.addListener((bp) => {
    bpListener.resizeLayout(bp);
    bpListener.hideShowComponents(bp);
});
