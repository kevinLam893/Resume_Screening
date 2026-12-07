/** Resume list demo: card/list toggle + pagination + empty state */

const PAGE_SIZE = 6;

const STATUS_LABEL = {
  pending: "待处理",
  parsing: "解析中",
  indexed: "已入库",
  failed: "失败",
  archived: "已归档",
};

const SOURCE_LABEL = {
  upload: "人工上传",
  url: "网页抓取",
  email: "邮箱",
};

const ALL_RESUMES = [
  { id: 1, name: "林凯", years: 11, role: "Java / AI 应用", education: "本科", source: "upload", status: "indexed", skills: ["Java", "Spring", "RAG", "FastAPI"], highlight: "大型零售 App 后端 + RAG 落地经验" },
  { id: 2, name: "王浩然", years: 8, role: "Java 后端", education: "本科", source: "upload", status: "indexed", skills: ["Java", "Spring Cloud", "Kafka", "MySQL"], highlight: "支付清结算，日均千万级订单" },
  { id: 3, name: "陈思远", years: 6, role: "前端", education: "本科", source: "upload", status: "indexed", skills: ["Vue3", "TypeScript", "微前端"], highlight: "中后台重构与组件库建设" },
  { id: 4, name: "李雨桐", years: 5, role: "AI 算法", education: "硕士", source: "url", status: "indexed", skills: ["Python", "LLM", "RAG"], highlight: "企业知识库 RAG，准确率提升到 86%" },
  { id: 5, name: "周婉清", years: 6, role: "测试开发", education: "本科", source: "email", status: "indexed", skills: ["Pytest", "接口自动化", "质量门禁"], highlight: "自动化覆盖核心交易链路 90%" },
  { id: 6, name: "吴佳宁", years: 7, role: "产品经理", education: "本科", source: "upload", status: "indexed", skills: ["ToB", "招聘 SaaS", "数据驱动"], highlight: "智能招聘产品线 0-1 商业化" },
  { id: 7, name: "郑启明", years: 9, role: "项目经理", education: "本科", source: "upload", status: "indexed", skills: ["PMP", "交付", "风险管理"], highlight: "智慧园区项目按期上线，团队 20+" },
  { id: 8, name: "孙博文", years: 5, role: "Go 后端", education: "本科", source: "url", status: "indexed", skills: ["Go", "Kubernetes", "网关"], highlight: "开放平台网关，峰值 QPS 8 万" },
  { id: 9, name: "何嘉慧", years: 4, role: "全栈", education: "本科", source: "upload", status: "indexed", skills: ["Vue3", "Node.js", "PostgreSQL"], highlight: "内容运营后台 0-1 一体交付" },
  { id: 10, name: "刘振宇", years: 6, role: "DevOps", education: "本科", source: "email", status: "indexed", skills: ["Docker", "K8s", "CI/CD"], highlight: "发布时长从 40 分钟降到 8 分钟" },
  { id: 11, name: "赵明轩", years: 7, role: "C++", education: "本科", source: "upload", status: "indexed", skills: ["C++17", "多线程", "网络"], highlight: "实时对战服，十万级在线" },
  { id: 12, name: "唐可欣", years: 3, role: "前端", education: "本科", source: "upload", status: "failed", skills: ["React", "Vite"], highlight: "解析失败示例，可重新索引" },
  { id: 13, name: "马俊杰", years: 10, role: "架构师", education: "硕士", source: "url", status: "indexed", skills: ["Java", "DDD", "中间件"], highlight: "多业务线中台架构落地" },
  { id: 14, name: "沈依琳", years: 5, role: "数据分析", education: "硕士", source: "email", status: "indexed", skills: ["SQL", "Python", "画像"], highlight: "招聘漏斗与转化分析看板" },
];

const state = {
  view: "cards",
  page: 1,
  filtered: [...ALL_RESUMES],
  filters: { keyword: "", yearsMin: "", source: "", status: "" },
};

function $(id) {
  return document.getElementById(id);
}

