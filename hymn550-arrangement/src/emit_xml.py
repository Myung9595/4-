"""Emit MusicXML (for Logic Pro / Cubase / MuseScore / Sibelius) via music21."""
from music21 import (stream, note, chord, meter, key, tempo, clef, bar, harmony, dynamics,
                     expressions, spanner, tie, layout, instrument, metadata, articulations)
from notation import measures_of

DYN = {'\\pp', '\\p', '\\mp', '\\mf', '\\f', '\\ff'}
CLEFS = {'treble': clef.TrebleClef, 'bass': clef.BassClef, 'treble_8': clef.Treble8vbClef}
INSTR = {'desc': instrument.Soprano, 'sop': instrument.Soprano, 'alt': instrument.Alto,
         'ten': instrument.Tenor, 'bas': instrument.Bass, 'pr': instrument.Piano, 'pl': instrument.Piano,
         'or': instrument.PipeOrgan, 'ol': instrument.PipeOrgan, 'ped': instrument.PipeOrgan}


def make_note(ev):
    if ev.is_rest:
        r = note.Rest(quarterLength=float(ev.dur))
        if getattr(ev, 'spacer', False):
            r.style.hideObjectOnPrint = True
        elif ev.full_rest:
            r.fullMeasure = True
        return r
    if len(ev.pitches) == 1:
        n = note.Note(ev.pitches[0].m21(), quarterLength=float(ev.dur))
    else:
        n = chord.Chord([p.m21() for p in ev.pitches], quarterLength=float(ev.dur))
    if ev.lyric:
        n.lyric = ev.lyric
    for mk in ev.marks:
        if mk == '\\fermata':
            n.expressions.append(expressions.Fermata())
        elif mk == '->':
            n.articulations.append(articulations.Accent())
        elif mk == '-.':
            n.articulations.append(articulations.Staccato())
        elif mk == '--':
            n.articulations.append(articulations.Tenuto())
    return n


def make_part(staff, nmeas, glob, track=None, part_cls=stream.Part, name=None):
    p = part_cls()
    p.id = staff.id
    p.partName = name if name is not None else staff.name
    p.partAbbreviation = staff.short
    vms = [measures_of(v) for v in staff.voices]
    nv = len(staff.voices)
    prev_tie = [False] * nv
    slur_start = [None] * nv
    slurs = []
    for mi in range(nmeas):
        mnum = mi + 1
        m = stream.Measure(number=mnum)
        g = glob.get(mnum, {})
        if mi == 0:
            m.insert(0, INSTR[staff.id]())
            m.insert(0, CLEFS[staff.clef]())
            m.insert(0, key.KeySignature(-4))
            m.insert(0, meter.TimeSignature('3/4'))
        elif 'key' in g:
            m.insert(0, key.KeySignature(3))
        if 'tempo' in g and staff.id in ('desc', 'pr', 'or'):
            txt, bpm = g['tempo']
            mm = tempo.MetronomeMark(text=txt, number=bpm, referent=1.0) if bpm else tempo.TempoText(txt)
            m.insert(0, mm)
        if 'mark' in g and staff.id in ('desc', 'pr', 'or'):
            m.insert(0, expressions.RehearsalMark(g['mark']))
        if 'bar' in g:
            m.rightBarline = bar.Barline('final' if g['bar'] == '|.' else 'double')
        if track is not None:
            for off, d, c in track.m[mnum]:
                m.insert(off / 2, harmony.ChordSymbol(c.m21()))
        targets = []
        if nv == 1:
            targets = [m]
        else:
            for vi in range(nv):
                v = stream.Voice(id=str(vi + 1))
                m.insert(0, v)
                targets.append(v)
        for vi in range(nv):
            for off, ev in vms[vi][mi]:
                n = make_note(ev)
                if not ev.is_rest:
                    if ev.tie and prev_tie[vi]:
                        n.tie = tie.Tie('continue')
                    elif ev.tie:
                        n.tie = tie.Tie('start')
                    elif prev_tie[vi]:
                        n.tie = tie.Tie('stop')
                    prev_tie[vi] = ev.tie
                else:
                    prev_tie[vi] = False
                targets[vi].insert(float(off), n)
                for mk in ev.marks:
                    if mk in DYN:
                        targets[vi].insert(float(off), dynamics.Dynamic(mk[1:]))
                for dr, t in ev.texts:
                    te = expressions.TextExpression(t)
                    te.placement = 'above' if dr == '^' else 'below'
                    targets[vi].insert(float(off), te)
                if ev.slur_start and not ev.is_rest:
                    slur_start[vi] = n
                if ev.slur_end and slur_start[vi] is not None:
                    slurs.append(spanner.Slur(slur_start[vi], n))
                    slur_start[vi] = None
        p.append(m)
    for s in slurs:
        p.insert(0, s)
    return p


def build_xml(st, track, glob, nmeas, path, title):
    sc = stream.Score()
    sc.metadata = metadata.Metadata()
    sc.metadata.title = title
    sc.metadata.composer = 'L. Mason (WESLEY) — 편곡: SATB · Piano · Organ'
    for sid in ('desc', 'sop', 'alt', 'ten', 'bas'):
        sc.insert(0, make_part(st[sid], nmeas, glob, track if sid == 'desc' else None))
    pr = make_part(st['pr'], nmeas, glob, track, stream.PartStaff, 'Piano')
    pl = make_part(st['pl'], nmeas, glob, None, stream.PartStaff, 'Piano')
    sc.insert(0, pr)
    sc.insert(0, pl)
    sc.insert(0, layout.StaffGroup([pr, pl], name='Piano', abbreviation='Pno.', symbol='brace'))
    o1 = make_part(st['or'], nmeas, glob, None, stream.PartStaff, 'Organ')
    o2 = make_part(st['ol'], nmeas, glob, None, stream.PartStaff, 'Organ')
    o3 = make_part(st['ped'], nmeas, glob, None, stream.PartStaff, 'Organ')
    for x in (o1, o2, o3):
        sc.insert(0, x)
    sc.insert(0, layout.StaffGroup([o1, o2, o3], name='Organ', abbreviation='Org.', symbol='brace'))
    sc.write('musicxml', fp=path)
    return sc
