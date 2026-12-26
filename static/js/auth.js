/**
 * Authentication handlers for login, registration, and logout.
 */

import { apiRequest } from "./api.js";
import {
  clearFormErrors,
  setButtonBusy,
  showFormErrors,
  showToast,
} from "./ui.js";

function initLoginForm() {
  const form = document.getElementById("login-form");
  if (!form) {
    return;
  }
  const errorBox = document.getElementById("login-error");
  const submitBtn = document.getElementById("login-submit-btn");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFormErrors(form, errorBox);

    const username = form.username.value.trim();
    const password = form.password.value;
    if (!username || !password) {
      showFormErrors(form, {
        message: "Please enter both username and password.",
        errors: {
          username: !username ? "Username is required." : "",
          password: !password ? "Password is required." : "",
        },
      }, errorBox);
      return;
    }

    setButtonBusy(submitBtn, true, "Signing in...");
    try {
      await apiRequest("/api/auth/login/", {
        method: "POST",
        body: { username, password },
        skipAuthRedirect: true,
      });
      window.location.assign("/");
    } catch (err) {
      showFormErrors(form, err, errorBox);
    } finally {
      setButtonBusy(submitBtn, false);
    }
  });
}

function initRegisterForm() {
  const form = document.getElementById("register-form");
  if (!form) {
    return;
  }
  const errorBox = document.getElementById("register-error");
  const submitBtn = document.getElementById("register-submit-btn");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFormErrors(form, errorBox);

    const username = form.username.value.trim();
    const displayName = form.display_name.value.trim();
    const email = form.email.value.trim();
    const password = form.password.value;
    const passwordConfirm = form.password_confirm.value;

    const clientErrors = {};
    if (!username) {
      clientErrors.username = "Username is required.";
    }
    if (!email) {
      clientErrors.email = "Email is required.";
    }
    if (password.length < 8) {
      clientErrors.password = "Password must be at least 8 characters.";
    }
    if (password !== passwordConfirm) {
      clientErrors.password_confirm = "Passwords do not match.";
    }

    if (Object.keys(clientErrors).length > 0) {
      showFormErrors(form, {
        message: "Please fix the highlighted fields.",
        errors: clientErrors,
      }, errorBox);
      return;
    }

    setButtonBusy(submitBtn, true, "Creating account...");
    try {
      await apiRequest("/api/auth/register/", {
        method: "POST",
        body: {
          username,
          display_name: displayName,
          email,
          password,
        },
        skipAuthRedirect: true,
      });
      window.location.assign("/");
    } catch (err) {
      showFormErrors(form, err, errorBox);
    } finally {
      setButtonBusy(submitBtn, false);
    }
  });
}

function initLogoutButton() {
  const logoutBtn = document.getElementById("logout-btn");
  if (!logoutBtn) {
    return;
  }
  logoutBtn.addEventListener("click", async () => {
    if (logoutBtn.disabled) {
      return;
    }
    logoutBtn.disabled = true;
    try {
      await apiRequest("/api/auth/logout/", { method: "POST" });
      window.location.assign("/login/");
    } catch (err) {
      showToast(err.message || "Could not log out.", "error");
      logoutBtn.disabled = false;
    }
  });
}

initLoginForm();
initRegisterForm();
initLogoutButton();
