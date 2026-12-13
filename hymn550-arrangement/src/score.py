"""Score container + accompaniment pattern generators driven by the chord track."""
from fractions import Fraction as F
from notation import (Ev, Chord, parse_music, normalize, pick_voicing, pick_bass,
                      chord_tone_near, MEASURE, total, Pitch)

E8 = F(1, 2)


class Track:
    """Chord track: measure -> list of (offset_in_eighths, dur_eighths, Chord)."""

    def __init__(self):
        self.m = {}

    def add(self, measure, spec):
        """spec like 'Ab 4, Eb/G 2'  (durations in eighths; must sum to 6)."""
        segs, off = [], 0
        for part in spec.split(','):
            sym, d = part.split()
            d = int(d)
            segs.append((off, d, Chord(sym)))
            off += d
        if off != 6:
            raise ValueError(f'm{measure}: chord track sums to {off}')
        self.m[measure] = segs

    def at(self, measure, eighth):
        for off, d, c in self.m[measure]:
            if off <= eighth < off + d:
                return c
        raise KeyError((measure, eighth))

    def segs(self, measure, min_len=1):
        segs = list(self.m[measure])
        if min_len > 1:
            merged = []
            for s in segs:
                if s[1] < min_len and merged:
                    o, d, c = merged[-1]
                    merged[-1] = (o, d + s[1], c)
                elif s[1] < min_len:
                    merged.append(s)
                else:
                    if merged and merged[-1][1] < min_len:
                        o, d, c = merged.pop()
                        merged.append((o, d + s[1], s[2]))
                    else:
                        merged.append(s)
            segs = merged
        return segs


class Staff:
    def __init__(self, sid, name, short, clef='treble', nvoices=1, midi='acoustic grand'):
        self.id, self.name, self.short, self.clef = sid, name, short, clef
        self.voices = [[] for _ in range(nvoices)]
        self.lyrics = {}      # voice index -> list of (measure_from, text) chunks
        self.midi = midi

    def add(self, v, evs):
        self.voices[v].extend(evs)


def spacer(nmeas):
    out = []
    for _ in range(nmeas):
        e = Ev([], MEASURE)
        e.spacer = True
        out.append(e)
    return out


def rests(nmeas):
    out = []
    for _ in range(nmeas):
        e = Ev([], MEASURE)
        e.full_rest = True
        out.append(e)
    return out


def music(src, where=''):
    return normalize(parse_music(src, where))


def chordev(pitches, dur):
    return Ev([p.copy() for p in pitches], dur)


def _mark_first(evs, marks):
    if marks and evs:
        for mk in marks:
            if mk.startswith('^') or mk.startswith('_'):
                evs[0].texts.append((mk[0], mk[1:].strip('"')))
            else:
                evs[0].marks.append(mk)