function readFilters() {
  return {
    keyword: ($("q-keyword").value || "").trim(),
    yearsMin: ($("q-years").value || "").trim(),
    source: $("q-source").value,
    status: $("q-status").value,
  };
}

function applyFilter() {
  state.filters = readFilters();
  const keyword = state.filters.keyword.toLowerCase();
  const yearsMin = Number(state.filters.yearsMin);

  state.filtered = ALL_RESUMES.filter((r) => {
    if (state.filters.source && r.source !== state.filters.source) return false;
    if (state.filters.status && r.status !== state.filters.status) return false;
    if (state.filters.yearsMin !== "" && !Number.isNaN(yearsMin) && r.years < yearsMin) return false;
    if (!keyword) return true;
    const blob = `${r.name} ${r.role} ${r.skills.join(" ")} ${r.highlight}`.toLowerCase();
    return blob.includes(keyword);
  });
  state.page = 1;
  render();
}

function resetFilters() {
  $("q-keyword").value = "";
  $("q-years").value = "";
  $("q-source").value = "";
  $("q-status").value = "";
  applyFilter();
}

function pageItems() {
  const start = (state.page - 1) * PAGE_SIZE;
  return state.filtered.slice(start, start + PAGE_SIZE);
}

function totalPages() {
  return Math.max(1, Math.ceil(state.filtered.length / PAGE_SIZE));
}

function hasActiveFilters() {
  const f = state.filters;
  return Boolean(f.keyword || f.yearsMin || f.source || f.status);
}

function filterEchoChips() {
  const f = state.filters;
  const chips = [];
  if (f.keyword) chips.push(`关键词「${f.keyword}」`);
  if (f.yearsMin !== "") chips.push(`≥${f.yearsMin} 年`);
  if (f.source) chips.push(`来源：${SOURCE_LABEL[f.source] || f.source}`);
  if (f.status) chips.push(`状态：${STATUS_LABEL[f.status] || f.status}`);
  return chips;
}

function renderSummary() {
  const root = $("result-summary");
  const chips = filterEchoChips();
  const count = state.filtered.length;
  const total = ALL_RESUMES.length;

  if (!chips.length) {
    root.innerHTML = `
      <div class="result-summary__row">
        <strong>全部简历</strong>
        <span class="result-summary__count">共 ${count} 人</span>
      </div>
      <p class="note" style="margin:6px 0 0">未设置筛选条件，显示全部入库样本。</p>
    `;
    return;
  }

  root.innerHTML = `
    <div class="result-summary__row">
      <strong>当前筛选结果</strong>
      <span class="result-summary__count">共 ${count} 人 · 库内 ${total} 人</span>
    </div>
    <div class="result-summary__chips">
      ${chips.map((c) => `<span class="echo-chip">${c}</span>`).join("")}
    </div>
  `;
}

function renderEmpty() {
  const empty = $("empty-state");
  const actions = $("empty-actions");
  const isEmpty = state.filtered.length === 0;
  empty.classList.toggle("hidden", !isEmpty);
  $("card-view").classList.toggle("hidden", isEmpty || state.view !== "cards");
  $("list-view").classList.toggle("hidden", isEmpty || state.view !== "list");
  $("pager").classList.toggle("hidden", isEmpty);

  if (!isEmpty) return;

  const suggestions = [];
  if (state.filters.yearsMin !== "") {
    suggestions.push({
      label: "放宽年限",
      run: () => {
        $("q-years").value = "";
        applyFilter();
      },
    });
  }
  if (state.filters.keyword) {
    suggestions.push({
      label: "去掉关键词",
      run: () => {
        $("q-keyword").value = "";
        applyFilter();
      },
    });
  }
  if (state.filters.status) {
    suggestions.push({
      label: "查看全部状态",
      run: () => {
        $("q-status").value = "";
        applyFilter();
      },
    });
  }
  if (state.filters.source) {
    suggestions.push({
      label: "查看全部来源",
      run: () => {
        $("q-source").value = "";
        applyFilter();
      },
    });
  }
  suggestions.push({ label: "清空全部筛选", run: resetFilters });

  actions.innerHTML = suggestions
    .map((s, i) => `<button type="button" class="chip-btn" data-empty-action="${i}">${s.label}</button>`)
    .join("");
  actions.onclick = (e) => {
    const btn = e.target.closest("[data-empty-action]");
    if (!btn) return;
    const idx = Number(btn.dataset.emptyAction);
    suggestions[idx]?.run();
  };
}

