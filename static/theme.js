(function () {
  var THEME_KEY = "dion-theme";
  var PETAL_KEY = "dion-petals";
  var root = document.documentElement;

  function read(key, fallback) {
    try {
      var val = localStorage.getItem(key);
      return val !== null ? val : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function write(key, val) {
    try {
      localStorage.setItem(key, val);
    } catch (_) {}
  }

  function getTheme() {
    return read(THEME_KEY, "light") === "dark" ? "dark" : "light";
  }

  function getPetals() {
    return read(PETAL_KEY, "on") === "off" ? "off" : "on";
  }

  function syncUI() {
    var theme = getTheme();
    var petals = getPetals();

    if (theme === "dark") root.setAttribute("data-theme", "dark");
    else root.removeAttribute("data-theme");

    if (petals === "off") root.setAttribute("data-petals", "off");
    else root.removeAttribute("data-petals");

    var topBtn = document.getElementById("theme-toggle");
    if (topBtn) {
      topBtn.textContent = theme === "dark" ? "[light]" : "[dark]";
      topBtn.setAttribute(
        "aria-label",
        theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
      );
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
    topBtn.addEventListener("click", function () {
      write(THEME_KEY, getTheme() === "dark" ? "light" : "dark");
      syncUI();
    });
  }

  var petalsBtn = document.getElementById("petals-toggle");
  if (petalsBtn) {
    petalsBtn.addEventListener("click", function () {
      write(PETAL_KEY, getPetals() === "off" ? "on" : "off");
      syncUI();
    });
  }

  // Hover/tap TIPS popovers on index.html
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
})();
