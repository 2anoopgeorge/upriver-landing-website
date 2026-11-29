/* Upriver Landing — site behaviour. Everything still works without JS;
   this only adds tabs, the slideshow, the gallery viewer and tracking. */
(function () {
  document.documentElement.classList.add("js");
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* GA4 events: any element with data-track sends an event when clicked */
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-track]");
    if (el && typeof window.gtag === "function") {
      window.gtag("event", el.getAttribute("data-track"), {
        link_url: el.href || "", link_text: (el.textContent || "").trim().slice(0, 60), page_path: location.pathname
      });
    }
  });

  /* mobile navigation */
  var toggle = $(".nav-toggle"), mnav = $("#mobile-nav");
  if (toggle && mnav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      toggle.setAttribute("aria-label", open ? "Open menu" : "Close menu");
      mnav.hidden = open;
    });
  }

  /* hero slideshow */
  var slides = $$(".slide");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (slides.length > 1 && !reduce) {
    var i = 0;
    setInterval(function () {
      slides[i].classList.remove("active");
      i = (i + 1) % slides.length;
      slides[i].classList.add("active");
    }, 6000);
  }

  /* highlight today's hours */
  var dayNames = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  var now = new Date(), today = dayNames[now.getDay()];
  $$(".hours-table tr").forEach(function (tr) {
    var label = tr.querySelector("th").textContent;
    var order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    var m = label.split("–").map(function (s) { return s.trim(); });
    var a = order.indexOf(m[0]), b = order.indexOf(m[1] || m[0]), t = order.indexOf(today);
    if (a > -1 && t >= a && t <= b) tr.classList.add("today");
  });

  /* hide promotions after their end date */
  $$("[data-until]").forEach(function (el) {
    var end = new Date(el.getAttribute("data-until") + "T23:59:59");
    if (now > end) el.hidden = true;
  });

  /* menu tabs: opens the right menu for old links (?cat=14 etc.),
     a #section link, or whatever is being served right now */
  var tabs = $$(".menu-tabs [role=tab]");
  if (tabs.length) {
    var show = function (id, focus) {
      tabs.forEach(function (t) {
        var on = t.getAttribute("data-menu") === id;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        $("#panel-" + t.getAttribute("data-menu")).hidden = !on;
        if (on && focus) t.focus();
      });
    };
    tabs.forEach(function (t, idx) {
      t.addEventListener("click", function () {
        show(t.getAttribute("data-menu"));
        history.replaceState(null, "", "?cat=" + t.getAttribute("data-cat"));
      });
      t.addEventListener("keydown", function (ev) {
        var d = ev.key === "ArrowRight" ? 1 : ev.key === "ArrowLeft" ? -1 : 0;
        if (d) { var n = tabs[(idx + d + tabs.length) % tabs.length]; show(n.getAttribute("data-menu"), true); }
      });
    });
    var pick = null;
    var cat = new URLSearchParams(location.search).get("cat");
    tabs.forEach(function (t) { if (t.getAttribute("data-cat") === cat) pick = t.getAttribute("data-menu"); });
    var hash = location.hash.slice(1);
    if (hash) {
      var target = document.getElementById(hash);
      var panel = target && target.closest(".menu-panel");
      if (panel) pick = panel.id.replace("panel-", "");
    }
    if (!pick) {
      var h = now.getHours() + now.getMinutes() / 60, wkend = now.getDay() === 0 || now.getDay() === 6;
      pick = wkend && h < 14.5 ? "brunch" : h < 16 ? "lunch" : "dinner";
    }
    show(pick);
    if (hash && document.getElementById(hash)) setTimeout(function () { document.getElementById(hash).scrollIntoView(); }, 50);
  }

  /* gallery filters + viewer */
  var filters = $$(".filters button");
  filters.forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.getAttribute("data-filter");
      filters.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      $$(".gallery-grid li").forEach(function (li) { li.hidden = f !== "all" && li.getAttribute("data-cat") !== f; });
    });
  });
  var lb = $(".lightbox");
  if (lb && typeof lb.showModal === "function") {
    $$(".g-item").forEach(function (g) {
      g.addEventListener("click", function () {
        var img = lb.querySelector("img");
        img.src = g.getAttribute("data-full");
        img.alt = g.querySelector("img").alt;
        lb.showModal();
      });
    });
    lb.addEventListener("click", function (ev) { if (ev.target === lb || ev.target.closest(".lb-close")) lb.close(); });
  }

  /* group enquiry form: posts to Netlify Forms when hosted there,
     otherwise opens a pre-filled email so no enquiry is lost */
  var form = $("form[data-mailto]");
  if (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var status = $(".form-status", form);
      var data = new FormData(form);
      var mailto = function () {
        var body = ["name", "phone", "email", "date", "guests", "occasion", "message"].map(function (k) {
          return k.charAt(0).toUpperCase() + k.slice(1) + ": " + (data.get(k) || "");
        }).join("\n");
        location.href = "mailto:" + form.getAttribute("data-mailto") + "?subject=" +
          encodeURIComponent("Group event enquiry – " + (data.get("date") || "")) + "&body=" + encodeURIComponent(body);
        status.textContent = "Your email app should open with the details filled in. If it doesn't, please call us.";
      };
      fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams(data).toString() })
        .then(function (r) {
          if (!r.ok) throw new Error("no form service");
          if (typeof window.gtag === "function") window.gtag("event", "group_event_inquiry_sent");
          form.reset();
          status.textContent = "Thank you! Our team will be in touch soon.";
        })
        .catch(mailto);
    });
  }
})();
