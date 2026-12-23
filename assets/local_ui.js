/* Local interactive UI helpers for offline LearnCpp reader */

function cppSolutionToggle(el, link, showText, hideText) {
  if (!el) return false;
  var isHidden = el.style.display === "none" || getComputedStyle(el).display === "none";
  if (isHidden) {
    el.style.display = "block";
    if (link) link.textContent = hideText || "隐藏答案";
  } else {
    el.style.display = "none";
    if (link) link.textContent = showText || "显示答案";
  }
  return false;
}

(function () {
  document.addEventListener("DOMContentLoaded", function () {
    // 两种页面共用；尊重减少动态效果的偏好，避免强制滚动动画。
    var toTop = document.getElementById("local-to-top");
    if (toTop) {
      function updateToTop() {
        toTop.hidden = window.scrollY <= 240;
      }
      window.addEventListener("scroll", updateToTop, { passive: true });
      window.addEventListener("pageshow", updateToTop);
      updateToTop();
      toTop.addEventListener("click", function () {
        var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        window.scrollTo({ top: 0, behavior: reduceMotion ? "instant" : "smooth" });
      });
    }

    // 首页只提供章级锚点；窄屏默认折叠，选中章节后收起以留出阅读空间。
    var chapterMenu = document.getElementById("local-chapter-menu");
    if (chapterMenu) {
      var chapterMobile = window.matchMedia("(max-width: 960px)");
      function syncChapterMenu() {
        chapterMenu.open = !chapterMobile.matches;
      }
      syncChapterMenu();
      chapterMobile.addEventListener("change", syncChapterMenu);
      chapterMenu.querySelectorAll("nav a").forEach(function (link) {
        link.addEventListener("click", function () {
          if (chapterMobile.matches) chapterMenu.open = false;
        });
      });
    }

    // 1. Localize "Show Solution" buttons
    document.querySelectorAll("a.solution_link_show").forEach(function (a) {
      if (a.textContent.trim() === "Show Solution") {
        a.textContent = "显示答案";
      }
    });

    // 2. Dark mode toggle (icon only)
    var btn = document.getElementById("local-theme-toggle");
    if (btn) {
      var saved = localStorage.getItem("learncpp_zh_theme");
      if (saved === "dark") {
        document.documentElement.classList.add("local-dark");
      }
      // 图标由主题样式切换，按钮说明始终指向点击后的目标主题。
      function updateThemeLabel(isDark) {
        var label = isDark ? "切换到浅色模式" : "切换到深色模式";
        btn.setAttribute("title", label);
        btn.setAttribute("aria-label", label);
      }
      updateThemeLabel(document.documentElement.classList.contains("local-dark"));
      var themeTimer = null;
      btn.addEventListener("click", function () {
        document.documentElement.classList.add("local-theme-transition");
        clearTimeout(themeTimer);
        var isDark = document.documentElement.classList.toggle("local-dark");
        localStorage.setItem("learncpp_zh_theme", isDark ? "dark" : "light");
        updateThemeLabel(isDark);
        themeTimer = setTimeout(function () {
          document.documentElement.classList.remove("local-theme-transition");
        }, 350);
      });
    }

    // 3. Mobile left sidebar toggle
    var menuBtn = document.getElementById("local-menu-toggle");
    var leftSidebar = document.getElementById("local-sidebar-left");
    var activeLink = null;
    function centerCurrentLesson() {
      // 只移动目录，避免 scrollIntoView 同时滚动正文，打断旧书签和搜索锚点定位。
      var link = activeLink.getBoundingClientRect();
      var sidebar = leftSidebar.getBoundingClientRect();
      leftSidebar.scrollTop += link.top - sidebar.top + (link.height - sidebar.height) / 2;
    }
    if (menuBtn && leftSidebar) {
      menuBtn.addEventListener("click", function () {
        var open = leftSidebar.classList.toggle("open");
        // 窄屏下初始目录不可见，展开后才能定位到当前课。
        if (open && activeLink) {
          activeLink.closest("details").open = true;
          centerCurrentLesson();
        }
      });
    }

    // 4. Render Left Sidebar (Site-wide Tutorial TOC) from window.LEARNCPP_TOC
    if (leftSidebar && Array.isArray(window.LEARNCPP_TOC)) {
      var currentFile = window.location.pathname.split("/").pop();
      var navRoot = document.createElement("div");
      leftSidebar.appendChild(navRoot);

      window.LEARNCPP_TOC.forEach(function (ch) {
        var details = document.createElement("details");
        details.className = "local-toc-group";

        var summary = document.createElement("summary");
        summary.textContent = ch.chapter;
        details.appendChild(summary);

        var ul = document.createElement("ul");
        var hasCurrent = false;
        var numberWidth = 0;

        ch.lessons.forEach(function (l) {
          var li = document.createElement("li");
          var a = document.createElement("a");
          a.href = l.file;

          var dot = document.createElement("span");
          dot.className = "local-toc-dot " + (l.zh ? "zh" : "en");
          a.appendChild(dot);

          // 编号独立成列，长标题换行时不占用编号和状态圆点的位置。
          var titleText = l.title || "";
          var titleMatch = titleText.match(/^([A-Za-z0-9]+\.[A-Za-z0-9]+)\s*[-–—]+\s*(.+)$/);
          var lessonNumber = titleMatch ? titleMatch[1] : (l.num || "");
          numberWidth = Math.max(numberWidth, lessonNumber.length);

          var number = document.createElement("span");
          number.className = "toc-lesson-number";
          number.textContent = lessonNumber;
          a.appendChild(number);

          var label = document.createElement("span");
          label.className = "toc-lesson-title";
          label.textContent = titleMatch ? titleMatch[2] : titleText;
          a.appendChild(label);

          if (l.file === currentFile) {
            a.classList.add("active");
            hasCurrent = true;
            activeLink = a;
          }
          li.appendChild(a);
          ul.appendChild(li);
        });

        details.style.setProperty("--toc-number-width", numberWidth + "ch");
        if (hasCurrent) details.open = true;
        details.appendChild(ul);
        navRoot.appendChild(details);
      });

      if (activeLink && leftSidebar.offsetHeight) {
        centerCurrentLesson();
      }
    }

    // 4.5 Normalize footer prev/next labels
    document.querySelectorAll(".nav-button-prev .nav-button-title").forEach(function (el) {
      el.textContent = "上一页";
    });
    document.querySelectorAll(".nav-button-next .nav-button-title").forEach(function (el) {
      el.textContent = "下一页";
    });

    // 5. Render Right Sidebar (Current Page Heading Outline)
    var rightSidebar = document.getElementById("local-sidebar-right");
    var entryContent = document.querySelector(".entry-content");
    if (rightSidebar && entryContent) {
      var headings = Array.from(
        entryContent.querySelectorAll("h2, h3, h4, .cpp-section")
      ).filter(function (el) {
        return el.textContent.trim().length > 0;
      });

      if (headings.length === 0) {
        rightSidebar.style.display = "none";
      } else {
        var ul = document.createElement("ul");
        ul.className = "local-outline-list";
        var links = [];

        headings.forEach(function (h, idx) {
          if (!h.id) h.id = "sec-" + idx;
          var li = document.createElement("li");
          var a = document.createElement("a");
          a.href = "#" + h.id;
          var outlineText = h.textContent.trim().replace(/\s*[（(][A-Za-z][A-Za-z0-9\s,:'\-/]{3,}[）)]\s*$/, "");
          a.textContent = outlineText || h.textContent.trim();
          if (h.tagName === "H3" || h.tagName === "H4") {
            a.classList.add("local-outline-sub");
          }
          a.addEventListener("click", function (ev) {
            ev.preventDefault();
            h.scrollIntoView({ behavior: "smooth", block: "start" });
            history.replaceState(null, "", "#" + h.id);
          });
          li.appendChild(a);
          ul.appendChild(li);
          links.push({ el: h, a: a });
        });

        rightSidebar.appendChild(ul);

        // Highlight active heading on scroll
        var updateActive = function () {
          var current = links[0];
          for (var i = 0; i < links.length; i++) {
            if (links[i].el.getBoundingClientRect().top <= 110) {
              current = links[i];
            }
          }
          links.forEach(function (item) {
            item.a.classList.toggle("active", item === current);
          });
        };
        window.addEventListener("scroll", updateActive, { passive: true });
        updateActive();
      }
    }

    // 6. Pure-static full-text search (lazy-loads assets/search_index.js)
    var searchInput = document.getElementById("local-search-input");
    var searchResults = document.getElementById("local-search-results");
    if (searchInput && searchResults) {
      var rootPrefix = searchInput.getAttribute("data-root") || "..";
      var tutorialPrefix = rootPrefix === "." ? "tutorials/" : "";
      var indexLoading = false;
      var indexLoaded = Array.isArray(window.LEARNCPP_SEARCH_INDEX);
      var pendingRun = false;
      var activeIdx = -1;

      function escapeHtml(str) {
        return str
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      }

      function highlightTerms(text, terms) {
        var safe = escapeHtml(text);
        terms.forEach(function (t) {
          if (!t) return;
          var escT = escapeHtml(t).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
          safe = safe.replace(new RegExp("(" + escT + ")", "gi"), "<mark>$1</mark>");
        });
        return safe;
      }

      function ensureIndex(cb, silent) {
        if (Array.isArray(window.LEARNCPP_SEARCH_INDEX)) {
          indexLoaded = true;
          if (cb) cb();
          return;
        }
        if (indexLoading) {
          if (!silent) {
            pendingRun = true;
            searchResults.innerHTML = '<div class="local-search-status">正在加载搜索索引...</div>';
            searchResults.classList.add("open");
          }
          return;
        }
        indexLoading = true;
        if (!silent) {
          pendingRun = true;
          searchResults.innerHTML = '<div class="local-search-status">正在加载搜索索引...</div>';
          searchResults.classList.add("open");
        }
        var s = document.createElement("script");
        s.src = rootPrefix + "/assets/search_index.js";
        s.async = true;
        s.onload = function () {
          indexLoaded = true;
          indexLoading = false;
          if (cb) cb();
          if (pendingRun && searchInput.value.trim()) {
            pendingRun = false;
            runSearch();
          }
        };
        s.onerror = function () {
          indexLoading = false;
          if (!silent || pendingRun) {
            searchResults.innerHTML = '<div class="local-search-status">搜索索引加载失败</div>';
            searchResults.classList.add("open");
          }
        };
        document.body.appendChild(s);
      }

      // Async preload on page initialization without blocking initial render
      if (typeof requestIdleCallback === "function") {
        requestIdleCallback(function () {
          ensureIndex(null, true);
        });
      } else {
        setTimeout(function () {
          ensureIndex(null, true);
        }, 50);
      }

      function runSearch() {
        var raw = searchInput.value.trim();
        if (!raw) {
          searchResults.classList.remove("open");
          searchResults.innerHTML = "";
          activeIdx = -1;
          return;
        }
        if (!indexLoaded) {
          ensureIndex(runSearch);
          return;
        }

        var terms = raw.toLowerCase().split(/\s+/).filter(Boolean);
        var hits = [];
        var data = window.LEARNCPP_SEARCH_INDEX || [];

        for (var i = 0; i < data.length; i++) {
          var doc = data[i];
          var titleLower = doc.t.toLowerCase();
          var contentLower = doc.c.toLowerCase();
          var secTexts = doc.h || [];

          var allMatch = true;
          var score = 0;
          var matchedSec = null;

          for (var j = 0; j < terms.length; j++) {
            var term = terms[j];
            var inTitle = titleLower.indexOf(term) !== -1;
            var inContent = contentLower.indexOf(term) !== -1;
            var inSec = null;
            for (var k = 0; k < secTexts.length; k++) {
              if (secTexts[k].t.toLowerCase().indexOf(term) !== -1) {
                inSec = secTexts[k];
                break;
              }
            }
            if (!inTitle && !inContent && !inSec) {
              allMatch = false;
              break;
            }
            if (inTitle) score += 100;
            if (inSec) {
              score += 40;
              if (!matchedSec) matchedSec = inSec;
            }
            if (inContent) {
              score += 10;
              // Small bonus for earlier/multiple occurrences
              var pos = contentLower.indexOf(term);
              if (pos < 400) score += 4;
            }
          }

          if (allMatch) {
            hits.push({ doc: doc, score: score, sec: matchedSec });
          }
        }

        hits.sort(function (a, b) {
          return b.score - a.score;
        });

        var top = hits.slice(0, 20);
        if (top.length === 0) {
          searchResults.innerHTML = '<div class="local-search-status">未找到匹配的文章</div>';
          searchResults.classList.add("open");
          activeIdx = -1;
          return;
        }

        var html = '<div class="local-search-status">找到 ' + hits.length + ' 篇相关文章' + (hits.length > 20 ? '（显示前 20 篇）' : '') + '</div>';
        top.forEach(function (item) {
          var doc = item.doc;
          var href = tutorialPrefix + doc.f + (item.sec ? "#" + item.sec.id : "");
          var contentLower = doc.c.toLowerCase();
          var firstPos = -1;
          for (var j = 0; j < terms.length; j++) {
            var p = contentLower.indexOf(terms[j]);
            if (p !== -1 && (firstPos === -1 || p < firstPos)) {
              firstPos = p;
            }
          }
          var snippet = "";
          if (firstPos !== -1) {
            var start = Math.max(0, firstPos - 32);
            var end = Math.min(doc.c.length, firstPos + 72);
            snippet = (start > 0 ? "..." : "") + doc.c.slice(start, end) + (end < doc.c.length ? "..." : "");
          } else {
            snippet = doc.c.slice(0, 90) + (doc.c.length > 90 ? "..." : "");
          }

          html += '<a class="local-search-item" href="' + href + '">'
            + '<div class="local-search-item-title">' + highlightTerms(doc.t, terms) + '</div>'
            + (item.sec ? '<div class="local-search-item-sec">§ ' + highlightTerms(item.sec.t, terms) + '</div>' : '')
            + '<div class="local-search-item-snippet">' + highlightTerms(snippet, terms) + '</div>'
            + '</a>';
        });

        searchResults.innerHTML = html;
        searchResults.classList.add("open");
        activeIdx = -1;
      }

      var debounceTimer = null;
      searchInput.addEventListener("focus", function () {
        if (!indexLoaded) ensureIndex(function () {
          if (searchInput.value.trim()) runSearch();
        });
        else if (searchInput.value.trim()) {
          searchResults.classList.add("open");
        }
      });

      searchInput.addEventListener("input", function () {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(runSearch, 120);
      });

      searchInput.addEventListener("keydown", function (e) {
        var items = searchResults.querySelectorAll(".local-search-item");
        if (e.key === "Escape") {
          searchResults.classList.remove("open");
          searchInput.blur();
          return;
        }
        if (!items.length) return;
        if (e.key === "ArrowDown") {
          e.preventDefault();
          activeIdx = (activeIdx + 1) % items.length;
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          activeIdx = (activeIdx - 1 + items.length) % items.length;
        } else if (e.key === "Enter" && activeIdx >= 0) {
          e.preventDefault();
          items[activeIdx].click();
          return;
        } else {
          return;
        }
        items.forEach(function (el, idx) {
          el.classList.toggle("active", idx === activeIdx);
          if (idx === activeIdx) el.scrollIntoView({ block: "nearest" });
        });
      });

      document.addEventListener("click", function (e) {
        if (!e.target.closest(".local-topbar-center")) {
          searchResults.classList.remove("open");
        }
      });

      document.addEventListener("keydown", function (e) {
        if ((e.key === "/" && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")) {
          e.preventDefault();
          searchInput.focus();
          searchInput.select();
        }
      });
    }
  });
})();
