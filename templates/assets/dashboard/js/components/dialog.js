class DialogManager {

  static stack = [];

  static open(dialogInstance) {

    this.stack.push(dialogInstance);

    const zIndex = 1000 + this.stack.length * 2;

    dialogInstance.overlay.style.zIndex = zIndex;
    dialogInstance.dialog.style.zIndex = zIndex + 1;

    document.body.style.overflow = "hidden";
  }

  static close(dialogInstance) {

    this.stack = this.stack.filter(d => d !== dialogInstance);

    if (this.stack.length === 0) {
      document.body.style.overflow = "";
    }
  }

  static getTop() {
    return this.stack[this.stack.length - 1];
  }
}

class Dialog {

  constructor({ title = "", content = "", size = "md", animation = "fade" } = {}) {

    this.title = title;
    this.content = content;
    this.size = size;
    this.animation = animation;

    this._previousActiveElement = null;

    this._mount();
  }

  /* ======================= */
  /* Mount DOM Automatically */
  /* ======================= */
  _mount() {

    this.overlay = document.createElement("div");
    this.overlay.className = "db-dialog-overlay";

    this.dialog = document.createElement("div");
    this.dialog.className = `db-dialog db-dialog--${this.size} db-dialog--${this.animation}`;
    this.dialog.setAttribute("role", "dialog");
    this.dialog.setAttribute("aria-modal", "true");
    this.dialog.setAttribute("tabindex", "-1");

    this.dialog.innerHTML = `
      <div class="db-dialog__header">
        <span>${this.title}</span>
        <button data-close>&times;</button>
      </div>
      <div class="db-dialog__body">${this.content}</div>
      <div class="db-dialog__footer"></div>
    `;

    document.body.appendChild(this.overlay);
    document.body.appendChild(this.dialog);

    this._attachEvents();
  }

  /* ======================= */
  /* Focus Trap */
  /* ======================= */
  _trapFocus(e) {

    if (e.key !== "Tab") return;

    const focusable = this.dialog.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    );

    const first = focusable[0];
    const last = focusable[focusable.length - 1];

    if (e.shiftKey) {
      if (document.activeElement === first) {
        e.preventDefault();
        last.focus();
      }
    } else {
      if (document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  }

  /* ======================= */
  /* Events */
  /* ======================= */
  _attachEvents() {

    this.overlay.addEventListener("click", () => this.close());

    this.dialog.addEventListener("click", e => {
      if (e.target.hasAttribute("data-close")) {
        this.close();
      }
    });

    document.addEventListener("keydown", this._handleKeyDown = (e) => {

      if (DialogManager.getTop() !== this) return;

      if (e.key === "Escape") {
        this.close();
      }

      this._trapFocus(e);
    });
  }

  /* ======================= */
  /* Open */
  /* ======================= */
  open() {

    this._previousActiveElement = document.activeElement;

    DialogManager.open(this);

    requestAnimationFrame(() => {
      this.overlay.classList.add("is-open");
      this.dialog.classList.add("is-open");
      this.dialog.focus();
    });
  }

  /* ======================= */
  /* Close */
  /* ======================= */
  close() {

    this.overlay.classList.remove("is-open");
    this.dialog.classList.remove("is-open");

    DialogManager.close(this);

    setTimeout(() => {
      this._unmount();
    }, 250);
  }

  /* ======================= */
  /* Unmount */
  /* ======================= */
  _unmount() {

    document.removeEventListener("keydown", this._handleKeyDown);

    this.overlay.remove();
    this.dialog.remove();

    if (this._previousActiveElement) {
      this._previousActiveElement.focus();
    }
  }

}

// Promise-Based Confirm Dialog
// function confirmDialog(message, options = {}) {

//   return new Promise((resolve) => {

//     const dialog = new Dialog({
//       title: options.title || "Confirm",
//       content: `<p>${message}</p>`,
//       size: "sm",
//       animation: "slide"
//     });

//     const footer = dialog.dialog.querySelector(".db-dialog__footer");

//     footer.innerHTML = `
//       <button data-cancel>Cancel</button>
//       <button data-confirm>Confirm</button>
//     `;

//     footer.querySelector("[data-confirm]").addEventListener("click", () => {
//       dialog.close();
//       resolve(true);
//     });

//     footer.querySelector("[data-cancel]").addEventListener("click", () => {
//       dialog.close();
//       resolve(false);
//     });

//     dialog.open();
//   });
// }

// ✅ Usage
// confirmDialog("Delete this record?")
//   .then(result => {
//     if (result) {
//       console.log("Confirmed");
//     } else {
//       console.log("Cancelled");
//     }
//   });