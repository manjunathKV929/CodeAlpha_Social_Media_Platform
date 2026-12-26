/**
 * Profile view (posts, followers, following, follow/unfollow) and Edit Profile page.
 */

import { apiRequest } from "./api.js";
import { createPostCard } from "./post-card.js";
import {
  clearFormErrors,
  defaultAvatarUrl,
  el,
  formatTimestamp,
  isSafeHttpUrl,
  renderUserRow,
  setButtonBusy,
  showFormErrors,
  showToast,
} from "./ui.js";

function initProfilePage() {
  const root = document.getElementById("profile-root");
  if (!root) {
    return;
  }

  const userId = root.dataset.profileUserId;
  const loadingEl = document.getElementById("profile-loading");
  const errorEl = document.getElementById("profile-error");
  const contentEl = document.getElementById("profile-content");

  const avatarEl = document.getElementById("profile-avatar");
  const nameEl = document.getElementById("profile-heading");
  const usernameEl = document.getElementById("profile-username");
  const bioEl = document.getElementById("profile-bio");
  const metaEl = document.getElementById("profile-meta");
  const actionsEl = document.getElementById("profile-actions");

  const postsCountEl = document.getElementById("stat-posts-count");
  const followersCountEl = document.getElementById("stat-followers-count");
  const followingCountEl = document.getElementById("stat-following-count");

  const tabButtons = Array.from(document.querySelectorAll("[data-tab]"));
  const listStatusEl = document.getElementById("profile-list-status");
  const listContainerEl = document.getElementById("profile-list-container");
  const paginationEl = document.getElementById("profile-pagination");
  const prevBtn = document.getElementById("profile-prev-btn");
  const nextBtn = document.getElementById("profile-next-btn");
  const pageInfoEl = document.getElementById("profile-page-info");

  let activeTab = "posts";
  let currentPage = 1;
  let profileData = null;

  function renderProfileHeader(data) {
    profileData = data;
    avatarEl.src = data.avatar_url || defaultAvatarUrl();
    avatarEl.alt = `Avatar for ${data.username}`;
    nameEl.textContent = data.display_name || data.username;
    usernameEl.textContent = `@${data.username}`;

    if (data.bio) {
      bioEl.textContent = data.bio;
      bioEl.classList.remove("hidden");
    } else {
      bioEl.classList.add("hidden");
    }

    metaEl.replaceChildren();
    if (data.location) {
      metaEl.appendChild(el("li", { text: `Location: ${data.location}` }));
    }
    if (isSafeHttpUrl(data.website)) {
      metaEl.appendChild(
        el("li", {}, [
          "Website: ",
          el("a", {
            href: data.website,
            target: "_blank",
            rel: "noopener noreferrer",
            text: data.website,
          }),
        ])
      );
    }
    if (data.date_joined) {
      metaEl.appendChild(el("li", { text: `Joined ${formatTimestamp(data.date_joined)}` }));
    }

    postsCountEl.textContent = String(data.posts_count || 0);
    followersCountEl.textContent = String(data.followers_count || 0);
    followingCountEl.textContent = String(data.following_count || 0);

    actionsEl.replaceChildren();
    if (data.is_self) {
      actionsEl.appendChild(
        el("a", { className: "btn btn-secondary btn-sm", href: "/profile/edit/", text: "Edit profile" })
      );
    } else {
      let isFollowing = Boolean(data.is_following);
      const followBtn = el("button", {
        type: "button",
        className: isFollowing ? "btn btn-secondary" : "btn btn-primary",
        text: isFollowing ? "Following" : "Follow",
      });
      followBtn.setAttribute("aria-pressed", String(isFollowing));
      followBtn.addEventListener("click", async () => {
        if (followBtn.disabled) {
          return;
        }
        followBtn.disabled = true;
        try {
          const result = await apiRequest(`/api/users/${userId}/follow/`, {
            method: isFollowing ? "DELETE" : "POST",
          });
          isFollowing = Boolean(result.following);
          followBtn.textContent = isFollowing ? "Following" : "Follow";
          followBtn.className = isFollowing ? "btn btn-secondary" : "btn btn-primary";
          followBtn.setAttribute("aria-pressed", String(isFollowing));
          followersCountEl.textContent = String(result.followers_count || 0);
          followingCountEl.textContent = String(result.following_count || 0);
          if (activeTab === "followers") {
            loadTab("followers", 1);
          }
        } catch (err) {
          showToast(err.message || "Could not update follow status.", "error");
        } finally {
          followBtn.disabled = false;
        }
      });
      actionsEl.appendChild(followBtn);
    }
  }

  async function loadTab(tab, page = 1) {
    activeTab = tab;
    currentPage = page;
    for (const btn of tabButtons) {
      btn.setAttribute("aria-selected", String(btn.dataset.tab === tab));
    }

    listStatusEl.textContent = `Loading ${tab}...`;
    listStatusEl.classList.remove("hidden");
    listContainerEl.replaceChildren();
    paginationEl.classList.add("hidden");

    const endpoint =
      tab === "posts"
        ? `/api/posts/?author=${userId}&page=${page}`
        : tab === "followers"
        ? `/api/users/${userId}/followers/?page=${page}`
        : `/api/users/${userId}/following/?page=${page}`;

    try {
      const data = await apiRequest(endpoint);
      const items = data.results || [];
      if (items.length === 0) {
        listStatusEl.textContent =
          tab === "posts"
            ? "No posts yet."
            : tab === "followers"
            ? "No followers yet."
            : "Not following anyone yet.";
        listStatusEl.classList.remove("hidden");
        return;
      }

      listStatusEl.classList.add("hidden");
      for (const item of items) {
        if (tab === "posts") {
          listContainerEl.appendChild(
            createPostCard(item, {
              onDeleted: async () => {
                await refreshProfile();
                await loadTab("posts", currentPage);
              },
            })
          );
        } else {
          listContainerEl.appendChild(
            renderUserRow(item, {
              onFollowChange: async () => {
                if (profileData && profileData.is_self) {
                  await refreshProfile();
                }
              },
            })
          );
        }
      }

      const totalPages = Math.max(1, Math.ceil((data.count || items.length) / 10));
      if (data.previous || data.next) {
        pageInfoEl.textContent = `Page ${currentPage} of ${totalPages}`;
        prevBtn.disabled = !data.previous;
        nextBtn.disabled = !data.next;
        paginationEl.classList.remove("hidden");
      }
    } catch (err) {
      listStatusEl.textContent = err.message || `Could not load ${tab}.`;
      listStatusEl.classList.remove("hidden");
    }
  }

  async function refreshProfile() {
    const data = await apiRequest(`/api/users/${userId}/`);
    renderProfileHeader(data);
  }

  for (const btn of tabButtons) {
    btn.addEventListener("click", () => loadTab(btn.dataset.tab, 1));
  }

  prevBtn.addEventListener("click", () => {
    if (currentPage > 1) {
      loadTab(activeTab, currentPage - 1);
    }
  });
  nextBtn.addEventListener("click", () => {
    loadTab(activeTab, currentPage + 1);
  });

  (async () => {
    try {
      await refreshProfile();
      loadingEl.classList.add("hidden");
      contentEl.classList.remove("hidden");
      await loadTab("posts", 1);
    } catch (err) {
      loadingEl.classList.add("hidden");
      errorEl.textContent = err.message || "Unable to load profile.";
      errorEl.classList.remove("hidden");
    }
  })();
}

