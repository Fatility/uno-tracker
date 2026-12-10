"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const createVoiceController = require("./voice.js");

function setup({ autoStart = true, autoEnd = true, instantEnd = false, provideSetLang = true } = {}) {
  const sessions = [];
  const applied = [];
  const messages = [];
  const spoken = [];
  const timers = new Map();
  let enabled = false;
  let visible = true;
  let dialogOpen = false;
  let now = 0;
  let lang = "en-IN";
  const setLang = (value) => { lang = value; };
  const controller = createVoiceController({
    createRecognizer() {
      const recognizer = {
        started: false,
        aborted: false,
        start() {
          this.started = true;
          if (autoStart) this.onstart();
          if (instantEnd) this.onend();
        },
        abort() {
          this.aborted = true;
          if (autoEnd) this.onend();
        },
        result(phrases, isFinal = true) {
          const transcripts = Array.isArray(phrases) ? phrases : [phrases];
          const alternatives = transcripts.map((transcript) => ({ transcript }));
          const result = { ...alternatives, length: alternatives.length, isFinal };
          this.onresult({ resultIndex: 0, results: [result] });
        },
      };
      sessions.push(recognizer);
      return recognizer;
    },
    applyTranscript: (transcripts) => applied.push(transcripts),
    getLang: () => lang,
    ...(provideSetLang ? { setLang } : {}),
    speakText: (text, end, error, language) => spoken.push({ text, end, error, language }),
    cancelSpeech: () => spoken.push("cancel"),
    onMicChange: (value) => { enabled = value; },
    onMessage: (message) => messages.push(message),
    isVisible: () => visible,
    isDialogOpen: () => dialogOpen,
    schedule(fn, wait) {
      const id = Symbol();
      timers.set(id, { fn, at: now + wait });
      return id;
    },
    unschedule: (id) => timers.delete(id),
    now: () => now,
  });

  function advance(ms = 0) {
    const until = now + ms;
    while (timers.size > 0) {
      const [id, next] = [...timers].sort((a, b) => a[1].at - b[1].at)[0];
      if (next.at > until) break;
      now = next.at;
      timers.delete(id);
      next.fn();
    }
    now = until;
  }

  return {
    controller, sessions, applied, messages, spoken, advance, setLang,
    isEnabled: () => enabled,
    showDialog(value) {
      dialogOpen = value;
      controller.dialogChanged();
    },
    showPage(value) {
      visible = value;
      controller.visibilityChanged();
    },
  };
}

test("a one-result session consumes one final result and ignores interim and repeated results", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  fake.advance();
  const [session] = fake.sessions;
  assert.equal(session.continuous, false);
  assert.equal(session.interimResults, false);
  assert.equal(session.lang, "en-IN");
  assert.equal(session.maxAlternatives, 5);
  session.result("Ammad", false);
  session.result(["Bilal", "Ammad one", "Ahmed"]);
  session.result("Ammad one");
  assert.deepEqual(fake.applied, [["Bilal", "Ammad one", "Ahmed"]]);
});

test("the language is read for each new session and utterance", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  fake.setLang("en-GB");
  assert.equal(fake.sessions[0].lang, "en-IN");
  fake.controller.speak("Aqib won");
  assert.equal(fake.spoken[0].language, "en-GB");
  fake.spoken[0].end();
  fake.advance();
  assert.equal(fake.sessions[1].lang, "en-GB");
});

test("an unsupported language falls back to US once and stops both sessions", () => {
  const fake = setup();
  fake.setLang("en-GB");
  fake.controller.setEnabled(true);
  fake.sessions[0].onerror({ error: "language-not-supported" });
  fake.advance(20000);
  assert.equal(fake.sessions.length, 1);
  assert.equal(fake.isEnabled(), false);
  assert.deepEqual(fake.messages, ["This accent isn’t supported on this phone. Switched to English (US)."]);
  fake.controller.setEnabled(true);
  assert.equal(fake.sessions[1].lang, "en-US");
  fake.sessions[1].onerror({ error: "language-not-supported" });
  fake.advance(20000);
  assert.equal(fake.sessions.length, 2);
  assert.equal(fake.isEnabled(), false);
  assert.equal(fake.messages[1], "English (US) isn’t supported on this phone.");
});

test("an unsupported language stops the mic when no language setter is supplied", () => {
  const fake = setup({ provideSetLang: false });
  fake.controller.setEnabled(true);
  assert.doesNotThrow(() => fake.sessions[0].onerror({ error: "language-not-supported" }));
  fake.advance(20000);
  assert.equal(fake.sessions.length, 1);
  assert.equal(fake.isEnabled(), false);
});

