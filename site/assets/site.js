(() => {
  const root = document.documentElement;
  const bar = document.getElementById("progress-bar");

  const updateProgress = () => {
    if (!bar) return;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const value = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    bar.style.width = `${value * 100}%`;
  };

  if (bar) {
    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
  }

  const savedTheme = localStorage.getItem("mt-theme");
  if (savedTheme === "paper" || savedTheme === "night") {
    root.dataset.theme = savedTheme;
  }

  const savedSize = Number(localStorage.getItem("mt-reader-size"));
  if (savedSize >= 17 && savedSize <= 24) {
    root.style.setProperty("--reader-size", `${savedSize}px`);
  }

  const setSize = (delta) => {
    const current = Number.parseFloat(getComputedStyle(root).getPropertyValue("--reader-size")) || 19;
    const next = Math.min(24, Math.max(17, Math.round(current + delta)));
    root.style.setProperty("--reader-size", `${next}px`);
    localStorage.setItem("mt-reader-size", String(next));
  };

  document.querySelectorAll("[data-action]").forEach((button) => {
    button.addEventListener("click", () => {
      const action = button.getAttribute("data-action");
      if (action === "font-up") setSize(1);
      if (action === "font-down") setSize(-1);
      if (action === "theme") {
        const next = root.dataset.theme === "paper" ? "night" : "paper";
        root.dataset.theme = next;
        localStorage.setItem("mt-theme", next);
      }
    });
  });
})();
