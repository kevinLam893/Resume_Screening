/** Page portal transition for "查看详情" demos. */
(function () {
  const OVERLAY_ID = "page-portal";

  function ensureOverlay() {
    let el = document.getElementById(OVERLAY_ID);
    if (el) return el;
    el = document.createElement("div");
    el.id = OVERLAY_ID;
    el.className = "page-portal";
    el.innerHTML = `
      <div class="page-portal__burst"></div>
      <div class="page-portal__ring"></div>
      <div class="page-portal__copy">正在打开简历详情</div>
    `;
    document.body.appendChild(el);
    return el;
  }

  function playEnter(href) {
    const overlay = ensureOverlay();
    overlay.classList.remove("is-exit");
    // restart animation
    void overlay.offsetWidth;
    overlay.classList.add("is-active");
    window.setTimeout(() => {
      window.location.href = href;
    }, 520);
  }

  function playArrive() {
    if (!document.body.classList.contains("page-arrive")) return;
    const overlay = ensureOverlay();
    overlay.classList.add("is-active", "is-exit");
    document.body.classList.add("is-revealing");
    window.setTimeout(() => {
      overlay.classList.remove("is-active", "is-exit");
      document.body.classList.add("is-ready");
    }, 480);
  }

  function bindDetailLinks(root = document) {
    root.querySelectorAll('a[href*="resume-detail.html"]').forEach((a) => {
      if (a.dataset.portalBound) return;
      a.dataset.portalBound = "1";
      a.addEventListener("click", (e) => {
        // allow new tab / modified clicks
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
        e.preventDefault();
        playEnter(a.getAttribute("href"));
      });
    });
  }

  window.ResumeUITransition = { playEnter, playArrive, bindDetailLinks };

  document.addEventListener("DOMContentLoaded", () => {
    bindDetailLinks();
    playArrive();
  });
})();
