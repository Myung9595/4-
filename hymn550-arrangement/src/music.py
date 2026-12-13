"""시온의 영광이 빛나는 아침 (찬송가 550장, WESLEY / L. Mason)
SATB choir + piano + organ arrangement.  All musical content lives here.

Sections (measure numbers):
  1-8 intro | 9-24 v1 | 25-40 v2 | 41-44 interlude | 45-60 v3 | 61-64 modulation (Ab->A)
  65-80 v4 (A major) | 81-84 coda (tag) | 85-90 amen
"""
from score import Track, Staff, Gen, music, rests, spacer, copy_voice, slice_measures, by_measure
from notation import assign_lyrics

NMEAS = 90

# ----------------------------------------------------------------- chord track
TRACK_SPEC = {
    # intro (Ab) — piano solo m1-4 (descending lament bass Ab-G-F-Db-Eb), organ joins m5 (rising bass + hemiola)
    1: 'Ab 4, Db/Ab 2', 2: 'Abmaj7/G 4, Eb/G 2', 3: 'Fm7 6', 4: 'Db 2, Eb7sus4 2, Eb7 2',
    5: 'Ab 4, Bbm7 2', 6: 'Ab/C 4, Db/F 2', 7: 'Db/F 2, Ab/Eb 2, Eb7 2', 8: 'Ab 4, Eb7 2',
    # verse 1 (m9-16 women unison: piano reharmonises lightly; m17-24 original harmony under the choir)
    9: 'Ab 6', 10: 'Ab 4, Fm7 2', 11: 'Db 6', 12: 'Db/Ab 2, Ab 4',
    13: 'Ab 4, Eb/G 2', 14: 'Bb7/F 4, Eb 2', 15: 'Fm7/Ab 2, Eb/Bb 2, Bb7 2', 16: 'Eb/G 4, Eb7/Db 2',
    17: 'Ab/C 6', 18: 'Ab 4, Ab/C 2', 19: 'Eb7/Bb 4, Ab 2', 20: 'Ab/Eb 2, Eb/G 4',
    21: 'Ab 5, Eb7/Ab 1', 22: 'Ab 2, Eb 2, Fm 2', 23: 'Db 2, Ab/Eb 2, Eb7 2', 24: 'Ab 6',
    # verse 2 (original hymnal harmony)
    25: 'Ab 6', 26: 'Ab 6', 27: 'Db 6', 28: 'Db/Ab 2, Ab 4',
    29: 'Ab 4, Eb/G 2', 30: 'Bb7/F 4, Eb 2', 31: 'Fm7/Ab 2, Eb/Bb 2, Bb 2', 32: 'Eb 6',
    33: 'Ab 6', 34: 'Ab 4, Ab/C 2', 35: 'Eb7/Bb 4, Ab 2', 36: 'Ab/Eb 2, Eb 4',
    37: 'Ab 5, Eb7/Ab 1', 38: 'Ab 2, Eb 2, Fm 2', 39: 'Db 2, Ab/Eb 2, Eb7 2', 40: 'Ab 6',
    # interlude
    41: 'Ab 6', 42: 'Db/F 6', 43: 'Ab/Eb 6', 44: 'Eb7sus4 4, Eb7 2',
    # verse 3
    45: 'Ab/C 6', 46: 'Ab/C 4, Ab 2', 47: 'Db 6', 48: 'Db/Ab 2, Ab 4',
    49: 'Ab 4, Eb/G 2', 50: 'Bb7/F 4, Eb 2', 51: 'Fm7/Ab 2, Eb/G 2, Bb7 2', 52: 'Eb 6',
    53: 'Ab/C 6', 54: 'Ab 6', 55: 'Eb7/Bb 4, Ab 2', 56: 'Ab/Eb 2, Eb 4',
    57: 'Ab/C 5, Bbm7 1', 58: 'Ab/C 2, Eb7 2, Fm 2', 59: 'Db 2, Ab/Eb 2, Eb7 2', 60: 'Ab 6',
    # modulation
    61: 'Ab 6', 62: 'C#m/G# 6', 63: 'E7sus4 6', 64: 'E7 6',
    # verse 4 (A major)
    65: 'A 6', 66: 'A 6', 67: 'D 6', 68: 'D/A 2, A 4',
    69: 'A 4, E/G# 2', 70: 'B7/F# 4, E 2', 71: 'F#m7/A 2, E/B 2, B 2', 72: 'E 6',
    73: 'F#m 5, F#m/E 1', 74: 'C#m 6', 75: 'Bm7 4, C#7 2', 76: 'F#m/A 2, E 4',
    77: 'A/C# 5, Bm7 1', 78: 'A/E 2, E 2, F#m 2', 79: 'D 2, A/E 2, E7 2', 80: 'F 6',
    # coda
    81: 'F#m7 5, D/F# 1', 82: 'E/G# 2, E 2, A 2', 83: 'D/F# 2, A/E 2, E7 2', 84: 'A 6',
    # amen
    85: 'D 6', 86: 'D 6', 87: 'Dm/F 6', 88: 'A 6', 89: 'A 6', 90: 'A 6',
}

