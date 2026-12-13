"""Emit LilyPond source from the event model."""
from fractions import Fraction as F
from notation import LY_DUR, MEASURE, measures_of

HEADER = r'''
\header {
  title = "시온의 영광이 빛나는 아침"
  subtitle = "찬송가 550장 (통 248장)"
  subsubtitle = \markup { \italic "%(sub)s" }
  poet = "작사: T. Hastings"
  composer = "작곡: L. Mason (WESLEY)"
  arranger = "편곡: 혼성 4부 합창 · 피아노 · 오르간"
  dedication = \markup \small "여호와의 영광이 네 위에 임하였음이니라 (사 60:1)"
  tagline = \markup \tiny "가사: 새찬송가 550장 · 조판: LilyPond"
}
'''

PAPER = r'''
\paper {
  #(set-paper-size "a4")
  property-defaults.fonts.serif = "NanumMyeongjo"
  property-defaults.fonts.sans = "NanumGothic"
  top-margin = 10\mm
  bottom-margin = 10\mm
  left-margin = 12\mm
  right-margin = 10\mm
  ragged-last-bottom = ##t
  system-system-spacing.basic-distance = #%(sysdist)s
  print-page-number = ##t
}
'''


def dur_ly(d):
    return LY_DUR[F(d)]


def ev_ly(e):
    d = dur_ly(e.dur)
    if e.is_rest:
        if getattr(e, 'spacer', False):
            s = 's' + d
        elif e.full_rest and e.dur == MEASURE:
            s = 'R' + d
        else:
            s = 'r' + d
    else:
        def pl(p):
            return (r'\tweak font-size #-3 ' if p.small else '') + p.ly()
        if len(e.pitches) == 1 and not e.pitches[0].small:
            s = e.pitches[0].ly() + d
        else:
            s = '<' + ' '.join(pl(p) for p in e.pitches) + '>' + d
        if e.tie:
            s += '~'
    if e.slur_start:
        s += '('
    if e.slur_end:
        s += ')'
    for mk in e.marks:
        s += mk
    for dr, t in e.texts:
        s += dr + r'\markup \italic "' + t + '"'
    return s


def voice_ly(evs, other=None, which=0):
    """Emit one voice. If `other` is given (two voices on one staff), switch \\voiceOne/\\oneVoice per measure."""
    out = []
    ms = measures_of(evs)
    oms = measures_of(other) if other is not None else None
    state = None
    for i, m in enumerate(ms):
        line = []
        if oms is not None:
            other_empty = all(getattr(e, 'spacer', False) for _, e in oms[i])
            me_empty = all(getattr(e, 'spacer', False) for _, e in m)
            want = r'\oneVoice' if (other_empty or me_empty) else (r'\voiceOne' if which == 0 else r'\voiceTwo')
            if want != state:
                line.append(want)
                state = want
        line += [ev_ly(e) for _, e in m]
        out.append(' '.join(line) + f' | % {i + 1}')
    return '\n  '.join(out)


def lyrics_ly(evs):
    toks = []
    for e in evs:
        if e.lyric:
            toks.append('"' + e.lyric + '"' + (' __' if e.melisma else ''))
    return ' '.join(toks)


BREAKS = set(range(4, 85, 4)) | {87}


def global_ly(glob, nmeas, breaks=True):
    out = [r'\time 3/4']
    for m in range(1, nmeas + 1):
        g = glob.get(m, {})
        cmds = []
        if 'key' in g:
            cmds.append(r'\key %s \%s' % g['key'])
        if 'tempo' in g:
            txt, bpm = g['tempo']
            cmds.append(r'\tempo "%s"' % txt + (f' 4 = {bpm}' if bpm else ''))
        if 'mark' in g:
            cmds.append(r'\mark \markup \box \bold "%s"' % g['mark'])
        cmds.append('s2.')
        if 'bar' in g:
            cmds.append(r'\bar "%s"' % g['bar'])
        if breaks and m in BREAKS:
            cmds.append(r'\break')
        out.append(' '.join(cmds) + f' % {m}')
    return '\n  '.join(out)


def chords_ly(track, nmeas):
    out = []
    for m in range(1, nmeas + 1):
        toks = []
        for off, d, c in track.m[m]:
            from notation import split_dur
            pieces = split_dur(F(d, 2))
            for p in pieces:
                toks.append(c.ly(dur_ly(p)))
        out.append(' '.join(toks))
    return ' |\n  '.join(out)


CLEF = {'treble': 'treble', 'bass': 'bass', 'treble_8': '"treble_8"'}


