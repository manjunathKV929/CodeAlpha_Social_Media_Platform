/**
 * Single post detail view and comment lifecycle.
 */

import { apiRequest } from "./api.js";
import { createPostCard } from "./post-card.js";
import {
  clearFormErrors,
  confirmAction,
  defaultAvatarUrl,
  el,
  formatTimestamp,
  setButtonBusy,
  showFormErrors,
  showToast,
} from "./ui.js";

const root = document.getElementById("post-detail-root");
const postId = root ? root.dataset.postId : null;

const postStatus = document.getElementById("post-detail-status");
const postContainer = document.getElementById("post-detail-container");
const commentsSection = document.getElementById("comments-section");

const commentForm = document.getElementById("comment-create-form");
const commentInput = document.getElementById("comment-content");
const commentCharCount = document.getElementById("comment-char-count");
const commentError = document.getElementById("comment-error");
const commentSubmitBtn = document.getElementById("comment-submit-btn");

const commentsStatus = document.getElementById("comments-status");
const commentsList = document.getElementById("comments-list");
const commentsPagination = document.getElementById("comments-pagination");
const prevBtn = document.getElementById("comments-prev-btn");
const nextBtn = document.getElementById("comments-next-btn");
const pageInfo = document.getElementById("comments-page-info");

let currentPage = 1;

function syncCommentCount() {
  if (commentInput && commentCharCount) {
    commentCharCount.textContent = `${commentInput.value.length} / 1000`;
  }
}

if (commentInput) {
  commentInput.addEventListener("input", syncCommentCount);
  syncCommentCount();
}

function updatePostCommentBadge(count) {
  const badge = document.getElementById("detail-comment-count-badge");
  if (badge) {
    badge.textContent = `Comments (${count})`;
  }
}

function renderCommentItem(comment) {
  const item = el("article", { className: "comment-item", dataset: { commentId: comment.id } });

  const authorLink = el(
    "a",
    { className: "post-author-link", href: `/users/${comment.author.id}/` },
    [
      el("img", {
        className: "avatar avatar-sm",
        src: comment.author.avatar_url || defaultAvatarUrl(),
        alt: `Avatar for ${comment.author.username}`,
        loading: "lazy",
      }),
      el("div", { className: "author-meta" }, [
        el("span", {
          className: "author-display-name",
          text: comment.author.display_name || comment.author.username,
        }),
        el("span", { className: "author-username", text: `@${comment.author.username}` }),
      ]),
    ]
  );

  const rightMeta = el("div", { className: "post-action-group" }, [
    el("span", { className: "post-timestamp", text: formatTimestamp(comment.created_at) }),
  ]);

  if (comment.is_author) {
    const deleteBtn = el("button", {
      type: "button",
      className: "btn btn-ghost btn-sm",
      text: "Delete",
    });
    deleteBtn.addEventListener("click", async () => {
      const confirmed = await confirmAction({
        title: "Delete comment",
        message: "Are you sure you want to delete your comment?",
        confirmLabel: "Delete comment",
      });
      if (!confirmed) {
        return;
      }
      deleteBtn.disabled = true;
      try {
        await apiRequest(`/api/comments/${comment.id}/`, { method: "DELETE" });
        showToast("Comment deleted.", "success");
        await loadComments(currentPage);
      } catch (err) {
        showToast(err.message || "Could not delete comment.", "error");
        deleteBtn.disabled = false;
      }
    });
    rightMeta.appendChild(deleteBtn);
  }

  item.append(
    el("div", { className: "comment-header" }, [authorLink, rightMeta]),
    el("p", { className: "comment-body", text: comment.content })
  );
  return item;
}

async function loadComments(page = 1) {
  currentPage = page;
  commentsStatus.textContent = "Loading comments...";
  commentsStatus.classList.remove("hidden");
  commentsList.replaceChildren();
  commentsPagination.classList.add("hidden");

  try {
    const data = await apiRequest(`/api/posts/${postId}/comments/?page=${page}`);
    const comments = data.results || [];
    updatePostCommentBadge(data.count ?? comments.length);

    if (comments.length === 0) {
      commentsStatus.textContent = "No comments yet. Be the first to reply.";
      commentsStatus.classList.remove("hidden");
      return;
    }

    commentsStatus.classList.add("hidden");
    for (const comment of comments) {
      commentsList.appendChild(renderCommentItem(comment));
    }

    const totalPages = Math.max(1, Math.ceil((data.count || comments.length) / 10));
    if (data.previous || data.next) {
      pageInfo.textContent = `Page ${currentPage} of ${totalPages}`;
      prevBtn.disabled = !data.previous;
      nextBtn.disabled = !data.next;
      commentsPagination.classList.remove("hidden");
    }
  } catch (err) {
    commentsStatus.textContent = err.message || "Unable to load comments.";
    commentsStatus.classList.remove("hidden");
  }
}

async function loadPost() {
  if (!postId) {
    return;
  }
  try {
    const post = await apiRequest(`/api/posts/${postId}/`);
    postStatus.classList.add("hidden");
    postContainer.replaceChildren(
      createPostCard(post, {
        detailMode: true,
        onDeleted: () => {
          window.location.assign("/");
        },
      })
    );
    commentsSection.classList.remove("hidden");
    await loadComments(1);
  } catch (err) {
    postStatus.textContent =
      err.status === 404
        ? "This post was not found or has been deleted."
        : err.message || "Unable to load post.";
    postStatus.classList.remove("hidden");
  }
}

if (commentForm) {
  commentForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFormErrors(commentForm, commentError);

    const content = commentInput.value.trim();
    if (!content) {
      showFormErrors(
        commentForm,
        {
          message: "Comment cannot be blank.",
          errors: { content: "Comment cannot be blank." },
        },
        commentError
      );
      return;
    }

    setButtonBusy(commentSubmitBtn, true, "Posting...");
    try {
      await apiRequest(`/api/posts/${postId}/comments/`, {
        method: "POST",
        body: { content },
      });
      commentForm.reset();
      syncCommentCount();
      showToast("Comment added.", "success");
      await loadComments(currentPage);
    } catch (err) {
      showFormErrors(commentForm, err, commentError);
    } finally {
      setButtonBusy(commentSubmitBtn, false);
    }
  });
}

if (prevBtn) {
  prevBtn.addEventListener("click", () => {
    if (currentPage > 1) {
      loadComments(currentPage - 1);
    }
  });
}

if (nextBtn) {
  nextBtn.addEventListener("click", () => {
    loadComments(currentPage + 1);
  });
}

loadPost();
