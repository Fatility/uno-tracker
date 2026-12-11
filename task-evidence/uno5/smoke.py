"""Exercise UNO-5 and capture the same fixture on both local review servers."""

from argparse import ArgumentParser
import os
from pathlib import Path
import sys
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from smoke import FAKES, attach_errors, say, scores

BASE = "http://127.0.0.1:8001/"
HEAD = os.environ.get("UNO_TEST_URL", "http://127.0.0.1:8002/")
PHRASE = "a keeb one"
KEY = "uno.aliases.v1"
FIXTURE = (ROOT.parent / "uno4" / "fixture.js").read_text(encoding="utf-8")
VOICE = FAKES.replace(
    "testSpeech.spoken.push(utterance.text);",
    "testSpeech.spoken.push(utterance.text); testSpeech.lastLanguage = utterance.lang;",
)


def open_app(context, url=HEAD):
    page = context.new_page()
    assert page.goto(url, wait_until="networkidle").ok
    return page


def mic(page):
    return page.get_by_role("button", name="Mic", exact=True)


def correction(page, player="Aqib"):
    return page.get_by_role("button", name=f"That was {player}", exact=True)


def forget(page):
    return page.get_by_role("button", name="Forget learned names")


def aliases(page):
    return page.evaluate("(key) => JSON.parse(localStorage.getItem(key))", KEY)


def assert_miss(page, transcripts=PHRASE):
    status = page.locator("#status")
    previous_status = status.text_content()
    spoken = page.evaluate("testSpeech.spoken")
    say(page, transcripts)
    phrase = transcripts if isinstance(transcripts, str) else transcripts[0]
    expect(page.locator("#heard")).to_have_text(f"Heard: “{phrase}”")
    expect(page.locator('[aria-live="polite"] #heard-status')).to_have_text(f"Heard: “{phrase}”")
    assert status.text_content() == previous_status
    assert page.evaluate("testSpeech.spoken") == spoken


def learning(page):
    mic(page).click()
    assert_miss(page)
    scores(page, (0, 0, 0))
    assert page.locator("#heard").get_attribute("aria-hidden") is None
    assert page.locator("[aria-live] #heard").count() == 0
    print("PASS pending correction exposes the heard text outside the live region")
    for player in ("Aqib", "Ammad", "Tahir"):
        expect(correction(page, player)).to_be_visible()

    correction(page).focus()
    page.keyboard.press("Enter")
    scores(page, (1, 0, 0))
    expect(page.locator('.card[data-player="Aqib"]')).to_be_focused()
    expect(correction(page)).to_be_hidden()
    assert aliases(page) == {"a keeb": "Aqib"}
    say(page, PHRASE)
    scores(page, (2, 0, 0))
    print("PASS eligible miss, keyboard correction records one win, exact learned recognition records one win")

    page.reload(wait_until="networkidle")
    mic(page).click()
    say(page, PHRASE)
    scores(page, (3, 0, 0))
    forget(page).click()
    assert aliases(page) is None
    say(page, PHRASE)
    expect(correction(page)).to_be_visible()
    page.locator('.card[data-player="Aqib"]').click()
    expect(correction(page)).to_be_hidden()
    scores(page, (4, 0, 0))
    assert aliases(page) is None
    print("PASS reload retains learning, Forget removes it, and an ordinary tap after a miss teaches nothing")

    assert_miss(page, "hello world")
    expect(correction(page)).to_be_hidden()
    say(page, "plus two")
    expect(page.locator("#stack-badge")).to_have_text("Stack +2")
    expect(correction(page)).to_be_hidden()
    assert_miss(page, [PHRASE, "Ammad", "Tahir"])
    expect(correction(page)).to_be_hidden()
    say(page, "")
    expect(page.locator("#heard")).to_be_hidden()
    expect(correction(page)).to_be_hidden()
    assert_miss(page, "<img src=x onerror=alert(1)>")
    assert page.locator("#heard img").count() == 0
    scores(page, (4, 0, 0))
    print("PASS plain-text display, empty input, non-win phrases, stack commands and conflicting alternatives")

    say(page, PHRASE)
    correction(page, "Tahir").click()
    scores(page, (4, 0, 1))
    expect(page.locator("#stack-badge")).to_be_hidden()
    assert aliases(page) == {"a keeb": "Tahir"}
    print("PASS correction with a live stack records one win and clears the stack")


