"""Small notation engine: a LilyPond-like input language -> event model -> LilyPond / MusicXML.

Input syntax (English note names, absolute octaves, c' = middle C):
  af'2.  cs''8  r4  R2.*4  <c' ef' af'>4  q  ~ ( )  \\p \\mf \\< \\! \\fermata  ^"text"  _"text"
  a note name followed by '@' inside a chord is printed small (ossia).
  '|' is a bar check (validated against 3/4).
"""
import re
from fractions import Fraction as F

LETTERS = 'CDEFGAB'
STEP_SEMI = [0, 2, 4, 5, 7, 9, 11]
ACC_LY = {0: '', 1: 's', 2: 'ss', -1: 'f', -2: 'ff'}
MEASURE = F(3)  # 3/4 in quarter lengths


class Pitch:
    __slots__ = ('step', 'alter', 'octave', 'small')

    def __init__(self, step, alter, octave, small=False):
        self.step, self.alter, self.octave, self.small = step, alter, octave, small

    @property
    def midi(self):
        return 12 * (self.octave + 1) + STEP_SEMI[self.step] + self.alter

    @property
    def pc(self):
        return (STEP_SEMI[self.step] + self.alter) % 12

    def ly(self):
        n = self.octave - 3
        return LETTERS[self.step].lower() + ACC_LY[self.alter] + ("'" * n if n > 0 else ',' * (-n))

    def name(self):
        return LETTERS[self.step] + {0: '', 1: '#', 2: '##', -1: 'b', -2: 'bb'}[self.alter] + str(self.octave)

    def m21(self):
        return LETTERS[self.step] + {0: '', 1: '#', 2: '##', -1: '-', -2: '--'}[self.alter] + str(self.octave)

    def copy(self, doct=0):
        return Pitch(self.step, self.alter, self.octave + doct, self.small)

    def __repr__(self):
        return self.name()


def pitch_from_spell(step, alter, midi_target):
    """Return the Pitch with given spelling whose midi is closest to midi_target."""
    best = None
    for octv in range(0, 9):
        p = Pitch(step, alter, octv)
        d = abs(p.midi - midi_target)
        if best is None or d < best[0]:
            best = (d, p)
    return best[1]


class Ev:
    def __init__(self, pitches, dur):
        self.pitches = pitches      # [] = rest
        self.dur = F(dur)
        self.tie = False
        self.slur_start = False
        self.slur_end = False
        self.marks = []             # lilypond postfix like \p \< \fermata ->
        self.texts = []             # (dir, text)
        self.lyric = None
        self.melisma = False        # syllable continues (extender)
        self.full_rest = False

    @property
    def is_rest(self):
        return not self.pitches

    def clone(self):
        e = Ev([p.copy() for p in self.pitches], self.dur)
        e.tie, e.slur_start, e.slur_end = self.tie, self.slur_start, self.slur_end
        e.marks, e.texts = list(self.marks), list(self.texts)
        e.full_rest = self.full_rest
        if getattr(self, 'spacer', False):
            e.spacer = True
        return e


PITCH_RE = re.compile(r"([a-g])(ss|ff|s|f)?([',]*)(@?)$")
DUR_RE = re.compile(r"(\d+)(\.*)")
TOKEN_RE = re.compile(r'(?:\\[<>!]|<[^>]*>|"[^"]*"|[^\s"<])+')
POST_RE = re.compile(r'~|\(|\)|\\[<>!]|\\[a-zA-Z]+|[\^_]"[^"]*"|->|-\.|--')


def parse_pitch(tok):
    m = PITCH_RE.match(tok)
    if not m:
        raise ValueError('bad pitch ' + tok)
    step = 'cdefgab'.index(m.group(1))
    alter = {None: 0, 's': 1, 'ss': 2, 'f': -1, 'ff': -2}[m.group(2)]
    marks = m.group(3)
    octv = 3 + marks.count("'") - marks.count(',')
    return Pitch(step, alter, octv, small=bool(m.group(4)))


def parse_dur(s):
    m = DUR_RE.match(s)
    base = F(4, int(m.group(1)))
    d, add = base, base
    for _ in m.group(2):
        add /= 2
        d += add
    return d, m.end()


