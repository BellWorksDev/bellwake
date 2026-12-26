"""Towns, fields and wild places."""
from songbook import song
from score import Song, Line, Mod, Join, Under, Arp, Bass, Pad, Kit, At
from motifs import *


@song
def bellfield():
    s = Song('bellfield', 132, 4, 'G', reverb=.28, voices=9)
    s.tr('lead', 'trumpet', 0, -.05, lead=True); s.tr('harm', 'horn', -5, .25); s.tr('vln', 'strings', -8, -.3)
    s.tr('reed', 'oboe', -1, .15, lead=True); s.tr('fl', 'flute', -5, .3)
    s.tr('lute', 'lute', -7, .35); s.tr('bass', 'bass', -4); s.tr('dr', 'kick', -3); s.tr('perc', 'kick', -4, .15)
    s.tr('bells', 'handbell', -3, -.2, free=True); s.tr('sq', 'p25', -11, -.45, echo=(.75, .4))
    arp = Arp('0 2 4 2 3 2 4 2', .5, 55); arp16 = Arp('0 2 4 5 4 2 3 2', .25, 67)
    road = Kit(kick='x..... x.x... ..x.'.replace(' ', ''), march='....x..o....x.oo', hat='x.o.x.o.x.o.x.o.')
    s.sec('I', 'G | F/G | C/G | D7sus', vln=Pad(3, 59, 76, 'x--xx-x-'), lute=arp, bass=Bass('R-R-R-R-'),
          lead='r1 | r1 | r1 | r2 r8 o4 d8 e8 f+8', dr=Kit(kick='x.....x.x.......'), perc=At('swell@13 snare@14 snare@14.5 snare@15 snare@15.5'))
    A = ROAD_A + ROAD_B; Ac = ROAD_A_CH + ROAD_B_CH
    s.sec('A', Ac, lead=A, vln=Pad(3, 55, 72, g=.9), lute=arp, bass=Bass('R--5R-5a'), dr=road, perc=At('crash@0'))
    s.sec('A2', ROAD_A_CH + 'G/B | C Cm6 | Am7:2 D7:2 | G G7', like='A', lead=ROAD_A + 'd8 g4 a8 b4. >d8 | e4. g8 e-4. d8 | c4 <b8 a8 d4 f+4 | g2. r4',
          harm=Under(A, 3, 9), fl='o5 r2 d8 e8 g4 | f+2 a4 f+4 | g2 b4. a8 | g2 e4 d4 | r2 d8 e8 g4 | g2 e-2 | e2 d4 c4 | <b4 >d4 g2')
    s.sec('B', 'C | D/C | Bm7 | Em | Am7 | D7 | Gmaj7 | G7/F', like='A', lead=None, perc=None,
          reed='o5 e4. d8 c4 g4 | f+4. e8 d4 <a4 | >d4. c8 <b4 f+4 | g2 b4 >e4 | c4. <b8 a4 >e4 | d4. c8 <a4 f+4 | b2 >d4 f+4 | g2 f=4 d4',
          harm='o4 g1 | a2 f+2 | f+2 d2 | e2 g2 | e2 g2 | f+2 d2 | f+2 b2 | b1',
          sq=arp16, bass=Bass('R--R5-R-'))
    s.sec('B2', 'C | D/C | Bm7 | Em7 | Cmaj7 | Bm7 | A7 | D7sus D7', like='B',
          reed='o5 e4. d8 c4 g4 | a4. g8 f+4 d4 | f+4. e8 d4 <b4 | >d2 <b4 g4 | >e4. d8 c4 <g4 | >d4. <b8 a4 f+4 | g4 a4 >c+4 e4 | g2 f+4 d4',
          fl=None, harm='o4 g1 | a2 f+2 | f+2 d2 | g2 e2 | g2 e2 | f+2 d2 | e2 g2 | a1')
    s.sec('C', 'Em9 | Bm7 | Cmaj7 | G/B | Am7 | Em7/G | Fmaj7 | D7sus D7', bells='o5 d1 | <b1 | r4 >e2. | d2 <b2 | a1 | >e2 <b2 | >e1 | r1',
          reed='o4 r4 g8 a8 b4 >d8 e8 | f+2. d4 | r4 g8 f+8 e4 <b8 >c8 | d2. r4 | r4 <a8 b8 >c4 e8 g8 | b2. g4 | a4. g8 e4 c4 | d2 r8 <d8 e8 f+8',
          lute=arp16, vln=Pad(3, 52, 72), bass=Bass('R-------'), dr=Kit(kick='x.........x.....', hat='..x...x...x...x.'), perc=At('swell@25 snare@30 snare@30.5 snare@31 snare@31.5'))
    s.sec('A3', like='A2', lead=ROAD_A + 'd8 g4 a8 b4. >d8 | e4. g8 e-4. d8 | c4 <b8 a8 d4 f+4 | g2 r8 d8 e8 f+8', bells='o5 r1 | r1 | r1 | r1 | r1 | r1 | r1 | d4 <b4 a4 >d4', sq=arp16)
    s.play('I', 'A', 'A2', 'B', 'B2', 'C', 'A3', intro=1)
    return s


@song
def saltry():
    s = Song('saltry', 112, 3, 'D', reverb=.3)              # 6/8, dotted quarter = 75
    s.tr('lead', 'concertina', 0, -.1, lead=True); s.tr('fid', 'violin', -3, .25, lead=True); s.tr('fl', 'flute', -6, .35)
    s.tr('lute', 'lute', -6, -.35); s.tr('str', 'strings', -11, .1); s.tr('bass', 'bass', -4); s.tr('dr', 'frame', -5, .1)
    s.tr('bells', 'handbell', -5, .3, free=True); s.tr('sq', 'p50', -14, .4, echo=(1, .35))
    ar = Arp('0 2 4 5 4 2', .5, 50); dr = Kit(.5, frame='x..o..', frametap='..x..x', shaker='xooxoo')
    A = '''o5 d4. a4 f+8 | g4 e8 c+4 <a8 | >d4 <b8 g4 b8 | a4. r4 a8 | b4 >d8 g4 f+8 | e4 c+8 a4 g8 | f+4 e8 d4 e8 | c+4.^4 r8 |'''
    A2 = '''o5 d4. a4 f+8 | g4 e8 c+4 <a8 | >d4 <b8 g4 b8 | a4. r4 a8 | b4 >d8 g4 b8 | a4 f+8 d4 f+8 | e4 f+8 g8 e8 c+8 | d4.^4 r8 |'''
    ch = 'D | A7/C# | G/B | D/A | G | A7 | D | A |'; ch2 = 'D | A7/C# | G/B | D/A | G | D/F# | Em7:1.5 A7:1.5 | D |'
    s.sec('A', ch + ch2, lead=A + A2, lute=ar, bass=Bass('R--5--'), str=Pad(3, 54, 69), dr=dr)
    s.sec('B', 'Bm | F#m | G | D | Em7 | A7 | D/F# | Bm7 | Em7 | A7 | Dmaj7 | Gmaj7 | Em7 | E7/G# | A7sus | A7', like='A', lead=None,
          fid='''o5 f+4. d4 <b8 | >c+4. <a4 f+8 | b4 >d8 g4 f+8 | f+4 e8 d4. | g4. e4 <b8 | >c+4 e8 a4 g8 | a4. f+4 d8 | <b4.^4 r8 |
                 >e4 f+8 g4 b8 | a4 g8 e4 c+8 | f+4 a8 >c+4 <a8 | b4.^4 a8 | g4. b4 e8 | e4 f+8 g+4 b8 | a4.^4 g8 | e4. c+4 e8 |''',
          fl='''o5 r2. | r2. | r2. | r4. f+8 g8 a8 | b4. g4. | a4.^4 r8 | r2. | r4. d8 e8 f+8 | g4.^4. | e4.^4. | c+4.^4. | d4. f+4. | e4. g4. | b4. e4. | d4.^4. | c+4. e4. |''')
    s.sec('A3', ch2, like='A', lead=A2, fid=Under(A2, 3, 8, g=.8), sq='o6 ' + 'r2. | ' * 3 + 'f+8 d8 <a8 f+8 a8 >d8 | r2. | r2. | r2. | d4. r4. |')
    s.sec('C', 'Gmaj7 | A/G | F#m7 | Bm7 | Em7 | A7 | D | D7 | G | A/G | F#7/A# | Bm | Gm6/Bb | D/A | Em7/A | A7', like='A',
          bells='o5 d2. | r2. | <a2. | r2. | >e2. | r2. | f+2. | r2. | d2. | r2. | r2. | r2. | r2. | r2. | r2. | r2.',
          lead='''o4 b4 >d8 g4 f+8 | e4 c+8 <a4 >c+8 | e4 f+8 a4 e8 | d4.^4 r8 | <g4 b8 >e4 d8 | c+4 e8 g4 f+8 | f+4 e8 d4 <a8 | >c=4.^4 r8 |
                  <b4 >d8 g4 b8 | a4 e8 c+4 e8 | c+4 e8 a+4 >c+8 | <b4. f+4 d8 | e4 g8 b-4 g8 | f+4 a8 >d4 <a8 | b4 g8 e4 g8 | a4. r4 <a8 |''',
          fid='''o4 b2. | a2. | a2. | f+2. | g2. | g2. | a2. | a4. f+4. | b2. | >c+2. | <a+2. | b2. | >d2. | d2. | <b2. | >c+4. e4. |''')
    s.play('A', 'B', 'A3', 'C')
    return s


