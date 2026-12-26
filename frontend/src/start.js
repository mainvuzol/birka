/*
 * The page before the app's own code: says that it is still coming, that it
 * did not come, or that this phone is too old for it (2026-12-23). A file of
 * its own, since the server's policy lets no script stand in the page, and
 * plain old JavaScript, copied beside the bundle as it is (vite.config.ts):
 * it is for the phones that cannot read the rest. Without it the page says
 * the first two by its style alone. It stands after the page's words and
 * before the app's own script and styles (index.html, vite.config.ts): the
 * words are drawn while it comes, and none of the app's files fails before
 * it listens.
 */
(function () {
  "use strict";
  var page = document.documentElement;
  // Light or dark as Telegram is, before anything else: by the launch's
  // background and Telegram's own rule for a dark colour, as the app goes
  // by once its code is here (`schemeOf`, src/shared/telegram.ts). Until
  // then the page stood in the phone's own scheme (2026-12-26). Outside
  // Telegram, or with a launch it cannot read, the phone's scheme stays.
  try {
    var theme = /[#&]tgWebAppThemeParams=([^&]*)/.exec(location.hash);
    var signed = /[#&?]tgWebAppData=[^&#]/;
    if (theme && signed.test(location.search + location.hash)) {
      var bg = JSON.parse(
        decodeURIComponent(theme[1].replace(/\+/g, " "))
      ).bg_color;
      if (typeof bg === "string" && /^#[0-9a-f]{6}$/i.test(bg)) {
        var red = parseInt(bg.slice(1, 3), 16);
        var green = parseInt(bg.slice(3, 5), 16);
        var blue = parseInt(bg.slice(5, 7), 16);
        var brightness = Math.sqrt(
          0.299 * red * red + 0.587 * green * green + 0.114 * blue * blue
        );
        page.setAttribute("data-theme", brightness < 120 ? "dark" : "light");
      }
    }
  } catch (unread) {
    // The phone's own scheme. Named, though unused: an old phone's engine
    // reads no `catch` without it, and this file is for those phones too.
    void unread;
  }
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
