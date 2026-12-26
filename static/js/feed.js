/**
 * Home feed page: post composer + paginated personalized feed.
 */

import { apiRequest } from "./api.js";
import { createPostCard } from "./post-card.js";
import {
  clearFormErrors,
  el,
  setButtonBusy,
  showFormErrors,
  showToast,
} from "./ui.js";

const form = document.getElementById("post-create-form");
const contentInput = document.getElementById("post-content");
const charCountEl = document.getElementById("post-char-count");
const imageInput = document.getElementById("post-image");
const previewBox = document.getElementById("post-image-preview-box");
const previewImg = document.getElementById("post-image-preview");
const clearImageBtn = document.getElementById("post-image-clear-btn");
const composerError = document.getElementById("composer-error");
const submitBtn = document.getElementById("post-submit-btn");

const feedStatus = document.getElementById("feed-status");
const feedList = document.getElementById("feed-list");
const paginationBar = document.getElementById("feed-pagination");
const prevBtn = document.getElementById("feed-prev-btn");
const nextBtn = document.getElementById("feed-next-btn");
const pageInfo = document.getElementById("feed-page-info");

let currentPage = 1;
let previewObjectUrl = null;

function clearSelectedImage() {
  if (previewObjectUrl) {
    URL.revokeObjectURL(previewObjectUrl);
    previewObjectUrl = null;
  }
  imageInput.value = "";
  previewImg.removeAttribute("src");
  previewBox.classList.add("hidden");
}

function updateCharCount() {
  charCountEl.textContent = `${contentInput.value.length} / 2000`;
}

if (contentInput) {
  contentInput.addEventListener("input", updateCharCount);
  updateCharCount();
}

if (imageInput) {
  imageInput.addEventListener("change", () => {
    const file = imageInput.files && imageInput.files[0];
    if (!file) {
      clearSelectedImage();
      return;
    }
    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
    }
    previewObjectUrl = URL.createObjectURL(file);
    previewImg.src = previewObjectUrl;
    previewBox.classList.remove("hidden");
  });
}

if (clearImageBtn) {
  clearImageBtn.addEventListener("click", clearSelectedImage);
}

async function loadFeed(page = 1) {
  currentPage = page;
  feedStatus.textContent = "Loading your feed...";
  feedStatus.classList.remove("hidden");
  feedList.classList.add("hidden");
  paginationBar.classList.add("hidden");

  try {
    const data = await apiRequest(`/api/posts/?page=${page}`);
    const posts = data.results || [];
    feedList.replaceChildren();

    if (posts.length === 0) {
      feedStatus.replaceChildren(
        el("p", { text: "Your feed is empty right now." }),
        el("p", { className: "page-subtitle" }, [
          "Publish a post above or ",
          el("a", { href: "/search/", text: "search for people to follow" }),
          ".",
        ])
      );
      feedStatus.classList.remove("hidden");
      return;
    }

    feedStatus.classList.add("hidden");
    for (const post of posts) {
      const card = createPostCard(post, {
        onDeleted: () => {
          loadFeed(currentPage);
        },
      });
      feedList.appendChild(card);
    }
    feedList.classList.remove("hidden");

    const totalPages = Math.max(1, Math.ceil((data.count || posts.length) / 10));
    if (data.previous || data.next) {
      pageInfo.textContent = `Page ${currentPage} of ${totalPages}`;
      prevBtn.disabled = !data.previous;
      nextBtn.disabled = !data.next;
      paginationBar.classList.remove("hidden");
    }
  } catch (err) {
    feedStatus.textContent = err.message || "Unable to load feed.";
    feedStatus.classList.remove("hidden");
  }
}

if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFormErrors(form, composerError);

    const content = contentInput.value.trim();
    if (!content) {
      showFormErrors(
        form,
        {
          message: "Please write something before posting.",
          errors: { content: "Post content cannot be blank." },
        },
        composerError
      );
      return;
    }

    const file = imageInput.files && imageInput.files[0];
    let body;
    if (file) {
      body = new FormData();
      body.append("content", content);
      body.append("image", file);
    } else {
      body = { content };
    }

    setButtonBusy(submitBtn, true, "Publishing...");
    try {
      await apiRequest("/api/posts/", {
        method: "POST",
        body,
      });
      form.reset();
      clearSelectedImage();
      updateCharCount();
      showToast("Post published.", "success");
      await loadFeed(1);
    } catch (err) {
      showFormErrors(form, err, composerError);
    } finally {
      setButtonBusy(submitBtn, false);
    }
  });
}

if (prevBtn) {
  prevBtn.addEventListener("click", () => {
    if (currentPage > 1) {
      loadFeed(currentPage - 1);
    }
  });
}

if (nextBtn) {
  nextBtn.addEventListener("click", () => {
    loadFeed(currentPage + 1);
  });
}

loadFeed(1);
