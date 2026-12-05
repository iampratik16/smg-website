/* Supreme Music Group — progressive enhancement only.
   If this file fails to load, the inline guard in each page drops the "js"
   class and every .wipe renders unclipped, so no content is ever lost. */
(function () {
  "use strict";
  window.__smg = 1;

  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- mobile nav ---- */
  var head = document.querySelector(".head");
  var toggle = document.querySelector(".nav-toggle");
  if (head && toggle) {
    toggle.addEventListener("click", function () {
      var open = head.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
      // never textContent: the button's two bars ARE its children
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      document.documentElement.classList.toggle("is-locked", open);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && head.classList.contains("is-open")) toggle.click();
    });
  }

  /* No scroll hijack. An eased wheel handler was here and it fought the user:
     every gesture kept travelling after the fingers stopped, which reads as
     slow even when it is not. Native scroll is already smooth on a trackpad,
     and it is the only one that never lags the input. */

  /* ---- contact form ----
     There is no server behind this site, so the form cannot post anywhere.
     Rather than fake a success state — which would silently bin real
     enquiries — it composes the message and hands it to the visitor's own
     mail client. Native validation does the checking: the fields carry
     required / type="email" / type="url" and the browser enforces them
     before submit ever fires.
     To post to a real endpoint instead, change the <form> action and method
     in contact.html and delete this block. */
  var form = document.querySelector(".form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var get = function (n) {
        var el = form.elements[n];
        return el && el.value.trim();
      };
      var subject = get("subject") || "Enquiry";
      // built by hand, not filter(Boolean): the blank line between the header
      // and the message is an empty string, and a truthiness filter eats it
      var head = [get("name") + " <" + get("email") + ">"];
      if (get("link")) head.push("Music: " + get("link"));
      var body = head.join("\n") + "\n\n" + get("message");

      // the address lives in the markup's action, so there is one copy of it
      location.href = form.getAttribute("action") +
        "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(body);

      var said = form.querySelector("[role=status]");
      said.textContent = "Your mail app should be opening with the message ready to send. " +
        "If nothing happened, write to info@suprememusic.group instead.";
      said.hidden = false;
    });
  }

  /* ---- scroll wipes, staggered inside a grid so they read as a beat ---- */
  var wipes = [].slice.call(document.querySelectorAll(".wipe"));
  if (!wipes.length) return;

  if (calm || !("IntersectionObserver" in window)) {
    wipes.forEach(function (el) { el.classList.add("is-in"); });
  } else {
    // Watch each wipe's CONTAINER, never the wipe itself. A clipped element
    // reports intersectionRatio 0 — clip-path feeds back into the observer —
    // so an element that hides itself can never be seen to come into view.
    // Revealing a container's children together is the intended effect anyway.
    var parents = [];
    wipes.forEach(function (el) {
      var p = el.parentElement;
      if (p && parents.indexOf(p) === -1) parents.push(p);
    });

    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        [].slice.call(entry.target.children)
          .filter(function (n) { return n.classList.contains("wipe"); })
          .forEach(function (el, i) {
            el.style.transitionDelay = Math.min(i, 8) * 70 + "ms";
            el.classList.add("is-in");
          });
        seen.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -5% 0px", threshold: 0 });

    parents.forEach(function (p) { seen.observe(p); });
  }

  /* ---- cursor: a dot that becomes a label over anything with data-cursor ---- */
  if (calm || !matchMedia("(hover: hover) and (pointer: fine)").matches) return;

  var dot = document.createElement("div");
  dot.className = "cursor";
  dot.setAttribute("aria-hidden", "true");
  dot.innerHTML = '<span class="cursor__t"></span>';
  var label = dot.firstChild;
  document.body.appendChild(dot);

  var x = 0, y = 0, queued = false;
  addEventListener("mousemove", function (e) {
    x = e.clientX; y = e.clientY;
    dot.classList.add("is-on");
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () {
      dot.style.transform = "translate(" + x + "px," + y + "px) translate(-50%,-50%)";
      queued = false;
    });
  }, { passive: true });

  addEventListener("mouseout", function (e) {
    if (!e.relatedTarget) dot.classList.remove("is-on");
  });

  document.addEventListener("mouseover", function (e) {
    var hit = e.target.closest("[data-cursor]");
    dot.classList.toggle("is-wide", !!hit);
    label.textContent = hit ? hit.getAttribute("data-cursor") : "";
  });
})();