test("turning the toggle off discards late events and cancels pending restart", () => {
  const fake = setup({ autoEnd: false });
  fake.controller.setEnabled(true);
  fake.advance();
  const [session] = fake.sessions;
  fake.controller.setEnabled(false);
  assert.equal(session.aborted, true);
  session.result("Ammad one");
  session.onend();
  fake.advance(20000);
  assert.deepEqual(fake.applied, []);
  assert.equal(fake.sessions.length, 1);
});

test("two sessions can count the same phrase and a retired session cannot count", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  fake.advance();
  const [first] = fake.sessions;
  first.result("Ammad one");
  first.onend();
  fake.advance();
  assert.equal(fake.sessions.length, 2);
  const second = fake.sessions[1];
  second.result("Ammad one");
  second.onend();
  first.result("Tahir wins");
  assert.deepEqual(fake.applied, [["Ammad one"], ["Ammad one"]]);
});

test("speech stops recognition and restart waits for speech, dialog and recognition end", () => {
  const fake = setup({ autoEnd: false });
  fake.controller.setEnabled(true);
  fake.advance();
  const [first] = fake.sessions;
  fake.controller.speak("Ammad: 1 win");
  assert.equal(first.aborted, true);
  assert.equal(fake.spoken[0].text, "Ammad: 1 win");
  fake.advance();
  assert.equal(fake.sessions.length, 1);

  fake.showDialog(true);
  fake.spoken[0].end();
  first.onend();
  fake.advance();
  assert.equal(fake.sessions.length, 1);
  fake.showDialog(false);
  fake.advance();
  assert.equal(fake.sessions.length, 2);

  fake.controller.speak("Ammad: 2 wins");
  fake.spoken[1].error();
  fake.advance();
  assert.equal(fake.sessions.length, 2);
  fake.sessions[1].onend();
  fake.advance();
  assert.equal(fake.sessions.length, 3);
});

test("permission errors turn the mic off and explain how to allow access", () => {
  for (const error of ["not-allowed", "service-not-allowed"]) {
    const fake = setup();
    fake.controller.setEnabled(true);
    fake.advance();
    fake.sessions[0].onerror({ error });
    assert.equal(fake.isEnabled(), false);
    assert.match(fake.messages[0], /microphone access.*site settings/);
    fake.advance(20000);
    assert.equal(fake.sessions.length, 1);
  }
});

test("three consecutive errors turn the mic off after retries with backoff", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  fake.advance();
  for (let i = 0; i < 3; i += 1) {
    fake.sessions[i].onerror({ error: "network" });
    fake.advance(399);
    assert.equal(fake.sessions.length, i + 1);
    fake.advance(1);
  }
  assert.equal(fake.isEnabled(), false);
  assert.deepEqual(fake.messages, ["Tap mic to retry"]);
  fake.advance(20000);
  assert.equal(fake.sessions.length, 3);
});

test("normal ends without results break the consecutive failure streak", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  for (let i = 0; i < 2; i += 1) {
    fake.sessions.at(-1).onerror({ error: "network" });
    fake.advance(400);
    fake.advance(1000);
    fake.sessions.at(-1).onend();
    fake.advance();
  }
  fake.sessions.at(-1).onerror({ error: "network" });
  fake.advance(400);
  assert.equal(fake.isEnabled(), true);
  assert.equal(fake.sessions.length, 6);
  assert.deepEqual(fake.messages, []);
});

for (const error of ["no-speech", "aborted"]) {
  test(`normal-length ${error} breaks the consecutive failure streak`, () => {
    const fake = setup();
    fake.controller.setEnabled(true);
    for (let i = 0; i < 2; i += 1) {
      fake.sessions.at(-1).onerror({ error: "network" });
      fake.advance(400);
      fake.advance(5000);
      fake.sessions.at(-1).onerror({ error });
      fake.advance(400);
    }
    fake.sessions.at(-1).onerror({ error: "network" });
    fake.advance(400);
    assert.equal(fake.isEnabled(), true);
    assert.equal(fake.sessions.length, 6);
    assert.deepEqual(fake.messages, []);
  });
}

