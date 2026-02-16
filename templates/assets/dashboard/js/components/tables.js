/**
 * TableHandler
 * Professional table utility with sorting, multi-column sort, sticky headers, pagination, and dynamic data.
 */
class TableHandler {
    zy
    /**
     * @param {HTMLTableElement} tableElement - Table to manage
     * @param {Object} options - Optional features
     *   options.paginationSize {number} - Rows per page
     */
    constructor(tableElement, options = {}) {
        if (!tableElement || tableElement.tagName !== "TABLE") {
            throw new Error("TableHandler requires a valid <table> element");
        }

        this.table = tableElement;
        this.thead = tableElement.querySelector("thead");
        this.tbody = tableElement.querySelector("tbody");
        this.headers = tableElement.querySelectorAll("thead th");
        this.rows = []; // will hold current table rows
        this.sortState = {}; // track sort direction per column
        this.multiSort = [];
        this.options = options;
        this.currentPage = 1;
        this.rowsPerPage = options.paginationSize || 10;
        // Pagination 
        this.prevBtn = document.getElementById("db-tb-prv-btn");
        this.nextBtn = document.getElementById("db-tb-nxt-btn");
        this.init();
        // this.renderPagination();
        this.serverMode = false

    }

    /** Initialize table functionalities */
    init() {
        this.renderPage();
    }

    /** 
     * --------------------------------------------------------------------------------------------------
     * DATA ACTIONS
     * --------------------------------------------------------------------------------------------------
    */
    /** Populate table with new data */
    populateTable(data = []) {
        if (!data || !data.length) return;

        // Clear table
        this.thead.innerHTML = "";
        this.tbody.innerHTML = "";

        // ===== Build Header from Data Keys =====
        const headerRow = document.createElement("tr");

        Object.keys(data[0]).forEach((key, index) => {
            const th = document.createElement("th");
            if (index === 0) {
                th.classList.add("db-tb-cell", "db-tb-cell--sticky");
            }
            th.classList.add("db-tb-head");
            th.textContent = key;

            // Enable sorting on click
            th.style.cursor = "pointer";
            th.addEventListener("click", (e) => {
                const multi = e.shiftKey; // Shift = multi sort
                this.sortColumn(index, multi);
            });

            headerRow.appendChild(th);
        });

        // Actions column
        const actionTh = document.createElement("th");
        actionTh.textContent = "Actions";
        headerRow.appendChild(actionTh);

        this.thead.appendChild(headerRow);

        // Refresh header reference
        this.headers = this.table.querySelectorAll("thead th");

        // ===== Build Body =====
        data.forEach(rowData => {
            const tr = document.createElement("tr");
            tr.classList.add("db-tb-row");

            Object.values(rowData).forEach((cellData, index) => {
                const td = document.createElement("td");
                if (index === 0) {
                    td.classList.add("db-tb-cell", "db-tb-cell--sticky");
                }
                td.classList.add("db-tb-cell");
                td.textContent = cellData;
                tr.appendChild(td);
            });

            // Actions column
            const tdActions = document.createElement("td");
            tdActions.classList.add("db-tb-cell");
            tdActions.innerHTML = `
            <button class="db-btn btn-md btn-rounded btn-contained btn-primary">
                <i class="fa fa-pencil"></i>
            </button>
            <button class="db-btn btn-md btn-rounded btn-contained btn-error">
                <i class="fa fa-trash"></i>
            </button>
        `;
            tr.appendChild(tdActions);

            this.tbody.appendChild(tr);
        });

        // Refresh rows
        this.rows = Array.from(this.tbody.querySelectorAll("tr"));

        this.currentPage = 1;
        this.renderPage();
        // this.renderPagination();
    }

    /** Filter table rows by search string across all columns */
    filterRows(searchText = "") {
        const lowerSearch = searchText.toLowerCase();
        this.rows.forEach(row => {
            const match = Array.from(row.cells).some(td =>
                td.textContent.toLowerCase().includes(lowerSearch)
            );
            row.style.display = match ? "" : "none";
        });
        this.renderPage();
        // this.renderPagination();
    }

    /** Detect type of column data **/
    detectType(value) {
        if (!value) return "text";
        const numValue = parseFloat(value.replace(/,/g, ""));
        if (!isNaN(numValue)) return "number";
        const dateValue = new Date(value);
        if (!isNaN(dateValue.getTime())) return "date";
        return "text";
    }

