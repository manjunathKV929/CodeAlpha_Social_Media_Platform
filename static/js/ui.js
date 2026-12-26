/**
 * Safe DOM builders, feedback alerts, confirmation dialog, and shared UI helpers.
 */

import { apiRequest } from "./api.js";

export function defaultAvatarUrl() {
  return document.body.dataset.defaultAvatar || "/static/img/default-avatar.svg";
}

export function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === undefined || value === null || value === false) {
      continue;
    }
    if (key === "className") {
      node.className = String(value);
    } else if (key === "text") {
      node.textContent = String(value);
    } else if (key === "dataset" && typeof value === "object") {
      for (const [dKey, dVal] of Object.entries(value)) {
        node.dataset[dKey] = String(dVal);
      }
    } else if (key === "value" && ("value" in node)) {
      node.value = String(value);
    } else if (value === true) {
      node.setAttribute(key, "");
    } else {
      node.setAttribute(key, String(value));
    }
  }
  const childList = Array.isArray(children) ? children : [children];
  for (const child of childList) {
    if (child === null || child === undefined || child === false) {
      continue;
    }
    if (typeof child === "string" || typeof child === "number") {
      node.appendChild(document.createTextNode(String(child)));
    } else {
      node.appendChild(child);
    }
  }
  return node;
}

export function isSafeHttpUrl(rawUrl) {
  if (!rawUrl || typeof rawUrl !== "string") {
    return false;
  }
  try {
    const parsed = new URL(rawUrl);
    return parsed.protocol === "http:" || parsed.protocol === "https:";
  } catch {
    return false;
  }
}

export function formatTimestamp(isoString) {
  if (!isoString) {
    return "";
  }
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) {
    return "";
  }
  return date.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function showToast(message, variant = "info") {
  const region = document.getElementById("toast-region");
  if (!region) {
    return;
  }
  const toast = el("div", {
    className: `toast${variant === "error" ? " toast-error" : variant === "success" ? " toast-success" : ""}`,
    text: message,
  });
  region.appendChild(toast);
  window.setTimeout(() => {
    toast.remove();
  }, 4000);
}

export function clearFormErrors(form, alertEl = null) {
  if (alertEl) {
    alertEl.textContent = "";
    alertEl.classList.add("hidden");
  }
  if (!form) {
    return;
  }
  for (const span of form.querySelectorAll("[data-error-for]")) {
    span.textContent = "";
  }
}

export function showFormErrors(form, error, alertEl = null) {
  if (alertEl) {
    alertEl.textContent = error.message || "Something went wrong.";
    alertEl.classList.remove("hidden");
  }
  if (!form || !error.errors) {
    return;
  }
  for (const [field, messages] of Object.entries(error.errors)) {
    const target = form.querySelector(`[data-error-for="${field}"]`);
    if (target) {
      target.textContent = Array.isArray(messages) ? String(messages[0]) : String(messages);
    }
  }
}

export function setButtonBusy(button, isBusy, busyLabel) {
  if (!button) {
    return;
  }
  if (isBusy) {
    if (!button.dataset.originalLabel) {
      button.dataset.originalLabel = button.textContent || "";
    }
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
    if (busyLabel) {
      button.textContent = busyLabel;
    }
  } else {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    if (button.dataset.originalLabel) {
      button.textContent = button.dataset.originalLabel;
    }
  }
}

export function confirmAction({
  title = "Confirm action",
  message = "Are you sure you want to continue?",
  confirmLabel = "Delete",
} = {}) {
  const dialog = document.getElementById("confirm-dialog");
  if (!dialog || typeof dialog.showModal !== "function") {
    return Promise.resolve(window.confirm(message));
  }

  const titleEl = document.getElementById("confirm-dialog-title");
  const msgEl = document.getElementById("confirm-dialog-message");
  const cancelBtn = document.getElementById("confirm-cancel-btn");
  const acceptBtn = document.getElementById("confirm-accept-btn");

  titleEl.textContent = title;
  msgEl.textContent = message;
  acceptBtn.textContent = confirmLabel;

  return new Promise((resolve) => {
    const cleanup = (result) => {
      cancelBtn.removeEventListener("click", onCancel);
      acceptBtn.removeEventListener("click", onAccept);
      dialog.removeEventListener("cancel", onDialogCancel);
      if (dialog.open) {
        dialog.close();
      }
      resolve(result);
    };

    const onCancel = () => cleanup(false);
    const onAccept = () => cleanup(true);
    const onDialogCancel = (event) => {
      event.preventDefault();
      cleanup(false);
    };

    cancelBtn.addEventListener("click", onCancel);
    acceptBtn.addEventListener("click", onAccept);
    dialog.addEventListener("cancel", onDialogCancel);
    dialog.showModal();
  });
}

export function renderUserRow(user, { onFollowChange } = {}) {
  const avatar = el("img", {
    className: "avatar",
    src: user.avatar_url || defaultAvatarUrl(),
    alt: `Avatar for ${user.username}`,
    loading: "lazy",
  });

  const infoLink = el(
    "a",
    { className: "post-author-link", href: `/users/${user.id}/` },
    [
      avatar,
      el("div", { className: "author-meta" }, [
        el("span", { className: "author-display-name", text: user.display_name || user.username }),
        el("span", { className: "author-username", text: `@${user.username}` }),
        user.bio ? el("p", { className: "user-row-bio", text: user.bio }) : null,
      ]),
    ]
  );

  const row = el("div", { className: "user-row" }, [
    el("div", { className: "user-row-info" }, [infoLink]),
  ]);

  if (!user.is_self) {
    let isFollowing = Boolean(user.is_following);
    const followBtn = el("button", {
      type: "button",
      className: isFollowing ? "btn btn-secondary btn-sm" : "btn btn-primary btn-sm",
      text: isFollowing ? "Following" : "Follow",
    });
    followBtn.setAttribute("aria-pressed", String(isFollowing));

    followBtn.addEventListener("click", async () => {
      if (followBtn.disabled) {
        return;
      }
      followBtn.disabled = true;
      try {
        const result = await apiRequest(`/api/users/${user.id}/follow/`, {
          method: isFollowing ? "DELETE" : "POST",
        });
        isFollowing = Boolean(result.following);
        followBtn.textContent = isFollowing ? "Following" : "Follow";
        followBtn.className = isFollowing
          ? "btn btn-secondary btn-sm"
          : "btn btn-primary btn-sm";
        followBtn.setAttribute("aria-pressed", String(isFollowing));
        if (typeof onFollowChange === "function") {
          onFollowChange(user.id, result);
        }
      } catch (err) {
        showToast(err.message || "Could not update follow status.", "error");
      } finally {
        followBtn.disabled = false;
      }
    });

    row.appendChild(followBtn);
  }

  return row;
}
