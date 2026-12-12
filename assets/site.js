// Local time in the three cities Ravi works across.
const clocks = document.querySelectorAll("[data-tz]");
function tick() {
  const now = new Date();
  clocks.forEach(el => {
    el.textContent = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: el.dataset.tz }).format(now);
  });
}
tick();
setInterval(tick, 15000);
