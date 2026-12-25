const MAX_RECORDING_MS = 29000; // Sarvam's speech-to-text takes at most 30 seconds.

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
  recorder.onstop = () => {
    stream.getTracks().forEach((track) => track.stop());
    recordButton.textContent = '● Record';
    const type = recorder.mimeType.split(';')[0];
    keepAudio(new Blob(chunks, { type }), `recording.${type.split('/')[1]}`);
  };
  recorder.start();
  recordButton.textContent = '■ Stop';
  const current = recorder;
  setTimeout(() => current.state === 'recording' && current.stop(), MAX_RECORDING_MS);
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
  byId('telemetry').textContent = JSON.stringify(result.telemetry, null, 2);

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
