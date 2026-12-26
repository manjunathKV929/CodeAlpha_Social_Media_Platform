/**
 * Shared safe DOM post card component with like, inline edit, and delete support.
 */

import { apiRequest } from "./api.js";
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

export function createPostCard(post, { onDeleted, onUpdated, detailMode = false } = {}) {
  let currentPost = { ...post };

  const article = el("article", { className: "post-card", dataset: { postId: currentPost.id } });

  const authorAvatar = el("img", {
    className: "avatar",
    src: currentPost.author.avatar_url || defaultAvatarUrl(),
    alt: `Avatar for ${currentPost.author.username}`,
    loading: "lazy",
  });

  const authorLink = el(
    "a",
    { className: "post-author-link", href: `/users/${currentPost.author.id}/` },
    [
      authorAvatar,
      el("div", { className: "author-meta" }, [
        el("span", {
          className: "author-display-name",
          text: currentPost.author.display_name || currentPost.author.username,
        }),
        el("span", {
          className: "author-username",
          text: `@${currentPost.author.username}`,
        }),
      ]),
    ]
  );

  const timestampLink = el("a", {
    className: "post-timestamp",
    href: `/posts/${currentPost.id}/`,
    text: formatTimestamp(currentPost.created_at),
  });

  const header = el("header", { className: "post-header" }, [authorLink, timestampLink]);

  const bodyEl = el("p", { className: "post-body", text: currentPost.content });

  const imageWrap = el("div", {
    className: `post-image-wrap${currentPost.image_url ? "" : " hidden"}`,
  });
  const imageEl = el("img", {
    className: "post-image",
    src: currentPost.image_url || "",
    alt: `Image attached to post by ${currentPost.author.username}`,
    loading: "lazy",
  });
  if (currentPost.image_url) {
    imageWrap.appendChild(imageEl);
  }

  const likeBtn = el("button", {
    type: "button",
    className: "btn btn-ghost btn-sm btn-like",
  });
  const syncLikeButton = () => {
    const icon = currentPost.is_liked ? "♥" : "♡";
    const label = currentPost.is_liked ? "Liked" : "Like";
    likeBtn.textContent = `${icon} ${label} (${currentPost.likes_count})`;
    likeBtn.setAttribute("aria-pressed", String(Boolean(currentPost.is_liked)));
  };
  syncLikeButton();

  likeBtn.addEventListener("click", async () => {
    if (likeBtn.disabled) {
      return;
    }
    likeBtn.disabled = true;
    try {
      const result = await apiRequest(`/api/posts/${currentPost.id}/like/`, {
        method: currentPost.is_liked ? "DELETE" : "POST",
      });
      currentPost.is_liked = Boolean(result.liked);
      currentPost.likes_count = Number(result.likes_count || 0);
      syncLikeButton();
    } catch (err) {
      showToast(err.message || "Unable to update like.", "error");
    } finally {
      likeBtn.disabled = false;
    }
  });

  const commentControl = detailMode
    ? el("span", {
        className: "btn btn-ghost btn-sm",
        id: "detail-comment-count-badge",
        text: `Comments (${currentPost.comments_count})`,
      })
    : el("a", {
        className: "btn btn-ghost btn-sm",
        href: `/posts/${currentPost.id}/`,
        text: `Comments (${currentPost.comments_count})`,
      });

  const leftActions = el("div", { className: "post-action-group" }, [likeBtn, commentControl]);
  const rightActions = el("div", { className: "post-action-group" });
  const actionsBar = el("div", { className: "post-actions" }, [leftActions, rightActions]);

  article.append(header, bodyEl, imageWrap, actionsBar);

  if (currentPost.is_author) {
    const editBtn = el("button", {
      type: "button",
      className: "btn btn-ghost btn-sm",
      text: "Edit",
    });
    const deleteBtn = el("button", {
      type: "button",
      className: "btn btn-ghost btn-sm",
      text: "Delete",
    });
    rightActions.append(editBtn, deleteBtn);

    let editFormEl = null;

    editBtn.addEventListener("click", () => {
      if (editFormEl) {
        editFormEl.remove();
        editFormEl = null;
        return;
      }

      const errorBox = el("div", { className: "alert alert-error hidden", role: "alert" });
      const textareaId = `edit-post-text-${currentPost.id}`;
      const fileId = `edit-post-image-${currentPost.id}`;
      const removeId = `edit-post-remove-${currentPost.id}`;

      const textarea = el("textarea", {
        className: "form-textarea",
        id: textareaId,
        name: "content",
        rows: 3,
        maxlength: 2000,
        required: true,
        value: currentPost.content,
      });
      textarea.value = currentPost.content;

      const fileInput = el("input", {
        className: "form-input",
        id: fileId,
        name: "image",
        type: "file",
        accept: "image/jpeg,image/png,image/webp,image/gif",
      });

      const removeCheckbox = el("input", {
        id: removeId,
        name: "remove_image",
        type: "checkbox",
      });

      const removeRow = currentPost.image_url
        ? el("label", { className: "form-hint", for: removeId }, [
            removeCheckbox,
            " Remove current image",
          ])
        : null;

      const cancelBtn = el("button", {
        type: "button",
        className: "btn btn-secondary btn-sm",
        text: "Cancel",
      });
      const saveBtn = el("button", {
        type: "submit",
        className: "btn btn-primary btn-sm",
        text: "Save",
      });

      editFormEl = el("form", { className: "inline-edit-form stack-sm", novalidate: true }, [
        errorBox,
        el("div", { className: "form-group" }, [
          el("label", { className: "form-label", for: textareaId, text: "Edit post content" }),
          textarea,
          el("span", { className: "field-error", dataset: { errorFor: "content" } }),
        ]),
        el("div", { className: "form-group" }, [
          el("label", { className: "form-label", for: fileId, text: "Replace image (optional)" }),
          fileInput,
          removeRow,
          el("span", { className: "field-error", dataset: { errorFor: "image" } }),
        ]),
        el("div", { className: "form-footer-row" }, [cancelBtn, saveBtn]),
      ]);

      cancelBtn.addEventListener("click", () => {
        editFormEl.remove();
        editFormEl = null;
      });

      editFormEl.addEventListener("submit", async (event) => {
        event.preventDefault();
        clearFormErrors(editFormEl, errorBox);

        const nextContent = textarea.value.trim();
        if (!nextContent) {
          showFormErrors(
            editFormEl,
            {
              message: "Post content cannot be blank.",
              errors: { content: "Post content cannot be blank." },
            },
            errorBox
          );
          return;
        }

        const hasFile = fileInput.files && fileInput.files.length > 0;
        const removeImage = Boolean(removeCheckbox.checked);
        let payload;
        if (hasFile) {
          payload = new FormData();
          payload.append("content", nextContent);
          payload.append("image", fileInput.files[0]);
        } else {
          payload = { content: nextContent, remove_image: removeImage };
        }

        setButtonBusy(saveBtn, true, "Saving...");
        try {
          const updated = await apiRequest(`/api/posts/${currentPost.id}/`, {
            method: "PATCH",
            body: payload,
          });
          currentPost = updated;
          bodyEl.textContent = currentPost.content;

          imageWrap.replaceChildren();
          if (currentPost.image_url) {
            imageEl.src = currentPost.image_url;
            imageWrap.appendChild(imageEl);
            imageWrap.classList.remove("hidden");
          } else {
            imageWrap.classList.add("hidden");
          }

          editFormEl.remove();
          editFormEl = null;
          showToast("Post updated.", "success");
          if (typeof onUpdated === "function") {
            onUpdated(currentPost);
          }
        } catch (err) {
          showFormErrors(editFormEl, err, errorBox);
        } finally {
          setButtonBusy(saveBtn, false);
        }
      });

      article.appendChild(editFormEl);
      textarea.focus();
    });

    deleteBtn.addEventListener("click", async () => {
      const confirmed = await confirmAction({
        title: "Delete post",
        message: "This post and its comments will be permanently deleted.",
        confirmLabel: "Delete post",
      });
      if (!confirmed) {
        return;
      }

      deleteBtn.disabled = true;
      try {
        await apiRequest(`/api/posts/${currentPost.id}/`, { method: "DELETE" });
        showToast("Post deleted.", "success");
        if (typeof onDeleted === "function") {
          onDeleted(currentPost.id, article);
        } else {
          article.remove();
        }
      } catch (err) {
        showToast(err.message || "Could not delete post.", "error");
        deleteBtn.disabled = false;
      }
    });
  }

  return article;
}
