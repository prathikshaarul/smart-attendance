// Run when the page loads
document.addEventListener("DOMContentLoaded", () => {
  console.log("scripts.js connected ✅");

  // 🔸 Hide flash messages after 3 seconds
  const flashes = document.querySelectorAll(".flash");
  flashes.forEach(flash => {
    setTimeout(() => flash.style.display = "none", 3000);
  });

  // 🔸 Highlight active link
  const currentPath = window.location.pathname;
  document.querySelectorAll(".navbar a").forEach(link => {
    if (link.getAttribute("href") === currentPath) {
      link.classList.add("active");
    }
  });

  // 🔸 Example: AJAX call to Flask API
  const markBtn = document.getElementById("markBtn");
  if (markBtn) {
    markBtn.addEventListener("click", async () => {
      const res = await fetch("/api/mark", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: "Admin" })
      });
      const data = await res.json();
      alert(data.message);
    });
  }
});
