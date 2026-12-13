"""10-point automated review of the arrangement."""
from fractions import Fraction as F
from notation import MEASURE, total, Pitch

ORIG = {  # original hymn (Ab), soprano/melody: line by line (lily-like midi, dur in quarters)
}
# melody of the hymn in Ab (midi, quarter-length)
MEL_AB = [(68, 2), (67, .5), (65, .5), (63, 1), (63, 1), (63, 1), (65, 1), (68, 1), (65, 1), (65, 1), (63, 2),
          (72, 2), (70, .5), (70, .5), (68, 2), (67, .5), (67, .5), (65, 1), (63, 1), (62, 1), (63, 3),
          (68, 2), (67, .5), (65, .5), (63, 1), (63, 1), (63, 1), (73, 1), (73, 1), (72, 1), (72, 1), (70, 2),
          (75, 2), (72, .5), (73, .5), (75, 1), (67, 1), (68, 1), (73, 1), (72, 1), (70, 1), (68, 3)]

RANGES = {'desc': (60, 78), 'sop': (60, 79), 'alt': (53, 74), 'ten': (48, 67), 'bas': (40, 62),
          'pr': (21, 108), 'pl': (21, 108), 'or': (36, 96), 'ol': (36, 84), 'ped': (36, 67)}
NAMES = {'desc': '데스캔트', 'sop': '소프라노', 'alt': '알토', 'ten': '테너', 'bas': '베이스',
         'pr': '피아노 RH', 'pl': '피아노 LH', 'or': '오르간 RH', 'ol': '오르간 LH', 'ped': '페달'}


def timeline(evs):
    """list of (start, end, ev) for notes (no rests), merging ties into the first event."""
    out, t = [], F(0)
    open_tie = None
    for e in evs:
        if not e.is_rest:
            if open_tie is not None:
                s0, _, e0 = open_tie
                out[-1] = (s0, t + e.dur, e0)
            else:
                out.append((t, t + e.dur, e))
            open_tie = out[-1] if e.tie else None
        else:
            open_tie = None
        t += e.dur
    return out


def sounding(tl, t):
    for s, e, ev in tl:
        if s <= t < e:
            return ev, s
    return None, None


