/* Simple Job Portal - Client-side interactivity */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Toggle Company Name visibility on Registration page based on selected role
    const roleSelect = document.getElementById("role");
    const companyFieldGroup = document.getElementById("company-field-group");

    if (roleSelect && companyFieldGroup) {
        const syncCompanyVisibility = function () {
            if (roleSelect.value === "employer") {
                companyFieldGroup.style.display = "block";
            } else {
                companyFieldGroup.style.display = "none";
            }
        };
        syncCompanyVisibility();
        roleSelect.addEventListener("change", syncCompanyVisibility);
    }

    // 2. Demo credential quick-fill buttons on Login page
    const demoButtons = document.querySelectorAll("[data-demo-email]");
    demoButtons.forEach(function (btn) {
        btn.addEventListener("click", function () {
            const emailInput = document.getElementById("email");
            const passwordInput = document.getElementById("password");
            if (emailInput && passwordInput) {
                emailInput.value = btn.getAttribute("data-demo-email");
                passwordInput.value = btn.getAttribute("data-demo-password");
            }
        });
    });

    // 3. Auto-dismiss non-error flash alerts after 5 seconds
    const alerts = document.querySelectorAll(".alert.auto-dismiss");
    alerts.forEach(function (alertEl) {
        setTimeout(function () {
            if (typeof bootstrap !== "undefined" && bootstrap.Alert) {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
                bsAlert.close();
            } else {
                alertEl.remove();
            }
        }, 5000);
    });

    // 4. Live character counter for textareas with data-max-chars
    const countedTextareas = document.querySelectorAll("textarea[data-max-chars]");
    countedTextareas.forEach(function (textarea) {
        const maxChars = parseInt(textarea.getAttribute("data-max-chars"), 10);
        const counterId = textarea.getAttribute("data-counter-target");
        const counterEl = counterId ? document.getElementById(counterId) : null;
        if (!counterEl || isNaN(maxChars)) {
            return;
        }
        const updateCount = function () {
            const remaining = maxChars - textarea.value.length;
            counterEl.textContent = textarea.value.length + " / " + maxChars + " characters";
            counterEl.classList.toggle("text-danger", remaining < 0);
        };
        updateCount();
        textarea.addEventListener("input", updateCount);
    });

    // 5. Confirmation handler for delete / withdraw actions
    const confirmForms = document.querySelectorAll("form[data-confirm]");
    confirmForms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const message = form.getAttribute("data-confirm") || "Are you sure you want to proceed?";
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
});
