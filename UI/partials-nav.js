/** Shared sidebar markup injector for static pages. */
(function () {
  const page = document.body.dataset.page || "";
  const mount = document.querySelector("[data-sidebar]");
  if (!mount) return;

  const items = [
    { id: "resumes", href: "./resumes.html", label: "简历列表" },
    { id: "ingest", href: "./ingest.html", label: "导入简历" },
    { id: "chat", href: "./chat.html", label: "AI 对话检索" },
  ];
  const activeId = page === "detail" ? "resumes" : page;

  mount.innerHTML = `
    <div class="brand">简历 AI</div>
    <div class="brand-sub">UI Demo · Aurora 卡片方案</div>
    <nav class="nav">
      ${items
        .map(
          (it) =>
            `<a href="${it.href}" class="${it.id === activeId ? "active" : ""}">${it.label}</a>`,
        )
        .join("")}
      <a href="./index.html">返回登录稿</a>
    </nav>
  `;
})();