    /** Sort a column, supports multi-column if multiSort=true **/
    sortColumn(columnIndex, multiSort = false) {
        const dir = this.sortState[columnIndex] === "asc" ? "desc" : "asc";
        this.sortState[columnIndex] = dir;

        if (multiSort) {
            const existingIndex = this.multiSort.findIndex(m => m.index === columnIndex);
            if (existingIndex >= 0) this.multiSort.splice(existingIndex, 1);
            this.multiSort.push({ index: columnIndex, dir });
        } else {
            this.multiSort = [{ index: columnIndex, dir }];
        }

        this.rows.sort((a, b) => {
            for (const sort of this.multiSort) {
                const cellA = a.cells[sort.index]?.textContent.trim() || "";
                const cellB = b.cells[sort.index]?.textContent.trim() || "";
                const type = this.detectType(cellA);

                let comp = 0;
                switch (type) {
                    case "number":
                        comp = parseFloat(cellA.replace(/,/g, "")) - parseFloat(cellB.replace(/,/g, ""));
                        break;
                    case "date":
                        comp = new Date(cellA) - new Date(cellB);
                        break;
                    default:
                        comp = cellA.localeCompare(cellB);
                }
                if (comp !== 0) return sort.dir === "asc" ? comp : -comp;
            }
            return 0;
        });

        this.renderPage();
        this.updateHeaderIndicators();
    }

    /** Show sort indicators in headers **/
    updateHeaderIndicators() {
        this.headers.forEach((th, i) => {
            th.textContent = th.textContent.replace(/ ▲| ▼/g, "");
            const sort = this.multiSort.find(m => m.index === i);
            if (sort) th.textContent += sort.dir === "asc" ? " ▲" : " ▼";
        });
    }

    /** Clear Filters **/
    clearFilters() {
        // Show all rows
        this.rows.forEach(row => {
            row.style.display = "";
        });

        // Reset to first page
        this.currentPage = 1;

        // Re-render table
        this.renderPage();
        // this.renderPagination
    }


    /** 
     * --------------------------------------------------------------------------------------------------
     * TABLE ROW ACTIONS
     * --------------------------------------------------------------------------------------------------
    */
    /**  Enable select all update **/
    enableRowSelection() {
        if (this.selectionEnabled) return;
        this.selectionEnabled = true;

        const headerRow = this.thead.querySelector("tr");

        // ===== Header Checkbox =====
        const th = document.createElement("th");
        const selectAllCheckbox = document.createElement("input");
        selectAllCheckbox.type = "checkbox";
        selectAllCheckbox.classList.add("db-select-all");

        th.appendChild(selectAllCheckbox);
        headerRow.prepend(th);

        // ===== Row Checkboxes =====
        this.rows.forEach(row => {
            const td = document.createElement("td");

            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.classList.add("db-row-checkbox");

            td.appendChild(checkbox);
            row.prepend(td);

            // Row Highlight
            checkbox.addEventListener("change", () => {
                row.classList.toggle("db-row-selected", checkbox.checked);
                this.updateSelectAllState();
            });
        });

        // Select All Logic
        selectAllCheckbox.addEventListener("change", (e) => {
            this.toggleSelectAll(e.target.checked);
        });
    }

    /** Select all update **/
    updateSelectAllState() {
        const selectAll = this.table.querySelector(".db-select-all");
        const checkboxes = this.table.querySelectorAll(".db-row-checkbox");

        const checkedCount = Array.from(checkboxes).filter(cb => cb.checked).length;

        if (checkedCount === 0) {
            selectAll.checked = false;
            selectAll.indeterminate = false;
        }
        else if (checkedCount === checkboxes.length) {
            selectAll.checked = true;
            selectAll.indeterminate = false;
        }
        else {
            selectAll.checked = false;
            selectAll.indeterminate = true;
        }
    }

    /** Select All **/
    toggleSelectAll(checked) {
        this.rows.forEach(row => {
            const checkbox = row.querySelector(".db-row-checkbox");
            if (checkbox) {
                checkbox.checked = checked;
                row.classList.toggle("db-row-selected", checked);
            }
        });

        this.updateSelectAllState();
    }

    /** Add Bulk Delete Method */
    // This removes rows both from DOM and internal array.
    bulkDelete() {
        const selectedRows = this.getSelectedRows();

        if (!selectedRows.length) return;

        selectedRows.forEach(row => {
            row.remove();
        });

        // Refresh row list
        this.rows = Array.from(this.tbody.querySelectorAll("tr"));

        this.updateSelectAllState();
        this.renderPage();
        // this.renderPagination();
    }

    // Get Selected Rows (DOM)
    getSelectedRows() {
        return this.rows.filter(row => {
            const checkbox = row.querySelector(".db-row-checkbox");
            return checkbox && checkbox.checked;
        });
    }

    // Get Selected Data (Clean Object Output)

