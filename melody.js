// The same pitches and timing drive the staff, the audio and both file formats.
// Store edits in the DOM so "Keep a copy" passes the new tune along.
const coda = document.querySelector('#coda');
const staff = coda.querySelector('.paper-score');
const playButton = coda.querySelector('.play');
const rhythmButton = coda.querySelector('.rhythm');
const errorMessage = coda.querySelector('.audio-error');
const pitches = [64, 65, 67, 69, 71, 72, 74, 76, 77];
const pitchNames = ['E4','F4','G4','A4','B4','C5','D5','E5','F5'];
const degrees = Array.from(coda.dataset.score, Number);
const initialScore = '24376532';
const rhythms = [
  [48, 48, 48, 48, 48, 48, 48, 48],  // even quarters
  [64, 32, 64, 32, 64, 32, 64, 32],  // swung pairs
  [72, 24, 48, 24, 48, 72, 24, 72],  // syncopation
];
const ticksPerBeat = 48;
const secondsPerTick = .5 / ticksPerBeat;
const velocities = [91, 72, 80, 89, 85, 72, 79, 87];
const sampleRate = 44100;
let rhythm = Number(coda.dataset.rhythm);
let audioContext, playing, beatFrame;

function score() {
  let tick = 0;
  return degrees.map((degree, i) => {
    const duration = rhythms[rhythm][i];
    const note = {pitch: pitches[degree], velocity: velocities[i], start: tick, duration};
    tick += duration;
    return note;
  });
}

function moveTone(i, direction) {
  degrees[i] = (degrees[i] + pitches.length + direction) % pitches.length;
  drawNotes();
  sound([{...score()[i], start: 0}], i);
}

const noteButtons = degrees.map((_, i) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'tone';
  button.innerHTML = '<i aria-hidden="true"></i>';
  button.addEventListener('click', () => moveTone(i, 1));
  button.addEventListener('keydown', event => {
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault();
      moveTone(i, event.key === 'ArrowUp' ? 1 : -1);
    }
  });
  staff.appendChild(button);
  return button;
});

function drawNotes() {
  coda.dataset.score = degrees.join('');
  coda.dataset.rhythm = rhythm;
  rhythmButton.querySelector('small').textContent = (rhythm + 1) + '/' + rhythms.length;
  const notes = score();
  const last = notes[notes.length - 1].start;
  noteButtons.forEach((button, i) => {
    const degree = degrees[i];
    button.dataset.low = degree < 4;
    button.dataset.edited = degree !== Number(initialScore[i]);
    // Keep eight generous tap targets while still showing uneven timing.
    const spacing = (notes[i].start / last + i / (notes.length - 1)) / 2;
    button.style.setProperty('--x', (6.25 + spacing * 87.5) + '%');
    button.style.setProperty('--y', (88 - 7.5 * degree) / 116 * 100 + '%');
    const name = pitchNames[degree];
    const label = isCs()
      ? 'Nota ' + (i + 1) + ', ' + name.replace('B','H') + '. Šipkami nahoru a dolů změníte výšku tónu.'
      : 'Note ' + (i + 1) + ', ' + name + '. Use up and down arrows to change pitch.';
    button.setAttribute('aria-label', label);
  });
}

function stopMelody() {
  cancelAnimationFrame(beatFrame);
  if (playing) {
    playing.onended = null;
    playing.stop();
    playing.disconnect();
    playing = null;
  }
  noteButtons.forEach(b => b.classList.remove('live'));
  playButton.classList.remove('playing');
  playButton.querySelector('[data-l=en]').textContent = 'Play';
  playButton.querySelector('[data-l=cs]').textContent = 'Přehrát';
}

// Render a plucked string entirely on the reader's device.
function renderAudio(notes) {
  const decay = 1.45;
  const length = notes[notes.length - 1].start * secondsPerTick + decay;
  const pcm = new Float32Array(Math.ceil(length * sampleRate));
  notes.forEach(({pitch, start, velocity}, i) => {
    const omega = 2 * Math.PI * 440 * Math.pow(2, (pitch - 69) / 12);
    const offset = Math.round(start * secondsPerTick * sampleRate);
    const damping = i === notes.length - 1 ? 3.5 : 5;
    for (let j = 0; j < sampleRate * decay; j++) {
      const t = j / sampleRate, phase = omega * t;
      const body = Math.sin(phase)
        + .27 * Math.sin(phase * 2.001) * Math.exp(-2 * t)
        + .18 * Math.sin(phase * 3.003) * Math.exp(-5 * t)
        + .12 * Math.sin(phase * 5.012) * Math.exp(-20 * t);
      const envelope = Math.min(1, t / .006, (decay - t) / .11) * Math.exp(-damping * t);
      pcm[offset + j] += .005 * velocity * body * envelope;
    }
  });
  return pcm;
}