function initEditProfilePage() {
  const root = document.getElementById("edit-profile-root");
  if (!root) {
    return;
  }

  const loadingEl = document.getElementById("edit-profile-loading");
  const errorEl = document.getElementById("edit-profile-error");
  const successEl = document.getElementById("edit-profile-success");
  const form = document.getElementById("edit-profile-form");

  const avatarPreview = document.getElementById("ep-avatar-preview");
  const avatarInput = document.getElementById("ep-avatar");
  const removeAvatarInput = document.getElementById("ep-remove-avatar");
  const displayNameInput = document.getElementById("ep-display-name");
  const bioInput = document.getElementById("ep-bio");
  const bioCountEl = document.getElementById("ep-bio-count");
  const websiteInput = document.getElementById("ep-website");
  const locationInput = document.getElementById("ep-location");
  const submitBtn = document.getElementById("ep-submit-btn");

  let currentAvatarUrl = defaultAvatarUrl();
  let previewObjectUrl = null;

  function syncBioCount() {
    bioCountEl.textContent = `${bioInput.value.length} / 500`;
  }

  bioInput.addEventListener("input", syncBioCount);

  avatarInput.addEventListener("change", () => {
    const file = avatarInput.files && avatarInput.files[0];
    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
      previewObjectUrl = null;
    }
    if (file) {
      removeAvatarInput.checked = false;
      previewObjectUrl = URL.createObjectURL(file);
      avatarPreview.src = previewObjectUrl;
    } else {
      avatarPreview.src = currentAvatarUrl;
    }
  });

  removeAvatarInput.addEventListener("change", () => {
    if (removeAvatarInput.checked) {
      avatarInput.value = "";
      avatarPreview.src = defaultAvatarUrl();
    } else {
      avatarPreview.src = currentAvatarUrl;
    }
  });

  (async () => {
    try {
      const me = await apiRequest("/api/auth/me/");
      currentAvatarUrl = me.avatar_url || defaultAvatarUrl();
      avatarPreview.src = currentAvatarUrl;
      displayNameInput.value = me.display_name || "";
      bioInput.value = me.bio || "";
      websiteInput.value = me.website || "";
      locationInput.value = me.location || "";
      syncBioCount();
      loadingEl.classList.add("hidden");
      form.classList.remove("hidden");
    } catch (err) {
      loadingEl.classList.add("hidden");
      errorEl.textContent = err.message || "Could not load your profile.";
      errorEl.classList.remove("hidden");
    }
  })();

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFormErrors(form, errorEl);
    successEl.classList.add("hidden");

    const formData = new FormData();
    formData.append("display_name", displayNameInput.value.trim());
    formData.append("bio", bioInput.value.trim());
    formData.append("website", websiteInput.value.trim());
    formData.append("location", locationInput.value.trim());

    const file = avatarInput.files && avatarInput.files[0];
    if (file) {
      formData.append("avatar", file);
    } else if (removeAvatarInput.checked) {
      formData.append("remove_avatar", "true");
    }

    setButtonBusy(submitBtn, true, "Saving...");
    try {
      const updated = await apiRequest("/api/profile/", {
        method: "PATCH",
        body: formData,
      });
      currentAvatarUrl = updated.avatar_url || defaultAvatarUrl();
      avatarPreview.src = currentAvatarUrl;
      avatarInput.value = "";
      removeAvatarInput.checked = false;
      successEl.textContent = "Profile updated successfully.";
      successEl.classList.remove("hidden");
      showToast("Profile saved.", "success");
    } catch (err) {
      showFormErrors(form, err, errorEl);
    } finally {
      setButtonBusy(submitBtn, false);
    }
  });
}

initProfilePage();
initEditProfilePage();