@song
def thornwick():
    s = Song('thornwick', 100, 4, 'Edor', reverb=.36, bright=1.8)       # clarinet and pipes over plucked strings and wood
    s.tr('lead', 'clarinet', 0, -.12, lead=True); s.tr('pan', 'panpipe', -1, .2, lead=True); s.tr('fl', 'flute', -5, .35)
    s.tr('vc', 'cello', -5, -.3); s.tr('piz', 'pizz', -5, .3); s.tr('mar', 'marimba', -6, -.4); s.tr('bass', 'pizz', -3, 0, tr=0)
    s.tr('pad', 'strings', -12, .1); s.tr('dr', 'wood', -6, .25); s.tr('gl', 'glock', -10, .4, free=True); s.tr('sq', 'w:tri', -9, -.1)
    dr = Kit(woodl='x.....x...x.....', wood='....o..o....x.o.', shaker='o.x.o.x.o.x.o.xo')
    mar = Arp('0.2.1.3.0.2.4.2.', .25, 57, g=.9); piz = Arp('.2.3.2.4', .5, 59); bass = Bass('R..5R.5.', .5, 40)
    A = 'o4 e4. f+8 g4 b4 | a4 g8 f+8 e4 c+4 | e4. f+8 g4 >d4 | <a2. f+8 g8 | '
    s.sec('A', 'Em | A/E | Em7 | D/F# | G | A | Bm7 | Em', lead=A + 'b4. a8 g4 d4 | e4 f+8 g8 a4 >c+4 | <b4. a8 f+4 d4 | e2. r4', mar=mar, piz=piz, bass=bass, dr=dr)
    s.sec('A2', 'Em | A/E | Em7 | D/F# | G | A | Cmaj7 | Em', like='A', pad=Pad(3, 52, 69),
          lead=A + 'b4. >c+8 d4 <b4 | a4 g8 a8 >c+4 <a4 | g4. f+8 e4 b4 | e2. r4',
          fl='o5 r1 | r2 r8 e8 a8 g8 | b2 g2 | f+2. r4 | r8 d8 g8 b8 >d4 <b4 | >c+4. <b8 a2 | b2 g2 | b2. r4')
    s.sec('B', 'Cmaj7 | D | Bm7 | Em7 | Am7 | D/F# | G | B7sus:2 B7:2', key='Em',
          pan='o5 e2 g4. e8 | f+2 a4. f+8 | d4 f+8 e8 d4 <b4 | >e2. r4 | c4. d8 e4 g4 | f+4. e8 d4 a4 | b2. a8 g8 | f+2 d+2',
          vc='o3 g2 e2 | a2. f+4 | b2. a4 | g2. r4 | a2 >c2 | <a2. f+4 | b2 d2 | e2 d+2',
          piz=Arp('0.2.4.2.3.2.4.2.', .25, 59, g=.8), pad=Pad(3, 52, 69, g=.8), bass=Bass('R---R-5-', .5, 40), dr=Kit(woodl='x...........x...', shaker='o...x...o...x..o'))
    s.sec('C', 'Em | Em/D | C#m7b5 | Cmaj7 | Am | Em/B | B7 | Em', key='Em', mar=mar, bass=Bass('R...R...', .5, 40), dr=dr,
          lead='o4 b4 e4 g4 b4 | a4. g8 g4 e4 | c+4 e4 g4 b4 | b4. a8 g4 e4 | >c4 <a4 e4 a4 | b4. g8 e4 g4 | f+4 a4 d+4 f+4 | e2. r4',
          gl='o6 r2 d4 <b4 | a2 r2 | r2 >e4 <b4 | r1 | r2 >e4 c4 | <b2 r2 | r2 a4 f+4 | e2 r2', sq=Bass('R-------', .5, 40, g=.7), pad=Pad(2, 50, 66, g=.7))
    s.play('A', 'A2', 'B', 'C')
    return s


@song
def moor():
    s = Song('moor', 126, 4.5, 'Ador', reverb=.38)          # 9/8 over an open drone, wind in the gaps
    s.tr('lead', 'violin', 0, -.15, lead=True); s.tr('pan', 'panpipe', 0, .2, lead=True); s.tr('hn', 'horn', -1, .1, lead=True)
    s.tr('harp', 'harp', -7, .35); s.tr('dro', 'strings', -10, -.2); s.tr('pad', 'strings', -10, .2); s.tr('bass', 'cello', -7); s.tr('dr', 'frame', -4, .1)
    s.tr('fl', 'flute', -7, .4)
    dro = Pad(2, 45, 57); fr = Kit(.5, frame='X..o..x..', frametap='.....x..x'); har = Arp('0123454321.2', .5, 57, g=.8)
    har = Arp('012345432', .5, 57, g=.85)
    A = '''o4 a4. >c4 d8 e4. | d4 <b8 g4. r4 a8 | >c4 d8 e4 g8 a4. | g4 e8 d4.^4 <b8 | >c4. e4 d8 c4 <a8 | >g4 e8 c4. e4. | d4 e8 d4 <b8 g4. | a4.^4.^4 r8 |'''
    s.sec('A', 'Am | G/A | Am | Em7 | Am | C | G | Am', lead=A, dro=dro, bass=Bass('R--------', .5, 40), dr=Kit(.5, frame='X.....o..'))
    s.sec('A2', 'Am | G/A | Am | Em7 | Am | C | G | Am', lead=A, harp=har, pad=Pad(3, 55, 71), bass=Bass('R-----5--', .5, 40), dr=fr,
          fl='o5 r4. r4. r4 e8 | g4. d4. r4. | r4. r4. e4 g8 | b4. g4.^4. | e4. r4. r4. | r4. e4 g8 >c4. | <b4. g4. d4. | e4.^4.^4 r8')
    s.sec('B', 'F | G | Em7 | Am | F | C/E | Dm7 | Esus4:3 E:1.5', key='Am', harp=har, pad=Pad(3, 53, 69), bass=Bass('R-----5--', .5, 40), dr=Kit(.5, frame='x.....o..'),
          pan='o5 c4. a4. g4 f8 | g4. d4.^4. | g4 e8 d4 <b8 >e4. | c4.^4.^4 r8 | <a4. >c4 f8 a4. | g4 e8 c4. g4. | f4 e8 d4. f4. | e4. <b4. g+4. |')
    s.sec('C', 'D | Am/C | D | G | C | G/B | Am7 | Em', harp=har, pad=Pad(3, 57, 74), bass=Bass('R--5--8--', .5, 40), dr=fr,
          hn='o4 f+4 a8 >d4. <a4. | >c4. <e4. a4. | f+4 a8 >d4 e8 f+4. | g4.^4. d4. | e4 d8 c4 <g8 >c4 e8 | d4. <b4. g4. | a4 b8 >c4 e8 d4. | <b4.^4.^4 r8 |',
          lead='o5 r4.^4.^4. | r4.^4. e4 c8 | r4.^4.^4. | b4 a8 g4 d8 <b4. | r4.^4.^4. | r4. g4 b8 >d4. | c4.^4. <a4. | g4.^4.^4 r8')
    s.play('A', 'A2', 'B', 'C')
    return s


@song
def galewick():
    s = Song('galewick', 132, 4, 'F', reverb=.26, swing=.3)
    s.tr('lead', 'recorder', 0, -.1, lead=True); s.tr('wh', 'whistle', -2, .2, lead=True); s.tr('harm', 'clarinet', -7, .3)
    s.tr('piz', 'pizz', -6, .35); s.tr('conc', 'concertina', -13, -.3); s.tr('bass', 'bass', -4); s.tr('dr', 'brush', -4, .1); s.tr('gl', 'glock', -10, -.4, free=True)
    s.tr('sq', 'p25', -14, .45, echo=(.5, .4)); s.tr('str', 'strings', -10, 0)
    dr = Kit(.5, softkick='x...x...', brush='..x...xo', hat='xoxoxoxo', tamb='......x.'); bass = Bass('R.5.R.5a')
    A = 'o5 c8 f8 a8 >c8 <a4 f4 | b-8 a8 g8 f8 d4 r4 | c8 f8 a8 >c8 d4 c4 | <g2. r4 | c8 f8 a8 >c8 <a4 >f4 | d8 c8 <b-8 a8 b-4 d4 | g4 b-8 a8 g8 e8 c8 e8 | f2. r4 |'
    ch = 'F | Bb/F | F | C7 | F | Bb | Gm7:2 C7:2 | F'
    s.sec('A', ch, lead=A, piz=Pad(3, 57, 74, '..x...x.', stac=True), bass=bass, dr=dr)
    s.sec('A2', like='A', wh=Mod(A, 12, .5), harm=Under(A, 3, 9), conc=Pad(3, 57, 72), sq='o6 r1 | r2 r8 f8 d8 <b-8 | r1 | r8 e8 g8 b-8 >c4 r4 | r1 | r1 | r1 | r8 <f8 a8 >c8 f4 r4')
    s.sec('B', 'Dm | Am | Bb | F/A | Gm | D7/F# | Gm7:2 G7/B:2 | C7', like='A', lead=None, conc=Pad(3, 57, 72), bass=Bass('R...5.8.'),
          wh='o5 a4. f8 d4 f4 | e4 c8 e8 a4 r4 | b-4. a8 g4 f4 | a4 c4 f4 r4 | g8 a8 b-4 >d4 <b-4 | a8 b-8 >c4 <f+4 r4 | g4 >d4 <b=4 g4 | b-4 g4 e4 r4 |',
          harm='o4 f1 | e2 c2 | d2 f2 | f2 a2 | b-2 g2 | a2 f+2 | b-2 b=2 | >c2. r4')
    s.sec('C', 'Dbmaj7 | Eb | F | F | Dbmaj7 | Eb | Csus4 | C7', str=Pad(3, 56, 74), bass=Bass('R--5R--5'), piz=Arp('0 2 4 5 4 2 3 2', .25, 60), dr=Kit(.5, softkick='x..x..x.', hat='x.x.x.xo', brush='....x...'),
          wh='o5 a-2 >c4. <a-8 | b-4. g8 e-4 b-4 | a2. >c4 | <a2. r4 | a-2 >c4 f4 | e-4. d-8 <b-4 g4 | f4 g4 >c4 f4 | e4 c4 <b-4 g4',
          gl='o6 r1 | r1 | r2 f8 e8 c8 <a8 | >c8 <a8 g8 f8 r2 | r1 | r1 | r1 | r1', harm='o4 f1 | g1 | a2 >c2 | <a2 f2 | f2 a-2 | g2 b-2 | >c1 | <b-1')
    s.play('A', 'B', 'A2', 'C')
    return s