def parse_music(src, where=''):
    evs = []
    cur = F(0)
    last_dur = F(1)
    last_pitches = None
    for tok in TOKEN_RE.findall(src):
        if tok == '|':
            if cur % MEASURE != 0:
                raise ValueError(f'bar check failed {where} at {float(cur)} ({len(evs)} events)')
            continue
        if tok.startswith('<'):
            inner, rest = tok[1:tok.index('>')], tok[tok.index('>') + 1:]
            pitches = [parse_pitch(t) for t in inner.split()]
        else:
            m = re.match(r"(R|r|s(?=\d|$)|q|[a-g](?:ss|ff|s|f)?[',]*@?)(.*)$", tok)
            if not m:
                raise ValueError(f'bad token {tok!r} {where}')
            head, rest = m.group(1), m.group(2)
            if head in ('r', 'R', 's'):
                pitches = []
            elif head == 'q':
                pitches = [p.copy() for p in last_pitches]
            else:
                pitches = [parse_pitch(head)]
        mult = 1
        if rest and rest[0].isdigit():
            d, n = parse_dur(rest)
            last_dur = d
            rest = rest[n:]
        d = last_dur
        if rest.startswith('*'):
            m2 = re.match(r'\*(\d+)', rest)
            mult = int(m2.group(1))
            rest = rest[m2.end():]
        for k in range(mult):
            e = Ev([p.copy() for p in pitches], d)
            if not pitches and tok.startswith('R'):
                e.full_rest = True
            if not pitches and tok.startswith('s'):
                e.spacer = True
            evs.append(e)
            cur += d
        e = evs[-1]
        for pm in POST_RE.findall(rest):
            if pm == '~':
                e.tie = True
            elif pm == '(':
                e.slur_start = True
            elif pm == ')':
                e.slur_end = True
            elif pm[0] in '^_':
                e.texts.append((pm[0], pm[2:-1]))
            else:
                e.marks.append(pm)
        leftover = POST_RE.sub('', rest)
        if leftover.strip():
            raise ValueError(f'unparsed {leftover!r} in {tok!r} {where}')
        if pitches:
            last_pitches = pitches
    if cur % MEASURE != 0:
        raise ValueError(f'{where}: total {float(cur)} not whole measures')
    return evs


# ---------------------------------------------------------------- durations
ALLOWED = [F(3), F(2), F(3, 2), F(1), F(3, 4), F(1, 2), F(1, 4)]
LY_DUR = {F(3): '2.', F(2): '2', F(3, 2): '4.', F(1): '4', F(3, 4): '8.', F(1, 2): '8', F(1, 4): '16'}


def split_dur(d):
    out = []
    while d > 0:
        for a in ALLOWED:
            if a <= d:
                out.append(a)
                d -= a
                break
        else:
            raise ValueError('cannot split')
    return out


def normalize(evs):
    """Split unrepresentable durations into tied pieces; split events crossing barlines."""
    out = []
    pos = F(0)
    for e in evs:
        remaining = e.dur
        pieces = []
        while remaining > 0:
            room = MEASURE - (pos % MEASURE)
            take = min(room, remaining)
            for p in split_dur(take):
                pieces.append(p)
            pos += take
            remaining -= take
        if len(pieces) == 1:
            out.append(e)
            continue
        for i, p in enumerate(pieces):
            c = e.clone()
            c.dur = p
            if i > 0:
                c.marks, c.texts, c.slur_start = [], [], False
            if i < len(pieces) - 1:
                c.slur_end = False
                if not e.is_rest:
                    c.tie = True
            else:
                c.tie = e.tie
            c.full_rest = False
            out.append(c)
    return out


def total(evs):
    return sum((e.dur for e in evs), F(0))


def measures_of(evs):
    """Split into list of measures (lists of (offset, ev))."""
    res, cur, pos = [], [], F(0)
    for e in evs:
        cur.append((pos % MEASURE, e))
        pos += e.dur
        if pos % MEASURE == 0:
            res.append(cur)
            cur = []
    if cur:
        res.append(cur)
    return res


# ---------------------------------------------------------------- lyrics
def assign_lyrics(evs, text):
    syls = text.split()
    i = 0
    in_slur = False
    prev_tied = False
    last_sung = None
    for e in evs:
        e.lyric = None
        if e.is_rest:
            prev_tied = False
            continue
        gets = not prev_tied and not in_slur
        if gets:
            if i >= len(syls):
                raise ValueError(f'not enough syllables (needed more after {i})')
            e.lyric = syls[i]
            i += 1
            last_sung = e
        else:
            if last_sung is not None:
                last_sung.melisma = True
        if e.slur_start:
            in_slur = True
        if e.slur_end:
            in_slur = False
        prev_tied = e.tie
    if i != len(syls):
        raise ValueError(f'{len(syls) - i} unused syllables: {syls[i:i + 5]}')
    return evs


# ---------------------------------------------------------------- chord symbols
QUAL = {
    '': [(0, 0), (2, 4), (4, 7)],
    'm': [(0, 0), (2, 3), (4, 7)],
    '7': [(0, 0), (2, 4), (4, 7), (6, 10)],
    'm7': [(0, 0), (2, 3), (4, 7), (6, 10)],
    'maj7': [(0, 0), (2, 4), (4, 7), (6, 11)],
    'sus4': [(0, 0), (3, 5), (4, 7)],
    '7sus4': [(0, 0), (3, 5), (4, 7), (6, 10)],
    'sus2': [(0, 0), (1, 2), (4, 7)],
    'add9': [(0, 0), (2, 4), (4, 7), (1, 2)],
    '9': [(0, 0), (2, 4), (4, 7), (6, 10), (1, 2)],
    'maj9': [(0, 0), (2, 4), (4, 7), (6, 11), (1, 2)],
    'm9': [(0, 0), (2, 3), (4, 7), (6, 10), (1, 2)],
    'dim7': [(0, 0), (2, 3), (4, 6), (6, 9)],
    'm7b5': [(0, 0), (2, 3), (4, 6), (6, 10)],
    '6': [(0, 0), (2, 4), (4, 7), (5, 9)],
}
SYM_RE = re.compile(r'([A-G])([b#]?)(maj9|maj7|7sus4|sus4|sus2|add9|m7b5|m9|m7|dim7|m|9|7|6|)(?:/([A-G])([b#]?))?$')


