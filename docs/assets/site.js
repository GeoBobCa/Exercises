/* Small progressive enhancements: content and ordinary links work without JS. */
(() => {
  "use strict";
  document.addEventListener("click", (event) => {
    const button = event.target.closest(".play-video");
    if (!button) return;
    const shell = button.closest(".video-shell");
    const iframe = document.createElement("iframe");
    iframe.src = shell.dataset.videoSrc;
    iframe.title = shell.dataset.videoTitle || "Exercise demonstration";
    iframe.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    iframe.allowFullscreen = true;
    iframe.referrerPolicy = "strict-origin-when-cross-origin";
    shell.replaceChildren(iframe);
    iframe.focus();
  });
  document.addEventListener("input", (event) => {
    if (event.target.id !== "exercise-search") return;
    const words = event.target.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const cards = [...document.querySelectorAll(".exercise-card[data-search]")];
    let count = 0;
    cards.forEach((card) => {
      card.hidden = !words.every((word) => card.dataset.search.includes(word));
      if (!card.hidden) count += 1;
    });
    document.getElementById("search-status").textContent = `${count} exercise${count === 1 ? "" : "s"} found`;
  });
})();