@song
def marsh():
    s = Song('marsh', 88, 4, 'Gm', reverb=.34, swing=.32)
    s.tr('lead', 'bassoon', 0, -.1, lead=True); s.tr('fl', 'flute', -2, .25, lead=True); s.tr('cl', 'clarinet', -1, .1, lead=True)
    s.tr('kal', 'kalimba', -5, .35); s.tr('mar', 'marimba', -7, -.4); s.tr('bass', 'bass', -4); s.tr('dr', 'wood', -5, .2); s.tr('pad', 'ooh', -13)
    s.tr('sq', 'w:reed', -14, -.4, echo=(1, .5))
    kal = Arp('0.2.3.1.', .5, 62); mar = Pad(3, 55, 70, '..x..x..', stac=True); dr = Kit(.5, softkick='x.......', woodl='...x..x.', wood='x....o.o', shaker='xoxoxoxo', frametap='..x...x.')
    A = 'o3 g4. b-8 >d4 <g4 | f4 g8 b-8 a8 g8 f4 | e-4. g8 b-4 >d4 | c4 <a4 f+4 d4 | g4. b-8 >d4 g4 | f8 e-8 d8 c8 <g4 >c4 | e-4 c8 <a8 f+4 a4 | g2. r4|'
    ch = 'Gm | Gm/F | Ebmaj7 | D7 | Gm | Cm/Eb | Am7b5:2 D7:2 | Gm'
    s.sec('A', ch, lead=A, kal=kal, mar=mar, bass=Bass('R..R..5.'), dr=dr)
    s.sec('A2', like='A', pad=Pad(3, 55, 70), fl='o5 r1 | r4 d8 f8 b-4. a8 | g2. r4 | r8 a8 f+8 d8 c4 r4 | r1 | r4 g8 a-8 g4 e-4 | c4. e-8 d4 c4 | <b-2. r4',
          sq='o6 r1 | r1 | r2 r4 g8 d8 | r1 | r2 r4 d8 <b-8 | r1 | r1 | r4 >g8 d8 r2')
    s.sec('B', 'Eb | F | Gm | Gm | Eb | F/Eb | Dm7 | D7', kal=Arp('0.2.4.3.2.4.5.3.', .25, 62, g=.8), mar=mar, bass=Bass('R-----5.'), pad=Pad(3, 55, 70), dr=Kit(.5, softkick='x...x...', shaker='xoxoxoxo', wood='.....x..'),
          fl='o5 r4 g4 b-4 g4 | a4. f8 c4 f4 | d2. r4 | r4 d8 e-8 f8 g8 b-4 | g4. e-8 <b-4 >e-4 | f4. g8 a4 >c4 | <a4. f8 d4 c4 | d4 f+4 a4 >c4 |')
    s.sec('C', 'Cm | Cm/Bb | Am7b5 | Abmaj7 | Gm/D | Eb7 | D7sus | D7', kal=kal, mar=mar, bass=Bass('R.......'), dr=Kit(.5, softkick='x.......', woodl='...x....', shaker='x.xox.xo'), pad=Pad(3, 53, 69),
          cl='o4 e-4. d8 c4 g4 | g4 f8 e-8 d4 c4 | e-4. g8 >c4 <a4 | a-4. g8 e-4 c4 | d4 g4 b-4 >d4 | d-4. <b-8 g4 e-4 | d4 g4 a4 >c4 | <a2 f+2 |')
    s.play('A', 'B', 'A2', 'C')
    return s


@song
def strand():
    s = Song('strand', 72, 4, 'Bm', reverb=.46)             # low tide: long glass chords, a far bell, an oboe on its own
    s.tr('lead', 'oboe', 0, -.15, lead=True); s.tr('vc', 'cello', 0, .15, lead=True); s.tr('gl', 'glass', -7, .1); s.tr('pad', 'strings', -11, -.2)
    s.tr('bell', 'handbell', -4, .35, free=True); s.tr('harp', 'harp', -7, -.35); s.tr('bass', 'w:tri', -7); s.tr('sq', 'p12', -17, .45, echo=(.75, .5)); s.tr('fx', 'gust', -9, .3)
    s.sec('A', 'Bm7 | Bm7 | Gmaj7 | Gmaj7 | Em7 | Em7 | F#m7 | F#7sus', gl=Pad(3, 57, 76), bass=Bass('R-------', 1, 33), harp=Arp('0.2.4...3.......', .5, 59),
          lead='o4 r2 f+4 b4 | >c+2 <b2 | r4 d4 g4 >c+4 | <b1 | r4 b4 >e4 d4 | <b2. g4 | a2 >c+4. <b8 | b2 r2', bell='o5 r1 | r2 r4 f+4 | r1 | r2 r4 d4 | r1 | r2 r4 <b4 | r1 | r4 >f+4 r2', fx=At('gust@6 gust@22'))
    s.sec('B', 'Gmaj7 | A6 | F#m7 | Bm | Em7 | G/A | D | C#m7b5:2 F#7:2', pad=Pad(3, 57, 74), gl=Pad(2, 66, 81, g=.6), bass=Bass('R-----5-', .5, 33), harp=Arp('0.2.4.3.', .5, 57),
          vc='o3 b2 >d4. c+8 | c+4. <a8 f+4 a4 | e4 a4 >c+4 e4 | d1 | <g4 b4 >e4. d8 | d4. <b8 a2 | a4. f+8 d4 f+4 | g4 e4 f+4 a+4|', sq='o6 r1 | r1 | r1 | r8 f+8 d8 <b8 r2 | r1 | r1 | r8 >a8 f+8 d8 r2 | r1')
    s.sec('C', 'Bm | Gm/Bb | D/A | G#m7b5 | Gmaj7 | Em7 | F#7sus | F#7', gl=Pad(3, 57, 76), pad=Pad(3, 50, 66, g=.8), bass=Bass('R-------', .5, 33), harp=Arp('0.2.4...', .5, 59), fx=At('gust@14'),
          lead='o5 d2. c+4 | d2 <b-2 | a2. f+4 | b2. >d4 | <b2 f+4 b4 | g4. f+8 e4 g4 | f+2 b2 | a+2. r4', bell='o5 r1 | d2 r2 | <b2 r2 | r1 | a2 r2 | r1 | >e2 r2 | r1')
    s.play('A', 'B', 'C')
    return s


@song
def kilnmarket():
    s = Song('kilnmarket', 120, 4, 'Amix', reverb=.24)      # hammers fall 3+3+2 and everybody works in time with them
    s.tr('lead', 'dulcimer', 1, -.1, lead=True); s.tr('cl', 'clarinet', -1, .2, lead=True); s.tr('hn', 'horn', -1, .1, lead=True); s.tr('fid', 'violin', -6, .35)
    s.tr('lute', 'lute', -7, -.35); s.tr('conc', 'concertina', -12, .3); s.tr('bass', 'bass', -3); s.tr('dr', 'kick', -3); s.tr('ham', 'anvil', -4, .3)
    s.tr('sq', 'p50', -14, -.45)
    dr = Kit(kick='x.....x.x.......', clap='....x.......x...', tamb='..x...x...x...x.'); ham = Kit(anvil='X..o..x.........', anvill='............x.o.')
    lute = Arp('0.23.23.0.23.2x.', .25, 57); lute = Arp('0-2-4-2-3-2-', .25, 57); lute = Arp('02420242', .5, 57)
    A = 'o4 a8 a8 b8 >c+8 r8 <a8 e4 | g8 a8 b8 g8 d4 r4 | f+8 a8 >d8 c+8 <b8 a8 f+8 a8 | e4 a4 a4 r4 | '
    s.sec('A', 'A | G/A | D/A | A | A | G | Em7 | A', lead=A + 'a8 a8 b8 >c+8 r8 e8 a4 | g8 f+8 e8 d8 <b4 >d4 | e4 d8 <b8 g4 b4 | a4 e8 e8 a4 r4', lute=lute, bass=Bass('R..R..5.'), dr=dr, ham=ham)
    s.sec('A2', 'A | G/A | D/A | A | A | G | D/F#:2 E:2 | A', like='A', conc=Pad(3, 57, 73, 'x--x--x-'),
          lead=A + 'a8 a8 b8 >c+8 r8 e8 a4 | b8 a8 g8 d8 <b4 >d4 | f+4 d8 <a8 b4 g+4 | a4 e8 e8 a4 r4', fid='o5 e2 c+2 | d2 <b2 | >d2 f+2 | e2. r4 | e2 c+4 e4 | d2 g2 | f+2 e2 | e2. r4')
    s.sec('B', 'F#m | Bm7 | D | E | F#m | D/F# | Bm7 | Esus4:2 E:2', key='A', like='A', lead=None, conc=Pad(3, 57, 73), bass=Bass('R--5R-5-'), ham=Kit(anvil='x..........o....'),
          cl='o4 c+4. f+8 a4 >c+4 | d4. c+8 <b4 a4 | f+4. a8 >d4 <a4 | b4 g+4 e4 r4 | >c+4. <b8 a4 f+4 | >d4. e8 f+4 d4 | d4 c+8 <b8 a4 f+4 | a4 e4 g+4 b4')
    s.sec('C', 'D | A/C# | Bm7 | A | G | D/F# | Em7 | E7sus', like='A', lead=None, conc=Pad(3, 57, 74, 'x-x-xxx-'), dr=Kit(kick='x..x..x.x..x..x.', clap='....x.......x...', tamb='x.x.x.x.x.x.x.x.'),
          hn='o4 f+4 d8 f+8 a4. >d8 | c+4 <a8 b8 >c+4 r4 | <b4 f+8 b8 >d4. c+8 | <a2. r4 | b4 g8 b8 >d4. e8 | f+4 d4 <a4 r4 | g4 b4 >e4 d4 | <b2 a4 b4',
          fid='o4 a2 f+2 | e2 a2 | b2 f+2 | e2. r4 | g2 b2 | a2 f+2 | b2 g2 | e2 e2', sq=Arp('0 2 4 5 4 2 3 2', .25, 69))
    s.play('A', 'A2', 'B', 'C', 'A2')
    return s


