"""Capture UNO-4 before/after states and record browser accessibility evidence."""
from itertools import combinations
from pathlib import Path
import re
import sys

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from smoke import FAKES, FX_TEST_MODE, say  # noqa: E402

BASE = "http://127.0.0.1:8003/"
HEAD = "http://127.0.0.1:8002/"
FIXTURE = (ROOT / "fixture.js").read_text(encoding="utf-8")
SCREENS = ROOT / "screens"
REVIEW = ROOT.parents[1] / ".impeccable" / "review"


def page_for(browser, url=HEAD, *, theme="light", reduced=False, forced=False,
             seed=FIXTURE, width=390, height=844, mobile=True):
    page = browser.new_page(
        viewport={"width": width, "height": height},
        device_scale_factor=1,
        is_mobile=mobile,
        has_touch=mobile,
        color_scheme=theme,
        reduced_motion="reduce" if reduced else "no-preference",
        forced_colors="active" if forced else "none",
        locale="en-US",
        timezone_id="Asia/Karachi",
    )
    for script in (FAKES, FX_TEST_MODE, seed):
        page.add_init_script(script)
    assert page.goto(url, wait_until="networkidle").ok
    page.evaluate("document.fonts.ready.then(() => true)")
    return page


def screenshot(page, filename, *, full=False, review=False):
    page.evaluate("""async () => {
        const transitions = document.getAnimations().filter(animation => animation instanceof CSSTransition);
        await Promise.allSettled(transitions.map(animation => animation.finished));
        await Promise.all(document.getAnimations().map(animation => animation.ready));
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")
    page.screenshot(path=(REVIEW if review else SCREENS) / filename, full_page=full)


def stack(page):
    page.locator("#mic").click()
    for phrase in ("plus two", "plus two", "Tahir plus four"):
        say(page, phrase)


def seek(page, ms):
    page.evaluate("ms => unoFxTest.seek(ms)", ms)


def capture(browser):
    for side, url in (("before", BASE), ("after", HEAD)):
        for number, theme in ((1, "light"), (2, "dark")):
            page = page_for(browser, url, theme=theme)
            screenshot(page, f"{number:02d}-{theme}-rest-{side}.png")
            page.close()

        page = page_for(browser, url, theme="dark")
        stack(page)
        seek(page, 330)
        assert page.locator(".fx-stack-card").count() == 1
        screenshot(page, f"03-stack-mid-fan-{side}.png")
        seek(page, 2000)
        say(page, "Aqib takes")
        seek(page, 740)
        assert page.locator(".fx-draw-number").count() == 1
        screenshot(page, f"04-take-impact-{side}.png")
        seek(page, 2000)
        page.locator("#new-game").click()
        expect(page.get_by_role("button", name="Cancel")).to_be_focused()
        screenshot(page, f"05-dialog-open-{side}.png")
        page.close()

        page = page_for(browser, url, reduced=True, theme="dark")
        stack(page)
        seek(page, 120)
        assert page.locator(".fx-stack-card").count() == 0
        assert page.locator(".fx-rim").count() > 0
        screenshot(page, f"08-reduced-motion-{side}.png")
        page.close()

        page = page_for(browser, url, seed='localStorage.setItem("uno.v2", "{invalid")')
        expect(page.locator("#storage-note")).to_be_visible()
        screenshot(page, f"09-corrupt-storage-{side}.png")
        page.close()

    page = page_for(browser)
    page.get_by_role("link", name="Past games").click()
    page.locator("#past summary").first.click()
    expect(page.locator("#past details").first).to_have_attribute("open", "")
    screenshot(page, "06-past-expanded-after.png")
    page.close()

    seed = FIXTURE + """
    const record = JSON.parse(localStorage.getItem("uno.v2"));
    record.past = { malformed: true };
    localStorage.setItem("uno.v2", JSON.stringify(record));
    """
    page = page_for(browser, seed=seed)
    expect(page.locator("#history-note")).to_be_visible()
    screenshot(page, "07-corrupt-past-after.png")
    page.close()

    page = page_for(browser, forced=True)
    page.keyboard.press("Tab")
    expect(page.locator(".card").first).to_be_focused()
    screenshot(page, "10-forced-colors-after.png")
    page.close()

    for file, width, height, mobile in (("mobile.png", 390, 844, True), ("desktop.png", 1440, 900, False)):
        page = page_for(browser, theme="dark", width=width, height=height, mobile=mobile)
        stack(page)
        seek(page, 2000)
        screenshot(page, file, full=not mobile, review=True)
        page.close()


def channel(value):
    value /= 255
    return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4


def contrast(a, b):
    def luminance(rgb):
        return sum(channel(value) * weight for value, weight in zip(rgb, (.2126, .7152, .0722), strict=True))
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def colors(page):
    return page.evaluate("""() => {
        const tokens = ["--page", "--surface", "--text", "--muted", "--focus", "--line", "--warning",
            "--bone", "--plum", "--table", "--yellow", "--tangerine", "--mint"];
        const meter = document.createElement("span");
        document.body.append(meter);
        const palette = Object.fromEntries(tokens.map(token => {
            meter.style.color = "var(" + token + ")";
            return [token.slice(2), getComputedStyle(meter).color.match(/\\d+/g).slice(0,3).map(Number)];
        }));
        meter.remove();
        return palette;
    }""")


def a11y(browser):
    pairs = [
        ("text", "page", 4.5), ("muted", "page", 4.5), ("warning", "page", 4.5),
        ("text", "surface", 4.5), ("plum", "bone", 4.5), ("plum", "yellow", 4.5),
        ("plum", "tangerine", 4.5), ("plum", "mint", 4.5), ("bone", "table", 4.5),
        ("yellow", "table", 3), ("line", "page", 3), ("line", "surface", 3),
        ("focus", "page", 3), ("focus", "surface", 3),
    ]
    lines = []
    for theme in ("light", "dark"):
        page = page_for(browser, theme=theme)
        rgb = colors(page)
        for fg, bg, minimum in pairs:
            ratio = contrast(rgb[fg], rgb[bg])
            lines.append(f"{'PASS' if ratio >= minimum else 'FAIL'} {theme}: {fg} on {bg} = {ratio:.2f}:1 (minimum {minimum:g}:1)")
        player = page.locator(".player-face").first
        samples = player.evaluate("""async first => {
            const images = [...document.querySelectorAll(".player-face")];
            const canvas = document.createElement("canvas");
            const ctx = canvas.getContext("2d", { willReadFrequently: true });
            return Promise.all(images.map(async image => {
                await image.decode();
                canvas.width = image.naturalWidth;
                canvas.height = image.naturalHeight;
                ctx.drawImage(image, 0, 0);
                const { data } = ctx.getImageData(65, 90, 125, 177);
                const sample = [];
                for (let i = 0; i < data.length; i += 4) sample.push(Array.from(data.slice(i, i + 3)));
                return sample;
            }));
        }""")
        for color, pixels in zip(("tangerine", "mint", "yellow"), samples, strict=True):
            ratio = min(contrast(rgb["plum"], pixel) for pixel in pixels)
            lines.append(f"{'PASS' if ratio >= 4.5 else 'FAIL'} {theme}: plum on actual {color} central face worst case = {ratio:.2f}:1")
        page.close()
    lines += [
        "Forced-colors keyboard focus: screens/10-forced-colors-after.png.",
        "Reduced-motion 250 ms fade: screens/08-reduced-motion-after.png and browser-smoke.txt.",
        "Edge Chromium emulation. Real assistive technology, phone display and microphone were not tested.",
    ]
    (ROOT / "a11y.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return all(not line.startswith("FAIL") for line in lines)


def style(control):
    return control.evaluate("""node => {
        const css = getComputedStyle(node);
        return [css.backgroundColor, css.borderColor, css.boxShadow, css.filter];
    }""")


def touch(page):
    rows = page.locator("button:visible, a[href]:visible, summary:visible").evaluate_all("""nodes => nodes.map(node => {
        const { x, y, width, height } = node.getBoundingClientRect();
        const { touchAction, cursor } = getComputedStyle(node);
        return { x, y, width, height, touchAction, cursor };
    })""")
    min_gap = min(
        (max(b["x"] - a["x"] - a["width"], a["x"] - b["x"] - b["width"],
             b["y"] - a["y"] - a["height"], a["y"] - b["y"] - b["height"])
         for a, b in combinations(rows, 2)), default=1000,
    )
    min_size = min(min(row["width"], row["height"]) for row in rows)
    return (
        min_size >= 44 and min_gap >= 7.99 and
        all(row["touchAction"] == "manipulation" and row["cursor"] == "pointer" for row in rows),
        f"minimum target {min_size:.1f}px, minimum gap {min_gap:.1f}px across {len(rows)} controls",
    )


def control_feedback(page, controls):
    results = []
    timing = []
    for control in controls:
        page.mouse.move(2, 2)
        control.scroll_into_view_if_needed()
        before = control.bounding_box()
        baseline = style(control)
        control.hover()
        page.wait_for_timeout(220)
        hover = style(control)
        after = control.bounding_box()
        timing.append(control.evaluate("node => getComputedStyle(node).transitionDuration"))
        page.mouse.down()
        page.wait_for_timeout(220)
        pressed = style(control)
        page.mouse.move(2, 2)
        page.mouse.up()
        results.append(baseline != hover and hover != pressed and before == after)
    return results, timing


def checklist(browser, ratios_ok):
    entries = []

    def check(number, case, ok, evidence):
        entries.append(f"{'PASS' if ok else 'FAIL'} {number}. {case} — {evidence}")

    page = page_for(browser, width=320)
    ok, details = touch(page)
    page.locator("#new-game").click()
    dialog_ok, dialog_details = touch_dialog(page)
    page.get_by_role("button", name="Cancel").click()
    check(1, "Touch", ok and dialog_ok, details + "; dialog " + dialog_details + "; manipulation and pointer checked")
    page.close()

    page = page_for(browser, width=1280, height=900, mobile=False)
    controls = page.locator("button:visible, a[href]:visible, summary:visible").all()
    results, hover_timing = control_feedback(page, controls)
    page.locator("#new-game").click()
    modal_results, modal_timing = control_feedback(page, page.locator("dialog button").all())
    page.get_by_role("button", name="Cancel").click()
    results += modal_results
    hover_timing += modal_timing
    check(2, "Hover and pressed states", all(results),
          f"{sum(results)}/{len(results)} visible controls change paint with identical hover bounds")

    detail = page.locator("#past details").first
    detail.locator("summary").click()
    info = detail.locator(".past-content").evaluate("""node => {
        const css = getComputedStyle(node);
        return [css.animationDuration, css.animationTimingFunction];
    }""")
    detail.locator("summary").click()
    mic = page.locator("#mic")
    assert page.locator("#mic-state").inner_text() == "Off"
    mic.click()
    toggle_timing = mic.evaluate("""node => {
        const css = getComputedStyle(node);
        return [css.transitionDuration, css.transitionTimingFunction];
    }""")
    say(page, "plus two")
    active = page.evaluate("""() => [
        getComputedStyle(document.getElementById("mic")).transitionDuration,
        !!document.querySelector(":root.fx-running"),
        unoFxTest.resources()?.id,
    ]""")
    say(page, "plus four")
    one_run = page.evaluate("document.querySelectorAll('.fx-stack').length === 1 && unoFxTest.resources()?.id")
    palette_match = """() => {
        const root = getComputedStyle(document.documentElement);
        const wheel = getComputedStyle(document.querySelector(".fx-wheel-color")).backgroundColor;
        const probe = document.createElement("span");
        document.body.append(probe);
        const palette = [1, 2, 3, 4].map(index => {
            probe.style.color = root.getPropertyValue("--fx-" + index);
            return getComputedStyle(probe).color;
        });
        probe.remove();
        return palette.includes(wheel);
    }"""
    light_palette = page.evaluate(palette_match)
    page.emulate_media(color_scheme="dark")
    say(page, "plus four")
    dark_palette = page.evaluate(palette_match)
    check(3, "Micro-interaction timing and one signature effect",
          all(re.fullmatch(r"(0\.18s)(, 0\.18s)*", value) for value in hover_timing)
          and set(toggle_timing[1].split(", ")) == {"ease-out"}
          and info == ["0.18s", "ease-out"] and active[0] == "0s" and active[1]
          and one_run == active[2] + 1 and light_palette and dark_palette,
          f"hover 180ms, archive {info}, transition during signature {active[0]}, one replacement run {one_run}, live light/dark palettes verified")
    seek(page, 2000)
    reduced_page = page_for(browser, reduced=True, theme="dark")
    stack(reduced_page)
    reduced_page.wait_for_function("[...document.querySelectorAll('.stack-art img')].every(img => img.currentSrc.endsWith('/back.webp'))")
    motion = reduced_page.evaluate("""() => ({
        transition: getComputedStyle(document.getElementById("mic")).transitionDuration,
        css: document.getAnimations().filter(a => a instanceof CSSAnimation || a instanceof CSSTransition).length,
        fx: document.getAnimations().filter(a => !(a instanceof CSSAnimation || a instanceof CSSTransition)).map(a => ({
            time: a.effect.getTiming().duration,
            keys: a.effect.getKeyframes().map(k => Object.keys(k).includes("opacity") && !Object.keys(k).includes("transform")),
        })),
        back: document.querySelector(".stack-art img").currentSrc.endsWith("/back.webp")
    })""")
    reduced_page.close()
    check(4, "Reduced motion", motion["transition"] == "0s" and motion["css"] == 0 and motion["back"] and
          bool(motion["fx"]) and all(x["time"] == 250 and all(x["keys"]) for x in motion["fx"]),
          f"{motion}; see 08-reduced-motion-after.png")
    check(5, "Contrast in both themes", ratios_ok, "computed colors and sampled raster colors in a11y.txt")

    focus_ok = []
    for theme in ("light", "dark"):
        focus_page = page_for(browser, theme=theme, mobile=False)
        selectors = [".card"] * 3 + [".past-strip", "#mic", "#undo", "#new-game"] + ["#past summary"] * 3
        for selector in selectors:
            focus_page.keyboard.press("Tab")
            focus_ok.append(focus_page.evaluate("""selector => document.activeElement.matches(selector) &&
                getComputedStyle(document.activeElement).outlineStyle === "solid" &&
                parseFloat(getComputedStyle(document.activeElement).outlineWidth) >= 3""", selector))
        focus_page.locator("#new-game").press("Enter")
        focus_ok.append(focus_page.evaluate("document.activeElement.matches('[value=cancel]') && getComputedStyle(document.activeElement).outlineStyle === 'solid'"))
        focus_page.keyboard.press("Tab")
        focus_ok.append(focus_page.evaluate("document.activeElement.matches('.confirm') && getComputedStyle(document.activeElement).outlineStyle === 'solid'"))
        focus_page.close()
    check(6, "Focus on every control", all(focus_ok), f"{sum(focus_ok)}/{len(focus_ok)} keyboard focus rings; forced-colors screenshot under screens/")
    icons = page.evaluate("""() => [...document.querySelectorAll(".tool-icon")].every(icon =>
        getComputedStyle(icon).width === "18px" && getComputedStyle(icon).maskImage.includes("/assets/icons/") &&
        getComputedStyle(icon).maskImage.endsWith('.svg")') && icon.getAttribute("aria-hidden") === "true")""")
    marks = page.evaluate("""() => [...document.querySelectorAll(".card img, .stack-art img")].every(image =>
        image.getAttribute("alt") === "")""")
    check(7, "Icon and image semantics", icons and marks,
          "Phosphor decorative 18px SVG masks; text labels on all controls; decorative card alt is empty")
    tag = page.locator(".card.is-leading .lead-tag")
    state = page.locator("#mic-state")
    check(8, "State is conveyed by text", tag.is_visible() and tag.inner_text() == "LEADS" and
          state.inner_text() == "On" and page.locator("#mic").get_attribute("aria-pressed") == "true",
          "LEADS badge on the raised Ammad card and On / aria-pressed on Mic")
    page.close()

    viewports = []
    for num, width in enumerate((320, 375, 768, 1024, 1440), start=15):
        page = page_for(browser, width=width, height=844, mobile=width < 768)
        report = page.evaluate("""() => [innerWidth, document.documentElement.scrollWidth,
            ...["body", ".instruction", ".stack-hint", ".status", ".past-totals"].map(selector =>
                getComputedStyle(document.querySelector(selector) || document.body).fontSize),
            ...["--z-base","--z-effects","--z-dialog"].map(name =>
            Number(getComputedStyle(document.documentElement).getPropertyValue(name)))]""")
        viewports.append(report[0] == report[1] and all(size == "16px" for size in report[2:7]) and report[7] < report[8] < report[9])
        screenshot(page, f"{num:02d}-layout-{width}-after.png")
        page.close()
    check(9, "Layout, font size and z-index scale", all(viewports),
          "no horizontal scroll at 320, 375, 768, 1024 and 1440; 16px body, hints, status and archive text; z-index 0/10/20; screenshots 15–19")

    page = page_for(browser)
    stack(page)
    seek(page, 2000)
    dimensions = page.evaluate("""async () => {
        const images = [...document.querySelectorAll(".card img, .stack-art img")];
        await Promise.all(images.map(image => image.decode()));
        return images.every(image => image.currentSrc.endsWith(".webp") &&
            Number(image.getAttribute("width")) === image.naturalWidth &&
            Number(image.getAttribute("height")) === image.naturalHeight);
    }""")
    check(10, "Sized WebP images", dimensions, "rendered player and stack art decode at declared sizes; card-assets.txt records all six file sizes")
    page.close()
    (ROOT / "uiux-checklist.txt").write_text("\n".join(entries) + "\n", encoding="utf-8", newline="\n")
    return all(not item.startswith("FAIL") for item in entries)


def touch_dialog(page):
    bounds = [button.bounding_box() for button in page.locator("dialog button:visible").all()]
    small = min(min(item["width"], item["height"]) for item in bounds)
    gap = bounds[1]["x"] - bounds[0]["x"] - bounds[0]["width"]
    return small >= 44 and gap >= 7.99, f"target {small:.1f}px, gap {gap:.1f}px"


if __name__ == "__main__":
    SCREENS.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        print(f"Edge {browser.version} exact base {BASE} and head {HEAD}")
        capture(browser)
        ratios_ok = a11y(browser)
        checklist_ok = checklist(browser, ratios_ok)
        browser.close()
    if not (ratios_ok and checklist_ok):
        raise SystemExit("A contrast or UI/UX check failed. See the evidence files.")
    print("PASS matched captures, WCAG contrast and all ten UI/UX categories")