# ------------------------------------------------------------------ generators
class Gen:
    """Keeps voicing continuity between calls."""

    def __init__(self, track):
        self.t = track
        self.prev = {}

    def _v(self, key, chord, n, lo, hi, center=None):
        v = pick_voicing(chord, n, lo, hi, self.prev.get(key), center)
        self.prev[key] = v
        return v

    def _b(self, key, chord, lo, hi):
        b = pick_bass(chord, lo, hi, self.prev.get(key))
        self.prev[key] = b
        return b

    # --- RH held chords per segment
    def hold(self, measures, key, n, lo, hi, min_len=1, marks=None, tie_same=True, center=None):
        out = []
        last = None
        for m in measures:
            for off, d, c in self.t.segs(m, min_len):
                v = self._v(key, c, n, lo, hi, center)
                e = Ev(v, d * E8)
                if tie_same and last is not None and [p.midi for p in last.pitches] == [p.midi for p in v]:
                    last.tie = True
                out.append(e)
                last = e
        out = normalize(out)
        _mark_first(out, marks)
        return out

    # --- single line held (organ LH inner voice)
    def inner(self, measures, key, lo, hi, min_len=2, marks=None):
        out, last = [], None
        for m in measures:
            for off, d, c in self.t.segs(m, min_len):
                prev = self.prev.get(key)
                tgt = prev.midi if prev else (lo + hi) // 2
                p = chord_tone_near(c, tgt)
                while p.midi > hi:
                    p = p.copy(-1)
                while p.midi < lo:
                    p = p.copy(1)
                self.prev[key] = p
                e = Ev([p], d * E8)
                if last is not None and last.pitches[0].midi == p.midi:
                    last.tie = True
                out.append(e)
                last = e
        out = normalize(out)
        _mark_first(out, marks)
        return out

    # --- bass held per segment (pedal / LH), optional octave doubling
    def bass(self, measures, key, lo, hi, octave=False, min_len=2, marks=None, tie_same=True):
        out, last = [], None
        for m in measures:
            for off, d, c in self.t.segs(m, min_len):
                b = self._b(key, c, lo, hi)
                ps = [b, b.copy(1)] if octave else [b]
                e = Ev(ps, d * E8)
                if tie_same and last is not None and last.pitches[0].midi == b.midi:
                    last.tie = True
                out.append(e)
                last = e
        out = normalize(out)
        _mark_first(out, marks)
        return out

    # --- 'light 3': LH bass (held), RH chords on beats 2 & 3
    def light3(self, measures, key, rh_lo, rh_hi, b_lo, b_hi, marks_r=None, marks_l=None):
        rh, lh = [], []
        for m in measures:
            beats = [self.t.at(m, 2 * b) for b in range(3)]
            # LH: group equal chords
            b = 0
            while b < 3:
                c = beats[b]
                n = 1
                while b + n < 3 and beats[b + n].sym == c.sym:
                    n += 1
                bp = self._b(key + 'B', c, b_lo, b_hi)
                lh.append(Ev([bp], F(n)))
                b += n
            rh.append(Ev([], F(1)))
            for b in (1, 2):
                v = self._v(key + 'R', beats[b], 3, rh_lo, rh_hi)
                rh.append(Ev(v, F(1)))
        rh, lh = normalize(rh), normalize(lh)
        _mark_first(rh, marks_r)
        _mark_first(lh, marks_l)
        return rh, lh

    # --- flowing LH eighths: bass, 5th, 8ve, 10th, 8ve, 5th
    FIG = [0, 7, 12, 16, 12, 7]

    def flow(self, measures, key, b_lo, b_hi, marks=None, fig=None):
        fig = fig or self.FIG
        out = []
        for m in measures:
            segs = self.t.segs(m)
            bassp = None
            for i in range(6):
                for off, d, c in segs:
                    if off <= i < off + d:
                        start, chord = off, c
                if i == start:
                    bassp = self._b(key, chord, b_lo, b_hi)
                    pos = 0
                else:
                    pos = i - start
                if pos == 0:
                    p = bassp
                else:
                    p = chord_tone_near(chord, bassp.midi + fig[pos], above=bassp.midi)
                out.append(Ev([p], E8))
        _mark_first(out, marks)
        return out

    # --- RH broken eighths over a held voicing
    def arp(self, measures, key, lo, hi, pattern=(2, 1, 0, 1, 2, 1), marks=None):
        out = []
        for m in measures:
            for i in range(6):
                c = self.t.at(m, i)
                if i == 0 or self.t.at(m, i - 1) is not c:
                    v = self._v(key, c, 3, lo, hi)
                out.append(Ev([v[pattern[i]]], E8))
        _mark_first(out, marks)
        return out

    # --- RH octaves on a melody with inner chord tones
    def octaves(self, measures, melody_measures, max_inner=2, marks=None):
        out = []
        for m, mel in zip(measures, melody_measures):
            pos = F(0)
            for e in mel:
                if e.is_rest:
                    out.append(Ev([], e.dur))
                else:
                    top = max(e.pitches, key=lambda p: p.midi)
                    c = self.t.at(m, int(pos / E8))
                    low = top.copy(-1)
                    inner = []
                    for s, a in c.tones:
                        from notation import pitch_from_spell
                        p = pitch_from_spell(s, a, top.midi - 6)
                        for q in (p, p.copy(1), p.copy(-1)):
                            if low.midi < q.midi < top.midi and q.pc != top.pc and all(q.midi != x.midi for x in inner):
                                inner.append(q)
                    inner = sorted(inner, key=lambda p: -p.midi)[:max_inner]
                    ne = Ev([low] + sorted(inner, key=lambda p: p.midi) + [top], e.dur)
                    ne.tie = e.tie
                    out.append(ne)
                pos += e.dur
        _mark_first(out, marks)
        return out

    # --- LH octaves on every beat
    def lh_beats(self, measures, key, lo, hi, marks=None):
        out = []
        for m in measures:
            for b in range(3):
                c = self.t.at(m, 2 * b)
                c2 = self.t.at(m, 2 * b + 1)
                p = self._b(key, c, lo, hi)
                if c2 is c:
                    out.append(Ev([p, p.copy(1)], F(1)))
                else:
                    out.append(Ev([p, p.copy(1)], E8))
                    p2 = self._b(key, c2, lo, hi)
                    out.append(Ev([p2, p2.copy(1)], E8))
        _mark_first(out, marks)
        return out


def copy_voice(evs, doct=0, strip_texts=True, strip_slurs=False, strip_marks=False):
    out = []
    for e in evs:
        c = e.clone()
        c.pitches = [p.copy(doct) for p in c.pitches]
        if strip_texts:
            c.texts = []
        if strip_slurs:
            c.slur_start = c.slur_end = False
        if strip_marks:
            c.marks = [mk for mk in c.marks if mk == '\\fermata']
        out.append(c)
    return out


def slice_measures(evs, m_from, m_to, first_measure=1):
    """Return events of measures m_from..m_to (inclusive) from a voice starting at first_measure."""
    start = (m_from - first_measure) * MEASURE
    end = (m_to - first_measure + 1) * MEASURE
    out, pos = [], F(0)
    for e in evs:
        if start <= pos < end:
            out.append(e)
        pos += e.dur
    return out


def by_measure(evs, m_from, m_to, first_measure=1):
    res = []
    for m in range(m_from, m_to + 1):
        res.append(slice_measures(evs, m, m, first_measure))
    return res