def spell(step, alter, steps, semis):
    s = (step + steps) % 7
    target = (STEP_SEMI[step] + alter + semis) % 12
    a = ((target - STEP_SEMI[s] + 6) % 12) - 6
    return (s, a)


class Chord:
    def __init__(self, sym):
        m = SYM_RE.match(sym)
        if not m:
            raise ValueError('bad chord ' + sym)
        self.sym = sym
        step = LETTERS.index(m.group(1))
        alter = {'': 0, 'b': -1, '#': 1}[m.group(2)]
        self.qual = m.group(3)
        self.root = (step, alter)
        self.tones = [spell(step, alter, a, b) for a, b in QUAL[self.qual]]
        if m.group(4):
            self.bass = (LETTERS.index(m.group(4)), {'': 0, 'b': -1, '#': 1}[m.group(5)])
        else:
            self.bass = self.root
        self.pcs = {(STEP_SEMI[s] + a) % 12 for s, a in self.tones}

    def ly(self, dur):
        def nm(sa):
            return 'cdefgab'[sa[0]] + ACC_LY[sa[1]]
        q = {'': '', 'm': ':m', '7': ':7', 'm7': ':m7', 'maj7': ':maj7', 'sus4': ':sus4', '7sus4': ':sus4.7',
             'sus2': ':sus2', 'add9': ':5.9', '9': ':9', 'maj9': ':maj9', 'm9': ':m9', 'dim7': ':dim7',
             'm7b5': ':m7.5-', '6': ':6'}[self.qual]
        s = nm(self.root) + dur + q
        if self.bass != self.root:
            s += '/' + nm(self.bass)
        return s

    def m21(self):
        def nm(sa):
            return LETTERS[sa[0]] + {0: '', 1: '#', -1: '-'}[sa[1]]
        s = nm(self.root) + {'m7b5': 'm7b5', 'dim7': 'o7', 'maj9': 'M9', 'sus2': 'sus2'}.get(self.qual, self.qual)
        if self.bass != self.root:
            s += '/' + nm(self.bass)
        return s


def realize(sa, target):
    return pitch_from_spell(sa[0], sa[1], target)


def close_voicings(chord, n, lo, hi):
    tones = list(chord.tones)
    if len(tones) > n:  # drop the 5th first
        tones = [t for i, t in enumerate(tones) if i != 2][:n]
    while len(tones) < n:
        tones = tones + [chord.root]
    res = []
    uniq = []
    for t in tones:
        if t not in uniq:
            uniq.append(t)
    for rot in range(len(tones)):
        order = tones[rot:] + tones[:rot]
        for base in range(lo, hi + 1):
            first = order[0]
            p0 = pitch_from_spell(first[0], first[1], base)
            if p0.midi != base:
                continue
            stack = [p0]
            ok = True
            for t in order[1:]:
                p = pitch_from_spell(t[0], t[1], stack[-1].midi + 6)
                while p.midi <= stack[-1].midi:
                    p = p.copy(1)
                while p.midi - stack[-1].midi > 12:
                    p = p.copy(-1)
                stack.append(p)
            if stack[-1].midi > hi:
                ok = False
            if ok and stack[-1].midi - stack[0].midi <= 12:
                res.append(stack)
    return res


def pick_voicing(chord, n, lo, hi, prev=None, center=None):
    cands = close_voicings(chord, n, lo, hi)
    if not cands:
        raise ValueError(f'no voicing for {chord.sym} in {lo}-{hi}')
    if center is None:
        center = (lo + hi) / 2

    def cost(v):
        c = abs(sum(p.midi for p in v) / len(v) - center) * 0.3
        if prev:
            pm = sorted(p.midi for p in prev)
            vm = sorted(p.midi for p in v)
            if len(pm) == len(vm):
                c += sum(abs(a - b) for a, b in zip(pm, vm))
            else:
                c += abs(sum(pm) / len(pm) - sum(vm) / len(vm)) * len(vm)
        return c
    return min(cands, key=cost)


def pick_bass(chord, lo, hi, prev=None):
    cands = []
    for m in range(lo, hi + 1):
        p = pitch_from_spell(chord.bass[0], chord.bass[1], m)
        if p.midi == m:
            cands.append(p)
    if not cands:
        raise ValueError('no bass')
    tgt = prev.midi if prev is not None else (lo + hi) / 2
    return min(cands, key=lambda p: (abs(p.midi - tgt), -p.midi))


def chord_tone_near(chord, target, above=None):
    best = None
    for s, a in chord.tones + [chord.bass]:
        p = pitch_from_spell(s, a, target)
        for q in (p, p.copy(1), p.copy(-1)):
            if above is not None and q.midi <= above:
                continue
            d = abs(q.midi - target)
            if best is None or d < best[0] or (d == best[0] and q.midi > best[1].midi):
                best = (d, q)
    return best[1]
