class FormManager {
    constructor(formSelector) {
        this.form = typeof formSelector === "string" ? document.querySelector(formSelector) : formSelector;
        if (!this.form) return console.error("Form not found");

        this.inputs = this.form.querySelectorAll(".db-form-control");
        this.init();
    }

    init() {
        this.inputs.forEach(input => {
            // Focus / Blur
            input.addEventListener("focus", () => input.classList.add("focus"));
            input.addEventListener("blur", () => input.classList.remove("focus"));

            // Hover
            input.addEventListener("mouseenter", () => input.classList.add("hover"));
            input.addEventListener("mouseleave", () => input.classList.remove("hover"));

            // Live Validation
            input.addEventListener("input", () => this.validateInput(input));
        });

        // Password Toggle
        const passwordToggles = this.form.querySelectorAll(".db-password-toggle");
        passwordToggles.forEach(toggle => {
            toggle.addEventListener("click", (e) => {
                e.preventDefault();
                const input = toggle.parentElement.querySelector("input");
                if (!input) return;
                if (input.type === "password") {
                    input.type = "text";
                    toggle.innerHTML = `<i class="fa fa-eye-slash"></i>`;
                } else {
                    input.type = "password";
                    toggle.innerHTML = `<i class="fa fa-eye"></i>`;
                }
            });
        });

        // Submit
        this.form.addEventListener("submit", (e) => {
            e.preventDefault();
            let valid = true;
            this.inputs.forEach(input => {
                if (!this.validateInput(input)) valid = false;
            });
            if (valid) {
                console.log("Form Submitted Successfully!");
            } else {
                console.log("Fix errors before submitting.");
            }
        });
    }

    validateInput(input) {
        const errorDiv = input.parentElement.querySelector(".error-msg");
        if (!errorDiv) return true;

        let valid = true;

        // Required
        if (input.hasAttribute("required") && !input.value.trim()) {
            valid = false;
            errorDiv.textContent = "This field is required";
        }

        // Email
        else if (input.type === "email" && input.value) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            valid = emailRegex.test(input.value);
            errorDiv.textContent = valid ? "" : "Invalid email address";
        }

        // Password length example
        else if (input.type === "password" && input.value && input.value.length < 6) {
            valid = false;
            errorDiv.textContent = "Password must be at least 6 characters";
        }

        else {
            errorDiv.textContent = "";
        }

        // Toggle classes
        input.classList.toggle("invalid", !valid);
        input.classList.toggle("valid", valid && input.value.trim() !== "");

        return valid;
    }

    resetForm() {
        this.inputs.forEach(input => {
            input.value = "";
            input.classList.remove("focus", "hover", "valid", "invalid");
            const errorDiv = input.parentElement.querySelector(".error-msg");
            if (errorDiv) errorDiv.textContent = "";
        });
    }
}

// Initialize
document.addEventListener("DOMContentLoaded", () => {
    new FormManager("#exampleForm");
});
