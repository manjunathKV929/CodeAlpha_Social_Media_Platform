/**
 * Username search page with pagination and inline follow controls.
 */

import { apiRequest } from "./api.js";
import { renderUserRow, setButtonBusy } from "./ui.js";

const form = document.getElementById("user-search-form");
const queryInput = document.getElementById("search-query");
const submitBtn = document.getElementById("search-submit-btn");

const statusEl = document.getElementById("search-status");
const resultsEl = document.getElementById("search-results");
const paginationEl = document.getElementById("search-pagination");
const prevBtn = document.getElementById("search-prev-btn");
const nextBtn = document.getElementById("search-next-btn");
const pageInfoEl = document.getElementById("search-page-info");

let currentQuery = "";
let currentPage = 1;

async function runSearch(query, page = 1) {
  currentQuery = query;
  currentPage = page;

  statusEl.textContent = "Searching users...";
  statusEl.classList.remove("hidden");
  resultsEl.classList.add("hidden");
  paginationEl.classList.add("hidden");

  const params = new URLSearchParams();
  if (query) {
    params.set("q", query);
  }
  params.set("page", String(page));

  const nextUrl = query ? `/search/?q=${encodeURIComponent(query)}` : "/search/";
  window.history.replaceState(null, "", nextUrl);

  try {
    const data = await apiRequest(`/api/users/?${params.toString()}`);
    const users = data.results || [];
    resultsEl.replaceChildren();

    if (users.length === 0) {
      statusEl.textContent = query
        ? `No users found matching "${query}".`
        : "No users found.";
      statusEl.classList.remove("hidden");
      return;
    }

    statusEl.classList.add("hidden");
    for (const user of users) {
      resultsEl.appendChild(renderUserRow(user));
    }
    resultsEl.classList.remove("hidden");

    const totalPages = Math.max(1, Math.ceil((data.count || users.length) / 10));
    if (data.previous || data.next) {
      pageInfoEl.textContent = `Page ${currentPage} of ${totalPages}`;
      prevBtn.disabled = !data.previous;
      nextBtn.disabled = !data.next;
      paginationEl.classList.remove("hidden");
    }
  } catch (err) {
    statusEl.textContent = err.message || "Unable to search users.";
    statusEl.classList.remove("hidden");
  }
}

if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    setButtonBusy(submitBtn, true, "Searching...");
    try {
      await runSearch(queryInput.value.trim(), 1);
    } finally {
      setButtonBusy(submitBtn, false);
    }
  });
}

if (prevBtn) {
  prevBtn.addEventListener("click", () => {
    if (currentPage > 1) {
      runSearch(currentQuery, currentPage - 1);
    }
  });
}

if (nextBtn) {
  nextBtn.addEventListener("click", () => {
    runSearch(currentQuery, currentPage + 1);
  });
}

const initialParams = new URLSearchParams(window.location.search);
const initialQuery = (initialParams.get("q") || "").trim();
if (queryInput) {
  queryInput.value = initialQuery;
}
runSearch(initialQuery, 1);
