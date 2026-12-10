"use strict";

const unoFx = (() => {
  const stackScale = (total) => Math.min(1 + total * 0.05, 1.6);
  const shakeAmplitude = (total) => Math.min(2 + total * 0.7, 10);
  const particleCount = (amount) => Math.min(amount * 10, 60);
  const flyerCount = (n) => Math.min(n, 12);

  function odometerValues(from, to) {
    const steps = Math.min(Math.abs(to - from), 12);
    if (!steps) return [from];
    return Array.from({ length: steps + 1 }, (_, step) =>
      Math.round(from + (to - from) * (step / steps)));
  }

  function create(effects, playerCard) {
    const motion = window.matchMedia?.("(prefers-reduced-motion: reduce)");
    const testing = window.__unoFxTest === true;
    let seed = 0;
    let nextId = 0;
    let active;

    function random() {
      if (!testing) return Math.random();
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    }

    function clear() {
      const run = active;
      active = undefined;
      if (!run) return;
      document.documentElement.classList.remove("fx-running");
      cancelAnimationFrame(run.frame);
      for (const timer of run.timers) clearTimeout(timer);
      for (const animation of run.animations) animation.cancel();
      run.burst?.paint(900);
      for (const node of run.nodes) node.remove();
    }

    function start() {
      clear();
      if (document.hidden || typeof effects.animate !== "function") return;
      const style = getComputedStyle(document.documentElement);
      const colors = [1, 2, 3, 4].map((index) => style.getPropertyValue("--fx-" + index).trim());
      active = {
        colors, reduced: !!motion?.matches, id: ++nextId,
        animations: [], nodes: [], timers: new Set(), frame: 0, flying: false,
      };
      document.documentElement.classList.add("fx-running");
      return active;
    }

    function current(run) {
      return active?.id === run.id;
    }

    function node(run, parent, className) {
      const element = document.createElement("span");
      element.className = className;
      element.setAttribute("aria-hidden", "true");
      run.nodes.push(element);
      parent.append(element);
      return element;
    }

    function animate(run, element, frames, options) {
      const animation = element.animate(frames, { fill: "both", ...options });
      run.animations.push(animation);
      if (testing) {
        animation.pause();
        animation.currentTime = 0;
      }
      return animation;
    }

    function later(run, delay, callback) {
      if (testing) return;
      const timer = setTimeout(() => {
        run.timers.delete(timer);
        if (current(run)) callback();
      }, delay);
      run.timers.add(timer);
    }

    function end(run, animation) {
      run.duration = animation.effect.getComputedTiming().endTime;
      if (testing) return;
      animation.finished.then(() => {
        if (current(run)) clear();
      }, (error) => {
        if (error.name !== "AbortError") throw error;
      });
    }

    function opacityCue(run, element, delay = 0, duration = 250, peak = 1) {
      return animate(run, element, [
        { opacity: 0 }, { offset: .2, opacity: peak },
        { offset: .65, opacity: peak }, { opacity: 0 },
      ], { delay, duration });
    }

    function roll(run, slot, from, to, format, delay, duration) {
      const values = odometerValues(from, to);
      const strip = node(run, slot, "fx-roll-strip");
      for (const value of values) {
        const row = document.createElement("span");
        row.textContent = format(value);
        strip.append(row);
      }
      const frames = values.flatMap((_, i) => {
        const transform = `translateY(${-100 * i / values.length}%)`;
        const steps = values.length - 1;
        if (i === steps) return [{ offset: 1, transform }];
        return [{ offset: i / steps, transform }, { offset: (i + .4) / steps, transform }];
      });
      animate(run, strip, frames, { delay, duration });
    }

    function shake(run, card, amount, delay = 0) {
      animate(run, card, [
        { transform: "translateX(0)" },
        { transform: `translateX(${amount}px)` },
        { transform: `translateX(${-amount * .75}px)` },
        { transform: `translateX(${amount * .35}px)` },
        { transform: "translateX(0)" },
      ], { duration: 260, delay });
    }

    function mark(run, card, delay, duration, className = "fx-rim") {
      const rim = node(run, card, className);
      return opacityCue(run, rim, delay, duration);
    }

    function burst(run, amount, kind) {
      const canvas = document.createElement("canvas");
      let context;
      try {
        context = canvas.getContext("2d");
      } catch {
        return;
      }
      if (!context) return;
      canvas.className = "fx-particles";
      canvas.setAttribute("aria-hidden", "true");
      run.nodes.push(canvas);
      effects.prepend(canvas);

      let width, height;
      const particles = Array.from({ length: particleCount(amount) }, (_, i) => {
        const angle = random() * 2 * Math.PI;
        const speed = 55 + random() * 170;
        return {
          vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
          size: 2 + random() * 5, color: run.colors[kind === 4 ? i % run.colors.length : 0],
        };
      });
      const started = performance.now();
      let age = 0;

      function resize() {
        const bounds = effects.getBoundingClientRect();
        width = bounds.width;
        height = bounds.height;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.round(width * dpr);
        canvas.height = Math.round(height * dpr);
        context.setTransform(dpr, 0, 0, dpr, 0, 0);
        paint(age);
      }

      function paint(time) {
        age = time;
        context.clearRect(0, 0, width, height);
        if (time >= 900) return;
        const t = time / 1000;
        context.globalAlpha = .8 * (1 - time / 900);
        for (const particle of particles) {
          context.fillStyle = particle.color;
          context.fillRect(
            width / 2 + particle.vx * t, height / 2 + particle.vy * t + 110 * t * t,
            particle.size, particle.size * .62,
          );
        }
      }

      function frame(timestamp) {
        run.frame = 0;
        if (!current(run)) return;
        paint(Math.max(0, timestamp - started));
        if (age < 900) run.frame = requestAnimationFrame(frame);
      }

      run.burst = { resize, paint };
      resize();
      if (!testing) run.frame = requestAnimationFrame(frame);
    }

    function stack({ total, prevTotal, amount, kind, player, atRect }) {
      const run = start();
      if (!run) return;
      const namedCard = player && playerCard(player);
      if (run.reduced) {
        const cue = mark(run, document.getElementById("stack-badge"), 0, 250);
        if (namedCard) mark(run, namedCard, 0, 250);
        end(run, cue);
        return;
      }

      burst(run, total, kind);
      const stage = node(run, effects, "fx-stack");
      const at = endpoint(atRect, effects.getBoundingClientRect());
      if (at) {
        stage.style.translate = (at.x - effects.clientWidth / 2) + "px " +
          (at.y - effects.clientHeight / 2) + "px";
      }
      const { colors } = run;
      if (kind === 4) {
        const selected = Math.floor(random() * colors.length);
        const color = node(run, stage, "fx-wheel-color");
        color.style.backgroundColor = colors[selected];
        animate(run, color, [{ opacity: 0 }, { opacity: 1 }], { delay: 520, duration: 210 });
        const wheel = node(run, stage, "fx-wheel");
        const rotation = 495 + ((3 - selected + 1) % 4) * 30;
        animate(run, wheel, [
          { transform: "rotate(0deg)", opacity: 0 },
          { offset: .14, opacity: .9 },
          { offset: .74, opacity: .9 },
          { transform: `rotate(${rotation}deg)`, opacity: 0 },
        ], { duration: 730, easing: "cubic-bezier(.17,.7,.24,1)" });
      }

      const card = node(run, stage, "fx-stack-card");
      card.dataset.kind = kind;
      const scale = stackScale(total);
      const offset = shakeAmplitude(total);
      animate(run, card, [
        { offset: 0, transform: "perspective(650px) translate(-40px, -28px) rotateY(-84deg) scale(.7)", opacity: .4 },
        { offset: .36, transform: `perspective(650px) rotateY(16deg) scale(${scale * 1.07})`, opacity: 1 },
        { offset: .53, transform: `perspective(650px) translateX(${offset}px) rotateY(-7deg) scale(${scale * .97})` },
        { offset: .71, transform: `perspective(650px) translateX(${-offset * .6}px) rotateY(3deg) scale(${scale})` },
        { offset: 1, transform: `perspective(650px) rotateY(0) scale(${scale})`, opacity: 1 },
      ], { duration: 550 });
      const slot = node(run, card, "fx-stack-number");
      roll(run, slot, prevTotal, total, (value) => `+${value}`, 45, 260 + 30 * amount);
      const fade = animate(run, stage, [{ opacity: 1 }, { opacity: 0 }], { delay: 770, duration: 290 });
      if (namedCard) mark(run, namedCard, 0, 680);
      end(run, fade);
    }

    function endpoint(rect, origin) {
      if (!rect?.width || !rect.height) return;
      const x = rect.left + rect.width / 2 - origin.left;
      const y = rect.top + rect.height / 2 - origin.top;
      if (x >= 0 && x <= origin.width && y >= 0 && y <= origin.height) return { x, y };
    }

    function fly(run, from, to, n) {
      const count = flyerCount(n);
      const duration = 360;
      const stagger = 40;
      for (let i = 0; i < count; i += 1) {
        const flyer = node(run, effects, "fx-flyer");
        const spread = (random() - .5) * 45;
        const frames = Array.from({ length: 7 }, (_, step) => {
          const t = step / 6;
          const arc = 4 * t * (1 - t);
          const x = from.x + (to.x - from.x) * t + spread * arc;
          const y = from.y + (to.y - from.y) * t - (50 + Math.abs(spread)) * arc;
          const angle = -12 + 20 * t + spread * arc;
          const scale = .75 - .3 * t + .4 * arc;
          return {
            transform: `translate(${x}px, ${y}px) rotate(${angle}deg) scale(${scale})`,
            opacity: Math.min(1, 6 * t, 6 * (1 - t)),
          };
        });
        animate(run, flyer, frames, { duration, delay: i * stagger, easing: "ease-in-out" });
      }
      return duration + (count - 1) * stagger;
    }

    function take({ player, n, prevDrew, newDrew, fromRect, toEl }) {
      const target = toEl || playerCard(player);
      if (!target) return;
      const run = start();
      if (!run) return;
      if (run.reduced) {
        end(run, mark(run, target, 0, 250, "fx-rim fx-take-mark"));
        return;
      }

      const origin = effects.getBoundingClientRect();
      const from = endpoint(fromRect, origin);
      const to = endpoint(target.getBoundingClientRect(), origin);
      if (!from || !to) {
        end(run, mark(run, target, 0, 500, "fx-rim fx-take-mark"));
        return;
      }

      const impact = fly(run, from, to, n);
      run.flying = true;
      later(run, impact, () => { run.flying = false; });
      const rim = mark(run, target, impact, 550, "fx-rim fx-take-mark");
      shake(run, target, shakeAmplitude(n), impact);

      const real = target.querySelector(".draw-count");
      const overlay = node(run, real.parentElement, "fx-draw-number");
      roll(run, overlay, prevDrew, newDrew, (value) => `drew ${value}`, impact, 340);
      const countTiming = { delay: 0, duration: impact + 390, fill: "none" };
      animate(run, real, [{ opacity: 0 }, { opacity: 0 }], countTiming);
      animate(run, overlay, [{ opacity: 1 }, { opacity: 1 }], countTiming);
      end(run, rim);
    }

    function geometryChanged() {
      if (active?.flying) clear();
      else active?.burst?.resize();
    }

    window.addEventListener("scroll", () => { if (active?.flying) clear(); }, { passive: true, capture: true });
    window.addEventListener("resize", geometryChanged);
    window.addEventListener("orientationchange", geometryChanged);
    window.visualViewport?.addEventListener("resize", geometryChanged);
    window.visualViewport?.addEventListener("scroll", () => { if (active?.flying) clear(); });
    document.addEventListener("visibilitychange", () => { if (document.hidden) clear(); });
    function motionChanged(event) {
      if (active && active.reduced !== event.matches) clear();
    }

    if (motion?.addEventListener) motion.addEventListener("change", motionChanged);
    else motion?.addListener?.(motionChanged);

    if (testing) {
      window.unoFxTest = {
        seek(ms) {
          const run = active;
          if (!run) return;
          if (ms >= run.duration) return clear();
          for (const animation of run.animations) animation.currentTime = ms;
          run.burst?.paint(ms);
        },
        resources() {
          return active && {
            id: active.id, nodes: active.nodes.length, animations: active.animations.length,
            timers: active.timers.size, frames: Number(Boolean(active.frame)),
          };
        },
      };
    }

    return { stack, take, clear };
  }

  return { create, stackScale, shakeAmplitude, particleCount, flyerCount, odometerValues };
})();

if (typeof window !== "undefined") window.unoFx = unoFx;
if (typeof module !== "undefined" && module.exports) module.exports = unoFx;