@song
def kiln():
    s = Song('kiln', 126, 4, 'Ephr', reverb=.3, bright=2.4)             # E with F natural and G sharp: heat haze and big drums
    s.tr('lead', 'horn', 1, -.1, lead=True); s.tr('tp', 'trumpet', -4, .2); s.tr('str', 'strings', -3, .1, lead=True); s.tr('low', 'brass', 0, -.2, lead=True)
    s.tr('cho', 'choir', -11, .1); s.tr('ost', 'cello', -5, .3); s.tr('bass', 'bass', -3); s.tr('dr', 'taiko', -2); s.tr('perc', 'tomm', -5, .2); s.tr('sq', 'p25', -14, -.45)
    dr = Kit(taiko='X.....x.x..x..x.', tomm='..o...........xo', shaker='x.oox.oox.oox.oo', anvill='....x.......x...'); dr2 = Kit(taiko='X..x..x.X..x..x.', toml='..............xx', shaker='x.oox.oox.oox.oo', snare='....o..o....o..o')
    ost = Arp('0 0 1 0 2 0 1 0', .5, 52, g=.9)
    A = 'o4 e4. f8 g+4 b4 | >c4. <b8 a4 f4 | b4 g+8 a8 b4 r4 | b4. a8 g4 d4 | e4. f8 g+4 b4 | >c4 f4 e4 c4 | d4. c8 <a4 f4 | e2. r4'
    s.sec('A', 'E | F/E | E | G/E | E | F/E | Dm | E5', lead=A, ost=ost, bass=Bass('R..R..R.', .5, 28), dr=dr)
    s.sec('A2', like='A', dr=dr2, tp=Mod(A, 12, .8, only=(0, 32)), cho=Pad(3, 57, 74), perc=At('crash@0'))
    s.sec('B', 'Am | F | Bb | C | Am | Dm/F | Bb/D | E7sus:2 E7:2', str='o5 e2 c4. <a8 | >f2 c4. <a8 | >d4. c8 <b-4 f4 | g2 >c4 e4 | e4. d8 c4 <a4 | >f4. e8 d4 <a4 | >d4. f8 b-4 f4 | e2 d4 <b4',
          cho=Pad(3, 57, 74), ost=Arp('0 2 3 2 4 2 3 2', .5, 52), bass=Bass('R--RR-5-', .5, 28), dr=dr, lead='o4 r1 | r2 a4 >c4 | <b-2. r4 | r2 g4 >c4 | <a2. r4 | r2 a4 >d4 | <b-2 f2 | a2 g+2')
    s.sec('C', 'Em7 | Em7 | Fmaj7/E | Fmaj7/E | Em7 | G/D | Cmaj7 | B7', low='o3 e2. g4 | b4. a8 g4 e4 | a2. >c4 | e4. d8 c4 <a4 | g4. a8 b4 >d4 | d2 <b4 g4 | >c4. <b8 g4 e4 | f+2 d+2',
          sq=Arp('0 2 3 4 3 2', .25, 64), str=None, ost=Arp('0.0.1.0.', .5, 52), bass=Bass('R.......', .5, 28), dr=Kit(taiko='x.........x.....', shaker='x.oox.oox.oox.oo'), perc=At('swell@29 tomh@31 tomm@31.25 toml@31.5 toml@31.75'))
    s.play('A', 'A2', 'B', 'C')
    return s


@song
def peaks():
    s = Song('peaks', 116, 3, 'E', reverb=.44)
    s.tr('lead', 'whistle', 0, -.1, lead=True); s.tr('str', 'strings', -2, .1, lead=True); s.tr('hn', 'horn', 0, .15, lead=True); s.tr('cel', 'celesta', -6, .35)
    s.tr('gl', 'glass', -10, -.3); s.tr('pad', 'strings', -10, -.15); s.tr('bass', 'cello', -6); s.tr('dr', 'triangle', -4, .3); s.tr('harp', 'harp', -7, -.35); s.tr('sq', 'p12', -16, .4, echo=(1, .45))
    cel = Arp('0 2 4 5 4 2', .5, 71); harp = Arp('0 1 2 3 4 5', .5, 52)
    A = 'o5 g+2 b4 | f+2. | e4. f+8 g+4 | d+2 <b4 | '
    s.sec('A', 'E | B/D# | C#m7 | G#m | A | E/G# | F#m7 | B7sus', lead=A + '>c+4. e8 a4 | g+2 b4 | a4. g+8 f+4 | e4 f+2 |', cel=cel, bass=Bass('R-----', .5, 40), gl=Pad(3, 64, 80), dr=Kit(.5, triangle='x.....'))
    s.sec('A2', 'E | B/D# | C#m7 | G#m | A | E/G# | F#m7:1.5 B7:1.5 | E', like='A', lead=A + '>c+4. <b8 a4 | b4 g+4 e4 | f+4. a8 d+4 | e2. ', pad=Pad(3, 56, 73), harp=harp, dr=Kit(.5, triangle='x...x.', shaker='x.o.o.'),
          hn='o4 r2. | r4 f+4 b4 | g+2. | r4 d+4 g+4 | e2. | b2 g+4 | a4. f+8 a4 | g+2.')
    s.sec('B', 'Cmaj7 | D | Em7 | Bm7 | Cmaj7 | D/C | B7sus | B7', key='Em', str='o5 e2 g4 | f+4. e8 d4 | b2 g4 | f+2 d4 | e4. g8 b4 | a2 f+4 | e2 f+4 | d+2. ', harp=harp, gl=Pad(3, 60, 76), bass=Bass('R---5-', .5, 40),
          sq='o6 r2. | r4 a8 f+8 d4 | r2. | r4 f+8 d8 <b4 | r2. | r4 >d8 <a8 f+4 | r2. | r2.', dr=Kit(.5, triangle='x.....', softkick='x.....'))
    s.sec('C', 'A | B/A | G#m7 | C#m7 | F#m7 | B7 | Emaj7 | E7', hn='o4 e4 a4 >c+4 | d+2 <b4 | b4. g+8 d+4 | e2 g+4 | a4. b8 >c+4 | <b2 f+4 | g+2 b4 | >d=2.', pad=Pad(3, 57, 74), harp=harp, cel=cel, bass=Bass('R-5-8-', .5, 40),
          dr=Kit(.5, softkick='x...x.', brush='..x...', triangle='x.....'))
    s.sec('C2', 'A | Am6 | E/G# | C#7 | F#m7 | A/B | E | B7sus', like='C', hn='o5 c+4. d+8 e4 | f+2 e4 | <b2 g+4 | >c+2 f=4 | f+4. e8 c+4 | e2 <a4 | b2 g+4 | b2.', lead='o5 a2. | a2. | g+2 b4 | g+2. | a2 >c+4 | <a2 e4 | g+2. | f+2.')
    s.play('A', 'A2', 'B', 'C', 'C2')
    return s


@song
def candlewatch():
    s = Song('candlewatch', 76, 4, 'A', reverb=.4)
    s.tr('lead', 'musicbox', 0, -.05, lead=True); s.tr('ob', 'oboe', -2, .15, lead=True); s.tr('harp', 'harp', -6, .3); s.tr('pad', 'concertina', -14, -.2)
    s.tr('vc', 'cello', -8, -.3); s.tr('gl', 'glock', -7, .35); s.tr('bass', 'pizz', -5); s.tr('str', 'strings', -13, .1)
    harp = Arp('0 2 4 3 2 4 3 2', .5, 57, g=.85); bass = Bass('R---5---', .5, 40)
    A = 'o5 r4 e4 a4 g+8 e8 | b2. r4 | r4 a4 >c+4 <b8 a8 | f+2. r4 | r4 e4 a4 >c+4 | d4. c+8 <a4 f+4 | b4. a8 f+4 d4 | e2. r4'
    s.sec('A', 'Aadd9 | E/G# | F#m7 | D | A/C# | D | Bm7 | E7sus', lead=A, harp=harp, bass=bass, pad=Pad(3, 57, 73))
    s.sec('B', 'F#m | C#m/E | D | A/C# | Bm7 | C#m7 | Dmaj7 | E', harp=harp, bass=bass, str=Pad(3, 57, 74), pad=None,
          ob='o4 a4. b8 >c+4 <a4 | g+2 e2 | f+4. a8 >d4 c+4 | <a2 e2 | b4. >c+8 d4 f+4 | e4. c+8 <b4 g+4 | a4 f+4 >c+4. <b8 | b2. r4', vc='o3 f+2. a4 | g+2. e4 | f+2 a2 | a2. e4 | f+2 b2 | g+2 >c+2 | <a2 f+2 | g+2. r4')
    s.sec('C', 'A | E/G# | F#m7 | D:2 E7sus:2', gl='o5 f+4. e8 c+4 r4 | <b2 >e4 r4 | a4. g+8 f+4 r4 | e2. r4', harp=harp, bass=bass, pad=Pad(3, 57, 73))
    s.play('A', 'B', 'C')
    return s


