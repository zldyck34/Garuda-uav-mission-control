const MAX_RECORDING_MS = 29000; // Sarvam's speech-to-text takes at most 30 seconds.
const PAUSE_MS = 1800; // this much quiet after speech ends the recording
const NO_SPEECH_MS = 8000;
const MIN_SPEECH_LEVEL = 0.015; // loudness from 0 to 1

const byId = (id) => document.getElementById(id);
const recordButton = byId('record');
let audio = null;
let recorder = null;

function keepAudio(blob, name) {
  audio = { blob, name };
  byId('audio-note').textContent = `Ready to send: ${name}`;
  byId('audio-note').hidden = false;
}

async function startRecording() {
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch {
    byId('status').textContent = 'Could not use the microphone. Allow it in your browser, or type the command.';
    return;
  }
  const chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (event) => chunks.push(event.data);
  const stopMeter = watchVoice(stream, recorder);
  recorder.onstop = () => {
    stopMeter();
    stream.getTracks().forEach((track) => track.stop());
    recordButton.textContent = '● Record';
    const type = recorder.mimeType.split(';')[0];
    keepAudio(new Blob(chunks, { type }), `recording.${type.split('/')[1]}`);
  };
  recorder.start();
  recordButton.textContent = '■ Stop';
}

// Draws the voice as moving bars and stops the recorder after a pause.
function watchVoice(stream, current) {
  const context = new AudioContext();
  const analyser = context.createAnalyser();
  context.createMediaStreamSource(stream).connect(analyser);
  const samples = new Float32Array(analyser.fftSize);
  const canvas = byId('wave');
  const pen = canvas.getContext('2d');
  const levels = new Array(60).fill(0);
  const started = Date.now();
  let lastSpoke = 0;
  let background = Infinity; // the quietest level heard, so a noisy room still counts as a pause
  byId('recording').hidden = false;
  byId('audio-note').hidden = true;

  const tick = setInterval(() => {
    analyser.getFloatTimeDomainData(samples);
    const level = Math.sqrt(samples.reduce((sum, x) => sum + x * x, 0) / samples.length);
    const now = Date.now();
    if (level > 0) background = Math.min(background, level);
    if (level > Math.max(MIN_SPEECH_LEVEL, Math.min(background * 3, 0.05))) lastSpoke = now;

    levels.shift();
    levels.push(level);
    pen.clearRect(0, 0, canvas.width, canvas.height);
    pen.fillStyle = '#4dffb4';
    levels.forEach((value, i) => {
      const height = Math.max(3, Math.min(1, value * 6) * canvas.height);
      pen.fillRect(i * 10, (canvas.height - height) / 2, 6, height);
    });
    byId('timer').textContent = `0:${String(Math.floor((now - started) / 1000)).padStart(2, '0')}`;

    const paused = lastSpoke ? now - lastSpoke > PAUSE_MS : now - started > NO_SPEECH_MS;
    if ((paused || now - started > MAX_RECORDING_MS) && current.state === 'recording') current.stop();
  }, 50);

  return () => {
    clearInterval(tick);
    context.close();
    byId('recording').hidden = true;
  };
}

function setBusy(busy) {
  document.querySelectorAll('button').forEach((button) => { button.disabled = busy; });
}

async function send(text) {
  const form = new FormData();
  form.append('text', text);
  if (!text.trim() && audio) form.append('audio', audio.blob, audio.name);

  setBusy(true);
  byId('status').textContent = 'Working…';
  byId('status').hidden = false;
  byId('response').hidden = true;
  byId('views').hidden = true;
  try {
    const response = await fetch('/api/command', { method: 'POST', body: form });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail);
    show(result);
  } catch (error) {
    byId('status').textContent = error.message || 'Something went wrong. Please try again.';
  } finally {
    setBusy(false);
  }
}

function show(result) {
  byId('status').hidden = true;
  byId('transcript').textContent = result.transcript;

  const rows = Object.entries(result.summary).flatMap(([label, value]) => {
    const term = document.createElement('dt');
    const detail = document.createElement('dd');
    term.textContent = label;
    detail.textContent = value;
    return [term, detail];
  });
  byId('summary').replaceChildren(...rows);

  const reply = byId('reply');
  reply.hidden = !result.reply_audio;
  if (result.reply_audio) {
    reply.src = `data:audio/wav;base64,${result.reply_audio}`;
    reply.play().catch(() => {}); // some browsers block autoplay; the controls still work
  }
  for (const id of ['radar', 'camera_before', 'camera_after']) byId(id).src = result[id];
  byId('response').hidden = false;
  byId('views').hidden = false;
}

recordButton.onclick = () => (recorder?.state === 'recording' ? recorder.stop() : startRecording());
byId('upload').onchange = (event) => {
  const file = event.target.files[0];
  if (file) keepAudio(file, file.name);
};
byId('send').onclick = () => {
  send(byId('text').value);
};
document.querySelectorAll('[data-command]').forEach((button) => {
  button.onclick = () => send(button.dataset.command);
});
