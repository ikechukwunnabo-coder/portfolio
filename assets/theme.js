/* ==========================================================================
   Portfolio theme + navigation
   - Persists light/dark preference and respects prefers-color-scheme.
   - Injects the shared sticky navigation, breadcrumbs, pagination,
     reading progress and back-to-top control.
   - Re-themes Plotly charts and wires the project filters.
   ========================================================================== */

(function () {
  "use strict";

  if (window.__portfolioThemeLoaded) return;
  window.__portfolioThemeLoaded = true;

  var STORAGE_KEY = "portfolio-theme";
  var root = document.documentElement;
  var reduceMotion = window.matchMedia
    ? window.matchMedia("(prefers-reduced-motion: reduce)")
    : null;

  function readStoredTheme() {
    try {
      var value = localStorage.getItem(STORAGE_KEY);
      return value === "light" || value === "dark" ? value : null;
    } catch (error) {
      return null;
    }
  }

  function storeTheme(theme) {
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (error) {
      /* storage can be unavailable in private mode */
    }
  }

  function systemTheme() {
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }

  function currentTheme() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function applyTheme(theme, persist) {
    root.setAttribute("data-theme", theme);
    root.style.colorScheme = theme;
    if (persist) storeTheme(theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0e1311" : "#f6f5f0");
    document.dispatchEvent(
      new CustomEvent("portfolio:themechange", { detail: { theme: theme } })
    );
  }

  applyTheme(readStoredTheme() || systemTheme(), false);

  if (window.matchMedia) {
    var systemQuery = window.matchMedia("(prefers-color-scheme: dark)");
    var onSystemChange = function (event) {
      if (!readStoredTheme()) {
        applyTheme(event.matches ? "dark" : "light", false);
      }
    };
    if (systemQuery.addEventListener) {
      systemQuery.addEventListener("change", onSystemChange);
    } else if (systemQuery.addListener) {
      systemQuery.addListener(onSystemChange);
    }
  }

  /* ------------------------------------------------------------------------
     Page map and root-relative URLs
     ------------------------------------------------------------------------ */

  var PAGES = [
    {
      key: "index.html",
      short: "Portfolio index",
      title: "Five projects, one method",
      crumbs: [{ label: "Portfolio index" }]
    },
    {
      key: "ROADMAP.html",
      short: "Roadmap",
      title: "Portfolio roadmap",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Roadmap" }
      ]
    },
    {
      key: "phase-1-sql-retail/DASHBOARD.html",
      short: "Phase 1 dashboard",
      title: "RetailPro sales dashboard",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Phase 1", href: "phase-1-sql-retail/DASHBOARD.html" },
        { label: "Dashboard" }
      ]
    },
    {
      key: "phase-1-sql-retail/REPORT.html",
      short: "Phase 1 report",
      title: "RetailPro performance report",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Phase 1", href: "phase-1-sql-retail/DASHBOARD.html" },
        { label: "Report" }
      ]
    },
    {
      key: "phase-4-portfolio/index.html",
      short: "Presentation pack",
      title: "Portfolio presentation pack",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Phase 4" }
      ]
    },
    {
      key: "phase-4-portfolio/docs/CASE_STUDY_PHASE1.html",
      short: "Retail case study",
      title: "Retail case study",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Phase 4", href: "phase-4-portfolio/index.html" },
        { label: "Retail case study" }
      ]
    },
    {
      key: "phase-4-portfolio/docs/CASE_STUDY_PHASE2.html",
      short: "Hospitality case study",
      title: "Hospitality case study",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Phase 4", href: "phase-4-portfolio/index.html" },
        { label: "Hospitality case study" }
      ]
    },
    {
      key: "phase-4-portfolio/docs/CASE_STUDY_PHASE3.html",
      short: "Education case study",
      title: "Education case study",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: "Phase 4", href: "phase-4-portfolio/index.html" },
        { label: "Education case study" }
      ]
    },
    {
      key: "phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.html",
      short: "Executive memo",
      title: "Executive recommendations",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        {
          label: "Phase 5",
          href: "phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.html"
        },
        { label: "Executive memo" }
      ]
    },
    {
      key: "phase-5-financial-modelling/reports/MARKET_COMPETITOR_RESEARCH.html",
      short: "Market study",
      title: "Market and competitor research",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        {
          label: "Phase 5",
          href: "phase-5-financial-modelling/reports/EXECUTIVE_RECOMMENDATIONS.html"
        },
        { label: "Market study" }
      ]
    }
  ];

  function scriptRoot() {
    var scripts = Array.prototype.slice.call(document.scripts || []);
    var script =
      scripts.filter(function (item) {
        return /\/assets\/theme\.js(?:\?|$)/.test(item.src);
      })[0] ||
      scripts.filter(function (item) {
        return /theme\.js(?:\?|$)/.test(item.src);
      })[0];

    if (!script) return new URL("./", window.location.href);
    return new URL("../", script.src);
  }

  var ROOT_URL = scriptRoot();

  function urlFor(path) {
    return new URL(path, ROOT_URL).href;
  }

  function currentRelativePath() {
    var path = decodeURIComponent(window.location.pathname)
      .replace(/\\/g, "/")
      .replace(/\/+/g, "/");
    var base = decodeURIComponent(ROOT_URL.pathname)
      .replace(/\\/g, "/")
      .replace(/\/+/g, "/");

    if (path.indexOf(base) === 0) {
      return path.slice(base.length).replace(/^\/+|\/+$/g, "");
    }
    return path.split("/").pop() || "index.html";
  }

  function findPage(relativePath) {
    var clean = relativePath.toLowerCase();
    if (!clean || clean.charAt(clean.length - 1) === "/") return PAGES[0];

    var exact = PAGES.filter(function (page) {
      return page.key.toLowerCase() === clean;
    })[0];
    if (exact) return exact;

    return (
      PAGES.filter(function (page) {
        return clean.slice(-page.key.length) === page.key.toLowerCase();
      })[0] || null
    );
  }

  /* ------------------------------------------------------------------------
     DOM helpers
     ------------------------------------------------------------------------ */

  function make(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function svgIcon(kind) {
    if (kind === "sun") {
      return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"></path></svg>';
    }
    if (kind === "moon") {
      return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.5 14.4A8.5 8.5 0 0 1 9.6 3.5 8.5 8.5 0 1 0 20.5 14.4Z"></path></svg>';
    }
    if (kind === "menu") {
      return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"></path></svg>';
    }
    return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m6 14 6-6 6 6"></path></svg>';
  }

  function buildNavigation(page) {
    var header = make("header", "site-nav");
    header.setAttribute("role", "banner");
    header.innerHTML =
      '<div class="site-nav__inner">' +
      '<a class="site-brand" href="' +
      urlFor("index.html") +
      '" aria-label="Data Analyst Portfolio home">' +
      '<span class="site-brand__mark" aria-hidden="true">DA</span>' +
      "<span>Data Analyst Portfolio</span>" +
      "</a>" +
      '<div class="site-nav__panel" id="site-nav-panel">' +
      '<nav aria-label="Primary">' +
      '<ul class="site-nav__links">' +
      '<li><a href="' +
      urlFor("index.html") +
      '" data-nav="index">Portfolio index</a></li>' +
      '<li><a href="' +
      urlFor("ROADMAP.html") +
      '" data-nav="roadmap">Roadmap</a></li>' +
      '<li><a href="' +
      urlFor("ROADMAP.pdf") +
      '" data-nav="roadmap-pdf">Roadmap PDF</a></li>' +
      '<li><a href="' +
      urlFor("README.md") +
      '" data-nav="readme">Repository readme</a></li>' +
      "</ul>" +
      "</nav>" +
      '<a class="btn btn--primary site-nav__cta" href="' +
      urlFor("phase-4-portfolio/docs/CV_BULLETS.md") +
      '" download="CV-Bullets.md">Download CV / Resume</a>' +
      "</div>" +
      '<div class="site-nav__tools">' +
      '<button type="button" class="theme-toggle" aria-label="Switch to dark theme" aria-pressed="false" title="Toggle dark mode">' +
      '<span class="icon-sun">' +
      svgIcon("sun") +
      "</span>" +
      '<span class="icon-moon">' +
      svgIcon("moon") +
      "</span>" +
      "</button>" +
      '<button type="button" class="site-menu-toggle" aria-label="Open navigation menu" aria-expanded="false" aria-controls="site-nav-panel">' +
      svgIcon("menu") +
      "</button>" +
      "</div>" +
      "</div>";

    var indexLink = header.querySelector('[data-nav="index"]');
    var roadmapLink = header.querySelector('[data-nav="roadmap"]');
    if (page.key === "index.html" && indexLink) {
      indexLink.setAttribute("aria-current", "page");
    }
    if (page.key === "ROADMAP.html" && roadmapLink) {
      roadmapLink.setAttribute("aria-current", "page");
    }
    return header;
  }

  function buildContext(page) {
    if (page.key === "index.html") return null;

    var strip = make("div", "site-context");
    var inner = make("div", "site-context__inner");
    var nav = make("nav", "breadcrumbs");
    nav.setAttribute("aria-label", "Breadcrumb");
    var list = make("ol");

    page.crumbs.forEach(function (crumb, index) {
      var item = make("li");
      var isCurrent = index === page.crumbs.length - 1;
      if (isCurrent || !crumb.href) {
        var current = make("span", null, crumb.label);
        if (isCurrent) current.setAttribute("aria-current", "page");
        item.appendChild(current);
      } else {
        var link = make("a", null, crumb.label);
        link.href = urlFor(crumb.href);
        item.appendChild(link);
      }
      list.appendChild(item);
    });

    nav.appendChild(list);
    var back = make("a", "back-index", "Back to portfolio index");
    back.href = urlFor("index.html");
    inner.appendChild(nav);
    inner.appendChild(back);
    strip.appendChild(inner);
    return strip;
  }

  function buildPagination(page, pageIndex) {
    if (page.key === "index.html" || pageIndex < 0) return null;

    var previous = pageIndex > 0 ? PAGES[pageIndex - 1] : null;
    var next = pageIndex < PAGES.length - 1 ? PAGES[pageIndex + 1] : PAGES[0];

    var nav = make("nav", "site-pagination");
    nav.setAttribute("aria-label", "Project pagination");

    function linkFor(target, direction) {
      var link = make(
        "a",
        "pagination-link pagination-link--" + direction
      );
      link.href = urlFor(target.key);
      var label = make(
        "span",
        "pagination-label",
        direction === "prev" ? "Previous" : "Next"
      );
      var title = make("span", "pagination-title", target.short || target.title);
      link.appendChild(label);
      link.appendChild(title);
      return link;
    }

    if (previous) {
      nav.appendChild(linkFor(previous, "prev"));
    } else {
      nav.appendChild(make("span", "pagination-placeholder"));
    }

    nav.appendChild(
      (function () {
        var all = make("a", "pagination-index", "All projects");
        all.href = urlFor("index.html");
        return all;
      })()
    );

    if (next) {
      nav.appendChild(linkFor(next, "next"));
    }

    return nav;
  }

  /* ------------------------------------------------------------------------
     Theme controls, menu, filters, charts
     ------------------------------------------------------------------------ */

  var themeToggle = null;

  function syncThemeToggle() {
    if (!themeToggle) return;
    var dark = currentTheme() === "dark";
    themeToggle.setAttribute("aria-pressed", String(dark));
    themeToggle.setAttribute(
      "aria-label",
      dark ? "Switch to light theme" : "Switch to dark theme"
    );
    themeToggle.setAttribute(
      "title",
      dark ? "Switch to light theme" : "Switch to dark theme"
    );
  }

  function chartColours() {
    var styles = getComputedStyle(root);
    function token(name, fallback) {
      var value = styles.getPropertyValue(name).trim();
      return value || fallback;
    }
    return {
      surface: token("--surface", "#ffffff"),
      ink: token("--ink", "#17211c"),
      muted: token("--muted", "#65716a"),
      grid: token("--border", "#e2e0d8")
    };
  }

  var CHART_COLOUR_MAP = {
    "#0d7a6f": "#34d399",
    "#b26a1f": "#f59e0b",
    "#2f4858": "#60a5fa",
    "#8a9a5b": "#a3e635",
    "#7d5ba6": "#c084fc",
    "#9c6644": "#fb923c",
    "#c1121f": "#f87171"
  };

  function mapChartColour(value) {
    if (Array.isArray(value)) return value.map(mapChartColour);
    if (typeof value !== "string") return value;

    var mapped = CHART_COLOUR_MAP[value.toLowerCase()];
    if (mapped) return mapped;
    if (/rgba?\(\s*13\s*,\s*122\s*,\s*111/i.test(value)) {
      return "rgba(52, 211, 153, 0.16)";
    }
    if (/rgba?\(\s*178\s*,\s*106\s*,\s*31/i.test(value)) {
      return "rgba(245, 158, 11, 0.16)";
    }
    return value;
  }

  function recolourChart(chart, dark) {
    if (!chart.data || !chart.data.length) return;

    if (!chart.__portfolioColours) {
      chart.__portfolioColours = chart.data.map(function (trace) {
        return {
          marker: trace.marker ? trace.marker.color : undefined,
          line: trace.line ? trace.line.color : undefined,
          fill: trace.fillcolor
        };
      });
    }

    if (dark) {
      chart.data.forEach(function (trace, index) {
        var original = chart.__portfolioColours[index];
        if (!original) return;
        var update = {};
        if (original.marker !== undefined && original.marker !== null) {
          update["marker.color"] = mapChartColour(original.marker);
        }
        if (original.line !== undefined && original.line !== null) {
          update["line.color"] = mapChartColour(original.line);
        }
        if (original.fill !== undefined && original.fill !== null) {
          update.fillcolor = mapChartColour(original.fill);
        }
        if (Object.keys(update).length) {
          window.Plotly.restyle(chart, update, [index]);
        }
      });
      chart.__portfolioDark = true;
    } else if (chart.__portfolioDark) {
      chart.data.forEach(function (trace, index) {
        var original = chart.__portfolioColours[index];
        if (!original) return;
        var update = {};
        if (original.marker !== undefined && original.marker !== null) {
          update["marker.color"] = original.marker;
        }
        if (original.line !== undefined && original.line !== null) {
          update["line.color"] = original.line;
        }
        if (original.fill !== undefined && original.fill !== null) {
          update.fillcolor = original.fill;
        }
        if (Object.keys(update).length) {
          window.Plotly.restyle(chart, update, [index]);
        }
      });
      chart.__portfolioDark = false;
    }
  }

  function themeCharts() {
    if (!window.Plotly) return;

    var colours = chartColours();
    var dark = currentTheme() === "dark";
    Array.prototype.forEach.call(
      document.querySelectorAll(".plotly-graph-div"),
      function (chart) {
        if (!chart || !chart.layout) return;
        try {
          window.Plotly.relayout(chart, {
            paper_bgcolor: colours.surface,
            plot_bgcolor: colours.surface,
            "font.color": colours.ink,
            "title.font.color": colours.ink,
            "xaxis.gridcolor": colours.grid,
            "xaxis.linecolor": colours.grid,
            "xaxis.zerolinecolor": colours.grid,
            "xaxis.tickfont.color": colours.muted,
            "xaxis.title.font.color": colours.muted,
            "yaxis.gridcolor": colours.grid,
            "yaxis.linecolor": colours.grid,
            "yaxis.zerolinecolor": colours.grid,
            "yaxis.tickfont.color": colours.muted,
            "yaxis.title.font.color": colours.muted,
            "legend.font.color": colours.ink,
            "hoverlabel.bgcolor": colours.ink,
            "hoverlabel.font.color": colours.surface
          });
          recolourChart(chart, dark);
        } catch (error) {
          /* a chart can disappear during a filter or resize */
        }
      }
    );
  }

  function wireFilters() {
    var buttons = Array.prototype.slice.call(
      document.querySelectorAll(".filters button[data-filter]")
    );
    var entries = Array.prototype.slice.call(
      document.querySelectorAll(".entry[data-tools]")
    );
    var resultCount = document.getElementById("visible-count");

    if (!buttons.length || !entries.length) return;

    var counts = { all: entries.length };

    entries.forEach(function (entry) {
      (entry.getAttribute("data-tools") || "")
        .split(/\s+/)
        .filter(Boolean)
        .forEach(function (tool) {
          counts[tool] = (counts[tool] || 0) + 1;
        });
    });

    buttons.forEach(function (button) {
      var filter = button.getAttribute("data-filter");
      var count = counts[filter] || 0;
      var label = (button.textContent || filter)
        .replace(/\d+/g, " ")
        .replace(/\s+/g, " ")
        .trim();
      var badge = button.querySelector(".filter-count");
      if (!badge) {
        badge = make("span", "filter-count");
        button.appendChild(badge);
      }
      badge.textContent = String(count);
      button.setAttribute(
        "aria-label",
        filter === "all"
          ? "Show all " + count + " projects"
          : "Show " + count + " " + label + " " + (count === 1 ? "project" : "projects")
      );
    });

    function applyFilter(filter) {
      var shown = 0;
      entries.forEach(function (entry) {
        var tools = (entry.getAttribute("data-tools") || "").split(/\s+/);
        var visible = filter === "all" || tools.indexOf(filter) !== -1;
        entry.hidden = !visible;
        if (visible) shown += 1;
      });

      buttons.forEach(function (button) {
        button.setAttribute(
          "aria-pressed",
          String(button.getAttribute("data-filter") === filter)
        );
      });

      if (resultCount) resultCount.textContent = String(shown);
    }

    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        applyFilter(button.getAttribute("data-filter"));
      });
    });

    applyFilter("all");
  }

  function wireTheme() {
    themeToggle = document.querySelector(".theme-toggle");
    if (!themeToggle) return;

    syncThemeToggle();
    themeToggle.addEventListener("click", function () {
      applyTheme(currentTheme() === "dark" ? "light" : "dark", true);
      syncThemeToggle();
      window.setTimeout(themeCharts, 60);
    });

    document.addEventListener("portfolio:themechange", function () {
      syncThemeToggle();
      window.setTimeout(themeCharts, 60);
    });

    window.addEventListener("storage", function (event) {
      if (event.key === STORAGE_KEY && (event.newValue === "light" || event.newValue === "dark")) {
        applyTheme(event.newValue, false);
        syncThemeToggle();
        window.setTimeout(themeCharts, 60);
      }
    });
  }

  function wireMenu() {
    var button = document.querySelector(".site-menu-toggle");
    var panel = document.getElementById("site-nav-panel");
    if (!button || !panel) return;

    function close() {
      panel.classList.remove("is-open");
      button.setAttribute("aria-expanded", "false");
      button.setAttribute("aria-label", "Open navigation menu");
    }

    button.addEventListener("click", function () {
      var open = panel.classList.toggle("is-open");
      button.setAttribute("aria-expanded", String(open));
      button.setAttribute("aria-label", open ? "Close navigation menu" : "Open navigation menu");
    });

    document.addEventListener("click", function (event) {
      if (!panel.classList.contains("is-open")) return;
      if (!panel.contains(event.target) && !button.contains(event.target)) close();
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") close();
    });

    Array.prototype.forEach.call(panel.querySelectorAll("a"), function (link) {
      link.addEventListener("click", close);
    });
  }

  function wireTables() {
    Array.prototype.forEach.call(
      document.querySelectorAll("main table"),
      function (table) {
        if (table.closest(".table-wrap, .table-scroll")) return;
        var wrapper = make("div", "table-scroll");
        table.parentNode.insertBefore(wrapper, table);
        wrapper.appendChild(table);
      }
    );
  }

  function wireScroll() {
    var progress = document.querySelector(".site-progress");
    var backToTop = document.querySelector(".back-to-top");
    var queued = false;

    function update() {
      var scrolled = window.scrollY || root.scrollTop || 0;
      var max = root.scrollHeight - window.innerHeight;
      var ratio = max > 0 ? Math.min(1, Math.max(0, scrolled / max)) : 0;

      if (progress) {
        progress.style.transform = "scaleX(" + ratio + ")";
        var longPage = root.scrollHeight > window.innerHeight * 1.35;
        progress.classList.toggle("is-visible", longPage && ratio > 0.004);
      }

      if (backToTop) {
        backToTop.classList.toggle("is-visible", scrolled > 640);
      }

      queued = false;
    }

    function requestUpdate() {
      if (queued) return;
      queued = true;
      window.requestAnimationFrame(update);
    }

    window.addEventListener("scroll", requestUpdate, { passive: true });
    window.addEventListener("resize", requestUpdate, { passive: true });

    if (backToTop) {
      backToTop.addEventListener("click", function () {
        var smooth = !(reduceMotion && reduceMotion.matches);
        window.scrollTo({ top: 0, behavior: smooth ? "smooth" : "auto" });
      });
    }

    update();
  }

  /* ------------------------------------------------------------------------
     Initialise
     ------------------------------------------------------------------------ */

  function init() {
    if (!document.body || document.body.getAttribute("data-site-ready") === "true") return;
    document.body.setAttribute("data-site-ready", "true");

    var relative = currentRelativePath();
    var page = findPage(relative) || {
      key: relative,
      short: document.title || "Portfolio page",
      title: document.title || "Portfolio page",
      crumbs: [
        { label: "Portfolio index", href: "index.html" },
        { label: document.title || "Portfolio page" }
      ]
    };
    var pageIndex = PAGES.indexOf(page);

    var main = document.querySelector("main");
    if (main && !main.id) main.id = "main-content";
    if (main && !main.hasAttribute("tabindex")) main.setAttribute("tabindex", "-1");

    var existingNav = document.querySelector(".site-nav");
    var nav = existingNav || buildNavigation(page);
    if (!existingNav) document.body.insertBefore(nav, document.body.firstChild);

    if (!document.querySelector(".skip-link")) {
      var skip = make("a", "skip-link", "Skip to content");
      skip.href = "#" + (main && main.id ? main.id : "main-content");
      document.body.insertBefore(skip, nav);
    }

    var context = buildContext(page);
    if (context) nav.insertAdjacentElement("afterend", context);

    var pagination = buildPagination(page, pageIndex);
    if (pagination && main) {
      main.appendChild(pagination);
    }

    var progress = make("div", "site-progress");
    progress.setAttribute("aria-hidden", "true");
    document.body.appendChild(progress);

    var backToTop = make("button", "back-to-top");
    backToTop.type = "button";
    backToTop.setAttribute("aria-label", "Back to top");
    backToTop.innerHTML = svgIcon("up");
    document.body.appendChild(backToTop);

    wireTheme();
    wireMenu();
    wireTables();
    wireScroll();
    wireFilters();

    [0, 400, 1200, 2500].forEach(function (delay) {
      window.setTimeout(themeCharts, delay);
    });
    window.addEventListener("load", themeCharts);
    document.addEventListener("portfolio:themechange", function () {
      window.setTimeout(themeCharts, 120);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
