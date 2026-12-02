// Toggle visibility password input
function togglePassword(inputId, btn) {
    const input = document.getElementById(inputId);
    if (!input) return;

    const trigger = btn || input.parentElement.querySelector(".toggle-pass-btn");
    if (input.type === "password") {
        input.type = "text";
        if (trigger && !trigger.querySelector("svg")) {
            trigger.textContent = "Sembunyi";
        } else if (trigger) {
            trigger.setAttribute("aria-pressed", "true");
            trigger.title = "Sembunyikan Password";
        }
    } else {
        input.type = "password";
        if (trigger && !trigger.querySelector("svg")) {
            trigger.textContent = "Lihat";
        } else if (trigger) {
            trigger.setAttribute("aria-pressed", "false");
            trigger.title = "Lihat Password";
        }
    }
}

// Validasi sederhana di sisi client sebelum form register dikirim
document.addEventListener("DOMContentLoaded", () => {
    const registerForm = document.getElementById("registerForm");

    if (registerForm) {
        registerForm.addEventListener("submit", (e) => {
            const usernameInput = document.getElementById("username");
            const username = usernameInput ? usernameInput.value.trim() : "";
            if (username.includes(" ")) {
                e.preventDefault();
                alert("Username tidak boleh mengandung spasi!");
            }
        });
    }
});
