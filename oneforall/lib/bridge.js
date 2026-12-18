// Normalize the two timeline contracts without changing project files or starting a playback loop.
(() => {
  const w = window;
  if (w.__oneforallReady) return;
  const previous = w.__ready;
  const loaded = document.readyState === 'loading'
    ? new Promise(resolve => document.addEventListener('DOMContentLoaded', resolve, { once: true }))
    : Promise.resolve();
  w.__oneforallReady = loaded.then(async () => {
    const ready = w.__ready || previous;
    if (ready && ready !== w.__oneforallReady) await ready;
    if (typeof w.__seek !== 'function') {
      const end = performance.now() + 175000;
      while (w.READY !== true) {
        if (performance.now() > end) throw Error('Timed out waiting for READY. Check the page and its assets.');
        await new Promise(resolve => setTimeout(resolve, 25));
      }
      if (typeof w.render !== 'function') throw Error('Missing render(t) or __seek(t)');
      w.__seek = async t => { await w.render(t); };
    } else if (typeof w.render !== 'function') {
      w.render = t => w.__seek(t);
    }
    const meta = {...w.__meta};
    const duration = meta.dur ?? w.DUR;
    if (!(Number.isFinite(duration) && duration > 0)) throw Error('Give DUR or __meta.dur in seconds.');
    if (w.DUR != null && w.DUR !== duration) throw Error('DUR and __meta.dur disagree.');
    const cuts = meta.cuts ?? w.CUTS ?? [];
    if (!Array.isArray(cuts) || cuts.some(c => !Number.isFinite(c) || c < 0 || c > duration)) {
      throw Error('Use an array of cut times in seconds inside the film.');
    }
    w.__meta = {...meta, dur:duration, cuts:[...new Set(cuts)].sort((a,b) => a-b)};
    w.DUR = duration;
    if (w.EV == null) w.EV = typeof w.__events === 'function' ? await w.__events() : [];
    if (typeof w.__events !== 'function') w.__events = () => w.EV;
    if (document.fonts) await document.fonts.ready;
    w.READY = true;
    return true;
  });
})();
