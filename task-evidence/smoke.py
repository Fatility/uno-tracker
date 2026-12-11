"""Run against the local HEAD server with installed Playwright and Edge."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parent
URL = os.environ.get("UNO_TEST_URL", "http://localhost:8002/")
FAKES = """
    window.testSpeech = { active: null, spoken: [] };
    window.SpeechRecognition = class {
        start() {
            if (testSpeech.active) throw new Error("Overlapping recognizers");
            testSpeech.active = this;
            this.onstart();
        }
        abort() {
            if (testSpeech.active !== this) return;
            testSpeech.active = null;
            this.onend();
        }
    };
    window.SpeechSynthesisUtterance = class {
        constructor(text) { this.text = text; }
    };
    Object.defineProperty(window, "speechSynthesis", {
        value: {
            speak(utterance) {
                if (testSpeech.active) throw new Error("Recognition active during speech");
                testSpeech.spoken.push(utterance.text);
                setTimeout(() => utterance.onend(), 0);
            },
            cancel() {},
        },
    });
"""


def say(page, phrase):
    page.wait_for_function("Boolean(testSpeech.active)")
    transcripts = [phrase] if isinstance(phrase, str) else phrase
    page.evaluate("""transcripts => {
        const session = testSpeech.active;
        const alternatives = transcripts.map(transcript => ({transcript}));
        session.onresult({
            resultIndex: 0,
            results: [{...alternatives, length: alternatives.length, isFinal: true}],
        });
        session.abort();
    }""", transcripts)


def scores(page, expected):
    for player, count in zip(("Aqib", "Ammad", "Tahir"), expected, strict=True):
        expect(page.locator(f'[data-player="{player}"] .count')).to_have_text(str(count))


def attach_errors(page, errors):
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)


def load(page):
    assert page.goto(URL, wait_until="networkidle").ok
    expect(page.get_by_role("heading", name="Stack Up")).to_be_visible()


def voice_alternatives(browser, errors):
    page = browser.new_page()
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    scores(page, (0, 0, 0))
    mic = page.get_by_role("button", name="Mic", exact=True)
    mic.click()
    status = page.locator("#status")
    recent = page.locator("#recent li")
    expect(page.locator(".status")).to_have_attribute("aria-live", "polite")

    say(page, ["Bilal", "Ahmed"])
    scores(page, (0, 1, 0))
    expect(recent).to_have_text(["Ammad won"])
    expect(status).to_be_visible()
    expect(status).to_have_text("Ammad: 1 win")
    assert page.evaluate("testSpeech.spoken") == ["Ammad: 1 win"]
    print("PASS voice fallback records one Ammad win with visible and spoken feedback")

    history = page.evaluate("localStorage.getItem('uno.v2')")
    assert history is not None
    previous_status = status.text_content()
    spoken = page.evaluate("testSpeech.spoken")
    say(page, ["undo", "Ahmed"])
    scores(page, (0, 1, 0))
    expect(recent).to_have_text(["Ammad won"])
    assert page.evaluate("localStorage.getItem('uno.v2')") == history
    assert status.text_content() == previous_status
    assert page.evaluate("testSpeech.spoken") == spoken
    expect(mic).to_have_attribute("aria-pressed", "true")
    say(page, "Tahir wins")
    scores(page, (0, 1, 1))
    expect(recent).to_have_text(["Tahir won", "Ammad won"])
    assert page.evaluate("testSpeech.spoken") == [*spoken, "Tahir: 1 win"]
    print("PASS conflicting voice alternatives are silent, preserve scores and history, and leave Mic ready for Tahir’s win")
    page.close()


def desktop(browser, errors):
    page = browser.new_page(viewport={"width": 1280, "height": 900}, color_scheme="light")
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    scores(page, (0, 0, 0))
    mic = page.get_by_role("button", name="Mic", exact=True)
    mic.click()
    expect(mic).to_have_attribute("aria-pressed", "true")
    for phrase in ("Ammad one", "Ammad one", "Tahir wins"):
        say(page, phrase)
    scores(page, (0, 2, 1))
    expect(page.locator("#leader")).to_have_text("Ammad leads")
    expect(page.locator("#recent li")).to_have_text(["Tahir won", "Ammad won", "Ammad won"])
    assert page.evaluate("testSpeech.spoken") == ["Ammad: 1 win", "Ammad: 2 wins", "Tahir: 1 win"]
    print("PASS desktop voice scoring, leader, recent wins, and spoken feedback")

    say(page, "score")
    scoreboard = "Aqib 0 wins, drew 0. Ammad 2 wins, drew 0. Tahir 1 win, drew 0"
    status = page.locator("#status")
    expect(status).to_have_text(scoreboard)
    assert page.evaluate("testSpeech.spoken.at(-1)") == scoreboard
    history = page.evaluate("localStorage.getItem('uno.v2')")
    previous_status = status.text_content()
    spoken = page.evaluate("testSpeech.spoken")
    say(page, "Ammad one Ammad one")
    assert status.text_content() == previous_status
    assert page.evaluate("testSpeech.spoken") == spoken
    scores(page, (0, 2, 1))
    expect(page.locator("#recent li")).to_have_text(["Tahir won", "Ammad won", "Ammad won"])
    assert page.evaluate("localStorage.getItem('uno.v2')") == history
    expect(mic).to_have_attribute("aria-pressed", "true")
    say(page, "Tahir wins")
    scores(page, (0, 2, 2))
    assert page.evaluate("testSpeech.spoken") == [*spoken, "Tahir: 2 wins"]
    print("PASS the score command speaks and an unrecognized phrase is silent, preserves scores and history, and leaves Mic ready for Tahir’s win")

    say(page, "undo")
    scores(page, (0, 2, 1))
    say(page, "undo")
    scores(page, (0, 2, 0))
    page.reload(wait_until="networkidle")
    scores(page, (0, 2, 0))
    expect(mic).to_have_attribute("aria-pressed", "false")
    print("PASS voice undo and reload persistence")

    page.locator('[data-player="Aqib"]').click()
    scores(page, (1, 2, 0))
    assert page.evaluate("testSpeech.spoken.at(-1)") == "Aqib: 1 win"
    print("PASS card tap and spoken tally")

    new_game = page.get_by_role("button", name="New game")
    dialog = page.get_by_role("dialog", name="Start a new game?")
    cancel = dialog.get_by_role("button", name="Cancel")
    confirm = dialog.get_by_role("button", name="Confirm")
    mic.click()
    say(page, "new game")
    expect(dialog).to_be_visible()
    expect(cancel).to_be_focused()
    assert not page.evaluate("testSpeech.active")
    scores(page, (1, 2, 0))
    original = page.evaluate("localStorage.getItem('uno.v2')")
    cancel.click()
    expect(dialog).not_to_be_visible()
    page.wait_for_function("Boolean(testSpeech.active)")
    scores(page, (1, 2, 0))
    assert page.evaluate("localStorage.getItem('uno.v2')") == original

    new_game.click()
    expect(cancel).to_be_focused()
    page.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()
    expect(new_game).to_be_focused()
    page.wait_for_function("Boolean(testSpeech.active)")
    assert page.evaluate("localStorage.getItem('uno.v2')") == original
    scores(page, (1, 2, 0))

    new_game.click()
    confirm.click()
    scores(page, (0, 0, 0))
    expect(page.locator("#leader")).to_have_text("Tie")
    page.reload(wait_until="networkidle")
    scores(page, (0, 0, 0))
    print("PASS voice and button reset, Cancel-first focus, Cancel, Escape, Confirm, and reset persistence")
    page.close()


def mobile(browser, errors):
    page = browser.new_page(
        viewport={"width": 360, "height": 780}, color_scheme="light",
        is_mobile=True, has_touch=True, device_scale_factor=1,
    )
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.evaluate("""[...document.querySelectorAll("button")]
        .filter(button => button.getClientRects().length)
        .every(button => button.offsetHeight >= 44 && button.offsetWidth >= 44)""")
    page.get_by_role("button", name="Mic", exact=True).tap()
    for phrase in ("Ammad one", "Ammad one", "Tahir wins"):
        say(page, phrase)
    scores(page, (0, 2, 1))
    page.get_by_role("button", name="New game").tap()
    expect(page.get_by_role("button", name="Cancel")).to_be_focused()
    page.get_by_role("button", name="Cancel").tap()
    page.emulate_media(color_scheme="dark")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(42, 16, 55)"
    page.set_viewport_size({"width": 320, "height": 780})
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    print("PASS 360px light/dark layout, 320px reflow, and 44px touch targets")
    page.close()


FIXTURE = """
    localStorage.setItem("uno.v2", JSON.stringify({
        players: ["Aqib", "Ammad", "Tahir"],
        events: [{ type: "draw", player: "Aqib", n: 6, at: 10 }],
    }));
