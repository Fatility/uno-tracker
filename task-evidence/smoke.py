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
    expect(page.locator("#recent li")).to_have_text(["Tahir", "Ammad", "Ammad"])
    assert page.evaluate("testSpeech.spoken") == ["Ammad: 1 win", "Ammad: 2 wins", "Tahir: 1 win"]
    print("PASS desktop voice scoring, leader, recent wins, and spoken feedback")

    say(page, "score")
    expect(page.locator("#status")).to_have_text("Aqib: 0 wins. Ammad: 2 wins. Tahir: 1 win")
    assert page.evaluate("testSpeech.spoken.at(-1)") == "Aqib: 0 wins. Ammad: 2 wins. Tahir: 1 win"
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
    page.screenshot(path=ROOT / "screens/01-initial.png")
    page.get_by_role("button", name="Mic", exact=True).tap()
    for phrase in ("Ammad one", "Ammad one", "Tahir wins"):
        say(page, phrase)
    scores(page, (0, 2, 1))
    page.wait_for_timeout(400)  # Let the browser's touch highlight fade before capture.
    page.screenshot(path=ROOT / "screens/02-after-wins.png")
    page.get_by_role("button", name="New game").tap()
    expect(page.get_by_role("button", name="Cancel")).to_be_focused()
    page.wait_for_timeout(400)
    page.screenshot(path=ROOT / "screens/03-dialog-open.png")
    page.get_by_role("button", name="Cancel").tap()
    page.emulate_media(color_scheme="dark")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(24, 23, 21)"
    page.screenshot(path=ROOT / "screens/04-dark-mode.png")
    page.set_viewport_size({"width": 320, "height": 780})
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    print("PASS 360px light/dark layout, 320px reflow, 44px touch targets, and four 360x780 captures")
    page.close()


def fallbacks(browser, errors):
    page = browser.new_page()
    page.add_init_script(FAKES)
    page.add_init_script("""
        window.webkitSpeechRecognition = undefined;
        localStorage.setItem("uno.v1", "{broken");
    """)
    attach_errors(page, errors)
    load(page)
    scores(page, (0, 0, 0))
    expect(page.locator("#storage-note")).to_contain_text("Saved scores are invalid")
    assert page.evaluate('localStorage.getItem("uno.v1")') == "{broken"
    page.locator('[data-player="Tahir"]').click()
    scores(page, (0, 0, 1))
    assert page.evaluate('JSON.parse(localStorage.getItem("uno.v1")).wins[0].player') == "Tahir"
    page.evaluate("""() => { Storage.prototype.setItem = () => { throw new Error("Storage blocked"); }; }""")
    page.locator('[data-player="Ammad"]').click()
    scores(page, (0, 1, 1))
    expect(page.locator("#storage-note")).to_have_text("Not saved")
    print("PASS malformed storage kept until new action, and failed save retains in-memory wins")
    page.close()

    page = browser.new_page()
    page.add_init_script("window.SpeechRecognition = window.webkitSpeechRecognition = undefined")
    attach_errors(page, errors)
    load(page)
    expect(page.locator("#mic")).to_be_hidden()
    expect(page.locator("#voice-note")).to_contain_text("You can still tap")
    page.keyboard.press("Tab")
    aqib = page.get_by_role("button", name="Aqib: 0 wins. Add a win.")
    expect(aqib).to_be_focused()
    assert aqib.evaluate("(button) => getComputedStyle(button).outlineStyle") == "solid"
    page.keyboard.press("Space")
    scores(page, (1, 0, 0))
    print("PASS unavailable microphone, visible keyboard focus, and keyboard scoring")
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


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    print(f"Edge {browser.version}, {URL}")
    errors = []
    desktop(browser, errors)
    mobile(browser, errors)
    fallbacks(browser, errors)
    manifest(browser, errors)
    assert not errors, errors
    print("PASS no browser console errors")
    browser.close()
