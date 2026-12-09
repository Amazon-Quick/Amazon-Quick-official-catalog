// Skill file viewer on catalog skill pages: choosing a file in the tree loads
// its prerendered fragment into the preview. Works on the page itself and
// inside the search page's panel, because it listens on the document.

const cache = new Map();

function previewOf(viewer) {
  return {
    path: viewer.querySelector(".skill-viewer-path"),
    body: viewer.querySelector(".skill-viewer-body"),
  };
}

function encodePath(path) {
  return path.split("/").map(encodeURIComponent).join("/");
}

async function fragmentFor(viewer, path) {
  const base = new URL(viewer.dataset.filesBase, window.location.href);
  const url = new URL(`${encodePath(path)}.json`, base);
  if (!cache.has(url.href)) {
    cache.set(
      url.href,
      fetch(url).then((response) => {
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        return response.json();
      }),
    );
  }
  const file = await cache.get(url.href);
  return { file, folder: new URL(encodePath(path), base) };
}

async function showFile(button) {
  const viewer = button.closest(".skill-viewer");
  const { path, body } = previewOf(viewer);
  viewer.querySelectorAll(".skill-viewer-file[aria-current]").forEach((other) => {
    other.removeAttribute("aria-current");
  });
  button.setAttribute("aria-current", "true");
  path.textContent = button.dataset.path;
  body.setAttribute("aria-busy", "true");
  try {
    const { file, folder } = await fragmentFor(viewer, button.dataset.path);
    if (button.getAttribute("aria-current") !== "true") {
      return;
    }
    body.innerHTML = file.html;
    body.querySelectorAll("img.skill-file-image").forEach((image) => {
      image.src = folder.href;
    });
  } catch {
    body.textContent = "This file couldn't be loaded.";
  } finally {
    body.removeAttribute("aria-busy");
    body.scrollTop = 0;
  }
}

document.addEventListener("click", (event) => {
  const button = event.target.closest(".skill-viewer-file");
  if (button) {
    showFile(button);
    return;
  }
  const link = event.target.closest(".skill-viewer a[data-skill-file]");
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey) {
    return;
  }
  const viewer = link.closest(".skill-viewer");
  const target = [...viewer.querySelectorAll(".skill-viewer-file")].find(
    (file) => file.dataset.path === link.dataset.skillFile,
  );
  if (target) {
    event.preventDefault();
    target.closest("details")?.setAttribute("open", "");
    showFile(target);
  }
});
