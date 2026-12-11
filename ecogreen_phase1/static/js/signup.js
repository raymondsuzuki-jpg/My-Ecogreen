(() => {
    const form = document.querySelector("[data-auth-form]");
    if (!form) {
        return;
    }

    const mode = form.dataset.authMode;
    const fields = Object.fromEntries(
        Array.from(
            form.querySelectorAll("input[name]:not([type='hidden'])"),
            (input) => [input.name, input]
        )
    );

    function setFieldError(name, message) {
        const input = fields[name];
        const field = input.closest(".auth-field");
        const errorMessage = field.querySelector(".field-error");

        field.classList.add("has-error");
        input.setAttribute("aria-invalid", "true");
        if (errorMessage) {
            errorMessage.textContent = message;
        }
    }

    function clearFieldError(name) {
        const input = fields[name];
        if (!input) {
            return;
        }

        const field = input.closest(".auth-field");
        const errorMessage = field.querySelector(".field-error");

        field.classList.remove("has-error");
        input.setAttribute("aria-invalid", "false");
        if (errorMessage) {
            errorMessage.textContent = "";
        }
    }

    function validate() {
        const errors = {};
        const email = fields.email.value.trim();
        const password = fields.password.value;
        const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

        if (!email) {
            errors.email = mode === "signup" ? "Email must be filled." : "This field must be filled.";
        } else if (!validEmail || email.length > 254) {
            errors.email = "Enter a valid email address.";
        }

        if (!password) {
            errors.password = mode === "signup" ? "Enter a valid password." : "This field must be filled.";
        }

        if (mode === "signup") {
            const fullName = fields.firstname.value.trim();
            const repeatedPassword = fields["repeat-password"].value;

            if (!fullName) {
                errors.firstname = "Full Name must be filled.";
            } else if (fullName.length < 3) {
                errors.firstname = "Name must be at least 3 characters long.";
            } else if (fullName.length > 80) {
                errors.firstname = "Name must be 80 characters or fewer.";
            }

            if (password && password.length < 8) {
                errors.password = "Password must contain at least 8 characters.";
            }

            if (!repeatedPassword) {
                errors["repeat-password"] = "This field must be filled.";
            } else if (password && password !== repeatedPassword) {
                errors.password = "Passwords do not match.";
                errors["repeat-password"] = "Passwords do not match.";
            }
        }

        return errors;
    }

    form.addEventListener("submit", (event) => {
        Object.keys(fields).forEach(clearFieldError);

        const errors = validate();
        const invalidFields = Object.keys(errors);
        invalidFields.forEach((name) => setFieldError(name, errors[name]));

        if (invalidFields.length > 0) {
            event.preventDefault();
            fields[invalidFields[0]].focus();
        }
    });

    form.addEventListener("input", (event) => {
        const name = event.target.name;
        if (!fields[name]) {
            return;
        }

        if (mode === "login") {
            clearFieldError("email");
            clearFieldError("password");
        } else if (name === "password" || name === "repeat-password") {
            clearFieldError("password");
            clearFieldError("repeat-password");
        } else {
            clearFieldError(name);
        }
    });
})();
