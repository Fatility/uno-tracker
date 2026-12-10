"""Capture UNO-2 review pairs and benchmark fresh, unpaused local fixtures."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from math import ceil
from pathlib import Path
from statistics import median
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from smoke import FAKES, FIXTURE, FX_TEST_MODE, say


EVIDENCE = Path(__file__).resolve().parent / "uno2"
BASE = "http://localhost:8001/"
HEAD = "http://localhost:8002/"


def fixture(browser, url, theme="light", reduced="no-preference", *, test_fx=False):
    page = browser.new_page(
        viewport={"width": 360, "height": 780}, device_scale_factor=1,
        is_mobile=True, has_touch=True, color_scheme=theme, reduced_motion=reduced,
    )
    page.add_init_script(FAKES)
    page.add_init_script(FIXTURE)
    if test_fx:
        page.add_init_script(FX_TEST_MODE)
    assert page.goto(url).ok
    page.locator("#mic").click()
    return page


def capture(browser, *, take_only=False):
    screens = EVIDENCE / "screens"
    screens.mkdir(parents=True, exist_ok=True)
    variants = [
        ("light", "no-preference"), ("dark", "no-preference"), ("light", "reduce"),
    ]
    for variant, (theme, reduced) in enumerate(variants[:2] if take_only else variants):
        label = "reduced" if reduced == "reduce" else theme
        for side, url in [("before", BASE), ("after", HEAD)]:
            head = side == "after"
            page = fixture(browser, url, theme, reduced, test_fx=head)

            def save(number, name):
                path = screens / f"{number:02d}-{label}-{name}-{side}.png"
                page.evaluate("""async () => {
                    await document.fonts.ready;
                    await Promise.all(document.getAnimations().map(animation => animation.ready));
                    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
                }""")
                page.screenshot(path=path)

            def seek(ms):
                if head:
                    page.evaluate("ms => unoFxTest.seek(ms)", ms)
                else:
                    page.evaluate("""async ms => {
                        const animations = document.getAnimations();
                        for (const animation of animations) animation.pause();
                        await Promise.all(animations.map(animation => animation.ready));
                        for (const animation of animations) animation.currentTime = ms;
                    }""", ms)

            def settle():
                if head:
                    seek(2000)
                    assert page.evaluate("unoFxTest.resources() === undefined")
                else:
                    page.evaluate("document.getAnimations().forEach(animation => animation.finish())")

            for phrase in ("+2", "+2", "Tahir +4"):
                say(page, phrase)
            if not take_only:
                seek(120 if reduced == "reduce" else (130 if head else 220))
                save(variant * 4 + 1, "stack-mid-flip")
            settle()
            expect(page.locator("#effects > *")).to_have_count(0)
            if not take_only:
                save(variant * 4 + 2, "settled-badge")
            page.keyboard.press("Tab")
            page.locator('[data-player="Aqib"]').focus()
            say(page, "Aqib takes")
            expect(page.locator('[data-player="Aqib"]')).to_have_accessible_name(
                "Aqib: 0 wins, drew 14. Add a win."
            )
            if reduced != "reduce":
                # The base takes immediately, so use its first frame as the comparison.
                seek(300 if head else 0)
                save(13 + variant, "take-pre-impact")
            seek(120 if reduced == "reduce" else (740 if head else 240))
            save(variant * 4 + 3, "take-impact")
            if not take_only:
                settle()
                expect(page.locator(".draw-hit, .fx-rim, .fx-draw-number")).to_have_count(0)
                save(variant * 4 + 4, "settled-count")
            page.close()
    print("PASS four 360x780 take pairs in light and dark" if take_only else
          "PASS 14 deterministic 360x780 pairs across light, dark and reduced motion")


def subpath(browser):
    class SubpathHandler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if not self.path.startswith("/uno-tracker/"):
                return self.send_error(404)
            self.path = self.path.removeprefix("/uno-tracker")
            return super().do_GET()

        def log_message(self, *_):
            pass

    root = EVIDENCE.parents[1]
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(SubpathHandler, directory=root)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/uno-tracker/"
            page = fixture(browser, url)
            fx_url = page.locator('script[src="./fx.js"]').evaluate("script => script.src")
            assert fx_url == url + "fx.js"
            assert page.request.get(fx_url).ok
            manifest_url = page.locator('link[rel="manifest"]').evaluate("link => link.href")
            manifest = page.request.get(manifest_url).json()
            assert manifest["name"] == manifest["short_name"] == "Stack Up"
            assert manifest["id"] == "/uno-tracker/"
            assert manifest["start_url"] == manifest["scope"] == "./"
            assert manifest_url == url + "manifest.json"
            assets = [
                "assets/icon.svg", "assets/cards/wheel.svg", "assets/cards/take.svg",
                "assets/icons/microphone.svg",
                "assets/icons/microphone-slash.svg", "assets/icons/arrow-counter-clockwise.svg",
                "assets/fonts/bricolage-grotesque-latin.woff2",
                *("assets/cards/" + name + ".webp" for name in
                  ("plus2", "plus4", "back", "face-tangerine", "face-mint", "face-yellow")),
            ]
            for asset in assets:
                assert page.request.get(url + asset).ok, asset
            sizes = page.evaluate("""async icons => Promise.all(icons.map(async ({src}) => {
                const image = new Image();
                image.src = src;
                await image.decode();
                return [image.naturalWidth, image.naturalHeight];
            }))""", manifest["icons"])
            assert sizes == [[192, 192], [512, 512]]

            say(page, "+4")
            expect(page.locator(".fx-wheel")).to_have_count(1)
            say(page, "Aqib takes")
            expect(page.locator('[data-player="Aqib"] .draw-count')).to_have_text("drew 10")
            page.close()
        finally:
            server.shutdown()
            thread.join()
    print("PASS subpath manifest name, identity, start URL and scope, both decoded PNGs, all thirteen assets, and stack/take effects")


PERF_PROBE = """
() => {
    const aqib = document.querySelector('[data-player="Aqib"]');
    const score = aqib.querySelector(".count");
    const tasks = [];
    const observer = new PerformanceObserver(list => tasks.push(...list.getEntries()));
    observer.observe({ type: "longtask" });
    let tapAt;
    let tapLatency;
    let sample;
    let id;
    let previous;
    aqib.addEventListener("click", event => { tapAt = event.timeStamp; }, true);
    new MutationObserver(() => {
        if (tapAt !== undefined && score.textContent === "1" && tapLatency === undefined) {
            tapLatency = performance.now() - tapAt;
        }
    }).observe(score, { childList: true });
    function frame(time) {
        if (previous !== undefined) sample.intervals.push(time - previous);
        previous = time;
        id = requestAnimationFrame(frame);
    }
    return {
        start(label) {
            sample = { label, start: performance.now(), intervals: [] };
            previous = undefined;
            id = requestAnimationFrame(frame);
        },
        stop() {
            cancelAnimationFrame(id);
            tasks.push(...observer.takeRecords());
            const end = performance.now();
            return {
                ...sample, tapLatency, elapsed: end - sample.start,
                longTasks: tasks.filter(task => task.startTime < end &&
                    task.startTime + task.duration > sample.start).map(task => task.duration),
            };
        },
    };
}
"""


def percentile95(intervals):
    return sorted(intervals)[ceil(len(intervals) * .95) - 1]


def measure(browser, url, scenario):
    page = fixture(browser, url)
    cdp = page.context.new_cdp_session(page)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    page.evaluate(f"window.perfProbe = ({PERF_PROBE})()")
    if scenario == "take-12":
        for _ in range(3):
            say(page, "+4")
        expect(page.locator("#effects > *")).to_have_count(0)
    page.evaluate("perfProbe.start('idle')")
    page.wait_for_timeout(700)
    idle = page.evaluate("perfProbe.stop()")
    page.evaluate("label => perfProbe.start(label)", scenario)
    if scenario == "take-12":
        say(page, "Aqib takes")
        expect(page.locator('[data-player="Aqib"] .draw-count')).to_have_text("drew 18")
        if url == HEAD:
            expect(page.locator(".fx-flyer")).to_have_count(12)
    elif scenario == "replace-5":
        for _ in range(5):
            say(page, "+4")
        expect(page.locator("#stack-badge")).to_have_text("Stack +20")
    else:
        say(page, "+4")
        page.wait_for_timeout(140)
        assert page.locator("#effects > *").count()
        page.touchscreen.tap(170, 150)
        expect(page.locator('[data-player="Aqib"] .count')).to_have_text("1")
    page.wait_for_timeout(650 if scenario == "tap" else 1575)
    result = page.evaluate("perfProbe.stop()")
    assert len(idle["intervals"]) >= 25 and len(result["intervals"]) >= 30
    result["idle"] = median(idle["intervals"])
    result["p95"] = percentile95(result["intervals"])
    result["idleClean"] = page.evaluate("""() =>
        document.getAnimations().length === 0 &&
        document.querySelector("#effects").childElementCount === 0 &&
        !document.querySelector(".draw-hit, .is-shaking, .fx-rim, .fx-draw-number, .card[style]")
    """)
    if scenario == "tap":
        assert result["tapLatency"] is not None
    page.close()
    return result


def perf(browser):
    print(f"Edge {browser.version}, 360x780, DPR 1, CDP CPU rate 4x, 3 fresh pages per build/scenario")
    print("Idle is median rAF interval, p95 is nearest-rank rAF interval, long tasks use PerformanceObserver.")
    print("Tap latency uses trusted click timeStamp to the score DOM mutation observer.")
    results = []
    for scenario in ("take-12", "replace-5", "tap"):
        for side, url in [("BASE", BASE), ("HEAD", HEAD)]:
            for trial in range(1, 4):
                entry = measure(browser, url, scenario)
                results.append((side, entry))
                idle, p95 = entry["idle"], entry["p95"]
                long = entry["longTasks"]
                tap = entry["tapLatency"]
                print(f"{side} {scenario:9} #{trial}: idle {idle:4.1f} ms, p95 {p95:4.1f} ms "
                      f"({p95/idle:.2f}x), {len(entry['intervals'])} intervals in {entry['elapsed']:.0f} ms, "
                      f"long tasks {long}, tap {f'{tap:.1f} ms' if tap is not None else 'n/a'}, "
                      f"idle cleanup {entry['idleClean']}")
    passed = all(
        max(entry["longTasks"], default=0) <= 50 and entry["p95"] <= entry["idle"] * 1.5
        and entry["idleClean"] for side, entry in results if side == "HEAD"
    )
    print(f"HEAD gates: {'PASS' if passed else 'FAIL'}")
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["capture", "capture-take", "subpath", "perf"])
    options = parser.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        if options.mode == "capture-take":
            result = capture(browser, take_only=True)
        else:
            result = {"capture": capture, "subpath": subpath, "perf": perf}[options.mode](browser)
        browser.close()
    if result is False:
        raise SystemExit(1)
