// One tap on the still plays the video with sound. Nothing loads before that tap.
for (const box of document.querySelectorAll('.vsl-box')) {
  const v = box.querySelector('video'), b = box.querySelector('.vsl-play');
  v.controls = false;
  b.hidden = false;
  const show = () => { b.hidden = true; v.controls = true; };
  b.addEventListener('click', () => {
    show();
    v.muted = false;
    v.play().catch(() => {});
    v.focus({ preventScroll: true });
  });
  v.addEventListener('play', show);
  // The button opens the calendar or the questions, so the video stops talking.
  addEventListener('click', (e) => { if (e.target.closest && e.target.closest('a.btn')) v.pause(); });
  addEventListener('hashchange', () => v.pause());
}