# ----------------------------------------------------------------- global
GLOBAL = {
    1: {'key': ('af', 'major'), 'time': True, 'tempo': ('보통으로', 96), 'mark': '전주'},
    8: {'bar': '||'},
    9: {'mark': '1절'},
    24: {'bar': '||'},
    25: {'mark': '2절'},
    40: {'bar': '||'},
    41: {'mark': '간주'},
    44: {'bar': '||'},
    45: {'mark': '3절', 'tempo': ('a tempo', None)},
    60: {'bar': '||'},
    61: {'mark': '전조'},
    62: {'key': ('a', 'major')},
    64: {'bar': '||'},
    65: {'mark': '4절'},
    80: {'bar': '||'},
    81: {'mark': '코다', 'tempo': ('Maestoso', 88)},
    84: {'bar': '||'},
    85: {'mark': '아멘'},
    90: {'bar': '|.'},
}

# ----------------------------------------------------------------- lyrics
V1 = ('시 온 의 영 광 이 빛 나 는 아 침 어 둡 던 이 땅 이 밝 아 오 네',
      '슬 픔 과 애 통 이 기 쁨 이 되 니 시 온 의 영 광 이 비 쳐 오 네')
V2 = '시 온 의 영 광 이 빛 나 는 아 침 매 였 던 종 들 이 돌 아 오 네 ' \
     '오 래 전 선 지 자 꿈 꾸 던 복 을 만 민 이 다 같 이 누 리 겠 네'
V3_MEN = '보 아 라 광 야 에 화 초 가 피 고 말 랐 던 시 냇 물 흘 러 오 네 이 산 과 ' \
         '마 주 쳐 울 려 주 예 수 은 총 을 찬 송 하 네'
V3_WOMEN = '저 산 이 마 주 쳐 울 려 주 예 수 은 총 을 찬 송 하 네'
V4 = '땅 들 아 바 다 야 많 은 섬 들 아 찬 양 을 주 님 께 드 리 어 라 ' \
     '싸 움 과 죄 악 이 가 득 한 땅 에 찬 송 이 하 늘 에 사 무 치 네'
TAG = '찬 송 이 하 늘 에 사 무 치 네'
AMEN = '아 멘'

LYR_WOMEN = ' '.join([V1[0], V1[1], V2, V3_WOMEN, '아', V4, TAG, AMEN])
LYR_MEN = ' '.join([V1[1], V2, V3_MEN, '아', V4, TAG, AMEN])
LYR_DESC = '아 아 아 아 아 멘'

