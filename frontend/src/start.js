/*
 * The page before the app's own code: says that it is still coming, that it
 * did not come, or that this phone is too old for it (2026-12-23). A file of
 * its own, since the server's policy lets no script stand in the page, and
 * plain old JavaScript, copied beside the bundle as it is (vite.config.ts):
 * it is for the phones that cannot read the rest. Without it the page says
 * the first two by its style alone.
 */
(function () {
  "use strict";
  var page = document.documentElement;
  // iOS 15.4 and Chrome 93 brought it: what the bundle is built for
  // (`target` in vite.config.ts).
  if (typeof Object.hasOwn !== "function") {
    var android = /Android/.test(navigator.userAgent);
    page.setAttribute("data-start", android ? "old-android" : "old");
    return;
  }
  // As long as the app itself waits for an answer (src/shared/api.ts).
  var PATIENCE = 20000;
  var failed = false;
  var timer = 0;
  var arrivals = null;
  function say(what) {
    page.setAttribute("data-start", what);
  }
  /** Something came, or the page just opened: the wait begins again. */
  function wait() {
    window.clearTimeout(timer);
    if (document.body && !document.querySelector(".not-loaded")) {
      // The app is drawn: nothing here is needed any more.
      if (arrivals) arrivals.disconnect();
      return;
    }
    if (failed) return;
    say("wait");
    timer = window.setTimeout(function () {
      say("late");
    }, PATIENCE);
  }
  wait();
  if (window.PerformanceObserver) {
    arrivals = new PerformanceObserver(wait);
    arrivals.observe({ entryTypes: ["resource"] });
  }
  // A script or the styles that could not come, or a script that broke before
  // the app was drawn: said at once, there is nothing to wait for.
  window.addEventListener(
    "error",
    function (event) {
      var from = event.target;
      var file =
        from && (from.tagName === "SCRIPT" || from.rel === "stylesheet");
      var broken = (event.filename || "").indexOf(location.origin) === 0;
      if ((!file && !broken) || !document.querySelector(".not-loaded")) return;
      failed = true;
      window.clearTimeout(timer);
      say("late");
    },
    true
  );
})();
