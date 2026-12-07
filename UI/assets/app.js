/** Lightweight demo interactions for static UI pages. */

function qs(sel, root = document) {
  return root.querySelector(sel);
}

function qsa(sel, root = document) {
  return [...root.querySelectorAll(sel)];
}

function initChatDemo() {
  const form = qs("#chat-form");
  const input = qs("#chat-input");
  const messages = qs("#messages");
  const chipsBar = qs("#followup-chips");
  const sendBtn = form ? qs('button[type="submit"]', form) : null;
  if (!form || !input || !messages) return;

  let busy = false;
  let lastCriteria = null;

  const demoMatches = [
    {
      rank: 1,
      name: "王浩然",
      years: 8,
      yearsLabel: "8 年",
      role: "Java 后端",
      score: 0.93,
      tags: ["Java", "Spring Cloud", "Kafka", "支付清结算"],
      skills: ["Java", "Spring Cloud", "Kafka", "支付清结算"],
      traits: ["清结算", "高并发"],
      highlights: [
        "硬条件完全命中：8 年经验 ≥ 5 年，主技能 Java",
        "有日均千万级订单清结算链路经验，和高并发场景匹配",
        "做过服务拆分与分库分表，适合后端核心岗",
      ],
      href: "./resume-detail.html?id=2",
    },
    {
      rank: 2,
      name: "林凯",
      years: 11,
      yearsLabel: "11 年",
      role: "Java / AI 应用",
      score: 0.88,
      tags: ["Java", "Spring Boot", "RAG", "FastAPI"],
      skills: ["Java", "Spring Boot", "RAG", "FastAPI"],
      traits: ["高并发"],
      highlights: [
        "年限突出（11 年），Java 后端功底扎实",
        "额外亮点：RAG / LLM 应用落地，利于智能化业务",
        "大型零售 App 后端与云上部署经验完整",
      ],
      href: "./resume-detail.html?id=1",
    },
    {
      rank: 3,
      name: "孙博文",
      years: 5,
      yearsLabel: "5 年",
      role: "Go 后端",
      score: 0.71,
      tags: ["Go", "Kubernetes", "网关"],
      skills: ["Go", "Kubernetes", "网关"],
      traits: ["高并发"],
      highlights: [
        "年限刚好达标，云原生与网关经验强",
        "Java 不是主栈，匹配度低于前两位",
        "可作为高并发基础架构备选",
      ],
      href: "./resume-detail.html?id=8",
    },
  ];

  const SEARCH_STEPS = [
    { label: "解析筛选意图", detail: "识别年限、技能与业务偏好" },
    { label: "混合检索候选人", detail: "向量召回 + 关键词过滤" },
    { label: "硬条件过滤", detail: "核对经验年限与主技能命中" },
    { label: "权重排序与亮点", detail: "硬条件 > 语义相关 > 附加亮点" },
  ];

  const CHAT_REFUSE_STEPS = [
    { label: "解析筛选意图", detail: "判断是否为有效检索请求" },
    { label: "判定为闲聊", detail: "未提取到可检索条件，跳过检索" },
  ];

  const FOLLOWUP_CHIPS = [
    { label: "只要有清结算", text: "在现有结果里只要有清结算经验的" },
    { label: "放宽到 3 年", text: "放宽年限到 3 年以上 Java 后端" },
    { label: "排除 Go", text: "排除 Go，只要 Java 后端" },
    { label: "只要 Top 2", text: "只要匹配分最高的前 2 名" },
  ];

  function parseCriteria(query) {
    const q = query || "";
    const yearsMatch = q.match(/(\d+)\s*年/);
    const skills = [];
    ["Java", "Go", "Vue", "Python", "RAG", "Kubernetes", "Spring"].forEach((s) => {
      if (new RegExp(s, "i").test(q)) skills.push(s);
    });
    const prefs = [];
    if (/清结算|结算/.test(q)) prefs.push("清结算");
    if (/高并发|并发/.test(q)) prefs.push("高并发");
    if (/AI|RAG|大模型/.test(q)) prefs.push("AI/RAG");
    if (/前端/.test(q)) skills.push("前端");
    if (/后端/.test(q) && !skills.includes("后端")) prefs.push("后端方向");

    return {
      raw: q,
      yearsMin: yearsMatch ? Number(yearsMatch[1]) : null,
      skills: [...new Set(skills)],
      prefs: [...new Set(prefs)],
    };
  }

  function criteriaChipsHtml(criteria) {
    const chips = [];
    if (criteria.yearsMin != null) chips.push(`≥${criteria.yearsMin} 年`);
    criteria.skills.forEach((s) => chips.push(s));
    criteria.prefs.forEach((p) => chips.push(p));
    if (!chips.length) chips.push("未识别到明确硬条件，按语义相关排序");
    return chips.map((c) => `<span class="echo-chip">${c}</span>`).join("");
  }

  function matchFlags(person, criteria) {
    const hit = [];
    const miss = [];

    if (criteria.yearsMin != null) {
      if (person.years >= criteria.yearsMin) hit.push(`年限 ${person.yearsLabel}`);
      else miss.push(`年限未达 ${criteria.yearsMin} 年`);
    }

    criteria.skills.forEach((skill) => {
      const ok = person.skills.some((s) => s.toLowerCase().includes(skill.toLowerCase()))
        || person.role.toLowerCase().includes(skill.toLowerCase());
      if (ok) hit.push(skill);
      else miss.push(`缺 ${skill}`);
    });

    criteria.prefs.forEach((pref) => {
      if (pref === "后端方向") {
        if (/后端/.test(person.role)) hit.push("后端方向");
        else miss.push("非后端方向");
        return;
      }
      if (pref === "AI/RAG") {
        if (person.skills.some((s) => /RAG|LLM|AI/i.test(s))) hit.push("AI/RAG");
        else miss.push("AI/RAG 证据弱");
        return;
      }
      if ((person.traits || []).includes(pref) || person.highlights.some((h) => h.includes(pref))) {
        hit.push(pref);
      } else {
        miss.push(`${pref} 证据弱`);
      }
    });

    return { hit, miss };
  }

  function setBusy(on) {
    busy = on;
    if (sendBtn) {
      sendBtn.disabled = on;
      sendBtn.textContent = on ? "查询中…" : "发送";
    }
    input.disabled = on;
    if (chipsBar) {
      chipsBar.querySelectorAll("button").forEach((b) => {
        b.disabled = on;
      });
    }
  }

  function createProgressPanel(steps) {
    const wrap = document.createElement("div");
    wrap.className = "bubble assistant";
    wrap.innerHTML = `
      <div class="query-progress" role="status" aria-live="polite">
        <div class="query-progress__head">
          <span class="query-progress__pulse" aria-hidden="true"></span>
          <strong>正在查询</strong>
          <span class="query-progress__step-count">第 1 / ${steps.length} 步</span>
        </div>
        <ol class="query-progress__steps">
          ${steps
            .map(
              (s, i) => `
            <li class="query-step" data-step="${i}">
              <span class="query-step__mark" aria-hidden="true"></span>
              <div>
                <div class="query-step__label">${s.label}</div>
                <div class="query-step__detail">${s.detail}</div>
              </div>
            </li>`
            )
            .join("")}
        </ol>
      </div>
    `;
    messages.appendChild(wrap);
    messages.scrollTop = messages.scrollHeight;
    return wrap;
  }

  function markStep(panel, index, status) {
    const items = qsa(".query-step", panel);
    items.forEach((el, i) => {
      el.classList.remove("is-active", "is-done");
      if (i < index) el.classList.add("is-done");
      else if (i === index && status !== "done-all") el.classList.add("is-active");
      else if (status === "done-all") el.classList.add("is-done");
    });
    const count = qs(".query-progress__step-count", panel);
    if (count) {
      count.textContent =
        status === "done-all"
          ? `已完成 ${items.length} 步`
          : `第 ${Math.min(index + 1, items.length)} / ${items.length} 步`;
    }
    messages.scrollTop = messages.scrollHeight;
  }

  function runSteps(steps, delays) {
    return new Promise((resolve) => {
      const panel = createProgressPanel(steps);
      let i = 0;
      markStep(panel, 0, "active");

      function tick() {
        if (i >= steps.length) {
          markStep(panel, steps.length - 1, "done-all");
          const head = qs(".query-progress__head strong", panel);
          if (head) head.textContent = "查询完成";
          panel.classList.add("is-finished");
          resolve(panel);
          return;
        }
        markStep(panel, i, "active");
        const wait = delays[i] ?? 420;
        i += 1;
        window.setTimeout(tick, wait);
      }

      window.setTimeout(tick, 180);
    });
  }

  function renderFollowupChips() {
    if (!chipsBar) return;
    chipsBar.innerHTML = `
      <span class="chips-label">继续追问</span>
      ${FOLLOWUP_CHIPS.map(
        (c) => `<button type="button" class="chip-btn" data-text="${c.text}">${c.label}</button>`
      ).join("")}
    `;
    chipsBar.classList.remove("hidden");
  }

  function hideFollowupChips() {
    if (!chipsBar) return;
    chipsBar.classList.add("hidden");
    chipsBar.innerHTML = "";
  }

  function renderAssistant(query, criteria) {
    lastCriteria = criteria;
    const wrap = document.createElement("div");
    wrap.className = "bubble assistant";

    const echo = document.createElement("div");
    echo.className = "criteria-echo";
    echo.innerHTML = `
      <div class="criteria-echo__title">已理解筛选条件</div>
      <div class="criteria-echo__chips">${criteriaChipsHtml(criteria)}</div>
      <p class="criteria-echo__note">AI 仅辅助筛选，录用由 HR 确认 · 匹配分非录用结论</p>
    `;

    const intro = document.createElement("div");
    intro.className = "assistant-intro";
    intro.textContent = `已按匹配权重排序。针对「${query}」，优先展示硬条件命中 + 业务亮点更强的候选人。`;

    const stack = document.createElement("div");
    stack.className = "match-stack";

    demoMatches.forEach((m, idx) => {
      const flags = matchFlags(m, criteria);
      const card = document.createElement("article");
      card.className = "person-card";
      card.style.animationDelay = `${idx * 0.06}s`;
      card.innerHTML = `
        <div class="person-card-head">
          <div>
            <h3 style="margin:0 0 4px;font-family:var(--font-display);font-size:22px;">${m.name}</h3>
            <div class="meta"><span>${m.role}</span><span>${m.yearsLabel}</span><span class="score">匹配分 ${m.score}</span></div>
          </div>
          <span class="rank-badge">Top ${m.rank}</span>
        </div>
        <div class="fit-flags">
          ${flags.hit.map((h) => `<span class="fit-flag hit">命中 · ${h}</span>`).join("")}
          ${flags.miss.map((h) => `<span class="fit-flag miss">未命中 · ${h}</span>`).join("")}
        </div>
        <div class="tags">${m.tags.map((t) => `<span class="tag">${t}</span>`).join("")}</div>
        <ul class="highlights">
          ${m.highlights.map((h) => `<li>${h}</li>`).join("")}
        </ul>
        <div class="person-card-foot">
          <span class="note">权重：硬条件命中 > 语义相关 > 附加亮点</span>
          <a class="btn ghost" href="${m.href}">查看简历详情</a>
        </div>
      `;
      stack.appendChild(card);
    });

    wrap.appendChild(echo);
    wrap.appendChild(intro);
    wrap.appendChild(stack);
    messages.appendChild(wrap);
    messages.scrollTop = messages.scrollHeight;
    if (window.ResumeUITransition) {
      window.ResumeUITransition.bindDetailLinks(wrap);
    }
    renderFollowupChips();
  }

  async function submitQuery(text) {
    if (busy) return;
    const query = (text || "").trim();
    if (!query) return;

    const userBubble = document.createElement("div");
    userBubble.className = "bubble user";
    userBubble.textContent = query;
    messages.appendChild(userBubble);
    input.value = "";
    messages.scrollTop = messages.scrollHeight;
    hideFollowupChips();

    setBusy(true);
    try {
      if (/^(你好|您好|hi|hello)$/i.test(query)) {
        await runSteps(CHAT_REFUSE_STEPS, [420, 520]);
        const refuse = document.createElement("div");
        refuse.className = "bubble assistant";
        refuse.innerHTML = `<div class="assistant-intro">我这边不能闲聊。请直接说筛选条件，例如「找 5 年以上 Java 后端」。</div>`;
        messages.appendChild(refuse);
        messages.scrollTop = messages.scrollHeight;
        return;
      }

      const criteria = parseCriteria(query);
      await runSteps(SEARCH_STEPS, [480, 620, 540, 580]);
      renderAssistant(query, criteria);
    } finally {
      setBusy(false);
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    submitQuery(input.value);
  });

  if (chipsBar) {
    chipsBar.addEventListener("click", (e) => {
      const btn = e.target.closest(".chip-btn");
      if (!btn || busy) return;
      submitQuery(btn.dataset.text);
    });
  }

  // Seed initial static cards with echo + fit flags for first paint consistency
  const seedEcho = qs("#seed-criteria-echo");
  if (seedEcho) {
    lastCriteria = parseCriteria("找 5 年以上 Java 后端，最好有高并发或清结算经验");
    seedEcho.innerHTML = `
      <div class="criteria-echo__title">已理解筛选条件</div>
      <div class="criteria-echo__chips">${criteriaChipsHtml(lastCriteria)}</div>
      <p class="criteria-echo__note">AI 仅辅助筛选，录用由 HR 确认 · 匹配分非录用结论</p>
    `;
  }
  qsa("[data-seed-person]").forEach((card) => {
    const name = card.dataset.seedPerson;
    const person = demoMatches.find((m) => m.name === name);
    if (!person || !lastCriteria) return;
    const flags = matchFlags(person, lastCriteria);
    const slot = qs(".fit-flags", card);
    if (!slot) return;
    slot.innerHTML = `
      ${flags.hit.map((h) => `<span class="fit-flag hit">命中 · ${h}</span>`).join("")}
      ${flags.miss.map((h) => `<span class="fit-flag miss">未命中 · ${h}</span>`).join("")}
    `;
  });
  renderFollowupChips();
}

document.addEventListener("DOMContentLoaded", () => {
  initChatDemo();
});