test("a full listening window breaks the consecutive failure streak", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  for (let i = 0; i < 2; i += 1) {
    fake.sessions.at(-1).onerror({ error: "network" });
    fake.advance(400);
    fake.advance(15000);
  }
  fake.sessions.at(-1).onerror({ error: "network" });
  fake.advance(400);
  assert.equal(fake.isEnabled(), true);
  assert.equal(fake.sessions.length, 6);
  assert.deepEqual(fake.messages, []);
});

test("a successful result resets the failure counter and normal no-speech or aborted can re-arm", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  fake.advance();
  for (const error of ["network", "network", "no-speech", "aborted"]) {
    fake.advance(1000);
    fake.sessions.at(-1).onerror({ error });
    fake.advance(400);
    assert.equal(fake.isEnabled(), true);
  }
  fake.sessions.at(-1).result("Tahir wins");
  fake.sessions.at(-1).onend();
  fake.advance();
  fake.sessions.at(-1).onerror({ error: "network" });
  fake.advance(400);
  assert.equal(fake.isEnabled(), true);
});

test("three instant ends back off then turn the mic off", () => {
  const fake = setup({ instantEnd: true });
  fake.controller.setEnabled(true);
  fake.advance(399);
  assert.equal(fake.sessions.length, 1);
  fake.advance(1);
  assert.equal(fake.sessions.length, 2);
  fake.advance(399);
  assert.equal(fake.sessions.length, 2);
  fake.advance(1);
  assert.equal(fake.isEnabled(), false);
  assert.deepEqual(fake.messages, ["Tap mic to retry"]);
  fake.advance(20000);
  assert.equal(fake.sessions.length, 3);
});

test("an immediate aborted error counts once and backs off before retrying", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  for (let i = 0; i < 3; i += 1) {
    fake.sessions[i].onerror({ error: "aborted" });
    fake.advance(399);
    assert.equal(fake.sessions.length, i + 1);
    assert.equal(fake.isEnabled(), i < 2);
    fake.advance(1);
  }
  assert.deepEqual(fake.messages, ["Tap mic to retry"]);
});

test("the listening watchdog aborts a hung session and releases it if end is missing", () => {
  const fake = setup({ autoEnd: false });
  fake.controller.setEnabled(true);
  const [first] = fake.sessions;
  fake.advance(14999);
  assert.equal(first.aborted, false);
  fake.advance(1);
  assert.equal(first.aborted, true);
  fake.advance(999);
  assert.equal(fake.sessions.length, 1);
  fake.advance(1);
  assert.equal(fake.sessions.length, 2);
  assert.equal(fake.isEnabled(), true);
  first.result("Ammad one");
  assert.deepEqual(fake.applied, []);
});

test("speech keeps only the newest message queued behind the current utterance", () => {
  const fake = setup();
  for (const text of ["one", "two", "three", "four", "five"]) fake.controller.speak(text);
  assert.deepEqual(fake.spoken.map(({ text }) => text), ["one"]);
  fake.spoken[0].end();
  assert.deepEqual(fake.spoken.map(({ text }) => text), ["one", "five"]);
  fake.spoken[1].end();
  assert.equal(fake.spoken.length, 2);
});

test("stalled starts expire and stop the mic after three failed attempts", () => {
  const fake = setup({ autoStart: false, autoEnd: false });
  fake.controller.setEnabled(true);
  fake.advance(7999);
  assert.equal(fake.sessions[0].aborted, false);
  fake.advance(1);
  assert.equal(fake.sessions[0].aborted, true);
  fake.advance(1399);
  assert.equal(fake.sessions.length, 1);
  fake.advance(1);
  assert.equal(fake.sessions.length, 2);
  fake.advance(17400);
  assert.equal(fake.sessions.length, 3);
  assert.ok(fake.sessions.every((session) => session.aborted));
  assert.equal(fake.isEnabled(), false);
  assert.deepEqual(fake.messages, ["Tap mic to retry"]);
});

test("speech watchdog unblocks recognition, and hiding the page cancels pending work", () => {
  const fake = setup();
  fake.controller.setEnabled(true);
  fake.advance();
  fake.controller.speak("Ammad: 1 win");
  fake.advance(3999);
  assert.equal(fake.sessions.length, 1);
  fake.advance(1);
  assert.equal(fake.spoken[1], "cancel");
  assert.equal(fake.sessions.length, 2);

  fake.controller.speak("Tahir: 1 win");
  fake.showPage(false);
  fake.advance(20000);
  assert.equal(fake.spoken[3], "cancel");
  assert.equal(fake.sessions.length, 2);
  fake.showPage(true);
  fake.advance();
  assert.equal(fake.sessions.length, 3);
});