@song
def heights():
    s = Song('heights', 100, 4, 'Cm', reverb=.4, bright=2)            # the bells' tune comes through the Murk with its notes bent flat
    s.tr('lead', 'cello', 1, -.1, lead=True); s.tr('vln', 'violin', -1, .15, lead=True); s.tr('ost', 'strings', -8, .25); s.tr('dro', 'murk', -7)
    s.tr('cho', 'choir', -9, .1); s.tr('bell', 'tubular', -4, .3, free=True); s.tr('bass', 'bass', -4); s.tr('dr', 'taiko', -5); s.tr('br', 'brass', -9, -.3); s.tr('sq', 'p12', -15, -.45, echo=(.75, .5)); s.tr('perc', 'swell', -5, .2)
    ost = Arp('0010 2010', .5, 55, g=.9); dr = Kit(taiko='x.......o..x....', hat='..o...o...o...oo')
    s.sec('A', 'Cm | Db/C | Cm | Bdim7 | Fm | Db/F | G7sus | G7', ost=ost, bass=Bass('R.....R.', .5, 28), dr=dr, dro='o3 c1^1^1 | r1 | c1^1 | r1 | r1',
          lead='o3 c2 e-4 g4 | a-4. g8 f4 d-4 | g2. e-4 | d2 f4 a-4 | >c4. <b-8 a-4 f4 | d-2 f4 a-4 | g2 f4 d4 | f2 d4 <b=4')
    s.sec('A2', like='A', vln='o5 r1 | r1 | r4 c4 d4 e-4 | f2. d4 | c1 | r4 <a-4 >d-4 f4 | g2. f4 | d2 <b=2', cho=Pad(3, 55, 72), br=Pad(3, 48, 65, 'x.......', stac=True, g=1.2), perc=At('swell@29'))
    s.sec('B', 'Ebm | Cm | Ebm | Cm | Abm | Fm | Dm7b5 | G7', ost=Arp('0121 3121', .5, 55, g=.9), bass=Bass('R..R..R.', .5, 28), cho=Pad(3, 55, 72), dr=Kit(taiko='x..x..x.....x.x.', hat='o.o.o.o.o.o.o.oo'), perc=At('crash@0'),
          vln='o5 e-2. g-4 | g=2 e-4 c4 | b-2. a-8 g-8 | g=2. r4 | a-4. b-8 >c-4 <a-4 | a-2 f4 c4 | d4. e-8 f4 a-4 | g2 f4 d4', lead='o3 r4 g-4 b-4 g-4 | g=2. r4 | r4 g-4 b-4 >d-4 | c2. r4 | <a-2 e-2 | f2 a-2 | a-2 f2 | g2 b=2')
    s.sec('C', 'Cm | Cm | Dbmaj7 | Dbmaj7 | Cm | Fm6 | Ab7 | G7', dro='o3 c1^1 | r1 | r1 | c1 | r1 | r1 | r1', bell='o5 d2 <b-2 | a2 r2 | r2 >e-2 | r1 | d2 <b-2 | a-2 r2 | r2 >f2 | r1',
          cho=Pad(3, 53, 70), ost=Arp('0...2...', .5, 55), bass=Bass('R.......', .5, 28), sq='o6 r1 | r4 g8 e-8 c4 r4 | r1 | r4 a-8 f8 c4 r4 | r1 | r4 f8 c8 <a-4 r4 | r1 | r1', dr=Kit(taiko='x...............'), perc=At('swell@13 swell@29'))
    s.play('A', 'A2', 'B', 'C')
    return s


@song
def cave():
    s = Song('cave', 84, 4, 'Fm', reverb=.5)
    s.tr('lead', 'w:hollow', -1, -.1, lead=True, echo=(1.5, .4)); s.tr('pan', 'panpipe', 0, .15, lead=True); s.tr('mar', 'marimba', -4, .35); s.tr('gl', 'glass', -9, -.2)
    s.tr('bass', 'bass', -4); s.tr('drip', 'celesta', -9, -.45, free=True); s.tr('dr', 'woodl', -7, .2); s.tr('str', 'strings', -11, .1)
    mar = Arp('0 . 2 . 4 3 . 1', .5, 53)
    drip = 'o6 r2 r8 c8 r4 | r1 | r4 f8 r8 r2 | r1 | r1 | r2 r4 e-8 r8 | r1 | r8 c8 r4 r2'
    ch = 'Fm7 | Fm7 | Dbmaj7 | Ebadd9 | Fm7 | Ab/Eb | Bbm7 | C7sus'
    s.sec('A', ch, lead='o5 r4 c4 a-4 g4 | c2. r4 | r4 f4 a-4 >c4 | <b-2. r4 | r4 c4 a-4 b-4 | >c2 <a-4 e-4 | d-4. f8 a-4 f4 | g2. r4', mar=mar, bass=Bass('R...5...'), gl=Pad(3, 60, 77), drip=drip, dr=Kit(.5, woodl='......x.', wood='.o......'))
    s.sec('B', 'Db | Cm7 | Bbm7 | Ab | Gb | Db/F | Ebm7 | C7', pan='o5 f4. e-8 d-4 a-4 | g2 e-4 c4 | d-4. f8 b-4 a-4 | e-2. r4 | d-4. e-8 g-4 b-4 | a-2 f4 d-4 | g-4. f8 e-4 d-4 | e=2. r4',
          str=Pad(3, 53, 70), mar=Arp('0 2 4 2 3 2 4 2', .5, 53, g=.8), bass=Bass('R---5---'), drip=drip)
    s.sec('A2', 'Fm7 | Fm7 | Dbmaj7 | Ebadd9 | Fm7 | Ab/Eb | Bbm7:2 C7:2 | Fm', like='A', pan='o5 r1 | r4 f4 g4 a-4 | f2. r4 | r4 g4 b-4 g4 | a-2. r4 | r4 a-4 >c4 e-4 | d-2 <b-4 g4 | a-2. r4',
          lead='o5 r4 c4 a-4 g4 | c2. r4 | r4 f4 a-4 >c4 | <b-2. r4 | r4 c4 a-4 b-4 | >c2 <a-4 e-4 | d-4. f8 e=4 g4 | f2. r4')
    s.play('A', 'B', 'A2')
    return s


@song
def shop():
    s = Song('shop', 126, 4, 'C', reverb=.2, swing=.3)
    s.tr('lead', 'recorder', 0, -.1, lead=True); s.tr('cl', 'clarinet', 0, .15, lead=True); s.tr('hc', 'harpsichord', -9, .3); s.tr('bn', 'bassoon', -4, -.2)
    s.tr('piz', 'pizz', -7, -.35); s.tr('dr', 'brush', -6, .1); s.tr('gl', 'glock', -11, .4, free=True); s.tr('sq', 'p25', -16, -.4)
    dr = Kit(.5, brush='..x...x.', wood='x...x..o', shaker='xoxoxoxo'); hc = Pad(3, 60, 76, '..x...x.', stac=True)
    A = 'o5 e8 g8 r8 e8 g8 >c8 <a8 g8 | e8 c+8 r8 e8 a4 r4 | f8 a8 r8 f8 a8 >d8 c8 <a8 | b4 g8 f8 d4 r4 | e8 g8 r8 e8 g8 >c8 <a8 g8 | b-4 g8 e8 c4 e4 | '
    s.sec('A', 'C | A7/C# | Dm | G7 | C | C7/E | F:2 F#dim7:2 | G7', lead=A + 'f4 a8 >c8 d+8 c8 <a4 | g4 b4 >d4 r4', hc=hc, bn=Bass('R.5.R.5a', .5, 36), piz=Arp('.0.1.0.2', .5, 64, g=.8), dr=dr)
    s.sec('B', 'Fmaj7 | Em7 | Dm7 | C | Fmaj7 | Bb7 | Am7:2 D7:2 | G7sus', cl='o4 a4. >c8 e4 c4 | <b4. g8 e4 g4 | a4 f8 a8 >d4 c4 | <g2 e4 r4 | a4. >c8 e4 f4 | d4. <b-8 a-4 f4 | g4 e4 f+4 a4 | g2 f4 d4',
          hc=Arp('0 2 3 2 4 2 3 2', .5, 60, g=.8), bn=Bass('R---5---', .5, 36), dr=Kit(.5, brush='..x...x.', shaker='x.x.x.x.'), sq='o6 r1 | r8 b8 g8 e8 r2 | r1 | r8 g8 e8 c8 r2 | r1 | r8 f8 d8 <b-8 r2 | r1 | r1')
    s.sec('A2', 'C | A7/C# | Dm | G7 | C | C7/E | F:2 G7:2 | C', like='A', lead=A + 'f8 a8 >c8 <a8 b8 g8 d8 f8 | e4 g4 c4 r4', gl='o6 r1 | r1 | r1 | r8 d8 f8 g8 b4 r4 | r1 | r1 | r1 | r8 c8 e8 g8 >c4 r4')
    s.play('A', 'B', 'A2')
    return s


