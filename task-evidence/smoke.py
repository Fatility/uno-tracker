"""Run against the local HEAD server with installed Playwright and Edge."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parent
SCREENS = Path(os.environ.get("UNO_ROUND2_SCREENS", ROOT / "screens/round2"))
ROUND3_SCREENS = ROOT / "screens/round3"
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
    page.evaluate("""phrase => {
        const session = testSpeech.active;
        session.onresult({
            resultIndex: 0,
            results: [{0: {transcript: phrase}, isFinal: true}],
        });
        session.abort();
    }""", phrase)


def scores(page, expected):
    for player, count in zip(("Aqib", "Ammad", "Tahir"), expected, strict=True):
        expect(page.locator(f'[data-player="{player}"] .count')).to_have_text(str(count))


def attach_errors(page, errors):
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)


def load(page):
    assert page.goto(URL, wait_until="networkidle").ok
    expect(page.get_by_role("heading", name="UNO Tracker")).to_be_visible()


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
    expect(page.locator("#status")).to_have_text(scoreboard)
    assert page.evaluate("testSpeech.spoken.at(-1)") == scoreboard
    say(page, "Ammad one Ammad one")
    expect(page.locator("#status")).to_have_text("Didn’t catch that")
    assert page.evaluate("testSpeech.spoken.at(-1)") == "Didn’t catch that"
    scores(page, (0, 2, 1))
    print("PASS score command and unrecognized phrase feedback")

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
    cancel.click()
    expect(dialog).not_to_be_visible()
    page.wait_for_function("Boolean(testSpeech.active)")
    scores(page, (1, 2, 0))

    new_game.click()
    expect(cancel).to_be_focused()
    page.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()
    expect(new_game).to_be_focused()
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
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(24, 23, 21)"
    page.set_viewport_size({"width": 320, "height": 780})
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    print("PASS 360px light/dark layout, 320px reflow, and 44px touch targets")
    page.close()


def stacking(browser, errors):
    page = browser.new_page(
        viewport={"width": 360, "height": 780}, color_scheme="light",
        is_mobile=True, has_touch=True, device_scale_factor=1,
    )
    page.add_init_script(FAKES)
    attach_errors(page, errors)
    load(page)
    mic = page.get_by_role("button", name="Mic", exact=True)
    badge = page.locator("#stack-badge")
    aqib_draws = page.locator('[data-player="Aqib"] .draw-count')
    mic.tap()
    say(page, "Ammad one")
    for phrase, amount in (("plus two", 2), ("Tahir plus two", 4)):
        say(page, phrase)
        expect(badge).to_have_text(f"Stack +{amount}")
        expect(page.locator(".stack-card")).to_have_text(f"+{amount}")
    expect(page.locator('[data-player="Tahir"]')).to_have_class("card is-shaking")
    page.wait_for_function('getComputedStyle(document.querySelector(".stack-overlay")).opacity === "1"')
    page.screenshot(path=SCREENS / "01-stack-plus-four.png")
    expect(page.locator(".stack-overlay")).to_have_count(0)
    expect(badge).to_be_visible()
    page.screenshot(path=SCREENS / "02-stack-badge.png")

    say(page, "Aqib takes")
    hit = page.locator('[data-player="Aqib"] .draw-hit')
    expect(hit).to_have_text("Aqib draws 4!")
    page.wait_for_function('getComputedStyle(document.querySelector(".draw-hit")).opacity === "1"')
    page.screenshot(path=SCREENS / "03-take-hit.png")
    expect(page.locator("#status")).to_have_text("Aqib draws 4!")
    expect(badge).to_be_hidden()
    scores(page, (0, 1, 0))
    expect(aqib_draws).to_have_text("drew 4")
    expect(page.locator("#recent li")).to_have_text(["Aqib drew 4", "Ammad won"])
    assert page.evaluate("testSpeech.spoken") == ["Ammad: 1 win"]
    page.wait_for_function("Boolean(testSpeech.active)")
    expect(hit).to_have_count(0)
    page.screenshot(path=SCREENS / "04-draw-counts.png")
    page.emulate_media(color_scheme="dark")
    page.screenshot(path=SCREENS / "05-dark-mode.png")
    print("PASS requested stack-to-draw sequence, live mic, no effect speech, and five 360x780 captures")

    page.reload(wait_until="networkidle")
    scores(page, (0, 1, 0))
    expect(aqib_draws).to_have_text("drew 4")
    mic.tap()
    say(page, "score")
    assert page.evaluate("testSpeech.spoken.at(-1)") == "Aqib 0 wins, drew 4. Ammad 1 win, drew 0. Tahir 0 wins, drew 0"
    say(page, "undo")
    expect(aqib_draws).to_have_text("drew 0")
    page.reload(wait_until="networkidle")
    scores(page, (0, 1, 0))
    expect(aqib_draws).to_have_text("drew 0")
    print("PASS draw persistence, spoken score with draws, draw undo, and reload after undo")

    mic.tap()
    say(page, "Aqib takes")
    expect(page.locator("#status")).to_have_text("No stack to take")
    page.emulate_media(reduced_motion="reduce")
    say(page, "wild draw four")
    assert page.locator(".stack-card").evaluate("""card =>
        getComputedStyle(card).animationName === "none" &&
        getComputedStyle(card).transform === "none" &&
        getComputedStyle(card.parentElement).animationDuration === "0.25s" &&
        getComputedStyle(card).backgroundImage.startsWith("conic-gradient")""")
    say(page, "cancel")
    expect(badge).to_be_hidden()
    expect(page.locator(".stack-overlay")).to_have_count(0)
    say(page, "plus two")
    page.locator('[data-player="Tahir"]').tap()
    expect(badge).to_be_hidden()
    say(page, "+4")
    page.reload(wait_until="networkidle")
    expect(badge).to_be_hidden()
    mic.tap()
    for phrase in ("plus four", "Tahir takes", "plus two"):
        say(page, phrase)
    page.get_by_role("button", name="New game").tap()
    page.get_by_role("button", name="Confirm").tap()
    expect(badge).to_be_hidden()
    scores(page, (0, 0, 0))
    expect(page.locator(".draw-count")).to_have_text(["drew 0", "drew 0", "drew 0"])
    print("PASS wild styling, reduced-motion fade, empty take, and stack reset by cancel, win, reload and new game")
    page.close()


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
    expect(page.locator(".stack-card.wild")).to_have_text("+4")
    expect(page.locator('[data-player="Ammad"]')).to_have_class("card is-shaking")
    page.wait_for_function('getComputedStyle(document.querySelector(".stack-overlay")).opacity === "1"')
    page.screenshot(path=ROUND3_SCREENS / "01-named-wild-four.png")
    say(page, "cancel")
    expect(status).to_have_text("Stack cleared")
    print("PASS named wild draw four shows the +4 wild overlay and Stack +4 badge")

    saved_score = page.evaluate('localStorage.getItem("uno.v2")')
    say(page, "plus two")
    expect(badge).to_have_text("Stack +2")
    say(page, "undo")
    expect(status).to_have_text("Stack cleared")
    expect(badge).to_be_hidden()
    expect(page.locator(".stack-overlay")).to_have_count(0)
    expect(page.locator("#recent li")).to_have_text(["Ammad won"])
    assert page.evaluate('localStorage.getItem("uno.v2")') == saved_score
    page.screenshot(path=ROUND3_SCREENS / "02-undo-cleared-stack.png")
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
    print("PASS stack expiry uses two minutes from the latest contribution")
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
    page.get_by_role("button", name="Undo").click()
    page.reload(wait_until="networkidle")
    scores(page, (0, 0, 0))
    print("PASS v1 wins migrate to v2, and undo does not restore the legacy win on reload")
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
    print("PASS manifest start and scope resolution, PNG sizes, and Apple touch icon")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        print(f"Edge {browser.version}, {URL}")
        errors = []
        desktop(browser, errors)
        mobile(browser, errors)
        stacking(browser, errors)
        review_fixes(browser, errors)
        expiry(browser, errors)
        fallbacks(browser, errors)
        migration(browser, errors)
        manifest(browser, errors)
        assert not errors, errors
        print("PASS no browser console errors")
        browser.close()
