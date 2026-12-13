(function () {
  var THEME_KEY = "dion-theme";
  var PETAL_KEY = "dion-petals";
  var root = document.documentElement;

  function readStorage(key, fallback) {
    try {
      var val = localStorage.getItem(key);
      return val !== null ? val : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function writeStorage(key, val) {
    try {
      localStorage.setItem(key, val);
    } catch (_) {}
  }

  function getTheme() {
    var saved = readStorage(THEME_KEY, "light");
    return saved === "dark" ? "dark" : "light";
  }

  function getPetals() {
    var saved = readStorage(PETAL_KEY, "on");
    return saved === "off" ? "off" : "on";
  }

  function syncUI() {
    var theme = getTheme();
    var petals = getPetals();

    if (theme === "dark") {
      root.setAttribute("data-theme", "dark");
    } else {
      root.removeAttribute("data-theme");
    }

    if (petals === "off") {
      root.setAttribute("data-petals", "off");
    } else {
      root.removeAttribute("data-petals");
    }

    var topBtn = document.getElementById("theme-toggle");
    if (topBtn) {
      topBtn.textContent = theme === "dark" ? "[light]" : "[dark]";
      topBtn.setAttribute(
        "aria-label",
        theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
      );
    }

    var cfgTheme = document.getElementById("cfg-theme");
    if (cfgTheme) {
      cfgTheme.textContent = "theme: " + theme;
    }

    var cfgPetals = document.getElementById("cfg-petals");
    if (cfgPetals) {
      cfgPetals.textContent = "petals: " + petals;
    }

    var petalsBtn = document.getElementById("petals-toggle");
    if (petalsBtn) {
      petalsBtn.textContent = "[petals: " + petals + "]";
      petalsBtn.setAttribute(
        "aria-label",
        petals === "off" ? "Turn sakura petals on" : "Turn sakura petals off"
      );
    }
  }

  function toggleTheme() {
    writeStorage(THEME_KEY, getTheme() === "dark" ? "light" : "dark");
    syncUI();
  }

  function togglePetals() {
    writeStorage(PETAL_KEY, getPetals() === "off" ? "on" : "off");
    syncUI();
  }

  // Apply before first paint
  syncUI();

  document.addEventListener("DOMContentLoaded", function () {
    // Inject faint sakura petal layer
    var layer = document.createElement("div");
    layer.className = "petal-layer";
    layer.setAttribute("aria-hidden", "true");
    for (var i = 0; i < 7; i++) {
      var p = document.createElement("span");
      p.className = "petal";
      layer.appendChild(p);
    }
    document.body.insertBefore(layer, document.body.firstChild);

    syncUI();

    var topBtn = document.getElementById("theme-toggle");
    if (topBtn) {
      topBtn.addEventListener("click", toggleTheme);
    }

    var cfgTheme = document.getElementById("cfg-theme");
    if (cfgTheme) {
      cfgTheme.addEventListener("click", toggleTheme);
    }

    var cfgPetals = document.getElementById("cfg-petals");
    if (cfgPetals) {
      cfgPetals.addEventListener("click", togglePetals);
    }

    var petalsBtn = document.getElementById("petals-toggle");
    if (petalsBtn) {
      petalsBtn.addEventListener("click", togglePetals);
    }

    // Hover/tap inline story notes on index.html
    var noteWraps = document.querySelectorAll(".note-wrap");
    if (noteWraps.length) {
      function closeAllNotes() {
        noteWraps.forEach(function (wrap) {
          wrap.classList.remove("is-open");
          var btn = wrap.querySelector(".note-trigger");
          if (btn) btn.setAttribute("aria-expanded", "false");
        });
      }

      noteWraps.forEach(function (wrap) {
        var btn = wrap.querySelector(".note-trigger");
        if (!btn) return;
        btn.addEventListener("click", function (e) {
          e.stopPropagation();
          var willOpen = !wrap.classList.contains("is-open");
          closeAllNotes();
          if (willOpen) {
            wrap.classList.add("is-open");
            btn.setAttribute("aria-expanded", "true");
          }
        });
        wrap.addEventListener("click", function (e) {
          e.stopPropagation();
        });
      });

      document.addEventListener("click", closeAllNotes);
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") closeAllNotes();
      });
    }

    // Certificate lightbox on cv.html
    var lightbox = document.getElementById("cert-lightbox");
    var lbImg = document.getElementById("lightbox-img");
    var lbTitle = document.getElementById("lightbox-title");
    var lbClose = document.getElementById("lightbox-close");
    var certCards = document.querySelectorAll(".cert-card");

    if (lightbox && lbImg && certCards.length) {
      certCards.forEach(function (card) {
        card.addEventListener("click", function () {
          lbImg.src = card.getAttribute("data-cert-src") || "";
          lbImg.alt = card.getAttribute("data-cert-title") || "";
          if (lbTitle) lbTitle.textContent = card.getAttribute("data-cert-title") || "";
          lightbox.showModal();
        });
      });

      if (lbClose) {
        lbClose.addEventListener("click", function () {
          lightbox.close();
        });
      }

      lightbox.addEventListener("click", function (e) {
        if (e.target === lightbox) lightbox.close();
      });
    }

    // Interactive VN dialogue on index.html
    var textEl = document.getElementById("vn-line");
    var hintEl = document.getElementById("vn-hint");
    var progEl = document.getElementById("vn-progress");
    var advBtn = document.getElementById("vn-advance");
    var nextBtn = document.getElementById("vn-next");
    var logBtn = document.getElementById("vn-log-btn");
    var cfgBtn = document.getElementById("vn-cfg-btn");
    var logDrawer = document.getElementById("vn-log");
    var cfgDrawer = document.getElementById("vn-cfg");
    var branchEl = document.getElementById("vn-branch");
    var optWork = document.getElementById("vn-opt-work");
    var optReplay = document.getElementById("vn-opt-replay");

    if (textEl && progEl) {
      var lines = [
        "Hi, I'm Dion. I'm a 5th-semester IT student at Universitas Brawijaya, mostly spending my time on AI research.",
        "I'm not quite sure how I ended up here, but I just liked math as a way to describe how nature behaves. Then linear algebra showed me eigenvectors, and realizing you can use them to compress info without losing what actually matters was super cool to me. The idea of being able to represent information in a compressed space is what pulled me into ML and AI, and then I dug myself through the rabbit hole of Kaggle and here I am (shoutout to Kak @belati, as my main initial motivation c;).",
        "I personally like working on problems that aren't trivial, the kind where you actually have to dig. Searching through the uncertainty is fun on its own, especially when you stumble onto an architecture or idea you haven't seen before.",
        "Outside of research, I'm usually on side quests trying to get better at games (mostly osu! right now). When I want something non-competitive, I read visual novels, and Linux ricing kind of just tagged along from the art side of it."
      ];
      var workLine =
        "Lately I've been working on trustworthy medical AI, nanobody screening with iGEM Brawijaya, and a campus social robot. You can check the details in cv or projects above.";

      var idx = 0;
      var inBranchReply = false;
      var typingTimer = null;
      var fullText = lines[0];
      var isTyping = false;
      var reducedMotion =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      function stopTyping() {
        if (typingTimer) {
          clearInterval(typingTimer);
          typingTimer = null;
        }
        isTyping = false;
      }

      function finishCurrentLine() {
        stopTyping();
        textEl.textContent = fullText;
        updateControls();
      }

      function updateControls() {
        if (inBranchReply) {
          progEl.textContent = "end";
          if (hintEl) hintEl.textContent = "click to replay";
          if (branchEl) branchEl.hidden = true;
          return;
        }

        progEl.textContent = (idx + 1) + "/" + lines.length;
        if (hintEl) {
          hintEl.textContent = idx === 0 ? "click to continue" : "";
        }
        if (branchEl) {
          branchEl.hidden = idx !== lines.length - 1 || isTyping;
        }
      }

      function showText(str) {
        stopTyping();
        fullText = str;
        if (branchEl) branchEl.hidden = true;

        if (reducedMotion) {
          textEl.textContent = str;
          updateControls();
          return;
        }

        isTyping = true;
        textEl.textContent = "";
        updateControls();

        var pos = 0;
        typingTimer = setInterval(function () {
          pos += 2;
          if (pos >= str.length) {
            finishCurrentLine();
          } else {
            textEl.textContent = str.slice(0, pos);
          }
        }, 18);
      }

      function advance() {
        if (isTyping) {
          finishCurrentLine();
          return;
        }
        if (inBranchReply) {
          inBranchReply = false;
          idx = 0;
          showText(lines[idx]);
          return;
        }
        idx = (idx + 1) % lines.length;
        showText(lines[idx]);
      }

      showText(lines[0]);

      if (advBtn) advBtn.addEventListener("click", advance);
      if (nextBtn) nextBtn.addEventListener("click", advance);

      if (optWork) {
        optWork.addEventListener("click", function () {
          inBranchReply = true;
          showText(workLine);
        });
      }

      if (optReplay) {
        optReplay.addEventListener("click", function () {
          inBranchReply = false;
          idx = 0;
          showText(lines[idx]);
        });
      }

      function closeDrawers() {
        if (logDrawer && !logDrawer.hidden) {
          logDrawer.hidden = true;
          if (logBtn) logBtn.setAttribute("aria-expanded", "false");
        }
        if (cfgDrawer && !cfgDrawer.hidden) {
          cfgDrawer.hidden = true;
          if (cfgBtn) cfgBtn.setAttribute("aria-expanded", "false");
        }
      }

      function toggleDrawer(target, other, btn, otherBtn) {
        var willOpen = target.hidden;
        target.hidden = !willOpen;
        btn.setAttribute("aria-expanded", String(willOpen));
        if (other && !other.hidden) {
          other.hidden = true;
          if (otherBtn) otherBtn.setAttribute("aria-expanded", "false");
        }
      }

      if (logBtn && logDrawer) {
        logBtn.addEventListener("click", function () {
          toggleDrawer(logDrawer, cfgDrawer, logBtn, cfgBtn);
        });
      }

      if (cfgBtn && cfgDrawer) {
        cfgBtn.addEventListener("click", function () {
          toggleDrawer(cfgDrawer, logDrawer, cfgBtn, logBtn);
        });
      }

      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") {
          closeDrawers();
        }
      });
    }
  });
})();