@song
def harrow():
    s = Song('harrow', 112, 4, 'Bb', reverb=.24, bright=1.5, swing=.34)       # a bassoon that takes itself seriously among hens and sheep
    s.tr('lead', 'bassoon', 0, -.1, lead=True); s.tr('fid', 'violin', -2, .2, lead=True); s.tr('rec', 'recorder', -4, .3, lead=True)
    s.tr('cla', 'clarinet', -1, .1, lead=True); s.tr('con', 'concertina', -10, -.35); s.tr('lute', 'lute', -6, .35, strum=.012)
    s.tr('bass', 'pizz', -3); s.tr('horn', 'horn', -8, -.25); s.tr('dr', 'wood', -8, .2)
    dr = Kit(softkick='x...x...', wood='..o...oo', shaker='.o.o.o.o'); chick = Pad(3, 57, 70, 'r4 x4 r4 x4', g=.4); bass = Bass('R.5.', 1, 38, g=.6)
    ch = 'Bb | Eb | F7 | Bb | Gm | C7 | F7 | Bb'
    A = 'f8 b8 >d4 c8 <b8 f4 | g8 b8 >e4 d8 c8 <g4 | a8 >c8 e4 d8 c8 <a4 | b4 >d8 <b8 f4 r4 | g8 b8 >d4 c8 <b8 g4 | '
    s.sec('A', ch, lead='o3 ' + A + '>c8 d8 e=4 c4 <b4 | a8 b8 >c8 d8 e8 d8 c8 <a8 | b4 f4 <b4 r4', lute=chick, bass=bass, dr=dr,
          rec='r1 | r1 | r1 | r2 r8 o5 f8 d8 f8 | r1 | r1 | r1 | r2 r8 o5 d8 `c+ d8 f8')
    s.sec('A2', 'Bb | Eb | F7 | Bb/D | Gm | C7 | F7sus:2 F7:2 | Bb', like='A', lead='r1 | r2 r4 o3 e8 g8 | f4 r4 r2 | r2 d8 f8 b4 | g4 r4 r2 | r2 e=8 g8 b8 >c8 | <b2 f8 e8 c4 | <b4 >f4 <b4 r4',
          fid='o4 ' + A + '>c8 d8 e=4 g4 e=4 | f8 e8 d8 c8 <b8 >c8 <a4 | b2. r4', horn='o3 d2 f2 | e2 g2 | e2 a2 | f1 | d2 g2 | e=2 b2 | b2 a2 | f2. r4')
    s.sec('B', 'Ebmaj7 | Bb/D | Cm7 | F7 | Dm7 | Gm7 | C7 | F7sus:2 F7:2', dr=Kit(softkick='x...x...', shaker='.o.o.o.o'), bass=Bass('R-5-', 1, 38, g=.9),
          cla='o5 g4. f8 e4 <b4 | >d4. c8 <b2 | e4 g4 b4 >c4 | <a4. g8 f2 | f4 a4 >c4 d4 | c4 <b4 g2 | b4 >c8 d8 e=4 <g4 | b2 a4 r4',
          lead='o3 v8 g2 b2 | f2 d2 | e2 g2 | f2 e2 | d2 a2 | b2 g2 | e=2 b2 | >c2 <f4 e4', con=Pad(3, 55, 70, g=.95), lute=Arp('0.2.1.2.', .5, 57, g=.8))
    s.sec('C', 'Gm | Cm/G | D7 | Gm | Eb | Bb/D | C7 | F7', dr=Kit(softkick='x.......', wood='..o.o.oo', woodl='x...x...'), bass=Bass('R...', 1, 38, g=.5), lute=chick,
          lead="o3 g8' r8 g8 a8 b4 g4 | r1 | f+8' r8 f+8 g8 a4 f+4 | r1 | e8' r8 e8 f8 g4 b4 | r1 | e=8' r8 e=8 g8 b4 >c4 | r1",
          rec="r1 | o5 c8' r8 c8 d8 e4 c4 | r1 | <b8' r8 b8 a8 g4 d4 | r1 | >d8' r8 d8 c8 <b4 f4 | r1 | a8 b8 >c8 d8 e8 c8 <a8 f8")
    s.sec('A3', 'Bb | Eb | F7 | Bb/D | Gm | C7 | F7sus:2 F7:2 | Bb', like='A', con=Pad(3, 55, 70, g=.95),
          lead='o3 ' + A + '>c8 d8 e=4 c4 <b4 | b8 >c8 d8 c8 <a8 g8 f8 e8 | d4 f4 <b4 r4',
          fid='o5 d2 c4 d4 | e2. c4 | c4. d8 e2 | d2 <b2 | >d2 <b4 >d4 | e=2 g4 e=4 | f4 d4 c4 <a4 | b2. r4',
          rec='r1 | r2 o5 g8 f8 e8 g8 | r1 | r2 r8 f8 d8 f8 | r1 | r2 g8 a8 b8 g8 | r1 | r2 r8 o5 d8 `c+ d8 f8')
    s.play('A', 'A2', 'B', 'C', 'A3')
    return s


@song
def oldroad():
    s = Song('oldroad', 92, 4, 'C', reverb=.3, bright=1.35, voices=13)     # a proud old road; what walks underneath, one note to a step, is Vane's theme
    s.tr('lead', 'oboe', 0, -.05, lead=True); s.tr('vln', 'violin', -1, .15, lead=True); s.tr('horn', 'horn', -1, -.2, lead=True)
    s.tr('bass', 'bassoon', -2, -.1, lead=True); s.tr('low', 'pizz', -6, 0); s.tr('hc', 'harpsichord', -10, .35); s.tr('str', 'strings', -9, .25)
    s.tr('vc', 'cello', -4, -.3); s.tr('tp', 'timpani', -8, 0); s.tr('dr', 'snare', -13, .1)
    ch = 'C:1 G/B:3 | C/G:1 Fm/Ab:3 | F:1 Dm7b5:1 Cm/Eb:1 G/B:1 | C | Cm/Eb:1 G/D:3 | G/B:1 C:3 | Ab:1 G:1 Cm/Eb:1 G7/D:1 | C'
    walk = 'o2 c4 b2. | g4 a-2. | f4 d4 e-4 <b4 | >c1 | e-4 >d2. | <b4 >c2. | <a-4 g4 e-4 d4 | c1'
    t = 'o4 g4 >d4. c8 <b4 | >c4 c4. <b8 a-4 | a4 a-8 f8 g4 >d4 | e2. r8 e16 f16 | g4 g4. f8 d4 | d4 e4. d8 c4 | c4 <b4 g8 >c8 <b8 >d8 | c2. r4'
    hc = Pad(3, 60, 74, 'r4 x8 x8 r4 x4', g=.4); dr = Kit(snare='x..oo.o.')
    s.sec('A', ch, lead=t, bass=walk, low=walk, hc=hc)
    s.sec('A2', ch, like='A', lead=None, vln=t, str=Pad(3, 55, 69), dr=dr, tp='o2 c4 r2. | g4 r2. | r1 | c4 r4 r4 c8 c8 | r1 | r4 c4 r2 | r2 r4 g8 g8 | c4 r2.',
          vc='o3 e4 g2 f4 | e4 f2. | f2 e-4 d4 | c2 e2 | e-4 g2 f4 | f4 g2 e4 | e-4 d4 e-4 f4 | e2. r4')
    s.sec('B', 'C | G/B | Am7 | F | C/E | F | C/G:2 G7:2 | C', horn=Mod(Line(ROAD_A + ' ' + ROAD_B, 'G'), tr=5), low=Bass('R...5.R.', .5, 36), str=Pad(3, 55, 69),
          hc=Arp('0.2.1.2.', .5, 60, g=.6), dr=dr, vln='o5 r1 | r2 d8 e8 f8 d8 | e2. r4 | r2 a8 g8 f8 a8 | g2. r4 | r2 a8 b8 >c8 <a8 | g2 f4 d4 | e2. r4')
    s.sec('C', 'Cm | Fm | Dm7b5:3 G7:1 | Cm | Cm/Eb | Ab | G7sus:1 G7:3 | Cm:2 G7:2', key='Cm', vc=Mod(Line(VANE4 + ' ' + VANE4_2, 'Gm'), tr=-7, g=1.2), hc=Arp('0.1.2.1.', .5, 60, g=.8), low=Bass('R...R...', .5, 36),
          str=Pad(3, 58, 72, g=.7), lead='o5 r1 | r2 c4 <a4 | r1 | r4 g8 a8 b8 >c8 d8 e8 | r1 | r2 e4 c4 | r1 | r4 <g8 a8 b=8 >c8 d8 f8', tp='o2 c1 | r1 | r1 | c4 r2. | r1 | r1 | r1 | c4 r4 <g4 g4')
    s.sec('A3', ch, like='A2', horn=Mod(Line(t, 'C'), tr=-12, g=.7), lead='o5 e4 g2. | g4 a-4. g8 f4 | c4 d4 e-4 g4 | g2. r4 | >c4 <b4. a8 b4 | g4 >c4. <b8 g4 | a-4 g4 e-4 f4 | e2. r4', dr=Kit(snare='x.ooo.oo'))
    s.play('A', 'A2', 'B', 'C', 'A3')
    return s


@song
def barrows():
    s = Song('barrows', 69, 4, 'F#m', reverb=.45, bright=1.4)       # the mounds: a march still going, with nobody left in it
    s.tr('lead', 'bassoon', 0, -.1, lead=True); s.tr('pan', 'panpipe', -1, .25, lead=True, echo=True); s.tr('vc', 'cello', -1, -.2, lead=True)
    s.tr('dr', 'frame', -5, 0); s.tr('dro', 'organ', -14, 0, free=True); s.tr('ooh', 'ooh', -9, .1); s.tr('harp', 'harp', -7, .35)
    s.tr('bell', 'greatbell', -9, -.3, free=True); s.tr('horn', 'horn', -6, .3); s.tr('wind', 'gust', -16, .2)
    ch = 'F#5 | F#5 | E | F#5 | D | C#m | Bm7 | C#5'
    t = "o3 f4. f16 g16 a4 g4 | f4 c2 r4 | e4. e16 f16 g4 b4 | f2. r4 | a4. g16 f16 a4 b4 | g4 e2 c4 | d4. d16 e16 f4 d4 | c2. r4"
    march = Kit(frame='X..xo...', rim='....o.oo'); dro = 'o2 [f>c]1 | [<f>c]1 | [<f>c]1 | [<f>c]1 | [<f>c]1 | [<f>c]1 | [<f>c]1 | [<f>c]1'
    s.sec('A', ch, lead=t, dr=march, dro=dro, bell='o2 f1 | r1 | r1 | r1 | r1 | r1 | r1 | c1', wind=At('gust@12 gust@28'))
    s.sec('A2', ch, like='A', pan='o4 r1 | r4 c4 f4 g4 | r1 | r4 f8 g8 a4 >c4 | r1 | r4 <g4 >c4 <b4 | r1 | r4 g8 f8 e4 c4', ooh=Pad(2, 54, 66), harp='o3 f4 r2. | r1 | e4 r2. | r1 | d4 r2. | c4 r2. | <b4 r2. | >c4 r2.')
    s.sec('B', 'D | A/C# | Bm7 | F#m | G | D/F# | Em7 | C#7sus:2 C#7:2', pan='o5 f2. e8 d8 | e2 c2 | d4. c8 <b4 a4 | >c2. r4 | <b4. >c=8 d4 g=4 | f2 d2 | e4. d8 <b4 g=4 | g2 e#2'.replace('e#', 'e+'),
          harp=Arp('0.2.3.2.', .5, 47, g=.8), ooh=Pad(3, 54, 69), dro=None, dr=Kit(frame='x.......'), vc=None, bell='o2 d1 | r1 | r1 | r1 | g=1 | r1 | r1 | c1')
    s.sec('C', ch, vc=Mod(Line(t, 'F#m'), tr=0), horn=Mod(Line(t, 'F#m'), tr=7, g=.6), dr=Kit(frame='X..xo.x.', march='..oo..oo'), ooh=Pad(2, 54, 66), dro=dro, bell='o2 f1 | r1 | r1 | f1 | r1 | r1 | r1 | c1', wind=At('gust@8 gust@24'))
    s.sec('D', 'F#5 | F#5 | E | F#5', lead='o3 f4. f16 g16 a4 r4 | r4 c2 r4 | e4. e16 f16 r2 | f2. r4', dr=Kit(frame='X..x....', rim='......oo'), dro='o2 [f>c]1 | [<f>c]1 | [<f>c]1 | [<f>c]1', bell='o2 r1 | r1 | r1 | f1')
    s.play('A', 'A2', 'B', 'C', 'D')
    return s


