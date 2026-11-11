(() => {
  const clock = document.getElementById('live-clock');
  if (!clock) return;
  const time = new Intl.DateTimeFormat('en-PH', {
    timeZone: 'Asia/Manila', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true,
  });
  const calendar = new Intl.DateTimeFormat('en-PH', {
    timeZone: 'Asia/Manila', year: 'numeric', month: 'short', day: '2-digit',
  });
  const date = new Intl.DateTimeFormat('en-PH', {
    timeZone: 'Asia/Manila', dateStyle: 'full', timeStyle: 'long',
  });
  function tick() {
    const now = new Date();
    clock.dateTime = now.toISOString();
    const day = document.getElementById('clock-date'), hour = document.getElementById('clock-time');
    if (day && hour) {
      day.textContent = calendar.format(now);
      hour.textContent = time.format(now);
    } else clock.textContent = calendar.format(now) + ' · ' + time.format(now);
    clock.title = date.format(now);
  }
  tick();
  setInterval(tick, 1000);
  document.addEventListener('visibilitychange', tick);
})();
