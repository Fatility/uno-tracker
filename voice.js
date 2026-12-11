"use strict";

function createVoiceController({
  createRecognizer,
  speakText,
  cancelSpeech,
  applyTranscript,
  onMicChange,
  onMessage,
  getLang = () => "en-IN",
  setLang = () => {},
  isVisible,
  isDialogOpen,
  schedule = setTimeout,
  unschedule = clearTimeout,
  now = () => performance.now(),
}) {
  const startTimeout = 8000;
  const sessionTimeout = 15000;
  const endTimeout = 1000;
  const rapidEnd = 1000;
  const retryDelay = 400;
  let enabled = false;
  let failures = 0;
  let session;
  let restartTimer;
  let retryAfter = 0;
  let utterance;
  let queuedSpeech;

  function ready() {
    return enabled && isVisible() && !isDialogOpen() && !utterance;
  }

  function clearRestart() {
    unschedule(restartTimer);
    restartTimer = undefined;
  }

  function end(current, failed = false) {
    if (session !== current) return;
    unschedule(current.timer);
    session = undefined;
    if (failed) recordFailure();
    else if (!current.stopping) failures = 0;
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
    const lang = getLang();
    recognizer.lang = lang;
    recognizer.maxAlternatives = 5;
    function failedQuickly() {
      return !current.consumed && now() - current.startedAt < rapidEnd;
    }

    recognizer.onstart = () => {
      if (!active()) return;
      unschedule(current.timer);
      current.timer = schedule(() => {
        failures = 0;
        stop(current);
        reconcile();
      }, sessionTimeout);
    };
    recognizer.onresult = (event) => {
      if (!active() || current.consumed) return;
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const result = event.results[i];
        if (!result.isFinal) continue;
        current.consumed = true;
        failures = 0;
        const transcripts = [];
        for (let j = 0; j < result.length; j += 1) {
          transcripts.push(result[j].transcript);
        }
        applyTranscript(transcripts);
        return;
      }
    };
    recognizer.onerror = ({ error }) => {
      if (!active()) return;
      if (error === "language-not-supported") {
        setEnabled(false);
        if (lang !== "en-US") {
          setLang("en-US");
          onMessage("This accent isn’t supported on this phone. Switched to English (US).");
        } else {
          onMessage("English (US) isn’t supported on this phone.");
        }
        return;
      }
      if (error === "not-allowed" || error === "service-not-allowed") {
        setEnabled(false);
        onMessage("Allow microphone access in your browser’s site settings, then tap Mic again.");
        return;
      }
      if ((error !== "no-speech" && error !== "aborted") || failedQuickly()) recordFailure();
      else failures = 0;
      stop(current);
      reconcile();
    };
    recognizer.onend = () => end(current, active() && failedQuickly());

    current.timer = schedule(() => {
      if (!active()) return;
      recordFailure();
      stop(current);
      reconcile();
    }, startTimeout);
    try {
      current.startedAt = now();
      recognizer.start();
    } catch {
      end(current, true);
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
    const text = queuedSpeech;
    queuedSpeech = undefined;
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
      speakText(text, () => finish(), () => finish(), getLang());
    } catch {
      finish();
    }
  }

  function speak(text) {
    if (!speakText || !isVisible()) return;
    queuedSpeech = text;
    if (!utterance) speakNext();
  }

  function visibilityChanged() {
    if (!isVisible() && utterance) {
      unschedule(utterance.timer);
      utterance = undefined;
      queuedSpeech = undefined;
      cancelSpeech();
    }
    reconcile();
  }

  return { setEnabled, speak, visibilityChanged, dialogChanged: reconcile };
}

if (typeof window !== "undefined") window.createVoiceController = createVoiceController;
if (typeof module !== "undefined" && module.exports) module.exports = createVoiceController;