@song
def reedmouth():
    s = Song('reedmouth', 108, 3, 'Cdor', reverb=.3, bright=1.35, voices=11)     # houses on stilts, water below, eyes behind the reeds; in six
    s.tr('lead', 'lute', 0, -.1, lead=True); s.tr('pan', 'flute', -2, .25, lead=True); s.tr('mar', 'marimba', -5, .3); s.tr('kal', 'kalimba', -6, -.35, echo=True)
    s.tr('piz', 'pizz', -4, 0); s.tr('ob', 'clarinet', -5, -.25); s.tr('str', 'strings', -13, .1); s.tr('dr', 'shaker', -9, .15); s.tr('drop', 'glass', -12, .4, free=True)
    ch = 'Cm | Bb/D | Eb | F | Cm | Gm7 | Ab | G7'; ch2 = 'Cm | Bb/D | Eb | F | Ab | Bb | G7sus:1.5 G7:1.5 | Cm'
    a = 'o4 g8 >c8 d8 e4 d8 | <b8 >d8 f8 d4 <b8 | g8 b8 >e8 g4 f8 | a=4. f4 r8 | '
    t1 = a.replace('>e8 g4', '>e8 g4') + 'e4 d8 c4 <g8 | b4 >d8 f4 d8 | e8 c8 <a-8 >c4 e8 | d4. <b=4 r8'; t2 = a + 'e8 c8 <a-8 >c4 e8 | f8 d8 <b8 >d4 f8 | g4 f8 d4 <b=8 | >c4. r4.'
    wat = Arp('021.12', .5, 60, g=.7); bass = Bass('R.5R..', .5, 36); dr = Kit(shaker='o.oo.o', woodl='x.....', wood='....o.')
    s.sec('A', ch, lead=t1, mar=wat, piz=bass, dr=dr)
    s.sec('A2', ch2, like='A', lead=t2, kal='o5 r2. | r2. | r4. g8 e8 <b8 | r2. | r2. | r4. f8 d8 <b8 | r2. | r8 g8 >c8 e8 c8 <g8', ob='o4 c2. | d2. | e2. | f2. | e2. | d2. | c4. <b=4. | >c2.', drop='o6 r2. | r2. | r2. | r4. c4. | r2. | r2. | r2. | g2.')
    s.sec('B', 'Ab | Gm7 | Fm7 | Cm/Eb | Db | Ab/C | Bb7sus | G7', pan='o5 c4. e4 c8 | <b4. >d4 <b8 | a-4 >c8 e4 c8 | <g4. r4. | a-8 b8 >c8 f4 d-8 | c4 <a-8 e4. | f8 b8 >c8 e4 c8 | d4. <b=4.', mar=Arp('0.21.2', .5, 60, g=.6), piz=Bass('R..5..', .5, 36), str=Pad(3, 55, 70),
          lead='o4 r2. | r4. g8 b8 >d8 | r2. | <r8 g8 >c8 e4 c8 | r2. | r4. <a-8 >c8 e8 | r2. | r8 <g8 b=8 >d8 f4', kal=None, dr=Kit(shaker='o..o..'))
    s.sec('C', 'Cm | Cm/B | Cm/Bb | F/A | Ab | Fm | Dm7b5 | G7', ob='o4 c4. e4 d8 | c4. g4. | e4. b4 g8 | f4. c4. | e4 c8 a-4 g8 | f4. e4 c8 | d4 f8 a-4 f8 | g4. f4.'.replace('/B', ''), kal=Arp('2..0.1', .5, 67, g=.8), piz=Bass('R..R.R', .5, 36, g=.65), dr=Kit(shaker='o.o...', woodl='x..o..'), drop='o6 g2. | r2. | r2. | c2. | r2. | r2. | f2. | r2.')
    s.sec('A3', ch2, like='A2', pan=Under(t2, 3, 9, g=.7), str=Pad(3, 55, 70))
    s.play('A', 'A2', 'B', 'C', 'A3')
    return s


@song
def steamfells():
    s = Song('steamfells', 138, 4, 'Ab', reverb=.32, bright=1.4, voices=12, swing=.3)      # hot pools that burp, snow falling into them
    s.tr('lead', 'clarinet', 0, -.1, lead=True); s.tr('xy', 'marimba', -1, .25, lead=True); s.tr('gl', 'glock', -8, .4); s.tr('bsn', 'bassoon', -4, -.3)
    s.tr('bass', 'pizz', -3, 0); s.tr('bub', 'p12', -14, .35, echo=(1, .3)); s.tr('ice', 'strings', -12, -.1); s.tr('ooh', 'ooh', -10, .1); s.tr('dr', 'woodl', -3, .1)
    ch = 'Ab | Bb/Ab | Eb7/G | Ab | Fm7 | Db | Bbm7 | Eb7'; ch2 = 'Ab | Bb/Ab | Eb7/G | Ab | Fm7 | Db | Bbm7:2 Eb7:2 | Ab'
    a = "o4 e8 a8 r8 >c8' r8 <a8 >c8 e8 | f4 d=8 <b8 r2 | >e8' r8 d-8 <b8 g8' r8 b8 >d8 | c4 <a4 r2 | "
    t1 = a + "a8 >c8 r8 e8' r8 c8 <a8 >c8 | f4 d8 <a8 r4 a8 >d8 | f8' r8 e8 d8 <b4 >d4 | e2 r2"; t2 = a + "a8 >c8 r8 e8' r8 c8 <a8 >c8 | f4 d8 <a8 r4 a8 b8 | >d8' r8 c8 <b8 g8 b8 >d8 <b8 | a2 r2"
    bass = Bass('R..5R.5.', .5, 32, g=.7); dr = Kit(woodl='x...x...', wood='...o..oo', shaker='o.o.o.o.'); bur = "o2 r1 | r2 r8 a8' >c8' e8' | r1 | r2 <a8 >c8 e8 a8 | r1 | r2 r8 <a8' >d8' f8' | r1 | "
    s.sec('A', ch, lead=t1, bass=bass, dr=dr, bsn=bur + "r2 e8 <b8 g8 e8", bub='o6 r1 | r2 {b>c<b>dc<b}2 | r1 | r1 | r1 | r2 {a>c<a>dc<a}2 | r1 | r1'.replace('{', '{'))
    s.sec('A2', ch2, like='A', lead=t2, xy=Arp('0.21.20.', .5, 60, g=.6), ice='o6 e1 | d=1 | d-1 | c1 | e1 | d1 | d2 <b2 | >c1', gl='o6 r1 | r1 | r1 | r4 e8 c8 <a4 r4 | r1 | r1 | r1 | r4 >c8 e8 a4 r4')
    s.sec('B', 'Db | Ab/C | Bbm7 | Ab | Gb | Db/F | Bb7/D | Eb7', xy="o5 f4 a8 f8 d8 f8 r8 a8 | e4 c8 e8 a4 r4 | d8 f8 r8 a8 r8 f8 d8 f8 | e4 c4 <a4 r4 | >d8 g-8 r8 b8 r8 g-8 d8 g-8 | f4 d8 f8 a4 r4 | b8 a8 f8 d=8 <b8 >d=8 f8 a8 | g4 e4 b4 r4",
          bass=bass, dr=Kit(woodl='x.....x.', shaker='o.oxo.ox'), ooh=Pad(3, 56, 70), gl=None, lead='o4 r1 | r2 r8 e8 a8 >c8 | r1 | r2 r8 <e8 a8 >c8 | r1 | r2 r8 <f8 a8 >d8 | r1 | r2 r8 <b8 >d8 e8')
    s.sec('C', 'Fm9 | Db | Ab | Eb/G | Fm9 | Dbmaj7 | Bbm7 | Eb7sus', key='Ab', ice='o5 g2 a4 >c4 | <a2. f4 | e2 a4 >c4 | <b1 | g2 a4 >c4 | f2 e4 c4 | d2 <b4 a4 | b1', lead=Mod(Line('o5 g2 a4 >c4 | <a2. f4 | e2 a4 >c4 | <b1 | g2 a4 >c4 | f2 e4 c4 | d2 <b4 a4 | b1', 'Ab'), tr=-12), ooh=Pad(3, 53, 68, g=.7), xy=Arp('0...2.1.', .5, 60, g=.45), gl='o6 c4 r2. | r2 f4 r4 | r1 | e4 r2. | c4 r2. | r2 a4 r4 | r1 | b4 r2.', bass=Bass('R.......', .5, 32, g=.7),
          dr=Kit(shaker='o...o...', triangle='......o.'))
    s.sec('A3', ch2, like='A2', bsn=bur + "r2 a8' r8 <a8' r8", ooh=Pad(3, 56, 70))
    s.play('A', 'A2', 'B', 'C', 'A3')
    return s