function renderCards(items) {
  const root = $("card-view");
  root.innerHTML = items
    .map(
      (r, idx) => `
    <article class="resume-card" style="animation-delay:${idx * 0.04}s">
      <div class="meta">
        <span class="tag">${STATUS_LABEL[r.status] || r.status}</span>
        <span class="tag neutral">${SOURCE_LABEL[r.source] || r.source}</span>
      </div>
      <h3>${r.name}</h3>
      <div class="meta"><span>${r.years} 年经验</span><span>${r.education}</span><span>${r.role}</span></div>
      <div class="tags">${r.skills.map((s) => `<span class="tag">${s}</span>`).join("")}</div>
      <p class="note">亮点预览：${r.highlight}</p>
      <div class="card-actions">
        <a class="btn ghost" href="./resume-detail.html?id=${r.id}">查看详情</a>
      </div>
    </article>`,
    )
    .join("");
}

function renderList(items) {
  const body = $("list-body");
  body.innerHTML = items
    .map(
      (r) => `
    <tr>
      <td>${r.id}</td>
      <td class="name-cell">${r.name}</td>
      <td>${r.years}</td>
      <td>${r.role}</td>
      <td>${r.skills.join("、")}</td>
      <td>${SOURCE_LABEL[r.source] || r.source}</td>
      <td><span class="tag">${STATUS_LABEL[r.status] || r.status}</span></td>
      <td><a class="btn ghost" href="./resume-detail.html?id=${r.id}">详情</a></td>
    </tr>`,
    )
    .join("");
}

function renderPager() {
  const pages = totalPages();
  $("pager-info").textContent = `共 ${state.filtered.length} 条 · 第 ${state.page}/${pages} 页 · 每页 ${PAGE_SIZE} 条`;
  const root = $("pager-pages");
  const buttons = [];
  buttons.push(`<button class="btn" type="button" data-page="prev" ${state.page <= 1 ? "disabled" : ""}>上一页</button>`);
  for (let i = 1; i <= pages; i += 1) {
    buttons.push(`<button class="btn ${i === state.page ? "active" : ""}" type="button" data-page="${i}">${i}</button>`);
  }
  buttons.push(`<button class="btn" type="button" data-page="next" ${state.page >= pages ? "disabled" : ""}>下一页</button>`);
  root.innerHTML = buttons.join("");
}

function setView(view) {
  state.view = view;
  $("btn-cards").classList.toggle("active", view === "cards");
  $("btn-list").classList.toggle("active", view === "list");
  render();
}

function render() {
  renderSummary();
  renderEmpty();
  if (state.filtered.length > 0) {
    const items = pageItems();
    if (state.view === "cards") renderCards(items);
    else renderList(items);
    renderPager();
    if (window.ResumeUITransition) {
      window.ResumeUITransition.bindDetailLinks();
    }
  }
  $("btn-reset").classList.toggle("is-dim", !hasActiveFilters());
}

document.addEventListener("DOMContentLoaded", () => {
  $("btn-cards").addEventListener("click", () => setView("cards"));
  $("btn-list").addEventListener("click", () => setView("list"));
  $("btn-search").addEventListener("click", applyFilter);
  $("btn-reset").addEventListener("click", resetFilters);
  ["q-keyword", "q-years"].forEach((id) => {
    $(id).addEventListener("keydown", (e) => {
      if (e.key === "Enter") applyFilter();
    });
  });
  $("pager-pages").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-page]");
    if (!btn || btn.disabled) return;
    const val = btn.dataset.page;
    const pages = totalPages();
    if (val === "prev") state.page = Math.max(1, state.page - 1);
    else if (val === "next") state.page = Math.min(pages, state.page + 1);
    else state.page = Number(val);
    render();
  });
  render();
});
