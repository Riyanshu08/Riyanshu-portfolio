// Scroll-reveal animation
const io = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  });
}, { threshold: 0.12 });
document.querySelectorAll(".reveal").forEach((el) => io.observe(el));

// Highlight the active nav link while scrolling
const links = [...document.querySelectorAll(".nav-links a")];
const sections = links.map((a) => document.querySelector(a.getAttribute("href")));
window.addEventListener("scroll", () => {
  const y = window.scrollY + 140;
  let current = -1;
  sections.forEach((s, i) => { if (s && s.offsetTop <= y) current = i; });
  links.forEach((a, i) => a.classList.toggle("active", i === current));
});

// Contact form -> Flask API
const form = document.getElementById("contact-form");
const statusEl = document.getElementById("form-status");
form.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const payload = Object.fromEntries(new FormData(form));
  const btn = form.querySelector("button");
  btn.disabled = true; btn.textContent = "Sending...";
  statusEl.className = "";
  try {
    const res = await fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const json = await res.json();
    statusEl.textContent = json.ok ? json.message : json.error;
    statusEl.className = json.ok ? "ok" : "err";
    if (json.ok) form.reset();
  } catch {
    statusEl.textContent = "Network error. Please try again.";
    statusEl.className = "err";
  }
  btn.disabled = false; btn.textContent = "Send message";
});