@song
def lantern():
    s = Song('lantern', 76, 4, 'E', reverb=.42, bright=1.3, voices=11)      # the cape: one lamp still turning, and somebody who will not let it out
    s.tr('lead', 'horn', 0, -.1, lead=True); s.tr('cl', 'violin', -1, .2, lead=True); s.tr('vc', 'cello', -4, -.3); s.tr('harp', 'harp', -6, .3)
    s.tr('str', 'strings', -11, .1); s.tr('bass', 'bass', -6); s.tr('lamp', 'celesta', -8, .45, echo=True, free=True); s.tr('wind', 'gust', -17, -.2); s.tr('tp', 'timpani', -10)
    ch = 'E | B/D# | C#m7 | A | E/G# | A | F#m7:2 B7sus:2 | E'; ch2 = 'E | B/D# | C#m7 | A | E/G# | A:2 Am6:2 | F#m7:2 B7:2 | E'
    a = 'o4 e4. f8 g4 b4 | b4. a8 f2 | e4. f8 g4 >c4 | <a1 | '
    t1 = a + 'b4. >c8 e4 <b4 | >c4. <b8 a4 e4 | f4 a4 b4. a8 | g2. r4'; t2 = a + 'b4. >c8 e4 g4 | f4 e4 c=4 <a4 | a4 g4 f4 d4 | e2. r4'
    lamp = 'o6 e4 <b8 g8 r2 | r1 | e4 c8 <g8 r2 | r1 | >b4 g8 e8 r2 | r1 | f4 c8 <a8 r2 | r1'
    s.sec('A', ch, lead=t1, harp=Arp('0.2.3.2.', .5, 52, g=.8), lamp=lamp, wind=At('gust@6 gust@22'), bass=Bass('R.......', .5, 28))
    s.sec('A2', ch2, like='A', lead=t2, vc='o3 g2 b2 | f2 d2 | e2 g2 | a2 c2 | g2 e2 | a2 a2 | a2 f2 | g2. r4', str=Pad(3, 56, 71))
    s.sec('B', 'C#m | G#m/B | A | E/G# | F#m7 | C#m/E | D | Bsus4:2 B7:2', cl='o5 e4. d8 c4 g4 | d4. c8 <b2 | >c4. <b8 a4 >e4 | <b2 g2 | a4 >c4 e4. f8 | g4 e4 c2 | d=4. e8 f4 a4 | f2 d2', harp=Arp('0.1.2.3.', .5, 52, g=.8), bass=Bass('R...5...', .5, 28),
          str=Pad(3, 54, 69), vc='o3 c1 | <b1 | a2 >c2 | <b1 | >c2 e2 | g2 e2 | f1 | e2 d2', wind=At('gust@14 gust@29'), lamp=None)
    s.sec('A3', ch2, like='A2', cl=t2, lead=Under(t2, 3, 9, g=.8), tp='o2 e4 r2. | b4 r2. | r1 | r1 | e4 r2. | r1 | r2 <b4 b4 | >e4 r2.', bass=Bass('R...5...', .5, 28))
    s.sec('D', 'E | E/D# | C#m7 | Aadd9', lead='o4 r1 | r1 | r4 e4 g4 b4 | a1', lamp='o6 e4 <b8 g8 r2 | r1 | e4 c8 <g8 r2 | r1', harp=Arp('0...2...', .5, 52, g=.8), wind=At('gust@3'), vc='o3 e1 | d1 | c1 | <a1')
    s.play('A', 'A2', 'B', 'A3', 'D')
    return s


@song
def isles():
    s = Song('isles', 60, 4, 'Bdor', reverb=.55, bright=1.7, voices=11)      # the drowned parish: slow water, and the bells still down there
    s.tr('lead', 'flute', 0, .1, lead=True, tr=-12); s.tr('vc', 'cello', 0, -.2, lead=True); s.tr('bell', 'tubular', -5, .3, free=True, echo=True); s.tr('deep', 'greatbell', -7, -.35, free=True)
    s.tr('harp', 'harp', -6, -.4); s.tr('ooh', 'ooh', -8, .1); s.tr('str', 'strings', -12, 0); s.tr('low', 'w:tri', -10, 0, free=True); s.tr('gl', 'glass', -10, .4)
    ch = 'Bm9 | E/B | Bm9 | A/B | G | D/F# | Em7 | F#m7'; wave = Arp('01232321', .5, 47, g=.8)
    s.sec('A', ch, bell='o4 ' + 'd2 <b2 | a2. >e4 | f1 | r1 | r1 | d2 <b2 | r4 >e2. | c1', deep='o2 b1 | r1 | b1 | r1 | g=1 | r1 | e1 | f1', harp=wave, low='o2 b1 | b1 | b1 | b1 | g=1 | f1 | e1 | f1',
          vc='o3 r1 | r1 | r2 d4 f4 | e2. c4 | d2 g=4 b4 | a2. f4 | g=4. f8 e4 <b4 | >c1')
    s.sec('B', ch, like='A', lead='o5 f2. e8 d8 | e2 <b2 | >c4 d4 f4 a4 | a4. g8 e2 | g=2. f8 e8 | f2 d2 | e4. f8 g=4 b4 | a2 f2', vc='o3 b1 | g1 | a2 f2 | e2 a2 | b2 g=2 | a1 | g=2 e2 | c1', ooh=Pad(3, 54, 69), bell='o4 r1 | r1 | f1 | r1 | d1 | r1 | <b1 | r1')
    s.sec('C', 'Gmaj7#11 | F#m7 | Em9 | Bm/D | C#m7b5 | Gmaj7 | Em7 | F#sus4:2 F#:2', vc='o3 f2 b4 >c4 | <a2 e2 | f4 g=4 b4 >d4 | <b2 f2 | e4 g=4 b4 >c4 | d4 c4 <b4 f4 | g=2 e4 d4 | c2 <a+2', gl='o5 r2 f4 c4 | r1 | r2 g=4 f4 | r1 | r2 e4 c4 | r1 | r2 d4 <b4 | r1', str=Pad(3, 54, 70), harp=Arp('0.2.3.2.', .5, 47, g=.8),
          low='o2 g=1 | f1 | e1 | d1 | c1 | <g=1 | >e1 | f1', deep='o2 g=1 | r1 | e1 | r1 | c1 | r1 | e1 | f1')
    s.sec('A2', ch, like='B', bell='o4 d2 <b2 | a2. >e4 | f1 | r1 | d2 <b2 | r1 | r4 >e2. | f1', str=Pad(3, 54, 70), gl='o6 r1 | r2 e4 <b4 | r1 | r1 | r1 | r2 >d4 <a4 | r1 | r1')
    s.play('A', 'B', 'C', 'A2')
    return s


@song
def greyed():
    s = Song('greyed', 132, 4, 'G', reverb=.5, bright=1.05, lufs=-20.)      # bellfield after the hush: same time, same places, most of the notes gone
    s.tr('lead', 'trumpet', -3, -.05, lead=True); s.tr('mb', 'musicbox', 0, .25, lead=True, echo=True); s.tr('lute', 'lute', -4, .35); s.tr('bass', 'bass', -4)
    s.tr('ooh', 'ooh', -9, -.2); s.tr('dr', 'rim', -9, .1); s.tr('wind', 'gust', -14, .3); s.tr('bells', 'handbell', -7, -.3, free=True); s.tr('low', 'w:tri', -14, free=True)
    ch = ROAD_A_CH + ROAD_B_CH; dro = 'o2 g1 | f+1 | e1 | c1 | <b1 | >c1 | d1 | g1'
    s.sec('A', ch, mb='o5 d8 g4 r8 r2 | r1 | a8 r8 r4 e4 r4 | r1 | d8 g4 r8 b4 r4 | r1 | <b4 r4 r4 >f+4 | r1', lute='o4 g8 r8 r2. | r1 | r2 b8 r8 r4 | r1 | r1 | r4 g8 r8 r2 | r1 | r1', low=dro, wind=At('gust@5 gust@22'), dr=Kit(rim='x...............'))
    s.sec('A2', ch, lead='o4 d8 g4 r8 r2 | a2 r2 | r1 | e2 r2 | r1 | e2. r4 | r1 | g2. r4', bass=Bass('R.......', .5, 31, g=.7), ooh=Pad(2, 55, 69, g=.7), mb='o5 r1 | r2 f+8 g8 r4 | r1 | r2 g4 a4 | r1 | r1 | r4 a8 g8 r4 f+4 | r1', dr=Kit(rim='x.......o.......'), wind=At('gust@12'))
    s.sec('B', 'C | Cm6 | Bm7 | Em | Am7 | D7 | Gmaj7 | G5', mb='o5 e4 r4 r4 g4 | r2 e-4 r4 | d4 r4 r2 | r2 b4 r4 | c4 r4 r4 e4 | r1 | r4 <b4 r4 >f+4 | r1', low='o2 c1 | c1 | <b1 | >e1 | <a1 | >d1 | g1 | g1', lute=Arp('0.......', .5, 55, g=.8), ooh=Pad(2, 55, 69, g=.7), wind=At('gust@9 gust@25'))
    s.sec('C', 'Em9 | Bm7 | Cmaj7 | G/B', bells='o5 d1 | r1 | r1 | r1', low='o2 e1 | <b1 | >c1 | <b1', dr=Kit(rim='x...............'), lead='o4 r1 | r1 | r2 r8 d8 e8 r8 | r1', wind=At('gust@6'))
    s.play('A', 'A2', 'B', 'C')
    return s