    getSelectedData() {
        const selectedRows = this.getSelectedRows();
        const headers = Array.from(this.headers)
            .map(th => th.textContent.trim())
            .filter(h => h !== "Actions"); // ignore actions column

        return selectedRows.map(row => {
            const cells = Array.from(row.cells).slice(1, headers.length + 1);
            const obj = {};
            headers.forEach((header, i) => {
                obj[header] = cells[i]?.textContent.trim();
            });
            return obj;
        });
    }


    /** 
     * --------------------------------------------------------------------------------------------------
     * PAGINATION
     * --------------------------------------------------------------------------------------------------
    */

    /** Render pagination controls */
    // renderPagination() {
    //     let container = document.getElementById("db-tb-pagination");
    //     if (container) container.remove();

    //     container = document.createElement("div");
    //     container.id = "db-tb-pagination";
    //     container.style.margin = "10px 0";
    //     container.style.textAlign = "center";

    //     const visibleRows = this.rows.filter(r => r.style.display !== "none");
    //     const totalPages = Math.ceil(visibleRows.length / this.rowsPerPage);

    //     for (let i = 1; i <= totalPages; i++) {
    //         const btn = document.createElement("button");
    //         btn.textContent = i;
    //         btn.classList.add("db-pill", "pill-sm", "pill-primary", "pill-contained");

    //         if (i === this.currentPage) {
    //             btn.classList.add("active");
    //         }

    //         btn.addEventListener("click", () => {
    //             this.currentPage = i;
    //             this.renderPage();
    //         });

    //         container.appendChild(btn);
    //     }

    //     this.table.parentElement.appendChild(container);
    // }
    renderPage() {
        const visibleRows = this.rows.filter(r => r.style.display !== "none");
        const start = (this.currentPage - 1) * this.rowsPerPage;
        const end = start + this.rowsPerPage;

        this.rows.forEach(r => r.style.display = "none");
        visibleRows.slice(start, end).forEach(r => r.style.display = "");
    }


    getTotalPages() {
        const visibleRows = this.rows.filter(r => r);
        return Math.max(1, Math.ceil(visibleRows.length / this.rowsPerPage));
    }

    getPageInfo() {
        const totalPages = this.getTotalPages();

        return {
            totalRows: totalPages,
            currentPage: this.currentPage,
            totalPages: totalPages,
            rowsPerPage: this.rowsPerPage
        };
    }

    nextPage() {
        const totalPages = this.getTotalPages();

        if (this.currentPage >= totalPages) return;

        this.currentPage++;
        this._updateTableAfterPageChange();
    }

    previousPage() {
        if (this.currentPage <= 1) return;

        this.currentPage--;
        this._updateTableAfterPageChange();
    }

    jumpToPage(pageNumber) {
        const totalPages = this.getTotalPages();

        if (pageNumber < 1) pageNumber = 1;
        if (pageNumber > totalPages) pageNumber = totalPages;

        if (pageNumber === this.currentPage) return;

        this.currentPage = pageNumber;
        this._updateTableAfterPageChange();
    }

    canGoNext() {
        return this.currentPage < this.getTotalPages();
    }

    canGoPrevious() {
        return this.currentPage > 1;
    }

    _updateTableAfterPageChange() {
        // Server-side mode
        if (this.serverMode === true && typeof this.fetchFunction === "function") {
            this._fetchServerPage();
            return;
        }

        // Client-side mode
        // this.renderPage();
        // this.renderPagination();
        // this._updateNavButtons();

        // Update external page info
        if (typeof this.updatePageInfo === "function") {
            this.updatePageInfo(this.getPageInfo());
        }
    }

    _updateNavButtons() {

        if (!this.canGoPrevious()) {
            this.prevBtn?.setAttribute("disabled", "true");
        } else {
            this.prevBtn?.removeAttribute("disabled");
        }

        if (!this.canGoNext()) {
            this.nextBtn?.setAttribute("disabled", "true");
        } else {
            this.nextBtn?.removeAttribute("disabled");
        }
    }




    /** Render the current page */
    renderPage() {
        const visibleRows = this.rows.filter(r => r.style.display !== "none");
        const start = (this.currentPage - 1) * this.rowsPerPage;
        const end = start + this.rowsPerPage;

        // Animate out
        this.tbody.classList.add("db-table-fade-out");

        setTimeout(() => {
            this.rows.forEach(r => r.style.display = "none");
            visibleRows.slice(start, end).forEach(r => r.style.display = "");

            this.tbody.classList.remove("db-table-fade-out");
            this.tbody.classList.add("db-table-fade-in");

            setTimeout(() => {
                this.tbody.classList.remove("db-table-fade-in");
            }, 150);

        }, 100);

        // this.renderPagination();
    }
}
