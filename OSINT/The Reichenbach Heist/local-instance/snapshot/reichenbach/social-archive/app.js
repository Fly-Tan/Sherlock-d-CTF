/**
 * INTHEGRAM - Minimal interactive JS
 * No clues exposed here — pure Instagram-like behaviour.
 */

const likeState   = { marlowe: false, julian: false, maya: false };
const likeCounts  = { marlowe: 1284, julian: 842, maya: 2150 };

// ---- Like toggle ----
function toggleLike(id) {
  likeState[id] = !likeState[id];
  const btn   = document.getElementById(`like-btn-${id}`);
  const count = document.getElementById(`likes-${id}`);

  if (likeState[id]) {
    btn.classList.add('liked');
    likeCounts[id]++;
  } else {
    btn.classList.remove('liked');
    likeCounts[id]--;
  }

  const n = likeCounts[id];
  count.textContent = n >= 1000
    ? (n / 1000).toFixed(n % 1000 === 0 ? 0 : 3).replace(/\.?0+$/, '') + ',000 likes'
    : n + ' likes';
}

// ---- Double-tap to like ----
function triggerLike(id) {
  const anim = document.getElementById(`like-anim-${id}`);
  anim.classList.remove('pop');
  void anim.offsetWidth; // reflow
  anim.classList.add('pop');

  if (!likeState[id]) toggleLike(id);
}

// ---- Focus comment input ----
function focusComment(inputId) {
  const input = document.getElementById(inputId);
  if (input) input.focus();
}

// ---- More menu sheet ----
function openMoreMenu(id) {
  document.getElementById('moreMenuOverlay').classList.add('open');
}

function closeMoreMenu() {
  document.getElementById('moreMenuOverlay').classList.remove('open');
}

// ---- Suggestion follow buttons ----
document.querySelectorAll('.sug-follow-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    if (btn.textContent === 'Follow') {
      btn.textContent = 'Following';
      btn.style.color = '#262626';
    } else {
      btn.textContent = 'Follow';
      btn.style.color = '#0095f6';
    }
  });
});

// ---- Story open (placeholder) ----
function openStory(user) {
  // no-op: stories are visual only for this exercise
}

// ---- Nav active state ----
document.querySelectorAll('.ig-menu-item').forEach(item => {
  item.addEventListener('click', () => {
    document.querySelectorAll('.ig-menu-item').forEach(i => i.classList.remove('active'));
    item.classList.add('active');
  });
});

// ---- Timestamp click-to-reveal (like Instagram's "X hours ago" → exact date) ----
document.querySelectorAll('.ts-toggle').forEach(ts => {
  ts.addEventListener('click', () => {
    const isExpanded = ts.classList.contains('expanded');
    if (isExpanded) {
      ts.textContent = ts.dataset.short;
      ts.classList.remove('expanded');
    } else {
      ts.textContent = ts.dataset.full;
      ts.classList.add('expanded');
    }
  });
});