# ----------------------------------------------------------------- choir
SOP = {
    'intro': 'R2.*8',
    'v1': '''af'2\\mp^"여성 유니즌" g'8 f' | ef'4 ef' ef' | f' af' f' | f' ef'2 |
             c''2 bf'8 bf' | af'2 g'8 g' | f'4 ef' d' | ef'2. |
             af'2\\mf^"전원 유니즌" g'8 f' | ef'4 ef' ef' | df'' df'' c'' | c'' bf'2 |
             ef''2 c''8 df'' | ef''4 g' af' | df'' c'' bf' | af'2. |''',
    'v2': '''af'2\\mf g'8 f' | ef'4 ef' ef' | f' af' f' | f' ef'2 |
             c''2 bf'8 bf' | af'2 g'8 g' | f'4 ef' d' | ef'2. |
             af'2 g'8 f' | ef'4 ef' ef' | df'' df'' c'' | c'' bf'2 |
             ef''2 c''8 df'' | ef''4 g' af' | df'' c'' bf' | af'2. |''',
    'inter': 'R2.*4',
    'v3': '''R2.*9 | ef'4\\p^"여성 (메아리)" ef' ef' | df''\\mf^"전원" df'' c'' | c'' bf'2 |
             ef''2 c''8 df'' | ef''4 g' af' | df'' c'' bf' | af'2. |''',
    'mod': '''c''2.\\mf\\<( | cs''2. | d''2.\\f) | R2. |''',
    'v4': '''a'2\\f^"S II (멜로디)" gs'8 fs' | e'4 e' e' | fs' a' fs' | fs' e'2 |
             cs''2 b'8 b' | a'2 gs'8 gs' | fs'4 e' ds' | e'2. |
             a'2^"S 전원" gs'8 fs' | e'4 e' e' | d'' d'' cs'' | cs'' b'2 |
             e''2\\ff^"S II" cs''8 d'' | e''4 gs' a' | d'' cs'' b' | a'2.^"poco rit." |''',
    'coda': '''e''2 cs''8 d'' | e''4 gs' a' | d'' cs'' b' | a'2. |''',
    'amen': '''a'2.~ | a'2. | a'2.~ | a'2.~^"rit." | a'2.~ | a'2.\\fermata |''',
}
ALT = {
    'intro': 'R2.*8',
    'v1': '''af'2\\mp g'8 f' | ef'4 ef' ef' | f' af' f' | f' ef'2 |
             c''2 bf'8 bf' | af'2 g'8 g' | f'4 ef' d' | ef'2. |
             af'2\\mf g'8 f' | ef'4 ef' ef' | df'' df'' c'' | c'' bf'2 |
             ef'2^"(원곡 알토)" ef'8 ef' | ef'4 ef'8( df') c'4 | f' ef' df' | c'2. |''',
    'v2': '''c'2\\mf c'8 df' | c'4 c' c' | df' df' df' | df' c'2 |
             ef'2 ef'8 ef' | d'2 ef'8 ef' | c'4 bf bf | bf2. |
             c'2 c'8 df' | c'4 c' ef' | ef' ef' ef' | ef' ef'2 |
             ef'2 ef'8 ef' | ef'4 ef'8( df') c'4 | f' ef' df' | c'2. |''',
    'inter': 'R2.*4',
    'v3': '''R2.*9 | c'4\\p c' c' | ef'\\mf ef' ef' | ef' ef'2 |
             ef'2 ef'8 f' | ef'4 ef'8( df') c'4 | f' ef' df' | c'2. |''',
    'mod': '''af'2.\\mf\\<( | gs'2. | a'2.\\f) | R2. |''',
    'v4': '''cs'2\\f cs'8 d' | cs'4 cs' cs' | d' d' d' | d' cs'2 |
             e'2 e'8 e' | ds'2 e'8 e' | cs'4 b b | b2. |
             fs'2 fs'8 fs' | cs'4 cs' cs' | fs' fs' es' | fs' gs'2 |
             e'2\\ff e'8 fs' | e'4 e'8( d') cs'4 | fs' e' d' | c'2. |''',
    'coda': '''e'2 e'8 fs' | e'4 e'8( d') cs'4 | d'4 e' d' | cs'2. |''',
    'amen': '''fs'2.~ | fs'2. | f'2.( | e'2.~) | e'2.~ | e'2.\\fermata |''',
}
TEN = {
    'intro': 'R2.*8',
    'v1': '''R2.*8 | af2\\mf^"남성 합류 (유니즌)" g8 f | ef4 ef ef | df' df' c' | c' bf2 |
             ef'2 c'8 df' | ef'4 g af | df' c' bf | af2. |''',
    'v2': '''ef2\\mf ef8 af | af4 af af | af f af | af af2 |
             af2 bf8 bf | bf2 bf8 bf | af4 g f | g2. |
             ef2 ef8 af | af4 af af | g g af | af g2 |
             c'2 af8 bf | c'4 bf af | af af g | af2. |''',
    'inter': 'R2.*4',
    'v3': '''af2\\p^"남성 2부 (테너 멜로디)" g8 f | ef4 ef ef | f af f | f ef2 |
             c'2 bf8 bf | af2 g8 g | f4 ef d | ef2. |
             af2^"남성 (메아리)" g8 f | R2. | g4\\mf g af | af g2 |
             af2 af8 af | c'4 bf af | af af g | af2. |''',
    'mod': '''ef'2.\\mf\\<( | e'2. | e'2.\\f) | R2. |''',
    'v4': '''e2\\f e8 a | a4 a a | a fs a | a a2 |
             a2 b8 b | b2 b8 b | a4 gs fs | gs2. |
             cs'2 cs'8 cs' | gs4 gs gs | a a gs | a b2 |
             a2\\ff a8 a | cs'4 b a | a a gs | a2. |''',
    'coda': '''a2 a8 a | b4 b a | a a gs | a2. |''',
    'amen': '''a2.~ | a2. | a2.( | cs'2.~) | cs'2.~ | cs'2.\\fermata |''',
}
BAS = {
    'intro': 'R2.*8',
    'v1': '''R2.*8 | af2\\mf g8 f | ef4 ef ef | bf,4^"(원곡 베이스)" bf, af, | ef g2 |
             af2 af8 af | af4 ef f | df ef ef | af,2. |''',
    'v2': '''af,2\\mf af,8 af, | af,4 af, af, | df df df | af, af,2 |
             af2 g8 g | f2 ef8 ef | af,4 bf, bf, | ef2. |
             af,2 af,8 af, | af,4 af, c | bf, bf, af, | ef ef2 |
             af2 af8 af | af4 ef f | df ef ef | af,2. |''',
    'inter': 'R2.*4',
    'v3': '''c2\\p bf,8 af, | c4 c af, | df f df | af, af,2 |
             af2 g8 g | f2 ef8 ef | af,4 g, bf, | ef2. |
             c2 bf,8 af, | R2. | bf,4\\mf bf, af, | ef ef2 |
             c2 c8 bf, | c4 ef f | df ef ef | af,2. |''',
    'mod': '''af,2.\\mf\\<( | gs,2. | e2.\\f) | R2. |''',
    'v4': '''a,2\\f a,8 a, | a,4 a, a, | d d d | a, a,2 |
             a2 gs8 gs | fs2 e8 e | a,4 b, b, | e2. |
             fs2 fs8 e | cs4 cs cs | b, b, cs | a, e2 |
             cs2\\ff cs8 b, | e4 e fs | d e e | f2. |''',
    'coda': '''fs2 fs8 fs | gs4 e a, | fs4 e e | a,2. |''',
    'amen': '''d2.~ | d2. | f2.( | a,2.~) | a,2.~ | a,2.\\fermata |''',
}
DESC = '''R2.*64 |
    e''2.\\f^"S I (데스캔트)"( | cs''4 d'' e'' | d''2 fs''4 | d''4 e''2) |
    e''2( e''4 | fs''2. | cs''4 e'' fs'' | e''2.) |
    R2.*4 |
    e''2.\\ff(~ | e''2. | fs''2. | f''2.) |
    e''2.(~ | e''2 e''4 | fs''2 e''4 | e''2.) |
    fs''2.~ | fs''2. | d''2.( | e''2.~) | e''2.~ | <e'' a''@>2.\\fermata^"(A5 선택)" |'''

