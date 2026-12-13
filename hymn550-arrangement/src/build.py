"""Build all deliverables: PDFs (score + parts), MIDI, MusicXML, check report."""
import os
import subprocess
import sys

from music import build, GLOBAL, NMEAS
from emit_ly import LyWriter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'output')
LYDIR = os.path.join(HERE, '..', 'ly')


def write_docs(st, track):
    w = LyWriter(st, track, GLOBAL, NMEAS)
    docs = {}
    docs['01_총보_Full_Score'] = w.document(
        w.chordnames() + '\n  ' + w.choir() + '\n  ' + w.piano() + '\n  ' + w.organ(remove=True),
        '총보 (Full Score)', staffsize=13, sysdist=10, midi=True)
    docs['02_합창_보컬스코어_Vocal_Score'] = w.document(
        w.chordnames() + '\n  ' + w.choir() + '\n  ' + w.piano(),
        '합창 보컬 스코어 (Choir + Piano)', staffsize=15)
    docs['03_파트보_Piano'] = w.document(
        w.chordnames() + '\n  ' + w.cue() + '\n  ' + w.piano(),
        '파트보 — Piano', staffsize=17, sysdist=14)
    docs['04_파트보_Organ'] = w.document(
        w.chordnames() + '\n  ' + w.cue() + '\n  ' + w.organ(),
        '파트보 — Organ (전자오르간, 페달 포함)', staffsize=17, sysdist=14, max_sys=4)
    names = {'sop': ('05', 'Soprano', '소프라노 (S I 데스캔트 포함)', ('desc', 'sop')),
             'alt': ('06', 'Alto', '알토', ('alt',)),
             'ten': ('07', 'Tenor', '테너', ('ten',)),
             'bas': ('08', 'Bass', '베이스', ('bas',))}
    for sid, (num, en, ko, which) in names.items():
        body = w.chordnames() + '\n  ' + r'\new ChoirStaff <<' + '\n'.join(
            w.vocal_staff(s, r'\RemoveAllEmptyStaves' if s == 'desc' else '') for s in which) + '>>\n  ' + w.piano(small=True)
        docs[f'{num}_파트보_{en}'] = w.document(body, f'파트보 — {ko} (피아노 큐 포함)', staffsize=16, sysdist=12, max_sys=5)
    os.makedirs(LYDIR, exist_ok=True)
    for name, src in docs.items():
        with open(os.path.join(LYDIR, name + '.ly'), 'w') as f:
            f.write(src)
    return list(docs)


def run_lily(names, only=None):
    os.makedirs(OUT, exist_ok=True)
    logs = {}
    for n in names:
        if only and not n.startswith(only):
            continue
        r = subprocess.run(['lilypond', '-dno-point-and-click', '-o', os.path.join(OUT, n), os.path.join(LYDIR, n + '.ly')],
                           capture_output=True, text=True)
        warn = [l for l in r.stderr.splitlines() if 'warning' in l or 'error' in l]
        logs[n] = (r.returncode, warn)
        print(n, 'rc=', r.returncode, 'warnings=', len(warn))
        for l in warn[:15]:
            print('   ', l)
    return logs


if __name__ == '__main__':
    from checks import run, report_text
    from emit_xml import build_xml
    st, track = build()
    names = write_docs(st, track)
    only = sys.argv[1] if len(sys.argv) > 1 else None
    if only != 'none':
        logs = run_lily(names, only)
    build_xml(st, track, GLOBAL, NMEAS, os.path.join(OUT, '09_MusicXML_시온의영광이빛나는아침.musicxml'),
              '시온의 영광이 빛나는 아침 (찬송가 550장)')
    rep = run(st, track, NMEAS)
    with open(os.path.join(HERE, '..', 'check_report.md'), 'w') as f:
        f.write('# 자동 검사 결과 (build.py 실행 시 생성)\n\n' + report_text(rep))
    print(report_text(rep))
