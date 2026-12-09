(() => {
  const form = document.getElementById("analyzeForm");
  const jdText = document.getElementById("jdText");
  const resumeText = document.getElementById("resumeText");
  const jdFileInput = document.getElementById("jdFile");
  const resumeFileInput = document.getElementById("resumeFile");
  const jdFileBadge = document.getElementById("jdFileBadge");
  const resumeFileBadge = document.getElementById("resumeFileBadge");
  const analyzeBtn = document.getElementById("analyzeBtn");
  const clearAllBtn = document.getElementById("clearAllBtn");
  const errorBanner = document.getElementById("errorBanner");
  const noticeBanner = document.getElementById("noticeBanner");
  const resultsSection = document.getElementById("resultsSection");
  const copyPlanBtn = document.getElementById("copyPlanBtn");
  const themeToggle = document.getElementById("themeToggle");

  const samplesScript = document.getElementById("samplesData");
  const SAMPLES = samplesScript ? JSON.parse(samplesScript.textContent) : [];

  let activeChart = null;
  let activeChartType = "radar";
  let lastResult = null;
  const droppedFiles = { jd: null, resume: null };

  // --- Theme toggle ---
  themeToggle?.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") || "light";
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("skillbridge-theme", next);
    if (lastResult) {
      renderChart(lastResult.category_breakdown || []);
    }
  });

  // --- Sample presets ---
  document.querySelectorAll(".sample-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sample = SAMPLES.find((s) => s.id === btn.dataset.sampleId);
      if (!sample) return;

      document.querySelectorAll(".sample-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");

      clearFile("jd");
      clearFile("resume");
      jdText.value = sample.job_description;
      resumeText.value = sample.resume;
      hideError();
    });
  });

  // --- File upload & drag/drop ---
  function updateFileBadge(target, file) {
    const badgeRow = target === "jd" ? jdFileBadge : resumeFileBadge;
    if (!badgeRow) return;
    if (file) {
      badgeRow.querySelector(".file-name").textContent = file.name;
      badgeRow.hidden = false;
    } else {
      badgeRow.querySelector(".file-name").textContent = "";
      badgeRow.hidden = true;
    }
  }

  function clearFile(target) {
    droppedFiles[target] = null;
    const input = target === "jd" ? jdFileInput : resumeFileInput;
    if (input) input.value = "";
    updateFileBadge(target, null);
  }

  jdFileInput?.addEventListener("change", () => {
    const file = jdFileInput.files?.[0] || null;
    droppedFiles.jd = file;
    updateFileBadge("jd", file);
    hideError();
  });

  resumeFileInput?.addEventListener("change", () => {
    const file = resumeFileInput.files?.[0] || null;
    droppedFiles.resume = file;
    updateFileBadge("resume", file);
    hideError();
  });

  document.querySelectorAll(".clear-file-btn").forEach((btn) => {
    btn.addEventListener("click", () => clearFile(btn.dataset.target));
  });

  document.querySelectorAll(".dropzone").forEach((zone) => {
    const target = zone.dataset.input;
    ["dragenter", "dragover"].forEach((evt) => {
      zone.addEventListener(evt, (e) => {
        e.preventDefault();
        zone.classList.add("drag-over");
      });
    });
    ["dragleave", "drop"].forEach((evt) => {
      zone.addEventListener(evt, (e) => {
        e.preventDefault();
        zone.classList.remove("drag-over");
      });
    });
    zone.addEventListener("drop", (e) => {
      const file = e.dataTransfer?.files?.[0];
      if (!file) return;
      droppedFiles[target] = file;
      updateFileBadge(target, file);
      hideError();
    });
  });

  clearAllBtn?.addEventListener("click", () => {
    jdText.value = "";
    resumeText.value = "";
    clearFile("jd");
    clearFile("resume");
    document.querySelectorAll(".sample-btn").forEach((b) => b.classList.remove("active"));
    hideError();
    resultsSection.hidden = true;
  });

  function showError(msg) {
    errorBanner.textContent = msg;
    errorBanner.hidden = false;
  }

  function hideError() {
    errorBanner.textContent = "";
    errorBanner.hidden = true;
  }

  function setLoading(loading) {
    analyzeBtn.disabled = loading;
    analyzeBtn.querySelector(".btn-label").textContent = loading ? "Analyzing..." : "Analyze Match";
    analyzeBtn.querySelector(".btn-spinner").hidden = !loading;
  }

  // --- Form submission via fetch('/api/analyze') ---
  form?.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideError();

    const fd = new FormData();
    fd.append("jd_text", jdText.value || "");
    fd.append("resume_text", resumeText.value || "");
    if (droppedFiles.jd) fd.append("jd_file", droppedFiles.jd);
    if (droppedFiles.resume) fd.append("resume_file", droppedFiles.resume);

    setLoading(true);
    try {
      const resp = await fetch("/api/analyze", {
        method: "POST",
        body: fd,
      });
      const data = await resp.json();
      if (!resp.ok) {
        showError(data.error || "Could not analyze inputs. Please check your text or file.");
        return;
      }
      renderResults(data);
      resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (_err) {
      showError("Network error while reaching the Flask backend. Please try again.");
    } finally {
      setLoading(false);
    }
  });

  // --- Chart.js rendering ---
  document.querySelectorAll(".toggle-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".toggle-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeChartType = btn.dataset.chartType || "radar";
      if (lastResult) {
        renderChart(lastResult.category_breakdown || []);
      }
    });
  });

  function renderChart(breakdown) {
    const canvas = document.getElementById("skillsChart");
    if (!canvas || typeof Chart === "undefined") return;

    if (activeChart) {
      activeChart.destroy();
    }

    const styles = getComputedStyle(document.documentElement);
    const textColor = styles.getPropertyValue("--text-secondary").trim() || "#475569";
    const gridColor = styles.getPropertyValue("--border").trim() || "#e2e8f0";
    const primary = styles.getPropertyValue("--primary").trim() || "#4f46e5";

    const labels = breakdown.map((b) => b.category);
    const scores = breakdown.map((b) => b.score);
    const targets = breakdown.map(() => 100);

    const commonDataset = {
      label: "Your Coverage (%)",
      data: scores,
      backgroundColor: activeChartType === "radar" ? "rgba(99, 102, 241, 0.22)" : "rgba(99, 102, 241, 0.78)",
      borderColor: primary,
      borderWidth: 2,
      borderRadius: activeChartType === "bar" ? 8 : 0,
      pointBackgroundColor: primary,
    };

    const datasets =
      activeChartType === "radar"
        ? [
            commonDataset,
            {
              label: "Role Target (100%)",
              data: targets,
              backgroundColor: "rgba(148, 163, 184, 0.08)",
              borderColor: "rgba(148, 163, 184, 0.5)",
              borderDash: [5, 5],
              borderWidth: 1.5,
              pointRadius: 2,
            },
          ]
        : [commonDataset];

    activeChart = new Chart(canvas, {
      type: activeChartType,
      data: { labels, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            labels: { color: textColor, boxWidth: 12, font: { size: 12, weight: "600" } },
          },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.r ?? ctx.parsed.y}%`,
            },
          },
        },
        scales:
          activeChartType === "radar"
            ? {
                r: {
                  min: 0,
                  max: 100,
                  ticks: {
                    stepSize: 50,
                    backdropColor: "transparent",
                    color: textColor,
                    font: { size: 10 },
                  },
                  grid: { color: gridColor },
                  angleLines: { color: gridColor },
                  pointLabels: {
                    color: textColor,
                    padding: 12,
                    font: { size: 11, weight: "600" },
                  },
                },
              }
            : {
                y: {
                  min: 0,
                  max: 100,
                  ticks: { color: textColor, callback: (v) => `${v}%` },
                  grid: { color: gridColor },
                },
                x: {
                  ticks: { color: textColor, font: { size: 11, weight: "600" } },
                  grid: { display: false },
                },
              },
      },
    });
  }

  // --- Render full dashboard ---
  function renderResults(data) {
    lastResult = data;
    resultsSection.hidden = false;

    // Engine & notice
    document.getElementById("engineBadge").textContent = data.engine || "SkillBridge Engine";
    if (data.notice) {
      noticeBanner.textContent = data.notice;
      noticeBanner.hidden = false;
    } else {
      noticeBanner.hidden = true;
    }

    // Score gauge
    const score = Math.max(0, Math.min(100, Number(data.match_score || 0)));
    const circumference = 2 * Math.PI * 66; // ~414.69
    const gauge = document.getElementById("gaugeProgress");
    const color = score >= 80 ? "var(--good)" : score >= 55 ? "var(--primary)" : "var(--warn)";
    gauge.style.stroke = color;
    gauge.style.strokeDashoffset = String(circumference * (1 - score / 100));

    document.getElementById("scoreValue").textContent = `${score}%`;
    document.getElementById("scoreTier").textContent = data.tier_label || "Match";
    document.getElementById("summaryText").textContent = data.summary || "";

    const matched = data.matched_skills || [];
    const missing = data.missing_skills || [];
    const plan = data.learning_plan || [];

    document.getElementById("kpiMatched").textContent = String(matched.length);
    document.getElementById("kpiMissing").textContent = String(missing.length);
    document.getElementById("kpiWeeks").textContent = `${plan.length}w`;

    document.getElementById("matchedCountBadge").textContent = String(matched.length);
    document.getElementById("missingCountBadge").textContent = String(missing.length);

    // Matched skills
    const matchedEl = document.getElementById("matchedSkillsList");
    matchedEl.innerHTML = "";
    if (!matched.length) {
      matchedEl.innerHTML = `<span class="panel-hint">No direct skill overlaps detected yet.</span>`;
    } else {
      matched.forEach((skill) => {
        const chip = document.createElement("span");
        chip.className = "skill-chip chip-good";
        chip.textContent = `✓ ${skill.name}`;
        matchedEl.appendChild(chip);
      });
    }

    // Bonus skills
    const bonusBlock = document.getElementById("bonusSkillsBlock");
    const bonusEl = document.getElementById("bonusSkillsList");
    const bonus = data.bonus_skills || [];
    bonusEl.innerHTML = "";
    if (bonus.length) {
      bonusBlock.hidden = false;
      bonus.forEach((name) => {
        const chip = document.createElement("span");
        chip.className = "skill-chip chip-bonus";
        chip.textContent = name;
        bonusEl.appendChild(chip);
      });
    } else {
      bonusBlock.hidden = true;
    }

    // Missing skills
    const missingEl = document.getElementById("missingSkillsList");
    missingEl.innerHTML = "";
    if (!missing.length) {
      missingEl.innerHTML = `<span class="panel-hint">Zero critical skill gaps found — focus on interview prep below!</span>`;
    } else {
      missing.forEach((skill) => {
        const chip = document.createElement("span");
        chip.className = "skill-chip chip-gap";
        const nameSpan = document.createElement("span");
        nameSpan.textContent = skill.name;
        const priSpan = document.createElement("span");
        priSpan.className = "priority-tag";
        priSpan.textContent = skill.priority || "Medium";
        chip.appendChild(nameSpan);
        chip.appendChild(priSpan);
        missingEl.appendChild(chip);
      });
    }

    // Chart
    renderChart(data.category_breakdown || []);

    // Week-by-week plan
    const planGrid = document.getElementById("learningPlanGrid");
    planGrid.innerHTML = "";
    plan.forEach((week) => {
      const card = document.createElement("article");
      card.className = "panel week-card";

      const head = document.createElement("div");
      head.className = "week-card-head";
      head.innerHTML = `<span class="week-badge">Week ${week.week}</span><span class="week-hours">~${week.hours} hrs</span>`;

      const title = document.createElement("h4");
      title.className = "week-title";
      title.textContent = week.theme;

      const goal = document.createElement("p");
      goal.className = "week-goal";
      goal.textContent = week.goal;

      const taskList = document.createElement("ul");
      taskList.className = "task-list";
      (week.tasks || []).forEach((taskText) => {
        const li = document.createElement("li");
        li.className = "task-item";
        const lbl = document.createElement("label");
        const cb = document.createElement("input");
        cb.type = "checkbox";
        const span = document.createElement("span");
        span.textContent = taskText;
        lbl.appendChild(cb);
        lbl.appendChild(span);
        li.appendChild(lbl);
        taskList.appendChild(li);
      });

      const resList = document.createElement("div");
      resList.className = "resource-list";
      (week.resources || []).forEach((res) => {
        const link = document.createElement("a");
        link.className = "resource-link";
        link.href = res.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";

        const meta = document.createElement("span");
        meta.className = "resource-meta";
        const rTitle = document.createElement("span");
        rTitle.className = "resource-title";
        rTitle.textContent = res.title;
        const rProv = document.createElement("span");
        rProv.className = "resource-provider";
        rProv.textContent = `${res.provider} • Free`;
        meta.appendChild(rTitle);
        meta.appendChild(rProv);

        const ext = document.createElement("span");
        ext.className = "resource-ext";
        ext.textContent = "Open ↗";

        link.appendChild(meta);
        link.appendChild(ext);
        resList.appendChild(link);
      });

      card.appendChild(head);
      card.appendChild(title);
      card.appendChild(goal);
      card.appendChild(taskList);
      card.appendChild(resList);
      planGrid.appendChild(card);
    });
  }

  // --- Copy Markdown Plan ---
  copyPlanBtn?.addEventListener("click", async () => {
    if (!lastResult) return;
    const lines = [
      `# SkillBridge AI Report — ${lastResult.match_score}% Match (${lastResult.tier_label})`,
      "",
      lastResult.summary || "",
      "",
      `## Matched Skills (${(lastResult.matched_skills || []).length})`,
      (lastResult.matched_skills || []).map((s) => `- ${s.name}`).join("\n") || "- None",
      "",
      `## Missing Skills (${(lastResult.missing_skills || []).length})`,
      (lastResult.missing_skills || []).map((s) => `- ${s.name} (${s.priority})`).join("\n") || "- None",
      "",
      "## Week-by-Week Learning Plan",
    ];
    (lastResult.learning_plan || []).forEach((w) => {
      lines.push(`\n### Week ${w.week}: ${w.theme} (~${w.hours} hrs)`);
      lines.push(w.goal);
      (w.tasks || []).forEach((t) => lines.push(`- [ ] ${t}`));
      (w.resources || []).forEach((r) => lines.push(`  - Resource: [${r.title} (${r.provider})](${r.url})`));
    });

    try {
      await navigator.clipboard.writeText(lines.join("\n"));
      const span = copyPlanBtn.querySelector("span");
      span.textContent = "Copied!";
      setTimeout(() => {
        span.textContent = "Copy Markdown Plan";
      }, 1800);
    } catch (_err) {
      showError("Clipboard permission denied by browser.");
    }
  });

  // Render server-supplied result when loaded via /analyze POST fallback
  const initialScript = document.getElementById("initialResultData");
  if (initialScript) {
    renderResults(JSON.parse(initialScript.textContent));
  }
})();