ORDER = ['intro', 'v1', 'v2', 'inter', 'v3', 'mod', 'v4', 'coda', 'amen']

# ----------------------------------------------------------------- hand-written accompaniment
# ---- piano, intro + verse 1 (hand-written, 4 layers: RH v1/v2, LH v1/v2; 's' = invisible spacer)
# intro m1-4  : piano solo. RH melody 8va with an inner voice in 6ths/3rds (4-3 suspension in m4),
#               LH tenor 8ths over a held, descending bass (Ab-G-F-Db-Eb); tenor fill in m4.
# intro m5-8  : organ joins. Rising bass Ab-Bb-C-Db-Eb + hemiola (m6-7), RH hands the pitch (G->Ab) to the choir.
# v1 m9-16    : women unison. RH = high countermelody (contrary motion, fills where the melody holds),
#               LH = walking bass in dotted rhythm + tenor dyads.  Nothing doubles the melody.
# v1 m17-24   : tutti. RH = countermelody above + moving inner voice, LH = tenor 8ths over a linear bass,
#               contrary-motion fills at m20 / m24.
PR1_A = """
    af''2(\\p^"dolce, con Ped." g''8 f'' | ef''4 ef'' ef'' | f'' af'' f'' | f'' ef''2) |
    ef''2\\mp\\<( c''8 df'' | ef''4 g' af' | df''\\mf c'' bf' | af'4.)\\> c''8( bf' g')\\! |
    r4 ef''4(\\mp af''~ | af''4 g''8 f'' ef'' c'' | df''4 f'' af'' | f''4) ef''8( df'' c'' bf' |
    ef''2 ef''4 | d''2 ef''4 | ef''4 bf' af' | bf'4) bf'8(\\< c'' df'' bf') |
    c''4(\\mf ef'' af''~ | af''4 g''8 f'' ef''4) | bf''4( g'' af'') | af''4 g''8( f'' ef'' df'') |
    af''2( g''4) | c'''4(\\< bf'' af'') | df'''4(\\f c''' bf'') | c'''4( af''8\\> ef'' c'' af')\\! |
"""
PR2_A = '''
    c''2 df''4 | c''2 bf'4 | af'4 c'' af' | af'4 af' g' |
    c''4 af' f' | af'4 ef' f' | af'4 af' g' | ef'2 df'4 |
    s2. | s2. | s2. | s2. |
    s2. | s2. | s2. | s2. |
    s4 c''2 | c''2. | ef''2. | c''4 bf'2 |
    c''2. | ef''4 ef'' f'' | f''4 ef'' df'' | <ef'' af''>4 s2 |
'''
PL1_A = '''
    r8 ef( af c' df' af) | r8 ef( af c' bf g) | r8 c( f af c' af) | r8 af( ef bf df'16 c' bf8) |
    r8 ef( af c' df' f) | <c, c>2 <f, f>4~ | q4 <ef, ef>2 | af,8( ef c' af ef4) |
    af,4. c8 <ef af>4 | <af, ef>4. g,8 <f, c>4 | df,4. af,8 <df f>4 | <af, f>4 af,8( ef af c') |
    <af, ef>4. c8 <g, ef>4 | <f, d>4. af,8 <ef, bf,>4 | <af, f>4 <bf, ef> <bf, d>8 af, | <g, ef>4. bf,8 <df g>4 |
    r8 ef( af c' ef' c') | r8 ef( af c' ef c') | r8 ef( g df' c' af) | r8 af( g bf ef' bf) |
    r8 ef( af c' ef' df') | r8 c'( g bf af c') | r8 af( ef c' bf g) | r8 ef( af c' af ef) |
'''
PL2_A = '''
    af,2. | g,2. | f,2. | df,4 ef,2 |
    af,2 bf,4 | s2. | s2. | s2. |
    s2. | s2. | s2. | s2. |
    s2. | s2. | s2. | s2. |
    c2. | af,2 c4 | bf,2 af,4 | ef4 g,2 |
    af,2. | af,4 ef, f, | df,4 ef,2 | af,2. |
'''
ORGAN_INTRO_R = '''R2.*4 | <ef' af'>2\\p^"Flute 8'" <df' f'>4 | <ef' af'>2 <f' af'>4 | <f' af'>4 <ef' af'> <df' g'> |
    <ef' af'>2 <df' g'>4 |'''
