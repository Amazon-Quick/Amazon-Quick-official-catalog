// Catalog search page: renders Pagefind results in batches, clears every
// filter with one button, and opens a result in a panel on this page so the
// search and filters stay as they were.

const BATCH_SIZE = 20;
const RESULT_LIST = "#catalog-results";
const MORE_BUTTON = "#catalog-more";
const CLEAR_BUTTON = "#catalog-clear";
const PANEL = "#catalog-panel";
const PANEL_BODY = "#catalog-panel-body";
const PANEL_LINK = "#catalog-panel-link";

// Pagefind ranking (https://pagefind.app/docs/ranking/). Long SKILL.md files
// would otherwise sink their own item when someone searches for its name, so
// page length doesn't count, an exact word beats a longer word that starts
// with it, and how often a word repeats counts half as much as usual.
const RANKING = { pageLength: 0.0, termSimilarity: 10.0, termFrequency: 0.5 };

const state = { results: [], shown: 0, renderId: 0 };

function escapeHtml(text) {
  const span = document.createElement("span");
  span.textContent = text ?? "";
  return span.innerHTML;
}

function resultItem(data) {
  const filters = data.filters ?? {};
  const type = (filters.type ?? [])[0] ?? "";
  const group = (filters.role ?? filters.industry ?? [])[0] ?? "";
  const publisher = (filters.publisher ?? [])[0] ?? "";
  const details = [type, group, publisher].filter(Boolean).map(escapeHtml).join(" · ");
  const summary = data.meta?.description ? escapeHtml(data.meta.description) : (data.excerpt ?? "");
  const item = document.createElement("li");
  item.className = "catalog-result";
  item.innerHTML =
    `<a class="catalog-result-link" href="${encodeURI(data.url)}">${escapeHtml(data.meta?.title)}</a>` +
    `<p class="catalog-result-details">${details}</p>` +
    `<p class="catalog-result-excerpt">${summary}</p>`;
  return item;
}

async function showNextBatch() {
  const renderId = state.renderId;
  const batch = state.results.slice(state.shown, state.shown + BATCH_SIZE);
  const loaded = await Promise.all(batch.map((result) => result.data()));
  if (renderId !== state.renderId) {
    return;
  }
  const list = document.querySelector(RESULT_LIST);
  loaded.forEach((data) => list.appendChild(resultItem(data)));
  state.shown += batch.length;
  document.querySelector(MORE_BUTTON).hidden = state.shown >= state.results.length;
}

function showResults(searchResult) {
  state.renderId += 1;
  state.results = searchResult.results;
  state.shown = 0;
  document.querySelector(RESULT_LIST).replaceChildren();
  showNextBatch();
}

function updateClearButton(instance) {
  const selected = Object.values(instance.searchFilters ?? {}).some(
    (values) => values.length > 0,
  );
  document.querySelector(CLEAR_BUTTON).disabled = !selected;
}

async function openInPanel(url) {
  const panel = document.querySelector(PANEL);
  const body = document.querySelector(PANEL_BODY);
  document.querySelector(PANEL_LINK).href = url;
  body.replaceChildren();
  body.textContent = "Opening…";
  panel.showModal();
  const response = await fetch(url);
  if (!response.ok) {
    window.location.href = url;
    return;
  }
  const page = new DOMParser().parseFromString(await response.text(), "text/html");
  const article = page.querySelector("[data-pagefind-body]");
  if (!article) {
    window.location.href = url;
    return;
  }
  article.querySelectorAll(".headerlink, [data-pagefind-ignore]").forEach((node) => node.remove());
  const base = new URL(url, window.location.href);
  article.querySelectorAll("a[href]").forEach((link) => {
    link.href = new URL(link.getAttribute("href"), base).href;
  });
  article.querySelectorAll("[data-files-base]").forEach((viewer) => {
    viewer.dataset.filesBase = new URL(viewer.dataset.filesBase, base).href;
  });
  body.replaceChildren(article);
  body.scrollTop = 0;
}

function connect() {
  const components = window.PagefindComponents;
  if (!components) {
    window.setTimeout(connect, 100);
    return;
  }
  const instance = components.getInstanceManager().getInstance("default");
  // Configure ranking before the index loads; Pagefind ignores it afterward.
  components.configureInstance("default", { ranking: RANKING });
  // With no search words, list items in catalog order, as AWS Quick's Official
  // row does. With words, list them by relevance.
  instance.on("search", (term) => {
    instance.searchSort = (term ?? "").trim() ? {} : { catalog: "asc" };
  });
  instance.on("results", (searchResult) => {
    showResults(searchResult);
    updateClearButton(instance);
  });
  instance.triggerLoad();

  document.querySelector(MORE_BUTTON).addEventListener("click", showNextBatch);
  document.querySelector(CLEAR_BUTTON).addEventListener("click", () => {
    instance.triggerFilters({});
  });
  document.querySelector(RESULT_LIST).addEventListener("click", (event) => {
    const link = event.target.closest("a.catalog-result-link");
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey) {
      return;
    }
    event.preventDefault();
    openInPanel(link.href);
  });
  document.querySelectorAll("[data-catalog-close]").forEach((button) => {
    button.addEventListener("click", () => document.querySelector(PANEL).close());
  });
  document.querySelector(PANEL_BODY).addEventListener("click", (event) => {
    const link = event.target.closest("a[href]");
    if (!link || !link.pathname.includes("/catalog/") || event.metaKey || event.ctrlKey) {
      return;
    }
    event.preventDefault();
    openInPanel(link.href);
  });
  document.querySelectorAll(".md-content table a[href]").forEach((link) => {
    if (!link.pathname.includes("/catalog/")) {
      return;
    }
    link.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey) {
        return;
      }
      event.preventDefault();
      openInPanel(link.href);
    });
  });
}

connect();
