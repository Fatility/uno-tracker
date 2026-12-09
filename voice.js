"use strict";

function createVoiceController({
  createRecognizer,
  speakText,
  cancelSpeech,
  applyTranscript,
  onMicChange,
  onMessage,
  isVisible,
  isDialogOpen,
  schedule = setTimeout,
  unschedule = clearTimeout,
}) {
  const startTimeout = 8000;
  const endTimeout = 1000;
  const retryDelay = 400;
  let enabled = false;
  let failures = 0;
  let session;
  let restartTimer;
  let retryAfter = 0;
  let utterance;
  const speechQueue = [];

  function ready() {
    return enabled && isVisible() && !isDialogOpen() && !utterance;
  }

  function clearRestart() {
    unschedule(restartTimer);
    restartTimer = undefined;
  }

  function end(current) {
    if (session !== current) return;
    unschedule(current.timer);
    session = undefined;
    reconcile();
  }

  function watchForEnd(current) {
    if (current.timer !== undefined) return;
    // A broken service can omit end even after abort. Release the expired
    // recognizer so it cannot strand the toggle or apply later events.
    current.timer = schedule(() => end(current), endTimeout);
  }

  function stop(current) {
    if (!current || current.stopping) return;
    current.stopping = true;
    unschedule(current.timer);
    current.timer = undefined;
    try {
      current.recognizer.abort();
    } catch {
      end(current);
    }
  }

  function setEnabled(value) {
    if (!createRecognizer || enabled === value) return;
    enabled = value;
    retryAfter = 0;
    if (enabled) failures = 0;
    onMicChange(enabled);
    if (ready() && !session) start();
    else reconcile();
  }

  function recordFailure() {
    failures += 1;
    if (failures >= 3) {
      setEnabled(false);
      onMessage("Tap mic to retry");
    } else {
      retryAfter = retryDelay;
    }
  }

  function start() {
    if (!ready() || session) return;
    let recognizer;
    try {
      recognizer = createRecognizer();
    } catch {
      recordFailure();
      reconcile();
      return;
    }

    const current = { recognizer, consumed: false, stopping: false };
    session = current;
    const active = () => session === current && !current.stopping && ready();
    recognizer.continuous = false;
    recognizer.interimResults = false;
    recognizer.lang = "en-US";
    recognizer.maxAlternatives = 1;
    recognizer.onstart = () => {
      if (!active()) return;
      unschedule(current.timer);
      current.timer = undefined;
    };
    recognizer.onresult = (event) => {
      if (!active() || current.consumed) return;
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        if (!event.results[i].isFinal) continue;
        current.consumed = true;
        failures = 0;
        applyTranscript(event.results[i][0].transcript);
        return;
      }
    };
    recognizer.onerror = ({ error }) => {
      if (!active()) return;
      if (error === "not-allowed" || error === "service-not-allowed") {
        setEnabled(false);
        onMessage("Allow microphone access in your browser’s site settings, then tap Mic again.");
        return;
      }
      if (error !== "no-speech" && error !== "aborted") recordFailure();
      stop(current);
      reconcile();
    };
    recognizer.onend = () => end(current);

    current.timer = schedule(() => {
      if (!active()) return;
      recordFailure();
      stop(current);
      reconcile();
    }, startTimeout);
    try {
      recognizer.start();
    } catch {
      if (session !== current) return;
      recordFailure();
      end(current);
    }
  }

  function reconcile() {
    if (!ready()) {
      clearRestart();
      if (!enabled || !isVisible()) {
        unschedule(session?.timer);
        if (session) session.timer = undefined;
      }
      stop(session);
      return;
    }
    if (session) {
      if (session.stopping) watchForEnd(session);
      return;
    }
    if (restartTimer !== undefined) return;
    restartTimer = schedule(() => {
      restartTimer = undefined;
      retryAfter = 0;
      start();
    }, retryAfter);
  }

  function speakNext() {
    const text = speechQueue.shift();
    if (!text) {
      reconcile();
      return;
    }
    const current = {};
    utterance = current;
    reconcile();

    function finish(expired = false) {
      if (utterance !== current) return;
      unschedule(current.timer);
      utterance = undefined;
      if (expired) cancelSpeech();
      speakNext();
    }

    // Some engines never dispatch end/error for a queued utterance.
    current.timer = schedule(() => finish(true), Math.max(4000, 180 * text.length));
    try {
      speakText(text, () => finish(), () => finish());
    } catch {
      finish();
    }
  }

  function speak(text) {
    if (!speakText || !isVisible()) return;
    speechQueue.push(text);
    if (!utterance) speakNext();
  }

  function visibilityChanged() {
    if (!isVisible() && utterance) {
      unschedule(utterance.timer);
      utterance = undefined;
      speechQueue.length = 0;
      cancelSpeech();
    }
    reconcile();
  }

  return { setEnabled, speak, visibilityChanged, dialogChanged: reconcile };
}

if (typeof window !== "undefined") window.createVoiceController = createVoiceController;
if (typeof module !== "undefined" && module.exports) module.exports = createVoiceController;
