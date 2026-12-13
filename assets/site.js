/* "New version available" bar. Every build stamps the pages and version.json with the same fingerprint.
   While a visitor has the site open we compare the two; when they differ, a bar offers a Refresh button.
   We never reload on our own. */
(() => {
  const stamp = document.querySelector('meta[name="site-version"]');
  if (!stamp || !location.protocol.startsWith("http")) return;
  let bar = null, busy = false, dismissed = "";

  const close = latest => { dismissed = latest; bar.remove(); bar = null; };
  const show = latest => {
    if (bar || dismissed === latest) return;
    bar = document.createElement("div");
    bar.className = "upd";
    bar.setAttribute("role", "status");
    bar.innerHTML = '<p>A new version of this site is ready.</p><button type="button">Refresh</button>';
    bar.querySelector("button").addEventListener("click", () => location.reload());
    bar.dataset.v = latest;
    document.body.append(bar);
  };
  // Escape puts the notice away until the next update
  addEventListener("keydown", e => { if (e.key === "Escape" && bar) close(bar.dataset.v); });

  const check = async () => {
    if (busy || document.hidden) return;
    busy = true;
    try {
      const res = await fetch(stamp.dataset.src + "?t=" + Date.now(), { cache: "no-store" });
      if (res.ok) { const { v } = await res.json(); if (v && v !== stamp.content) show(v); }
    } catch { /* offline: try again later */ }
    busy = false;
  };
  setTimeout(check, 4000);
  setInterval(check, 60000);
  addEventListener("focus", check);
  document.addEventListener("visibilitychange", check);
})();