def pending_clears(page):
    mic(page).click()
    for action in ("next result", "undo", "reset dialog", "mic off", "page hide", "forget"):
        say(page, PHRASE)
        expect(correction(page)).to_be_visible()
        if action == "next result":
            say(page, "hello world")
        elif action == "undo":
            page.get_by_role("button", name="Undo").click()
        elif action == "reset dialog":
            page.get_by_role("button", name="New game").click()
            page.get_by_role("button", name="Cancel").click()
        elif action == "mic off":
            mic(page).click()
            expect(correction(page)).to_be_hidden()
            mic(page).click()
        elif action == "page hide":
            page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        else:
            forget(page).click()
        expect(correction(page)).to_be_hidden()
        assert aliases(page) is None
    print("PASS pending correction clears on next result, undo, reset, mic off, page hide and Forget")


def storage_failures(page):
    mic(page).click()
    say(page, PHRASE)
    page.evaluate("""() => {
        const get = Storage.prototype.getItem;
        Storage.prototype.getItem = function (key) {
            if (key === 'uno.v2') {
                this.setItem(key, JSON.stringify({
                    players: ['Aqib', 'Ammad', 'Tahir'],
                    events: [{type: 'win', player: 'Ammad', at: 1}],
                    past: [],
                }));
                Storage.prototype.getItem = get;
            }
            return get.call(this, key);
        };
    }""")
    correction(page).click()
    scores(page, (0, 1, 0))
    expect(page.locator("#status")).to_have_text("Scores changed in another window. Try again.")
    assert aliases(page) is None
    print("PASS stale correction preserves the newer score and saves no alias")

    say(page, PHRASE)
    page.evaluate("""(aliasKey) => {
        const set = Storage.prototype.setItem;
        Storage.prototype.setItem = function (key, value) {
            if (key === aliasKey) throw new Error('alias write blocked');
            return set.call(this, key, value);
        };
    }""", KEY)
    correction(page).click()
    scores(page, (1, 1, 0))
    expect(page.locator("#settings-note")).to_have_text("Couldn’t save that name")
    assert aliases(page) is None
    page.locator('.card[data-player="Aqib"]').click()
    scores(page, (2, 1, 0))
    expect(page.locator("#settings-note")).to_have_text("Couldn’t save that name")
    print("PASS alias save failure stays visible after another card tap")
    page.evaluate("""(aliasKey) => {
        const remove = Storage.prototype.removeItem;
        Storage.prototype.removeItem = function (key) {
            if (key === aliasKey) throw new Error('alias removal blocked');
            return remove.call(this, key);
        };
    }""", KEY)
    say(page, PHRASE)
    expect(page.locator("#settings-note")).to_be_empty()
    forget(page).click()
    expect(correction(page)).to_be_hidden()
    expect(page.locator("#settings-note")).to_have_text("Couldn’t forget learned names")
    print("PASS failed alias save keeps the win and failed removal reports the error")


def accents(page):
    accent = page.get_by_label("Accent", exact=True)
    expect(accent).to_have_value("en-IN")
    expect(accent.locator("option")).to_have_text(["English (India)", "English (UK)", "English (US)"])
    mic(page).click()
    expect(mic(page)).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("testSpeech.active.lang") == "en-IN"
    accent.select_option("en-GB")
    assert page.evaluate("testSpeech.active.lang") == "en-IN"
    say(page, "Aqib wins")
    page.wait_for_function("testSpeech.active?.lang === 'en-GB'")
    assert page.evaluate("testSpeech.lastLanguage") == "en-GB"
    page.reload(wait_until="networkidle")
    expect(accent).to_have_value("en-GB")
    mic(page).click()
    page.wait_for_function("testSpeech.active?.lang === 'en-GB'")
    page.evaluate("testSpeech.active.onerror({ error: 'language-not-supported' })")
    expect(mic(page)).to_have_attribute("aria-pressed", "false")
    expect(accent).to_have_value("en-US")
    expect(page.locator("#voice-note")).to_have_text(
        "This accent isn’t supported on this phone. Switched to English (US)."
    )
    assert page.evaluate("localStorage.getItem('uno.lang')") == "en-US"
    assert page.evaluate("testSpeech.active") is None
    mic(page).click()
    page.wait_for_function("testSpeech.active?.lang === 'en-US'")
    page.evaluate("testSpeech.active.onerror({ error: 'language-not-supported' })")
    expect(mic(page)).to_have_attribute("aria-pressed", "false")
    expect(page.locator("#voice-note")).to_have_text("English (US) isn’t supported on this phone.")
    assert page.evaluate("testSpeech.active") is None
    page.evaluate("localStorage.setItem('uno.lang', 'en-AU')")
    page.reload(wait_until="networkidle")
    expect(accent).to_have_value("en-IN")
    print("PASS accent choices, next session and utterance, reload, unsupported fallback and invalid value")