ORGAN_INTRO_L = '''R2.*4 | c'2 bf4 | c'2 df'4 | df'4 c' bf | c'2 bf4 |'''
PED_INTRO = '''R2.*4 | af,2 bf,4 | c2 f4~ | f4 ef2 | af,2 ef4 |'''

PIANO_INTER_R = '''<ef' c''>4.\\mf <df' bf'>8 <c' af'>4 | <df' f'>4 <df' af'> <f' df''> |
    <ef' c''>4\\> <df' bf'> <c' af'> | <df' af'>2^"rit." <df' g'>4\\p |'''
PIANO_INTER_L = '''af,8 ef af c' af ef | f, df af df' af df | ef, c af c' af c | ef, bf, df af ef bf |'''

PIANO_MOD_R = '''<ef' af' c''>2.\\mf\\< | <e' gs' cs''>2. | <e' a' d''>2. | <d' gs' b' d''>4 q q\\f |'''
PIANO_MOD_L = '''af,8 ef af c' ef' af' | gs, e gs cs' e' gs' | e, b, e a b d' | <e,, e,>4 q q |'''
ORGAN_MOD_R = '''<ef' af' c''>2.\\<^"+ Principal 8'" | <e' gs' cs''>2. | <e' a' d''>2. | <d' gs' b'>2.\\f |'''
ORGAN_MOD_L = '''af2. | gs2. | a2. | gs2. |'''
PED_MOD = '''R2. | R2. | e,2.^"Ped. 16' + 8'" | e,2. |'''