function sound(notes, single) {
  stopMelody();
  try {
    audioContext ||= new (window.AudioContext || window.webkitAudioContext)();
    const ctx = audioContext;
    if (ctx.state !== 'running') ctx.resume().catch(() => { errorMessage.hidden = false; });
    const pcm = renderAudio(notes);
    const buffer = ctx.createBuffer(1, pcm.length, sampleRate);
    buffer.copyToChannel(pcm, 0);
    const node = ctx.createBufferSource();
    node.buffer = buffer;
    node.connect(ctx.destination);
    node.onended = () => {
      node.disconnect();
      if (playing === node) {
        playing = null;
        stopMelody();
      }
    };
    const t0 = ctx.currentTime;
    node.start(t0);
    playing = node;
    errorMessage.hidden = true;
    if (single !== undefined) {
      noteButtons[single].classList.add('live');
      return;
    }
    playButton.classList.add('playing');
    playButton.querySelector('[data-l=en]').textContent = 'Stop';
    playButton.querySelector('[data-l=cs]').textContent = 'Zastavit';
    let index = 0;
    function tick() {
      if (node !== playing) return;
      const elapsed = (ctx.currentTime - t0) / secondsPerTick;
      while (index + 1 < notes.length && elapsed >= notes[index + 1].start) index++;
      noteButtons.forEach((button, i) => button.classList.toggle('live', i === index));
      beatFrame = requestAnimationFrame(tick);
    }
    tick();
  } catch {
    stopMelody();
    errorMessage.hidden = false;
  }
}

function exportWav(notes) {
  const pcm = renderAudio(notes);
  const bytes = new ArrayBuffer(44 + pcm.length * 2);
  const view = new DataView(bytes);
  const tag = (offset, text) => [...text].forEach((c, i) => view.setUint8(offset + i, c.charCodeAt(0)));
  tag(0, 'RIFF');
  view.setUint32(4, bytes.byteLength - 8, true);
  tag(8, 'WAVEfmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  tag(36, 'data');
  view.setUint32(40, pcm.length * 2, true);
  pcm.forEach((v, i) => view.setInt16(44 + 2 * i, Math.round(32767 * Math.max(-1, Math.min(1, v))), true));
  return bytes;
}

function exportMidi(notes) {
  // Format 0, 120 bpm, nylon guitar. All eight durations fit one delta-time byte.
  const track = [0,255,81,3,7,161,32, 0,192,24];
  notes.forEach(({pitch, velocity, duration}) => {
    track.push(0,144,pitch,velocity, duration,128,pitch,0);
  });
  track.push(0,255,47,0);
  return Uint8Array.from([
    77,84,104,100,0,0,0,6,0,0,0,1,0,ticksPerBeat,
    77,84,114,107,0,0,0,track.length, ...track
  ]);
}

playButton.addEventListener('click', () => {
  if (playButton.classList.contains('playing')) stopMelody();
  else sound(score());
});
rhythmButton.addEventListener('click', () => {
  rhythm = (rhythm + 1) % rhythms.length;
  drawNotes();
  sound(score());
});
coda.querySelectorAll('[data-file]').forEach(button => button.addEventListener('click', () => {
  const midi = button.dataset.file === 'mid';
  const file = new Blob([midi ? exportMidi(score()) : exportWav(score())], {
    type: midi ? 'audio/midi' : 'audio/wav'
  });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(file);
  const name = isCs() ? 'prazdny-list' : 'blank-page';
  a.download = name + '-' + coda.dataset.score + '-' + (rhythm + 1) + '.' + button.dataset.file;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 12000);
}));
new MutationObserver(drawNotes).observe(root, {attributes: true, attributeFilter: ['lang']});
drawNotes();