def storage_event(context, page):
    other = open_app(context)
    other.evaluate("(key) => localStorage.setItem(key, '{\"a keeb\":\"Aqib\"}')", KEY)
    page.bring_to_front()
    mic(page).click()
    say(page, PHRASE)
    scores(page, (1, 0, 0))
    other.evaluate("(key) => localStorage.removeItem(key)", KEY)
    say(page, PHRASE)
    expect(correction(page)).to_be_visible()
    scores(page, (1, 0, 0))
    print("PASS real cross-tab storage events refresh learned names")


def check_review_layout(context, url, scheme, side, *, screenshots):
    context.add_init_script(FIXTURE)
    page = open_app(context, url)
    scores(page, (4, 6, 3))
    mic(page).click()
    say(page, PHRASE)
    if side == "after":
        expect(correction(page)).to_be_visible()
        for button in page.locator("#correction-actions button").all():
            assert button.bounding_box()["height"] >= 44
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.evaluate("window.scrollTo(0, 0)")
    if screenshots:
        page.screenshot(path=ROOT / "screens" / f"01-miss-{scheme}-{side}.png")
    if side == "after":
        correction(page).click()
    else:
        page.locator('.card[data-player="Aqib"]').click()
    scores(page, (5, 6, 3))
    page.evaluate("window.scrollTo(0, 0)")
    if screenshots:
        page.screenshot(path=ROOT / "screens" / f"02-win-{scheme}-{side}.png")
    page.locator(".toolbar").evaluate("node => node.scrollIntoView({ block: 'center' })")
    if side == "after":
        for control in (page.get_by_label("Accent", exact=True), forget(page)):
            assert control.bounding_box()["height"] >= 44
            expect(control).to_be_in_viewport()
    if screenshots:
        page.screenshot(path=ROOT / "screens" / f"03-settings-{scheme}-{side}.png")


def verify_servers():
    repo = ROOT.parents[1]
    from tempfile import gettempdir
    base = Path(gettempdir()) / "uno-tracker-UNO-5-base"
    for url, files in (
        (BASE, (base / "index.html", base / "parse.js", base / "voice.js")),
        (HEAD, (repo / "index.html", repo / "parse.js", repo / "voice.js", repo / "aliases.js")),
    ):
        for file in files:
            with urlopen(url + file.name, timeout=3) as response:
                assert response.read() == file.read_bytes(), (url, file)
    print("PASS both review URLs serve bytes from their respective worktrees")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--no-screenshots", action="store_true", help="run layout checks without capturing images")
    args = parser.parse_args()
    verify_servers()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        print(f"Edge {browser.version}")
        errors = []
        for check in (learning, pending_clears, storage_failures, accents, storage_event):
            with browser.new_context(viewport={"width": 360, "height": 780}) as context:
                context.add_init_script(VOICE)
                page = open_app(context)
                attach_errors(page, errors)
                if check is storage_event:
                    check(context, page)
                else:
                    check(page)
        for scheme in ("light", "dark"):
            for url, side in ((BASE, "before"), (HEAD, "after")):
                with browser.new_context(
                    viewport={"width": 360, "height": 780}, color_scheme=scheme, reduced_motion="reduce"
                ) as context:
                    context.add_init_script(VOICE)
                    check_review_layout(context, url, scheme, side, screenshots=not args.no_screenshots)
        print("PASS 360 × 780 comparison layouts, with 44 px controls and no horizontal overflow")
        if not args.no_screenshots:
            print("Saved 12 comparison screenshots")
        assert not errors, errors
        print("PASS no browser console errors")