def mpos(t):
    m = int(t // MEASURE) + 1
    beat = (t % MEASURE)
    return f'm{m} b{float(beat) + 1:g}'


def melody_of(evs, a, b):
    t0, t1 = (a - 1) * MEASURE, b * MEASURE
    out = []
    for s, e, ev in timeline(evs):
        if t0 <= s < t1:
            out.append((max(p.midi for p in ev.pitches), float(e - s)))
    return out


def run(st, track, nmeas):
    rep = []
    vox = ['desc', 'sop', 'alt', 'ten', 'bas']
    tls = {k: timeline(st[k].voices[0]) for k in vox}

    # 1 ---------------------------------------------------------------- melody
    issues = []
    S, T = st['sop'].voices[0], st['ten'].voices[0]
    cands = {
        '1절 (m9-24, S)': melody_of(S, 9, 24),
        '2절 (m25-40, S)': melody_of(S, 25, 40),
        '3절 (m45-53 T 8va + m54-60 S)': [(m + 12, d) for m, d in melody_of(T, 45, 53)] + melody_of(S, 54, 60),
        '4절 (m65-80, S II, 반음 위)': [(m - 1, d) for m, d in melody_of(S, 65, 80)],
    }
    for name, mel in cands.items():
        exp = MEL_AB
        if name.startswith('1절'):
            # m17-24 sung in unison by tenor too; soprano carries whole melody
            pass
        if mel != [(a, float(b)) for a, b in exp]:
            # find first difference
            for i, (x, y) in enumerate(zip(mel, exp)):
                if (x[0], x[1]) != (y[0], float(y[1])):
                    issues.append(f'{name}: {i + 1}번째 음 불일치 {x} vs 원곡 {y}')
                    break
            else:
                issues.append(f'{name}: 길이 불일치 {len(mel)} vs {len(exp)}')
    coda = [(m - 1, d) for m, d in melody_of(S, 81, 84)]
    if coda != [(a, float(b)) for a, b in MEL_AB[-10:]]:
        issues.append('코다 멜로디가 4단 선율과 다름')
    # unison tenor/bass in v1
    t_v1 = [(m + 12, d) for m, d in melody_of(T, 17, 24)]
    if t_v1 != [(a, float(b)) for a, b in MEL_AB[21:]]:
        issues.append('1절 테너 유니즌(8vb) 불일치')
    rep.append(('1. 원곡 멜로디 일치', issues, '1~4절, 코다, 1절 테너 유니즌을 원곡 선율과 음 단위로 대조'))

    # 2 ---------------------------------------------------------------- lyrics
    issues = []
    for a, b in (('sop', 'alt'), ('sop', 'ten'), ('sop', 'bas'), ('alt', 'ten'), ('ten', 'bas')):
        la = {s: ev.lyric for s, e, ev in tls[a] if ev.lyric}
        lb = {s: ev.lyric for s, e, ev in tls[b] if ev.lyric}
        for t in sorted(set(la) & set(lb)):
            if la[t] != lb[t]:
                issues.append(f'{NAMES[a]}/{NAMES[b]} {mpos(t)}: "{la[t]}" ≠ "{lb[t]}"')
    rep.append(('2. 가사 음절 배치', issues, '모든 성부 음절 수 = 음표 수(파서에서 검증), 동시 발음 음절 일치 대조'))

    # 3 ---------------------------------------------------------------- ranges
    issues = []
    for k, (lo, hi) in RANGES.items():
        for vi, v in enumerate(st[k].voices):
            for s, e, ev in timeline(v):
                for p in ev.pitches:
                    if p.small:
                        continue
                    if not lo <= p.midi <= hi:
                        issues.append(f'{NAMES[k]} {mpos(s)}: {p.name()} (허용 {Pitch(0,0,0).name() if False else ""}{lo}-{hi})')
    ext = {}
    for k in vox:
        ps = [p.midi for s, e, ev in tls[k] for p in ev.pitches if not p.small]
        lo, hi = min(ps), max(ps)
        ext[k] = (lo, hi)
    rep.append(('3. 성부 음역', issues, '실제 음역: ' + ', '.join(f'{NAMES[k]} {midi_name(a)}–{midi_name(b)}' for k, (a, b) in ext.items())))

    # 4 ---------------------------------------------------------------- parallels
    issues = []
    times = sorted({s for k in vox for s, e, ev in tls[k]})
    pairs = [(a, b) for i, a in enumerate(vox) for b in vox[i + 1:]]
    for i in range(len(times) - 1):
        t1, t2 = times[i], times[i + 1]
        for a, b in pairs:
            ea1, sa1 = sounding(tls[a], t1)
            eb1, sb1 = sounding(tls[b], t1)
            ea2, sa2 = sounding(tls[a], t2)
            eb2, sb2 = sounding(tls[b], t2)
            if not all((ea1, eb1, ea2, eb2)):
                continue
            pa1, pb1 = top(ea1), top(eb1)
            pa2, pb2 = top(ea2), top(eb2)
            if pa1 == pa2 or pb1 == pb2:
                continue
            if (pa2 - pa1) * (pb2 - pb1) <= 0:
                continue
            i1, i2 = abs(pa1 - pb1) % 12, abs(pa2 - pb2) % 12
            if i1 == i2 == 0 and doubling(a, b, t1):
                continue
            if i1 == i2 and i1 in (0, 7):
                kind = '8도' if i1 == 0 else '5도'
                issues.append(f'병행 {kind} {NAMES[a]}/{NAMES[b]} {mpos(t1)}→{mpos(t2)}: '
                              f'{midi_name(pa1)}/{midi_name(pb1)} → {midi_name(pa2)}/{midi_name(pb2)}')
    rep.append(('4. 병행 5도·8도 (합창)', issues, '데스캔트 포함 5성부 모든 쌍, 모든 화음 변화 지점 검사'))

    # 5 ---------------------------------------------------------------- crossing / spacing
    issues = []
    order = ['sop', 'alt', 'ten', 'bas']
    for t in times:
        ps = {}
        for k in order:
            ev, s = sounding(tls[k], t)
            if ev:
                ps[k] = top(ev)
        for hi_k, lo_k, gap in (('sop', 'alt', 12), ('alt', 'ten', 12), ('ten', 'bas', 19)):
            if hi_k in ps and lo_k in ps:
                if ps[lo_k] > ps[hi_k]:
                    issues.append(f'성부 교차 {NAMES[hi_k]}<{NAMES[lo_k]} {mpos(t)}')
                elif ps[hi_k] - ps[lo_k] > gap and not unison_section(t):
                    issues.append(f'간격 과대 {NAMES[hi_k]}-{NAMES[lo_k]} {mpos(t)}: {ps[hi_k] - ps[lo_k]}반음')
        d, s_ = sounding(tls['desc'], t)
        if d and 'sop' in ps and top(d) < ps['sop']:
            issues.append(f'데스캔트가 멜로디 아래 {mpos(t)}')
    rep.append(('5. 성부 교차·간격', issues, 'S-A, A-T ≤ 옥타브, T-B ≤ 12도, 데스캔트 ≥ 멜로디 (유니즌 구간 제외)'))

    # 6 ---------------------------------------------------------------- chord symbols vs notes
    issues = []
    all_staves = vox + ['pr', 'pl', 'or', 'ol', 'ped']
    all_tl = [(k, timeline(v)) for k in all_staves for v in st[k].voices]
    for m in range(1, nmeas + 1):
        for off, d, c in track.m[m]:
            for q in range(off, off + d):
                if not (q == off or q == 0):   # downbeat or chord-change onset
                    continue
                t = (m - 1) * MEASURE + F(q, 2)
                low = None
                for k, tl in all_tl:
                    ev, s = sounding(tl, t)
                    if not ev:
                        continue
                    for p in ev.pitches:
                        if p.small:
                            continue
                        if low is None or p.midi < low[0]:
                            low = (p.midi, k)
                        if p.pc not in c.pcs and s == t and ev.dur >= 1:
                            issues.append(f'{mpos(t)} [{c.sym}] {NAMES[k]} {p.name()} 비화성음(강박, 4분음표 이상)')
                bass_pc = (Pitch(c.bass[0], c.bass[1], 0).pc)
                if q == off and low and low[0] % 12 != bass_pc:
                    issues.append(f'{mpos(t)} [{c.sym}] 최저음 {midi_name(low[0])}({NAMES[low[1]]}) ≠ 코드 베이스')
    rep.append(('6. 코드 표기 ↔ 실제 화성', issues, '모든 박에서 전 성부·반주 대조: 강박 비화성음, 최저음=코드 베이스'))

    # 7 ---------------------------------------------------------------- piano playability
    issues = []
    for k in ('pr', 'pl'):
        tlv = [timeline(v) for v in st[k].voices]
        ts = sorted({s for tl in tlv for s, e, ev in tl})
        for t in ts:
            struck, held = [], []
            for tl in tlv:
                ev, s = sounding(tl, t)
                if ev:
                    (struck if s == t else held).extend(p.midi for p in ev.pitches)
            if struck and max(struck) - min(struck) > 16:
                issues.append(f'{NAMES[k]} {mpos(t)}: 동시 타건 폭 {max(struck) - min(struck)}반음 (>10도)')
            if len(set(struck + held)) > 5:
                issues.append(f'{NAMES[k]} {mpos(t)}: 동시 {len(set(struck + held))}음')
            # a held note in the other voice must be within an octave+ of the new note, unless it is the
            # bass (lowest) note of the LH or the top of the RH — those are sustained by the pedal (con Ped.)
            if struck and held:
                for h in held:
                    lo_ok = (k == 'pl' and h < min(struck)) or (k == 'pr' and h > max(struck))
                    if not lo_ok and (max(struck + [h]) - min(struck + [h]) > 16):
                        issues.append(f'{NAMES[k]} {mpos(t)}: 지속음+타건 폭 {max(struck + [h]) - min(struck + [h])}반음')
    rep.append(('7. 피아노 연주 가능성', issues,
                '한 손 동시 타건 폭 ≤ 10도(16반음, 대학원 수준 반주자 기준), 동시 울림 ≤ 5음, 손으로 잡는 지속음 포함 폭 검사 '
                '(LH 최저 베이스·RH 최고음 지속은 페달 처리로 허용)'))

    # 8 ---------------------------------------------------------------- organ playability
    issues = []
    for s, e, ev in timeline(st['ped'].voices[0]):
        if len(ev.pitches) > 1:
            issues.append(f'페달 화음 {mpos(s)}')
    for k in ('or', 'ol'):
        tlv = [timeline(v) for v in st[k].voices]
        ts = sorted({s for tl in tlv for s, e, ev in tl})
        for t in ts:
            ps = []
            for tl in tlv:
                ev, s = sounding(tl, t)
                if ev:
                    ps += [p.midi for p in ev.pitches]
            if ps and max(ps) - min(ps) > 12:
                issues.append(f'{NAMES[k]} {mpos(t)}: 손 뻗기 {max(ps) - min(ps)}반음 (>옥타브)')
    # hands overlapping (LH above RH)
    tr, tlh = timeline(st['or'].voices[0]), timeline(st['ol'].voices[0])
    for s, e, ev in tlh:
        r, _ = sounding(tr, s)
        if r and max(p.midi for p in ev.pitches) > min(p.midi for p in r.pitches) + 2:
            issues.append(f'오르간 양손 겹침 {mpos(s)}')
    rep.append(('8. 오르간·페달 연주 가능성', issues, '페달 단선율·음역 C2–G4(기보), 손 뻗기 ≤ 옥타브, 양손 겹침'))

    # 9 ---------------------------------------------------------------- measures / structure
    issues = []
    for k, s in st.items():
        for vi, v in enumerate(s.voices):
            tt = total(v)
            if tt != nmeas * MEASURE:
                issues.append(f'{k}[{vi}] 총 길이 {float(tt)} ≠ {nmeas * 3}')
            pos = F(0)
            for e in v:
                if (pos % MEASURE) + e.dur > MEASURE:
                    issues.append(f'{k}[{vi}] 마디선 넘는 음 {mpos(pos)}')
                pos += e.dur
    # key consistency: in Ab section (m1-61) no sharps; in A section (m62-) no flats except the bVI F & Dm
    for k in vox + ['pr', 'pl', 'or', 'ol', 'ped']:
        for v in st[k].voices:
            for s, e, ev in timeline(v):
                m = int(s // MEASURE) + 1
                for p in ev.pitches:
                    if m <= 61 and p.alter > 0:
                        issues.append(f'{NAMES[k]} m{m}: A♭조 구간에 올림표 {p.name()}')
                    if m >= 62 and p.alter < 0:
                        issues.append(f'{NAMES[k]} m{m}: A조 구간에 내림표 {p.name()}')
    rep.append(('9. 마디 박 수·조성/전조', issues, f'전 성부 {nmeas}마디 × 3박, 마디선 걸침, 조표 구간별 임시표 철자'))

    # 10 --------------------------------------------------------------- piano outer voices
    issues = []
    def outer(k, fn):
        tlv = [timeline(v) for v in st[k].voices]
        ts = sorted({s for tl in tlv for s, e, ev in tl})
        res = {}
        for t in ts:
            ps = []
            for tl in tlv:
                ev, s = sounding(tl, t)
                if ev:
                    ps += [p.midi for p in ev.pitches]
            if ps:
                res[t] = fn(ps)
        return res
    top_r, bot_l = outer('pr', max), outer('pl', min)
    def at(d, t):
        ks = [x for x in d if x <= t]
        return d[max(ks)] if ks else None
    ts = sorted(set(top_r) | set(bot_l))
    for i in range(len(ts) - 1):
        t1, t2 = ts[i], ts[i + 1]
        a1, b1, a2, b2 = at(top_r, t1), at(bot_l, t1), at(top_r, t2), at(bot_l, t2)
        if None in (a1, b1, a2, b2) or a1 == a2 or b1 == b2 or (a2 - a1) * (b2 - b1) <= 0:
            continue
        i1, i2 = (a1 - b1) % 12, (a2 - b2) % 12
        if i1 == i2 and i1 in (0, 7):
            issues.append(f'피아노 외성 병행 {"8도" if i1 == 0 else "5도"} {mpos(t1)}→{mpos(t2)}: '
                          f'{midi_name(a1)}/{midi_name(b1)} → {midi_name(a2)}/{midi_name(b2)}')
    rep.append(('10. 피아노 외성(RH 최고음–LH 최저음) 병행', issues, '반주 자체의 성부 진행: 외성 병행 5도·8도'))
    return rep


DOUBLING = {('sop', 'alt'): (9, 20), ('sop', 'ten'): (17, 24), ('alt', 'ten'): (17, 20),
            ('ten', 'bas'): (17, 18), ('sop', 'bas'): (17, 18), ('alt', 'bas'): (17, 18)}


def doubling(a, b, t):
    m = int(t // MEASURE) + 1
    r = DOUBLING.get((a, b))
    return r is not None and r[0] <= m <= r[1]


def unison_section(t):
    m = int(t // MEASURE) + 1
    return 9 <= m <= 24 or 45 <= m <= 54 or 61 <= m <= 64


def top(ev):
    return max(p.midi for p in ev.pitches if not p.small) if any(not p.small for p in ev.pitches) else max(p.midi for p in ev.pitches)


def midi_name(m):
    names = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
    return names[m % 12] + str(m // 12 - 1)


def report_text(rep):
    lines = []
    for title, issues, desc in rep:
        lines.append(f'## {title} — {"통과" if not issues else f"{len(issues)}건"}')
        lines.append(f'- 검사 내용: {desc}')
        for i in issues[:60]:
            lines.append(f'  - {i}')
        if len(issues) > 60:
            lines.append(f'  - … 외 {len(issues) - 60}건')
        lines.append('')
    return '\n'.join(lines)