PIANO_AMEN_R = '''<fs' a' d'' fs''>2.\\ff | <a' d'' fs'' a''>2. | <f' a' d'' f''>2. |
    <e' a' cs'' e''>2.~ | q2.~ | q2.\\fermata |'''
PIANO_AMEN_L = '''<d, d>2. | <d, a, d>2. | <f,, f,>2. | <a,, a,>2.~ | q2.~ | q2.\\fermata |'''
ORGAN_AMEN_R = '''<fs' a' d''>2.~ | q2. | <f' a' d''>2. | <e' a' cs''>2.~ | q2.~ | q2.\\fermata |'''
ORGAN_AMEN_L = '''<a d'>2.~ | q2. | <a d'>2. | <a cs'>2.~ | q2.~ | q2.\\fermata |'''
PED_AMEN = '''d,2.~ | d,2. | f,2. | a,2.~ | a,2.~ | a,2.\\fermata |'''


def rng(a, b):
    return list(range(a, b + 1))


def build():
    track = Track()
    for m, spec in TRACK_SPEC.items():
        track.add(m, spec)
    assert sorted(track.m) == rng(1, NMEAS)

    st = {
        'desc': Staff('desc', 'Descant (S I)', 'Desc.', 'treble', 1, 'choir aahs'),
        'sop': Staff('sop', 'Soprano', 'S.', 'treble', 1, 'choir aahs'),
        'alt': Staff('alt', 'Alto', 'A.', 'treble', 1, 'choir aahs'),
        'ten': Staff('ten', 'Tenor', 'T.', 'treble_8', 1, 'choir aahs'),
        'bas': Staff('bas', 'Bass', 'B.', 'bass', 1, 'choir aahs'),
        'pr': Staff('pr', 'Piano', 'Pno.', 'treble', 2, 'acoustic grand'),
        'pl': Staff('pl', '', '', 'bass', 2, 'acoustic grand'),
        'or': Staff('or', 'Organ', 'Org.', 'treble', 2, 'church organ'),
        'ol': Staff('ol', '', '', 'bass', 1, 'church organ'),
        'ped': Staff('ped', 'Ped.', 'Ped.', 'bass', 1, 'church organ'),
    }
    # ---- choir
    for key, src in (('sop', SOP), ('alt', ALT), ('ten', TEN), ('bas', BAS)):
        for sec in ORDER:
            st[key].add(0, music(src[sec], f'{key}:{sec}'))
    st['desc'].add(0, music(DESC, 'desc'))

    assign_lyrics(st['sop'].voices[0], LYR_WOMEN)
    assign_lyrics(st['alt'].voices[0], LYR_WOMEN)
    assign_lyrics(st['ten'].voices[0], LYR_MEN)
    assign_lyrics(st['bas'].voices[0], LYR_MEN)
    assign_lyrics(st['desc'].voices[0], LYR_DESC)

    g = Gen(track)
    S, A, T, B = (st[k].voices[0] for k in ('sop', 'alt', 'ten', 'bas'))

    def sl(v, a, b):
        return copy_voice(slice_measures(v, a, b), strip_slurs=True, strip_marks=True)

    # ---- piano
    pr, pl = st['pr'], st['pl']
    pr.add(0, music(PR1_A, 'pr1:A')); pl.add(0, music(PL1_A, 'pl1:A'))
    # verse 2: hymn-style doubling of SATB
    pr.add(0, _mk(sl(S, 25, 40), ['\\mf', '^"찬송가 화성"'])); pl.add(0, sl(T, 25, 40))
    pr.add(0, music(PIANO_INTER_R)); pl.add(0, music(PIANO_INTER_L))
    pr.add(0, g.hold(rng(45, 48), 'pH', 3, 67, 84, marks=['\\p', '^"dolce, legato"']))
    pr.add(0, g.arp(rng(49, 52), 'pH', 67, 84, marks=['^"시냇물처럼"']))
    pr.add(0, g.hold(rng(53, 60), 'pH', 3, 65, 81, marks=['\\mp']))
    pl.add(0, g.flow(rng(45, 60), 'pL', 40, 51, marks=['\\p']))
    pr.add(0, music(PIANO_MOD_R)); pl.add(0, music(PIANO_MOD_L))
    pr.add(0, g.hold(rng(65, 72), 'p4', 4, 57, 76, marks=['\\f', '^marcato'], tie_same=False))
    pl.add(0, g.bass(rng(65, 72), 'p4B', 33, 44, octave=True, tie_same=False))
    pr.add(0, g.octaves(rng(73, 84), by_measure(S, 73, 84), marks=['^"옥타브"']))
    pl.add(0, g.lh_beats(rng(73, 84), 'p4B', 33, 44))
    pr.add(0, music(PIANO_AMEN_R)); pl.add(0, music(PIANO_AMEN_L))
    # second voices of the piano (only verse 2 uses them)
    pr.add(1, music(PR2_A, 'pr2:A') + sl(A, 25, 40) + spacer(50))
    pl.add(1, music(PL2_A, 'pl2:A') + sl(B, 25, 40) + spacer(50))

    # ---- organ
    o_r, o_l, ped = st['or'], st['ol'], st['ped']
    o_r.add(0, music(ORGAN_INTRO_R)); o_l.add(0, music(ORGAN_INTRO_L)); ped.add(0, music(PED_INTRO))
    o_r.add(0, rests(8)); o_l.add(0, rests(8)); ped.add(0, rests(8))
    o_r.add(0, g.hold(rng(17, 24), 'oR', 3, 62, 76, min_len=2, marks=['\\mp', '^"Strings 8\'"']))
    o_l.add(0, g.inner(rng(17, 24), 'oL', 51, 60))
    ped.add(0, rests(8))
    o_r.add(0, g.hold(rng(25, 40), 'oR', 3, 63, 77, min_len=2, marks=['\\mf', '^"Flute 8\' + Strings 8\'"']))
    o_l.add(0, g.inner(rng(25, 40), 'oL', 51, 60))
    ped.add(0, rests(16))
    o_r.add(0, rests(4)); o_l.add(0, rests(4)); ped.add(0, rests(4))
    o_r.add(0, g.hold(rng(45, 60), 'oR', 3, 63, 77, min_len=2, marks=['\\p', '^"Flute 8\' + 4\'"']))
    o_l.add(0, g.inner(rng(45, 60), 'oL', 51, 60))
    ped.add(0, rests(16))
    o_r.add(0, music(ORGAN_MOD_R)); o_l.add(0, music(ORGAN_MOD_L)); ped.add(0, music(PED_MOD))
    o_r.add(0, _mk(sl(S, 65, 84), ['\\f', '^"Full (Principal 8\'·4\'·2\' + Mixture)"']))
    o_l.add(0, sl(T, 65, 84))
    ped.add(0, sl(B, 65, 84))
    o_r.add(0, music(ORGAN_AMEN_R)); o_l.add(0, music(ORGAN_AMEN_L)); ped.add(0, music(PED_AMEN))
    o_r.add(1, spacer(64) + sl(A, 65, 84) + spacer(6))

    # ---- melody cue (for instrumental parts)
    cue = (copy_voice(slice_measures(S, 1, 44), strip_slurs=True, strip_marks=True)
           + copy_voice(slice_measures(T, 45, 53), doct=1, strip_slurs=True, strip_marks=True)
           + copy_voice(slice_measures(S, 54, 90), strip_slurs=True, strip_marks=True))
    for e in cue:
        e.texts = []
    cue_staff = Staff('cue', 'Melody', 'Mel.', 'treble', 1, 'choir aahs')
    cue_staff.add(0, cue)
    st['cue'] = cue_staff
    return st, track


def _mk(evs, marks):
    from score import _mark_first
    _mark_first(evs, marks)
    return evs
