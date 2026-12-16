"""Exact caption timing: a small free speech recogniser (faster-whisper, runs on the GitHub machine, no API)
listens to the finished voice and tells WHEN each word was spoken. The recognised words are matched to the
script words (spelling differences do not matter), unmatched words are placed between their neighbours.
Returns None if it can not do it reliably; the engine then falls back to its estimate."""
import difflib, os, re, unicodedata
import numpy as np

_MODEL = None
MODEL_NAME = os.environ.get('ALIGN_MODEL', 'small')


def norm(w):
    w = unicodedata.normalize('NFKD', w.lower())
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', w)


def _model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel(MODEL_NAME, device='cpu', compute_type='int8')
    return _MODEL


def recognise(pcm, sr, lang, text):
    """[(start, end, word)] heard in the audio"""
    import scipy.signal as ss
    audio = pcm.astype(np.float32)
    if sr != 16000: audio = ss.resample_poly(audio, 16000, sr).astype(np.float32)
    segs, _ = _model().transcribe(audio, language=lang, word_timestamps=True, initial_prompt=text,
                                  beam_size=5, vad_filter=False, condition_on_previous_text=False)
    return [(w.start, w.end, w.word) for s in segs for w in (s.words or [])]


def match(toks, heard, dur):
    """map heard (start, end, word) onto the script tokens; None if too few words match"""
    a = [norm(t) for t in toks]
    b = [norm(w) for _, _, w in heard]
    times = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (heard[blk.b + k][0], heard[blk.b + k][1])
    # also accept near-identical words (e.g. a missed diacritic or a split word)
    for i, t in enumerate(times):
        if t is None and a[i]:
            best = max(range(len(b)), key=lambda j: difflib.SequenceMatcher(None, a[i], b[j]).ratio(), default=None)
            if best is not None and difflib.SequenceMatcher(None, a[i], b[best]).ratio() > 0.75:
                prev = max([x[1] for x in times[:i] if x] or [0])
                if heard[best][0] >= prev - 0.05: times[i] = (heard[best][0], heard[best][1])
    good = sum(1 for t in times if t)
    if good < max(2, 0.4 * len([x for x in a if x])): return None
    # fill gaps between known neighbours, proportional to word length
    out, i, n = [], 0, len(toks)
    while i < n:
        if times[i]:
            out.append((times[i][0], times[i][1], toks[i])); i += 1; continue
        j = i
        while j < n and not times[j]: j += 1
        lo = out[-1][1] if out else 0.0
        hi = times[j][0] if j < n else dur
        if hi < lo: hi = lo
        lens = [max(1, len(norm(t))) for t in toks[i:j]]; tot = sum(lens); t0 = lo
        for t, L in zip(toks[i:j], lens):
            d = (hi - lo) * L / tot; out.append((t0, t0 + d, t)); t0 += d
        i = j
    # keep order monotonic
    fixed, last = [], 0.0
    for s, e, w in out:
        s = max(s, last); e = max(e, s + 0.05); fixed.append((s, e, w)); last = s
    return fixed


def align(pcm, sr, lang, text):
    toks = text.split()
    try:
        heard = recognise(pcm, sr, lang, text)
    except Exception as e:
        print('align: speech recogniser not available -', type(e).__name__, str(e)[:80], flush=True)
        return None
    res = match(toks, heard, len(pcm) / sr)
    if res is None: print('align: too few words matched, using estimate', flush=True)
    return res