class LyWriter:
    def __init__(self, staves, track, glob, nmeas):
        self.st, self.track, self.glob, self.n = staves, track, glob, nmeas

    def defs(self):
        parts = [r'\version "2.24.0"', r'\language "english"']
        parts.append('global = {\n  ' + global_ly(self.glob, self.n) + '\n}')
        parts.append('chordTrack = \\chordmode {\n  ' + chords_ly(self.track, self.n) + '\n}')
        for sid, s in self.st.items():
            for vi, v in enumerate(s.voices):
                other = s.voices[1 - vi] if len(s.voices) == 2 else None
                parts.append(f'{self.vname(sid, vi)} = {{\n  ' + voice_ly(v, other, vi) + '\n}')
            if any(e.lyric for e in s.voices[0]):
                parts.append(f'{self.vname(sid, 0)}Lyr = \\lyricmode {{\n  ' + lyrics_ly(s.voices[0]) + '\n}')
        return '\n\n'.join(parts)

    @staticmethod
    def vname(sid, vi):
        return 'mus' + sid.capitalize().replace('_', '') + 'ABCD'[vi]

    # --- building blocks
    def chordnames(self):
        return r'''\new ChordNames \with { \override ChordName.font-size = #0.5 } { \set chordChanges = ##t \chordTrack }'''

    def vocal_staff(self, sid, remove='\\RemoveEmptyStaves', small=False):
        s = self.st[sid]
        vn = self.vname(sid, 0)
        mag = r'\magnifyStaff #3/4' if small else ''
        lyr = ''
        if any(e.lyric for e in s.voices[0]):
            lyr = rf'''\new Lyrics \with {{ \override LyricText.font-size = #{-2 if small else 0} }} \lyricsto "{sid}" {{ \{vn}Lyr }}'''
        return rf'''\new Staff = "{sid}" \with {{ instrumentName = "{s.name}" shortInstrumentName = "{s.short}" {remove} {mag} midiInstrument = "{s.midi}" }}
      << \clef {CLEF[s.clef]} \global \new Voice = "{sid}" {{ \dynamicUp \{vn} }} >>
    {lyr}'''

    def choir(self, which=('desc', 'sop', 'alt', 'ten', 'bas')):
        inner = []
        for sid in which:
            rem = r'\RemoveAllEmptyStaves' if sid == 'desc' else r'\RemoveEmptyStaves'
            inner.append(self.vocal_staff(sid, rem))
        return r'\new ChoirStaff <<' + '\n    '.join(inner) + '\n  >>'

    def kbd_staff(self, sid, small=False, remove=False):
        s = self.st[sid]
        mag = r'\magnifyStaff #3/4' if small else ''
        if remove:
            mag += r' \RemoveEmptyStaves'
        vs = []
        for vi in range(len(s.voices)):
            vs.append(rf'\new Voice {{ \{self.vname(sid, vi)} }}')
        name = f'instrumentName = "{s.name}" shortInstrumentName = "{s.short}"' if s.name else ''
        return rf'''\new Staff = "{sid}" \with {{ {name} {mag} midiInstrument = "{s.midi}" }} << \clef {CLEF[s.clef]} \global {' '.join(vs)} >>'''

    def piano(self, small=False):
        return rf'''\new PianoStaff \with {{ instrumentName = "Piano" shortInstrumentName = "Pno." }} <<
    {self.kbd_staff('pr', small).replace('instrumentName = "Piano" shortInstrumentName = "Pno."', '')}
    {self.kbd_staff('pl', small)}
  >>'''

    def organ(self, remove=False):
        return rf'''\new StaffGroup \with {{ systemStartDelimiter = #'SystemStartBrace }} <<
    \new PianoStaff \with {{ instrumentName = "Organ" shortInstrumentName = "Org." }} <<
      {self.kbd_staff('or', remove=remove).replace('instrumentName = "Organ" shortInstrumentName = "Org."', '')}
      {self.kbd_staff('ol', remove=remove)}
    >>
    {self.kbd_staff('ped', remove=remove)}
  >>'''

    def cue(self):
        return rf'''\new Staff = "cue" \with {{ instrumentName = "Melody" shortInstrumentName = "Mel." \magnifyStaff #2/3 }} << \global \new Voice {{ \{self.vname('cue', 0)} }} >>'''

    def document(self, body, sub, staffsize=15, sysdist=12, midi=False, extra_layout='', max_sys=None):
        mid = "\\midi { \\context { \\Score midiChannelMapping = #'instrument } }" if midi else ''
        return (self.defs() + '\n\n'
                + f'#(set-global-staff-size {staffsize})\n'
                + PAPER % {'sysdist': sysdist}
                + (f'\\paper {{ max-systems-per-page = {max_sys} }}\n' if max_sys else '')
                + HEADER % {'sub': sub}
                + r'''
\score {
  <<
  ''' + body + r'''
  >>
  \layout {
    \context { \Score \override RehearsalMark.font-size = #1 \override BarNumber.font-size = #-1 }
    \context { \Staff \override VerticalAxisGroup.remove-first = ##f }
    \context { \Score \override NonMusicalPaperColumn.line-break-permission = ##f }
    ''' + extra_layout + r'''
  }
  ''' + mid + '\n}\n')
