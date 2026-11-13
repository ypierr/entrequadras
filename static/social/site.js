document.addEventListener("submit", async (event) => {
  const form = event.target.closest("[data-reaction]");
  if (!form || !window.fetch) return;
  event.preventDefault();
  const button = form.querySelector("button");
  const state = form.elements.namedItem("state");
  button.disabled = true;
  try {
    const response = await fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { Accept: "application/json" },
      mode: "same-origin",
    });
    if (response.redirected) {
      window.location.assign(response.url);
      return;
    }
    if (!response.ok) throw new Error("Falha ao atualizar");
    const result = await response.json();
    state.value = result.active ? "off" : "on";
    button.classList.toggle("active", result.active);
    button.setAttribute("aria-pressed", String(result.active));
    const count = button.querySelector("[data-count]");
    if (count) count.textContent = result.count;
    if (!result.active && new URLSearchParams(location.search).get("visao") === "salvos" && !count) {
      window.location.reload();
    }
  } catch {
    HTMLFormElement.prototype.submit.call(form);
  } finally {
    button.disabled = false;
  }
});

document.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-share]");
  if (!button) return;
  const url = new URL(button.dataset.share, window.location.origin).href;
  try {
    await navigator.clipboard.writeText(url);
    button.textContent = "Link copiado";
  } catch {
    window.prompt("Copie o endereço da publicação", url);
  }
});

const shareTool = document.querySelector("[data-share-tool]");
if (shareTool) {
  const base = new URL(shareTool.dataset.publishUrl, window.location.origin).href;
  const code = `const target = ${JSON.stringify(base)} + "?link=" + encodeURIComponent(location.href) + "&texto=" + encodeURIComponent(document.title); window.open(target, "_blank", "noopener,noreferrer");`;
  shareTool.querySelector("[data-bookmarklet]").href = "javascript:(() => {" + code + "})()";
}

document.addEventListener("click", async (event) => {
  const link = event.target.closest("[data-load-more]");
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if (link.getAttribute("aria-disabled") === "true") return;
  link.setAttribute("aria-disabled", "true");
  try {
    const response = await fetch(link.href, { mode: "same-origin" });
    if (!response.ok || response.redirected) throw new Error("Falha ao carregar");
    const nextPage = new DOMParser().parseFromString(await response.text(), "text/html");
    const items = nextPage.querySelectorAll(".post-list > .post");
    const list = document.querySelector(".post-list");
    for (const item of items) {
      if (!document.getElementById(item.id)) list.append(item);
    }
    const nextLink = nextPage.querySelector("[data-load-more]");
    if (nextLink) link.href = nextLink.href;
    else link.textContent = "Fim das publicações";
    link.closest("[data-pager]").querySelector("span").textContent =
      nextPage.querySelector("[data-pager] span").textContent;
    if (items.length) {
      const first = document.getElementById(items[0].id);
      first.tabIndex = -1;
      first.focus();
    }
    if (nextLink) link.removeAttribute("aria-disabled");
  } catch {
    window.location.assign(link.href);
  }
});
