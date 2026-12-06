// ============ الأصوات عبر Web Audio API (بدون ملفات خارجية) ============
let audioCtx = null;
function getCtx() { if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)(); return audioCtx; }

function playTone(freq, duration, type='sine', volume=0.15) {
  if (!sessionStorage.getItem('soundOn') || sessionStorage.getItem('soundOn')==='false') return;
  try {
    const ctx = getCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type; osc.frequency.value = freq;
    gain.gain.setValueAtTime(volume, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start(); osc.stop(ctx.currentTime + duration);
  } catch(e) {}
}

function playSendSound() { playTone(800, 0.1, 'sine', 0.1); setTimeout(()=>playTone(1000, 0.15, 'sine', 0.1), 100); }
function playReceiveSound() { playTone(600, 0.15, 'triangle', 0.15); setTimeout(()=>playTone(800, 0.2, 'triangle', 0.15), 150); }
function playClickSound() { playTone(1200, 0.05, 'sine', 0.05); }

// تهيئة الصوت من localStorage
if (localStorage.getItem('sound') === null) localStorage.setItem('sound', 'true');
sessionStorage.setItem('soundOn', localStorage.getItem('sound'));

function toggleSound() {
  const cur = localStorage.getItem('sound') === 'true';
  localStorage.setItem('sound', !cur);
  sessionStorage.setItem('soundOn', !cur);
  document.getElementById('soundIcon').textContent = !cur ? '🔊' : '🔇';
  if (!cur) playClickSound();
  fetch('/toggle_sound');
}

function toggleTheme() {
  document.documentElement.classList.toggle('dark');
  localStorage.theme = document.documentElement.classList.contains('dark') ? 'dark' : 'light';
  playClickSound();
}

// ============ Polling للرسائل غير المقروءة ============
{% if current_user.is_authenticated %}
setInterval(() => {
  fetch('/api/unread_count').then(r=>r.json()).then(d => {
    const badge = document.getElementById('msgBadge');
    if (badge) {
      if (d.count > 0) {
        badge.textContent = d.count; badge.classList.remove('hidden');
        if (parseInt(badge.dataset.last||'0') < d.count) playReceiveSound();
        badge.dataset.last = d.count;
      } else badge.classList.add('hidden');
    }
  });
}, 8000);
{% endif %}

// نغمة عند النقر على الأزرار الرئيسية
document.addEventListener('click', e => {
  if (e.target.matches('button, a, input[type=submit]')) playClickSound();
});