"""

FX_TEST_MODE = "window.__unoFxTest = true"

FX_TRACKER = """
    window.fxPending = { timers: new Set(), frames: new Set() };
    for (const [schedule, cancel, set] of [
        ["setTimeout", "clearTimeout", fxPending.timers],
        ["requestAnimationFrame", "cancelAnimationFrame", fxPending.frames],
    ]) {
        const enqueue = window[schedule];
        const dequeue = window[cancel];
        window[schedule] = (callback, ...args) => {
            if (!new Error().stack.includes("/fx.js:")) return enqueue(callback, ...args);
            const handle = enqueue((...values) => {
                set.delete(handle);
                callback(...values);
            }, ...args);
            set.add(handle);
            return handle;
        };
        window[cancel] = (handle) => {
            set.delete(handle);
            return dequeue(handle);
        };
    }
"""

CLEAN = """() =>
    !document.querySelector('#effects > *, .fx-rim, .fx-draw-number, .card[style], .draw-count[style], #stack-badge[style]') &&
    !document.getAnimations().some(animation => !(animation instanceof CSSTransition || animation instanceof CSSAnimation)) &&
    fxPending.frames.size === 0 && fxPending.timers.size === 0
"""


def clean(page, *, immediate=True, timeout=5000):
    if immediate:
        assert page.evaluate(CLEAN), page.evaluate("""() => ({
            nodes: document.querySelector('#effects').innerHTML,
            timers: fxPending.timers.size, frames: fxPending.frames.size,
            animations: document.getAnimations().length,
        })""")
    else:
        page.wait_for_function(CLEAN, timeout=timeout)


def stacking(browser, errors):
    page = browser.new_page(
        viewport={"width": 360, "height": 780}, color_scheme="light",
        is_mobile=True, has_touch=True, device_scale_factor=1,
    )
    for script in (FAKES, FX_TRACKER, "if (!localStorage.getItem('uno.v2')) {" + FIXTURE + "}"):
        page.add_init_script(script)
    attach_errors(page, errors)
    load(page)
    mic = page.get_by_role("button", name="Mic", exact=True)
    badge = page.locator("#stack-badge")
    aqib = page.locator('[data-player="Aqib"]')
    aqib_draws = aqib.locator(".draw-count")
    mic.tap()
    for phrase, amount in (("+2", 2), ("Tahir +2", 4), ("+4", 8)):
        say(page, phrase)
        expect(badge).to_have_text(f"Stack +{amount}")
        expect(page.locator(".fx-stack-card")).to_have_count(1)
        if amount == 4:
            expect(page.locator('[data-player="Tahir"] .fx-rim')).to_have_count(1)
        if amount == 8:
            expect(page.locator(".fx-wheel")).to_have_count(1)
            assert page.locator(".fx-stack-number .fx-roll-strip > span").all_text_contents() == [
                "+4", "+5", "+6", "+7", "+8",
            ]
    page.keyboard.press("Tab")
    aqib.focus()
    say(page, "Aqib takes")
    expect(badge).to_be_hidden()
    expect(aqib_draws).to_have_text("drew 14")
    expect(aqib).to_have_accessible_name("Aqib: 0 wins, drew 14. Add a win.")
    expect(aqib).to_be_focused()
    assert aqib.evaluate("button => getComputedStyle(button).outlineStyle") == "solid"
    expect(page.locator("#status")).to_have_text("Aqib draws 8!")
    expect(page.locator("#recent li")).to_have_text(["Aqib drew 8", "Aqib drew 6"])
    expect(page.locator(".fx-flyer")).to_have_count(8)
    expect(aqib.locator(".fx-draw-number")).to_have_attribute("aria-hidden", "true")
    assert [event["n"] for event in page.evaluate('JSON.parse(localStorage.getItem("uno.v2")).events')] == [6, 8]
    assert page.evaluate("testSpeech.spoken") == []
    page.wait_for_function("Boolean(testSpeech.active)")
    clean(page, immediate=False)
    print("PASS +2, named +2, +4, take commits one draw of eight, gives drew 14, retains focus and uses no speech")

    page.reload(wait_until="networkidle")
    scores(page, (0, 0, 0))
    expect(aqib_draws).to_have_text("drew 14")
    mic.tap()
    say(page, "score")
    assert page.evaluate("testSpeech.spoken.at(-1)") == "Aqib 0 wins, drew 14. Ammad 0 wins, drew 0. Tahir 0 wins, drew 0"
    say(page, "undo")
    expect(aqib_draws).to_have_text("drew 6")
    page.reload(wait_until="networkidle")
    expect(aqib_draws).to_have_text("drew 6")
    print("PASS draw persistence, spoken score with draws, draw undo, and reload after undo")

    mic.tap()
    say(page, "Aqib takes")
    expect(page.locator("#status")).to_have_text("No stack to take")
    clean(page)
    print("PASS empty take leaves the saved count and effect resources unchanged")

    say(page, "+4")
    say(page, "Aqib takes")
    old_flyer = page.locator(".fx-flyer").first.element_handle()
    say(page, "+2")
    assert not old_flyer.evaluate("node => node.isConnected")
    expect(aqib_draws).to_have_text("drew 10")
    expect(page.locator(".fx-flyer, .fx-draw-number")).to_have_count(0)
    clean(page, immediate=False)
    say(page, "Aqib takes")
    say(page, "undo")
    expect(aqib_draws).to_have_text("drew 10")
    clean(page)
    print("PASS take interrupted by replacement and undo cleans up while preserving committed counts")

    for _ in range(5):
        say(page, "+4")
        assert page.locator(".fx-stack").count() == 1
        assert page.evaluate("fxPending.frames.size <= 1 && fxPending.timers.size === 0")
    say(page, "cancel")
    clean(page)
    print("PASS five rapid replacements and clear release all temporary resources")

    say(page, "+4")
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("matchMedia('(prefers-reduced-motion: reduce)').matches")
    clean(page, immediate=False, timeout=1500)
    say(page, "+4")
    expect(badge).to_have_text("Stack +8")
    assert page.evaluate("""() => {
        const [cue] = document.getAnimations().filter(a => !(a instanceof CSSTransition || a instanceof CSSAnimation));
        return cue.effect.getTiming().duration === 250 &&
            cue.effect.getKeyframes().every(frame => frame.opacity !== undefined && !frame.transform) &&
            !document.querySelector('#effects > *') && !fxPending.frames.size;
    }""")
    say(page, "Aqib takes")
    expect(aqib_draws).to_have_text("drew 18")
    assert page.evaluate("""() => {
        const [cue] = document.getAnimations().filter(a => !(a instanceof CSSTransition || a instanceof CSSAnimation));
        return cue.effect.getTiming().duration === 250 &&
            cue.effect.getKeyframes().every(frame => frame.opacity !== undefined && !frame.transform) &&
            !document.querySelector('#effects > *, .fx-draw-number') && !fxPending.frames.size;
    }""")
    clean(page, immediate=False)
    print("PASS preference change cancels motion and reduced-motion +4 and take use only 250 ms opacity")

    page.emulate_media(reduced_motion="no-preference")
    say(page, "+4")
    page.locator('[data-player="Tahir"]').tap()
    expect(badge).to_be_hidden()
    clean(page)
    say(page, "+4")
    page.reload(wait_until="networkidle")
    expect(badge).to_be_hidden()
    clean(page)
    mic.tap()
    for phrase in ("plus four", "Tahir takes", "plus two"):
        say(page, phrase)
    page.get_by_role("button", name="New game").tap()
    clean(page)
    page.get_by_role("button", name="Confirm").tap()
    expect(badge).to_be_hidden()
    scores(page, (0, 0, 0))
    expect(page.locator(".draw-count")).to_have_text(["drew 0", "drew 0", "drew 0"])
    print("PASS win, reload, and reset opening clear effect resources and reset confirms scores")
    page.close()


def take_timeline(browser, errors):
    page = browser.new_page(reduced_motion="no-preference")
    for script in (FAKES, FIXTURE, FX_TEST_MODE):
        page.add_init_script(script)
    attach_errors(page, errors)
    load(page)
    page.locator("#mic").click()
    for phrase in ("+2", "+2", "Tahir +4", "Aqib takes"):
        say(page, phrase)

    aqib = page.locator('[data-player="Aqib"]')
    impact = aqib.locator(".fx-draw-number .fx-roll-strip").evaluate(
        "strip => strip.getAnimations()[0].effect.getTiming().delay"
    )
    visible_counts = []
    for ms in (0, 300, impact - 1, impact + 1, impact + 170, impact + 340, impact + 390, 2000):
        page.evaluate("ms => unoFxTest.seek(ms)", ms)
        text = aqib.evaluate("""card => {
            const overlay = card.querySelector(".fx-draw-number");
            if (!overlay || Number(getComputedStyle(overlay).opacity) <= 0.5) {
                const real = card.querySelector(".draw-count");
                return Number(getComputedStyle(real).opacity) > 0.5 ? real.textContent : null;
            }
            const bounds = overlay.getBoundingClientRect();
            const center = (bounds.top + bounds.bottom) / 2;
            return Array.from(overlay.querySelectorAll(".fx-roll-strip > span")).find(row => {
                const {top, bottom} = row.getBoundingClientRect();
                return top <= center && center < bottom;
            })?.textContent;
        }""")
        assert text and text.startswith("drew "), (ms, text)
        visible_counts.append(int(text.removeprefix("drew ")))
        expect(aqib).to_have_accessible_name("Aqib: 0 wins, drew 14. Add a win.")
        if ms == 300:
            expect(page.locator("#stack-badge")).to_be_hidden()
            resources = page.evaluate("unoFxTest.resources()")
            assert resources and page.locator(".fx-flyer").count() == 8
            say(page, "cancel")
            expect(page.locator("#status")).to_have_text("No stack to clear")
            assert page.evaluate("unoFxTest.resources()") == resources
            print("PASS empty-stack cancel preserves the in-flight take and reports No stack to clear")

    assert visible_counts[:3] == [6, 6, 6], visible_counts
    assert visible_counts == sorted(visible_counts) and visible_counts[-1] == 14, visible_counts
    assert page.evaluate("unoFxTest.resources() === undefined")
    print(f"PASS visible take count never decreases {visible_counts}; accessible draw total stays at 14")
    page.close()


def query_does_not_freeze_effects(browser, errors):
    page = browser.new_page(reduced_motion="no-preference")
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    assert page.goto(URL + "?fxtest=1", wait_until="networkidle").ok
    page.locator("#mic").click()
    say(page, "+2")
    card = page.locator(".fx-stack-card")
    expect(card).to_have_count(1)
    page.wait_for_timeout(2000)
    expect(card).to_be_hidden(timeout=100)
    assert page.evaluate("window.unoFxTest === undefined")
    print("PASS ?fxtest=1 alone leaves normal stack animation and cleanup running")
    page.close()


def geometry_and_fallbacks(browser, errors):
    page = browser.new_page(viewport={"width": 320, "height": 400}, device_scale_factor=3)
    for script in (FAKES, FX_TRACKER):
        page.add_init_script(script)
    attach_errors(page, errors)
    load(page)
    page.locator("#mic").click()
    page.evaluate("""() => {
        document.body.style.minHeight = '1200px';
        scrollTo(0, 220);
    }""")
    page.wait_for_function("scrollY === 220")
    say(page, "+4")
    assert page.locator("canvas").evaluate(
        "canvas => canvas.width === 640 && canvas.height === 800 && canvas.getContext('2d').getTransform().a === 2"
    )
    page.set_viewport_size({"width": 326, "height": 400})
    expect(page.locator("canvas")).to_have_attribute("width", "652")
    assert page.locator("canvas").evaluate("canvas => canvas.getContext('2d').getTransform().a === 2")
    source = page.locator("#stack-fan").bounding_box()
    say(page, "Aqib takes")
    assert page.locator(".fx-flyer").first.evaluate(r"""(node, source) => {
        const start = node.getAnimations()[0].effect.getKeyframes()[0].transform;
        const pos = start.match(/^translate\(([^,]+)px, ([^)]+)px\)/);
        return Math.abs(Number(pos[1]) - (source.x + source.width / 2)) < .1 &&
            Math.abs(Number(pos[2]) - (source.y + source.height / 2)) < .1;
    }""", source)
    page.evaluate("scrollTo(0, 0)")
    clean(page, immediate=False, timeout=350)
    expect(page.locator('[data-player="Aqib"] .draw-count')).to_have_text("drew 4")
    say(page, "+4")
    say(page, "Aqib takes")
    expect(page.locator(".fx-flyer")).to_have_count(0)
    expect(page.locator(".fx-draw-number")).to_have_count(0)
    expect(page.locator('[data-player="Aqib"] .fx-rim')).to_have_count(1)
    clean(page, immediate=False)
    page.evaluate("scrollTo(0, 220)")
    page.wait_for_function("scrollY === 220")
    page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
    say(page, "+2")
    say(page, "Aqib takes")
    expect(page.locator(".fx-flyer")).to_have_count(2)
    page.set_viewport_size({"width": 360, "height": 405})
    clean(page, immediate=False, timeout=350)
    say(page, "+2")
    page.evaluate("""() => {
        Object.defineProperty(document, 'hidden', { configurable: true, value: true });
        document.dispatchEvent(new Event('visibilitychange'));
    }""")
    clean(page)
    print("PASS 320px scrolled geometry, DPR cap and transform reset, offscreen cue, scroll, resize and hidden cleanup")
    page.close()

    for script in ("Element.prototype.animate = undefined", "HTMLCanvasElement.prototype.getContext = () => null"):
        page = browser.new_page()
        for init in (script, FAKES, FX_TRACKER):
            page.add_init_script(init)
        attach_errors(page, errors)
        load(page)
        page.locator("#mic").click()
        say(page, "+4")
        expect(page.locator("#stack-badge")).to_have_text("Stack +4")
        expect(page.locator("canvas")).to_have_count(0)
        say(page, "Aqib takes")
        expect(page.locator('[data-player="Aqib"] .draw-count')).to_have_text("drew 4")
        expect(page.locator("#status")).to_have_text("Aqib draws 4!")
        clean(page, immediate=script.startswith("Element"))
        page.close()
    print("PASS unavailable WAAPI or canvas preserves saved scores, static values and live status")


def review_fixes(browser, errors):
    page = browser.new_page(
        viewport={"width": 360, "height": 780}, color_scheme="light",
        is_mobile=True, has_touch=True, device_scale_factor=1,
    )
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    page.get_by_role("button", name="Mic", exact=True).tap()
    badge = page.locator("#stack-badge")
    status = page.locator("#status")
    expect(page.locator(".status")).to_have_attribute("aria-live", "polite")
    say(page, "Ammad one")
    say(page, "Ammad wild draw four")
    expect(badge).to_be_visible()
    expect(badge).to_have_text("Stack +4")
    expect(page.locator(".fx-wheel")).to_have_count(1)
    expect(page.locator('[data-player="Ammad"] .fx-rim')).to_have_count(1)
    say(page, "cancel")
    expect(status).to_have_text("Stack cleared")
    print("PASS named wild draw four shows the +4 wild overlay and Stack +4 badge")

    saved_score = page.evaluate('localStorage.getItem("uno.v2")')
    say(page, "plus two")
    expect(badge).to_have_text("Stack +2")
    say(page, "undo")
    expect(status).to_have_text("Stack cleared")
    expect(badge).to_be_hidden()
    expect(page.locator("#effects > *")).to_have_count(0)
    expect(page.locator("#recent li")).to_have_text(["Ammad won"])
    assert page.evaluate('localStorage.getItem("uno.v2")') == saved_score
    say(page, "undo")
    expect(status).to_have_text("Undid the last win. Ammad: 0 wins")
    scores(page, (0, 0, 0))
    assert page.evaluate('JSON.parse(localStorage.getItem("uno.v2")).events') == []
    print("PASS first voice undo clears the stack and preserves saved events, second undo removes the event")

    say(page, "plus two")
    undo = page.get_by_role("button", name="Undo")
    undo.focus()
    page.keyboard.press("Space")
    expect(status).to_have_text("Stack cleared")
    expect(badge).to_be_hidden()
    expect(undo).to_be_focused()
    print("PASS keyboard activation of Undo clears a stack with no events and retains focus")

    for phrase in ("stop", "cancel"):
        say(page, phrase)
        expect(status).to_have_text("No stack to clear")
    print("PASS stop and cancel report No stack to clear on an empty stack")
    page.close()


def expiry(browser, errors):
    page = browser.new_page()
    page.clock.install()
    page.add_init_script(FAKES)
    page.add_init_script(FX_TRACKER)
    attach_errors(page, errors)
    load(page)
    page.get_by_role("button", name="Mic", exact=True).click()
    say(page, "plus two")
    page.clock.fast_forward(60000)
    say(page, "plus four")
    page.clock.fast_forward(60000)
    expect(page.locator("#stack-badge")).to_have_text("Stack +6")
    page.clock.fast_forward(60000)
    expect(page.locator("#stack-badge")).to_be_hidden()
    expect(page.locator("#status")).to_have_text("Stack expired")
    clean(page)
    print("PASS stack expiry uses two minutes from the latest contribution and releases effect resources")
    page.close()


def fallbacks(browser, errors):
    page = browser.new_page()
    page.add_init_script(FAKES)
    page.add_init_script("""
        window.webkitSpeechRecognition = undefined;
        localStorage.setItem("uno.v2", "{broken");
    """)
    attach_errors(page, errors)
    load(page)
    scores(page, (0, 0, 0))
    expect(page.locator("#storage-note")).to_contain_text("Saved scores are invalid")
    assert page.evaluate('localStorage.getItem("uno.v2")') == "{broken"
    page.reload(wait_until="networkidle")
    assert page.evaluate('localStorage.getItem("uno.v2")') == "{broken"
    assert page.evaluate('Object.keys(localStorage).filter(key => key.startsWith("uno.v2.bad.")).map(key => localStorage.getItem(key))') == ["{broken"]
    page.locator('[data-player="Tahir"]').click()
    scores(page, (0, 0, 1))
    assert page.evaluate('JSON.parse(localStorage.getItem("uno.v2")).events[0].player') == "Tahir"
    page.evaluate("""() => { Storage.prototype.setItem = () => { throw new Error("Storage blocked"); }; }""")
    page.locator('[data-player="Ammad"]').click()
    scores(page, (0, 1, 1))
    expect(page.locator("#storage-note")).to_have_text("Not saved")
    print("PASS malformed v2 storage backed up once across reload, and failed save retains in-memory wins")
    page.close()

    page = browser.new_page()
    page.add_init_script("window.SpeechRecognition = window.webkitSpeechRecognition = undefined")
    attach_errors(page, errors)
    load(page)
    expect(page.locator("#mic")).to_be_hidden()
    expect(page.locator("#voice-note")).to_contain_text("You can still tap")
    page.keyboard.press("Tab")
    aqib = page.get_by_role("button", name="Aqib: 0 wins, drew 0. Add a win.")
    expect(aqib).to_be_focused()
    assert aqib.evaluate("(button) => getComputedStyle(button).outlineStyle") == "solid"
    page.keyboard.press("Space")
    scores(page, (1, 0, 0))
    print("PASS unavailable microphone, visible keyboard focus, and keyboard scoring")
    page.close()


def migration(browser, errors):
    page = browser.new_page()
    page.add_init_script(FAKES)
    page.add_init_script("""
        window.legacyScores = JSON.stringify({
            players: ["Aqib", "Ammad", "Tahir"], wins: [{ player: "Ammad", at: 10 }],
        });
        localStorage.setItem("uno.v1", legacyScores);
    """)
    attach_errors(page, errors)
    load(page)
    scores(page, (0, 1, 0))
    assert page.evaluate('localStorage.getItem("uno.v1") === legacyScores')
    assert page.evaluate('JSON.parse(localStorage.getItem("uno.v2")).events') == [
        {"type": "win", "player": "Ammad", "at": 10},
    ]
    confirm_reset(page)
    expect(page.locator("#past .past-day-result")).to_have_text("Ammad won the day")
    page.reload(wait_until="networkidle")
    scores(page, (0, 0, 0))
    assert page.evaluate("JSON.parse(localStorage.getItem('uno.v2')).past[0].wins.Ammad") == 1
    assert page.evaluate("localStorage.getItem('uno.v1') === legacyScores")
    print("PASS v1 wins migrate to v2, archive on first reset and stay archived through reload")
    page.close()


def manifest(browser, errors):
    page = browser.new_page()
    attach_errors(page, errors)
    load(page)
    details = page.evaluate("""async () => {
        const manifestURL = document.querySelector('link[rel=manifest]').href;
        const manifest = await (await fetch(manifestURL)).json();
        const iconSizes = await Promise.all(manifest.icons.map(async ({src}) => {
            const img = new Image();
            img.src = new URL(src, manifestURL);
            await img.decode();
            return [img.naturalWidth, img.naturalHeight];
        }));
        const appleIcon = new Image();
        appleIcon.src = document.querySelector('link[rel=apple-touch-icon]').href;
        await appleIcon.decode();
        return {
            manifest, iconSizes, appleWidth: appleIcon.naturalWidth,
            start: new URL(manifest.start_url, manifestURL).href,
            scope: new URL(manifest.scope, manifestURL).href,
        };
    }""")
    assert details["iconSizes"] == [[192, 192], [512, 512]]
    assert details["appleWidth"] == 192
    assert details["start"] == details["scope"] == URL
    assert details["manifest"]["display"] == "standalone"
    assert details["manifest"]["id"] == "/uno-tracker/"
    assert details["manifest"]["name"] == details["manifest"]["short_name"] == "Stack Up"
    print("PASS manifest start and scope resolution, PNG sizes, and Apple touch icon")
    page.close()




def confirm_reset(page):
    page.locator("#new-game").click()
    page.get_by_role("button", name="Confirm").click()


def archive_and_failed_reset(browser, errors):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.clock.install()
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    page.locator('[data-player="Aqib"]').click()
    page.locator("#mic").click()
    say(page, "plus four")
    expect(page.locator("#stack-badge")).to_have_text("Stack +4")
    raw = page.evaluate("localStorage.getItem('uno.v2')")
    page.clock.fast_forward(65000)
    page.evaluate("""() => {
        window.realSetItem = Storage.prototype.setItem;
        Storage.prototype.setItem = () => { throw new Error("Storage full"); };
    }""")
    confirm_reset(page)
    expect(page.locator("#status")).to_have_text("Couldn’t start a new game. Scores not saved.")
    assert page.evaluate("localStorage.getItem('uno.v2')") == raw
    scores(page, (1, 0, 0))
    expect(page.locator("#stack-badge")).to_have_text("Stack +4")
    page.clock.fast_forward(53000)
    expect(page.locator("#stack-badge")).to_have_text("Stack +4")
    page.clock.fast_forward(2500)
    expect(page.locator("#stack-badge")).to_be_hidden()
    expect(page.locator("#status")).to_have_text("Stack expired")
    page.evaluate("() => { Storage.prototype.setItem = window.realSetItem; }")
    say(page, "plus two")
    confirm_reset(page)
    expect(page.locator("#status")).to_have_text("New game started.")
    expect(page.locator("#stack-badge")).to_be_hidden()
    expect(page.locator("#past > li")).to_have_count(1)
    scores(page, (0, 0, 0))
    page.locator('[data-player="Tahir"]').click()
    page.clock.fast_forward(121000)
    expect(page.locator("#status")).to_have_text("Tahir: 1 win")
    page.locator("#undo").click()
    scores(page, (0, 0, 0))
    page.reload(wait_until="networkidle")
    expect(page.locator("#past > li")).to_have_count(1)
    expect(page.locator("#past .past-day-result")).to_have_text("Aqib won the day")
    page.set_viewport_size({"width": 320, "height": 844})
    link = page.get_by_role("link", name="Past days")
    link.press("Enter")
    expect(page.locator("#history")).to_be_focused()
    expect(page.locator("#past details, #game-number")).to_have_count(0)
    expect(page.locator(".past-day-line")).to_contain_text("· Aqib 1 · Ammad 0 · Tahir 0")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.locator("#mic").click()
    say(page, "plus four")
    confirm_reset(page)
    expect(page.locator("#stack-badge")).to_be_hidden()
    expect(page.locator("#past > li")).to_have_count(1)
    print("PASS failed reset preserves scores and original stack expiry; retry archives once, Undo stays local, archive reflows at 320px")
    print("PASS empty reset clears a pending stack without creating an archive")
    page.close()


def multiple_pages(browser, errors):
    context = browser.new_context()
    a, b = context.new_page(), context.new_page()
    b.add_init_script(FAKES)
    b.add_init_script("""window.addEventListener("storage", event => {
        if (window.holdStorageEvent) event.stopImmediatePropagation();
    }, true)""")
    attach_errors(a, errors)
    attach_errors(b, errors)
    load(a)
    load(b)
    b.locator("#mic").click()
    say(b, "plus two")
    a.locator('[data-player="Aqib"]').click()
    scores(b, (1, 0, 0))
    expect(b.locator("#stack-badge")).to_have_text("Stack +2")
    b.evaluate("window.holdStorageEvent = true")
    a.locator('[data-player="Ammad"]').click()
    b.locator('[data-player="Tahir"]').click()
    expect(b.locator("#status")).to_have_text("Scores changed in another window. Try again.")
    scores(b, (1, 1, 0))
    expect(b.locator("#stack-badge")).to_have_text("Stack +2")
    assert b.evaluate("JSON.parse(localStorage.getItem('uno.v2')).events.map(e => e.player)") == ["Aqib", "Ammad"]
    b.evaluate("window.holdStorageEvent = false")
    confirm_reset(a)
    expect(b.locator("#past > li")).to_have_count(1)
    expect(b.locator("#past .past-day-result")).to_have_text("Tie")
    scores(b, (0, 0, 0))
    expect(b.locator("#stack-badge")).to_have_text("Stack +2")
    print("PASS two tabs synchronize scores and archives while preserving a local stack; a stale action is refused")
    context.close()


def corrupt_past(browser, errors):
    page = browser.new_page()
    page.add_init_script("""if (!localStorage.getItem('uno.v2')) {
        localStorage.setItem('uno.v2', '{"players":["Aqib","Ammad","Tahir"],"events":[{"type":"win","player":"Tahir","at":10}],"past":{ "bad": [1, 2] }}');
    }""")
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    scores(page, (0, 0, 1))
    note = page.locator("#history-note")
    expect(note).to_have_text("Past days can’t be read. They are kept as they were.")
    expect(note).to_have_attribute("role", "status")
    assert note.evaluate("node => !node.closest('[aria-atomic=true]')")
    expect(page.locator("#past")).to_be_hidden()
    page.locator('[data-player="Aqib"]').click()
    expect(note).to_be_visible()
    raw = page.evaluate("localStorage.getItem('uno.v2')")
    assert '"past":{ "bad": [1, 2] }' in raw
    page.evaluate("""() => {
        window.realSetItem = Storage.prototype.setItem;
        Storage.prototype.setItem = function (key, value) {
            if (key.startsWith("uno.v2.bad.")) throw new Error("Backup blocked");
            return window.realSetItem.call(this, key, value);
        };
    }""")
    confirm_reset(page)
    expect(page.locator("#status")).to_have_text("Couldn’t back up past days. New game not started.")
    scores(page, (1, 0, 1))
    assert page.evaluate("localStorage.getItem('uno.v2')") == raw
    page.evaluate("() => { Storage.prototype.setItem = window.realSetItem; }")
    confirm_reset(page)
    expect(note).to_be_hidden()
    expect(page.locator("#past > li")).to_have_count(2)
    expect(page.locator("#past .past-day-result")).to_have_text(["Aqib won the day", "Tahir won the day"])
    expect(page.locator("#status")).to_have_text("New game started. Old past days were backed up.")
    assert page.evaluate("""Object.keys(localStorage).filter(key => key.startsWith('uno.v2.bad.'))
        .map(key => localStorage.getItem(key))""") == [raw]
    print("PASS corrupt archive stays byte-identical across saves; blocked backup refuses reset and recovery keeps the original")
    page.close()


def unsaved_tab_replacement(browser, errors):
    context = browser.new_context()
    a, b = context.new_page(), context.new_page()
    for page in (a, b):
        page.add_init_script(FAKES)
        attach_errors(page, errors)
        load(page)
    b.evaluate("""() => {
        Storage.prototype.setItem = () => { throw new Error("Storage full"); };
    }""")
    b.locator('[data-player="Aqib"]').click()
    scores(b, (1, 0, 0))
    expect(b.locator("#storage-note")).to_have_text("Not saved")
    a.locator('[data-player="Ammad"]').click()
    scores(b, (0, 1, 0))
    expect(b.locator("#status")).to_have_text("Scores changed in another window. Unsaved changes here were dropped.")
    expect(b.locator("#storage-note")).to_have_text("")
    b.locator('[data-player="Aqib"]').click()
    b.locator("#undo").click()
    scores(b, (0, 1, 0))
    a.locator('[data-player="Tahir"]').click()
    scores(b, (0, 1, 1))
    expect(b.locator("#status")).to_have_text("Undid the last win. Aqib: 0 wins")
    print("PASS a storage event reports dropped unsaved scores and keeps feedback for an already undone change")
    context.close()


def past_day_migration(browser, errors):
    page = browser.new_page(timezone_id="Asia/Karachi", viewport={"width": 320, "height": 844})
    page.add_init_script(FAKES)
    page.add_init_script("""if (localStorage.getItem("uno.v2") === null) {
        const players = ["Aqib", "Ammad", "Tahir"];
        const late = Date.UTC(2026, 11, 8, 18, 59);
        const early = Date.UTC(2026, 11, 8, 19, 1);
        const win = (player, at) => ({ type: "win", player, at });
        const events = [win("Ammad", late), win("Aqib", early), { type: "draw", player: "Tahir", n: 8, at: late }];
        const past = [{ endedAt: early, events: [win("Aqib", late), win("Tahir", early), win("Aqib", early)] }];
        localStorage.setItem("uno.v2", JSON.stringify({players, events, past}));
    }""")
    attach_errors(page, errors)
    load(page)
    scores(page, (1, 1, 0))
    expect(page.locator('[data-player="Tahir"] .draw-count')).to_have_text("drew 8")
    assert page.evaluate("JSON.parse(localStorage.getItem('uno.v2')).past") == [
        {"day": "2026-12-08", "wins": {"Aqib": 1, "Ammad": 0, "Tahir": 0}},
        {"day": "2026-12-09", "wins": {"Aqib": 1, "Ammad": 0, "Tahir": 1}},
    ]
    confirm_reset(page)
    scores(page, (0, 0, 0))
    expect(page.locator("#past .past-day-line")).to_have_text([
        "Wed 9 Dec · Aqib 2 · Tahir 1 · Ammad 0",
        "Tue 8 Dec · Aqib 1 · Ammad 1 · Tahir 0",
    ])
    expect(page.locator("#past .past-day-result")).to_have_text(["Aqib won the day", "Tie"])
    expect(page.locator("#past-preview time")).to_have_text(["9 Dec", "8 Dec"])
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    print("PASS legacy per-game history migrates on load; reset adds wins by local midnight and renders ranked Past days")
    page.close()


def past_days_strip_and_ranking(browser, errors):
    page = browser.new_page(viewport={"width": 320, "height": 844})
    page.add_init_script("""{
        const players = ["Aqib", "Ammad", "Tahir"];
        const past = [
            { day: "2026-12-06", wins: { Aqib: 2, Ammad: 3, Tahir: 1 } },
            { day: "2026-12-08", wins: { Aqib: 2, Ammad: 4, Tahir: 2 } },
            { day: "2026-12-05", wins: { Aqib: 1, Ammad: 0, Tahir: 2 } },
            { day: "2026-12-07", wins: { Aqib: 4, Ammad: 4, Tahir: 1 } },
        ];
        localStorage.setItem("uno.v2", JSON.stringify({ players, events: [], past }));
    }""")
    attach_errors(page, errors)
    load(page)
    preview = page.locator("#past-preview")
    expect(preview.locator("time")).to_have_text(["8 Dec", "7 Dec", "6 Dec"])
    assert preview.text_content() == "8 Dec · 7 Dec · 6 Dec"
    expect(page.get_by_role("link", name="Past days")).to_have_accessible_description("8 Dec · 7 Dec · 6 Dec")
    rows = page.locator("#past > li")
    expect(rows).to_have_count(4)
    expect(rows.nth(0).locator("strong")).to_have_text("Ammad 4")
    expect(rows.nth(0).locator(".past-day-result")).to_have_text("Ammad won the day")
    expect(rows.nth(1).locator("strong")).to_have_count(0)
    expect(rows.nth(1).locator(".past-day-result")).to_have_text("Tie")
    assert rows.evaluate_all("""rows => rows.every(row => {
        const scores = row.querySelector(".past-day-line").getBoundingClientRect();
        const result = row.querySelector(".past-day-result").getBoundingClientRect();
        return row.childNodes.length === 2 && result.top >= scores.bottom && result.left === scores.left;
    })""")
    print("PASS the strip shows the three newest of four dates; a single leader stands out through a tie for second")
    page.close()


def reset_archive_range_error(browser, errors):
    page = browser.new_page(timezone_id="UTC")
    page.add_init_script("""{
        const players = ["Aqib", "Ammad", "Tahir"];
        const events = [{ type: "win", player: "Aqib", at: Date.UTC(2026, 11, 8, 12) }];
        const past = [{ day: "2026-12-08", wins: { Aqib: Number.MAX_SAFE_INTEGER, Ammad: 0, Tahir: 0 } }];
        localStorage.setItem("uno.v2", JSON.stringify({ players, events, past }));
    }""")
    attach_errors(page, errors)
    load(page)
    raw = page.evaluate("localStorage.getItem('uno.v2')")
    confirm_reset(page)
    expect(page.locator("#status")).to_have_text("Couldn’t start a new game. Scores are still saved.")
    scores(page, (1, 0, 0))
    assert page.evaluate("localStorage.getItem('uno.v2')") == raw
    print("PASS an archive range error reports that scores are still saved and preserves the record")

    page.evaluate("""() => {
        window.realSetItem = Storage.prototype.setItem;
        Storage.prototype.setItem = () => { throw new Error("Storage full"); };
    }""")
    page.locator('[data-player="Ammad"]').click()
    expect(page.locator("#storage-note")).to_have_text("Not saved")
    page.evaluate("() => { Storage.prototype.setItem = window.realSetItem; }")
    confirm_reset(page)
    expect(page.locator("#status")).to_have_text("Couldn’t start a new game. Scores not saved.")
    expect(page.locator("#storage-note")).to_have_text("Not saved")
    scores(page, (1, 1, 0))
    assert page.evaluate("localStorage.getItem('uno.v2')") == raw
    print("PASS an archive range error reports unsaved scores and preserves both in-memory wins and the saved record")
    page.close()


def large_history(browser, errors):
    page = browser.new_page(timezone_id="UTC")
    page.add_init_script("""{
        const players = ["Aqib", "Ammad", "Tahir"];
        const past = Array.from({length: 50}, (_, game) => {
            const start = Date.UTC(2026, 8, 1 + game, 12);
            return {
                endedAt: start + 600000,
                events: Array.from({length: 200}, (_, i) => ({
                    player: players[i % 3], type: i % 2 ? "win" : "draw", at: start + i * 1000, ...(i % 2 ? {} : {n: 4}),
                })),
            };
        });
        const raw = JSON.stringify({players, events: [], past});
        localStorage.setItem("uno.v2", raw);
        window.legacyHistoryBytes = new TextEncoder().encode(raw).length;
        document.addEventListener("DOMContentLoaded", () => {
            requestAnimationFrame(() => requestAnimationFrame(() => { window.historyPaint = performance.now(); }));
        });
    }""")
    attach_errors(page, errors)
    assert page.goto(URL, wait_until="domcontentloaded").ok
    page.wait_for_function("Number.isFinite(window.historyPaint)")
    ms, original_size, data = page.evaluate("""[
        window.historyPaint, window.legacyHistoryBytes, JSON.parse(localStorage.getItem('uno.v2')).past
    ]""")
    assert len(data) == page.locator("#past > li").count() == 30
    assert page.locator("#past details").count() == 0
    assert all(sum(day["wins"].values()) == 100 for day in data)
    print(f"{'PASS' if ms < 200 else 'FAIL'} 50×200 legacy events ({original_size:,} bytes) migrated to 30 daily summaries in {ms:.1f}ms")
    assert ms < 200, ms
    page.close()


def art_fallback(browser):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.route("**/assets/cards/*.webp", lambda route: route.abort())
    page.add_init_script(FAKES)
    load(page)
    aqib = page.locator('[data-player="Aqib"]')
    assert aqib.evaluate("node => getComputedStyle(node).backgroundColor") == "rgb(255, 90, 31)"
    assert aqib.locator("img").evaluate("img => img.complete && img.naturalWidth === 0")
    page.locator("#mic").click()
    say(page, "plus four")
    expect(page.locator("#stack-badge")).to_have_text("Stack +4")
    hint = page.locator(".stack-playing-card")
    assert hint.evaluate("node => getComputedStyle(node).backgroundColor") == "rgb(255, 210, 63)"
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    print("PASS missing card images fall back to the plain card palette with live score and stack text")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        print(f"Edge {browser.version}, {URL}")
        errors = []
        voice_alternatives(browser, errors)
        desktop(browser, errors)
        mobile(browser, errors)
        stacking(browser, errors)
        take_timeline(browser, errors)
        query_does_not_freeze_effects(browser, errors)
        geometry_and_fallbacks(browser, errors)
        review_fixes(browser, errors)
        expiry(browser, errors)
        fallbacks(browser, errors)
        migration(browser, errors)
        manifest(browser, errors)
        archive_and_failed_reset(browser, errors)
        multiple_pages(browser, errors)
        unsaved_tab_replacement(browser, errors)
        corrupt_past(browser, errors)
        past_day_migration(browser, errors)
        past_days_strip_and_ranking(browser, errors)
        reset_archive_range_error(browser, errors)
        large_history(browser, errors)
        art_fallback(browser)
        assert not errors, errors
        print("PASS no browser console errors")
        browser.close()
