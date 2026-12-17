(function () {
  const finePointerQuery = window.matchMedia("(hover: hover) and (pointer: fine)");
  const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");

  const dot = document.getElementById("custom-cursor-dot");
  const ring = document.getElementById("custom-cursor-ring");
  if (!dot || !ring) return;

  let mouseX = -100;
  let mouseY = -100;
  let ringX = -100;
  let ringY = -100;
  let rafId = null;
  let isVisible = false;
  let isEnabled = false;
  let isHovering = false;
  let isPressed = false;

  const INTERACTIVE_SELECTOR = [
    "a",
    "button",
    "select",
    "input",
    "textarea",
    "[role='button']",
    ".sample-btn",
    "canvas",
  ].join(",");

  function updateDotTransform() {
    const scale = isPressed ? 0.75 : 1;
    dot.style.transform = `translate3d(${mouseX}px, ${mouseY}px, 0) translate(-50%, -50%) scale(${scale})`;
  }

  function updateRingTransform() {
    const scale = isPressed ? 0.82 : isHovering ? 1.45 : 1;
    ring.style.transform = `translate3d(${ringX}px, ${ringY}px, 0) translate(-50%, -50%) scale(${scale})`;
  }

  function animateRing() {
    const dx = mouseX - ringX;
    const dy = mouseY - ringY;

    if (Math.abs(dx) < 0.05 && Math.abs(dy) < 0.05) {
      ringX = mouseX;
      ringY = mouseY;
      updateRingTransform();
      rafId = null;
      return;
    }

    ringX += dx * 0.16;
    ringY += dy * 0.16;
    updateRingTransform();
    rafId = window.requestAnimationFrame(animateRing);
  }

  function ensureAnimating() {
    if (rafId === null) {
      rafId = window.requestAnimationFrame(animateRing);
    }
  }

  function setVisible(visible) {
    isVisible = visible;
    const opacity = visible ? "1" : "0";
    dot.style.opacity = opacity;
    ring.style.opacity = opacity;
  }

  function onMouseMove(e) {
    mouseX = e.clientX;
    mouseY = e.clientY;

    if (!isVisible) {
      ringX = mouseX;
      ringY = mouseY;
      setVisible(true);
    }

    updateDotTransform();
    ensureAnimating();

    const target = e.target instanceof Element ? e.target.closest(INTERACTIVE_SELECTOR) : null;
    const nextHover = Boolean(target);
    if (nextHover !== isHovering) {
      isHovering = nextHover;
      ring.classList.toggle("is-hovering", isHovering);
      updateRingTransform();
    }
  }

  function onMouseDown() {
    if (!isEnabled) return;
    isPressed = true;
    dot.classList.add("is-pressed");
    ring.classList.add("is-pressed");
    updateDotTransform();
    updateRingTransform();
  }

  function onMouseUp() {
    if (!isEnabled) return;
    isPressed = false;
    dot.classList.remove("is-pressed");
    ring.classList.remove("is-pressed");
    updateDotTransform();
    updateRingTransform();
  }

  function onMouseLeave() {
    setVisible(false);
  }

  function enable() {
    if (isEnabled) return;
    isEnabled = true;
    document.documentElement.classList.add("has-custom-cursor");
    document.addEventListener("mousemove", onMouseMove, { passive: true });
    document.addEventListener("mousedown", onMouseDown, { passive: true });
    document.addEventListener("mouseup", onMouseUp, { passive: true });
    document.addEventListener("mouseleave", onMouseLeave, { passive: true });
    window.addEventListener("blur", onMouseLeave, { passive: true });
  }

  function disable() {
    if (!isEnabled) return;
    isEnabled = false;
    isHovering = false;
    isPressed = false;
    setVisible(false);
    document.documentElement.classList.remove("has-custom-cursor");
    document.removeEventListener("mousemove", onMouseMove);
    document.removeEventListener("mousedown", onMouseDown);
    document.removeEventListener("mouseup", onMouseUp);
    document.removeEventListener("mouseleave", onMouseLeave);
    window.removeEventListener("blur", onMouseLeave);
    if (rafId !== null) {
      window.cancelAnimationFrame(rafId);
      rafId = null;
    }
  }

  function syncMode() {
    if (finePointerQuery.matches && !reducedMotionQuery.matches) {
      enable();
    } else {
      disable();
    }
  }

  syncMode();
  finePointerQuery.addEventListener("change", syncMode);
  reducedMotionQuery.addEventListener("change", syncMode);
})();
