"""Title, story scenes, ending, credits and the short jingles."""
from songbook import song
from score import Song, Line, Mod, Join, Under, Arp, Bass, Pad, Kit, At
from motifs import *


@song
def title():
    s = Song('title', 80, 3, 'G', reverb=.48)
    s.tr('bell', 'handbell', 0, 0, lead=True); s.tr('lead', 'flute', 0, -.12, lead=True); s.tr('vln', 'violin', 0, .15, lead=True); s.tr('box', 'musicbox', -5, .4); s.tr('harp', 'harp', -5, -.35)
    s.tr('str', 'strings', -8, .2); s.tr('bass', 'cello', -5); s.tr('hn', 'horn', -3, -.2, lead=True); s.tr('sea', 'gust', -4, .3); s.tr('cho', 'choir', -10, 0)
    harp = Arp('0 2 3 4 3 2', .5, 50, g=.85); b = Bass('R-----', .5, 33)
    s.sec('A', 'D | Bm7 | A/C# | Em7 | D/F# | Bm7 | Em7 | A7sus', key='D', bell='o5 d2. | <b2. | a2. | >e2. | f+2.^2. | r2. | r2.', harp=harp, bass=b, str=Pad(3, 54, 71, g=.8), sea=At('gust@0 gust@12'),
          box='o6 r2. | r2. | r2. | r2. | r2. | r4 d4 f+4 | g4 f+4 e4 | d4 <b4 a4')
    s.sec('B', NELL_A_CH + 'G | D/F# | C | B7/D# | Cmaj7 | Am7 | B7sus | B7', key='G', lead=NELL_A + 'r2. |' * 8, vln='o4 r2. | r2. | r2. | r4 f+4 a4 | g2. | g2. | e2 a4 | f+2. |' + 'o5 ' + NELL_B.rsplit('b4. a8', 1)[0] + 'b2. | a2.', harp=harp, bass=b, str=Pad(3, 54, 72),
          box=Join(Mod('o5 ' + 'r2. |' * 8 + NELL_B.rsplit('b4. a8', 1)[0] + 'r2. | r2.', 12, .6)))
    # she nearly gets to the end of the tune, and the sea music comes in instead of the last two bars
    s.sec('C', 'Em | Em/D | Cmaj7 | Am7 | G/B | C | D7sus | D7', lead='o5 r2. | r2. | r4 g4 b4 | >c2 <b4 | d2 g4 | e4 f+4 g4 | a2 g4 | f+2.', hn='o4 b4. a8 g4 | e2 f+4 | g4. a8 b4 | a2 e4 | g4. a8 b4 | >c2 e4 | d2 c4 | <a2.', harp=harp, bass=b, str=Pad(4, 55, 74), cho=Pad(3, 60, 76), sea=At('gust@0 gust@14'))
    s.play('A', 'B', 'C')
    return s


@song
def prologue():
    s = Song('prologue', 66, 4, 'Eb', reverb=.6)            # the sea cave: Lydian light on wet stone
    s.tr('lead', 'ooh', 0, 0, lead=True); s.tr('cel', 'celesta', -4, .35, lead=True); s.tr('harp', 'harp', -5, -.35); s.tr('gl', 'glass', -9, .2); s.tr('str', 'strings', -10, -.2)
    s.tr('bass', 'w:tri', -7); s.tr('bell', 'bell', -6, .3, free=True); s.tr('ob', 'oboe', -2, .1, lead=True)
    h = Arp('0 2 3 5 4 3 2 3', .5, 51, g=.85)
    ch = 'Ebadd9 | F/Eb | Ebmaj7 | Cm7 | Abmaj7 | Gm7 | Fm7 | Bbsus4:2 Bb:2'
    s.sec('I', 'Ebadd9 | F/Eb', harp=h, gl=Pad(3, 60, 76), bass=Bass('R-------', .5, 36), bell='o5 r2 e-2 | r1')
    s.sec('A', ch, lead='o4 r2 g4 b-4 | >c2 <a=4 g4 | b-2. g4 | >e-2 d4 c4 | <b-4. a-8 g4 e-4 | f4 b-2 g4 | a-4 g4 f4 a-4 | b-2 f2', harp=h, bass=Bass('R-------', .5, 36), gl=Pad(3, 60, 76),
          cel='o6 r1 | r2 r8 c8 <a=8 g8 | r1 | r1 | r2 r8 e-8 g8 b-8 | r1 | r1 | r2 f8 b-8 >d8 r8')
    s.sec('B', 'Cm7 | F/C | Bb/D | Ebmaj7 | Abmaj7 | Bb/Ab | Gm7 | Cm7 | Fm7 | Bb7sus', ob='o5 e-4. f8 g4 e-4 | f4 c4 <a=2 | b-4. >c8 d4 f4 | g2. r4 | c4. d8 e-4 g4 | f4 d4 <b-2 | >d4. e-8 f4 d4 | e-2. c4 | c4. <b-8 a-4 >c4 | e-2 f2',
          harp=h, str=Pad(3, 55, 72), bass=Bass('R-------', .5, 36), bell='o5 r1 | r1 | r1 | r1 | r1 | d1 | r1 | r1 | r1 | <b-1', cel='o6 r1 | r1 | r1 | r4 d8 <b-8 g8 b-8 r4 | r1 | r1 | r1 | r4 e-8 c8 <b-8 g8 r4 | r1 | r1')
    s.play('I', 'A', 'B', intro=0)
    return s


@song
def sorrow():
    s = Song('sorrow', 60, 3, 'G', reverb=.5)               # the revelation: the lullaby on a piano, every phrase answered by its minor half
    s.tr('lead', 'piano', 0, -.05, lead=True); s.tr('lh', 'piano', -7, .1); s.tr('vc', 'cello', -1, .15, lead=True); s.tr('str', 'strings', -10, -.2)
    lh = Arp('0 2 3 4 3 2', .5, 43, g=.8)
    s.sec('A', 'G | D/F# | Em7 | Bm7 | C | G/B | Am7 | D', lead=NELL_A, lh=lh)
    s.sec('B', 'Em | Bm/D | C | G/B | Am7 | Em/G | F#m7b5 | B7', lead='o5 r4 g4 f+4 | f+4. e8 d4 | r4 e4 d4 | d2. | r4 c4 <b4 | b2 e4 | a4. g8 a4 | b2. |', vc='o3 b2. | b2. | >e2. | d2. | e2 c4 | <b2. | >c2 e4 | d+2. |', lh=lh, str=Pad(3, 52, 69, g=.8))
    s.sec('C', 'Cm | Gm/Bb | Ab | Eb/G | Fm7 | Cm/Eb | D7sus | D7', key='Gm', vc='o4 g4. f8 d4 | d2 g4 | b-4. a-8 g4 | g2. | a-4. g8 f4 | e-2 c4 | d2 g4 | f+2. |', lead='o5 r4 e-4 g4 | r4 d4 g4 | r4 c4 e-4 | r4 <b-4 >e-4 | r4 c4 e-4 | r4 <g4 >c4 | r4 c4 d4 | r4 c4 <a4', lh=Arp('0 2 3', 1, 43, g=.8), str=Pad(3, 55, 72))
    s.play('A', 'B', 'C')
    return s


@song
def hush():
    s = Song('hush', 72, 4, 'Gm', reverb=.45, bright=2)     # someone polite has come to stop the clocks
    s.tr('lead', 'clarinet', 0, -.1, lead=True); s.tr('vc', 'cello', -1, .15, lead=True); s.tr('org', 'organ', -9, .2); s.tr('str', 'strings', -9, -.25); s.tr('bass', 'pizz', -2); s.tr('tick', 'woodl', 4, .35)
    s.tr('tub', 'tubular', -6, .3, free=True); s.tr('mk', 'murk', -11); s.tr('cel', 'celesta', -8, -.4)
    tick = Kit(.5, woodl='x...x...', wood='..o...o.'); b = Bass('R..5..R.', .5, 31)
    s.sec('A', VANE4_CH, lead=VANE4 + VANE4_2, bass=b, tick=tick, org=Pad(3, 50, 66, g=.8), tub='o4 g1 | r1 | r1 | r1 | r1 | r1 | d1 | r1')
    s.sec('B', 'Ab | Eb/G | Fm7 | Cm | Ab | Gm | Am7b5 | D7', vc='o4 c4. <b-8 a-4 e-4 | g2 b-2 | >e-4. d8 c4 <a-4 | g2 >c2 | e-4. d8 c4 <a-4 | b-2 >d2 | e-4 d4 c4 <a4 | f+2 a2', str=Pad(3, 55, 72), bass=Bass('R...5...', .5, 31), tick=tick, mk='o3 a-1 | r1 | r1 | r1 | r1 | r1 | r1 | r1',
          cel='o6 r1 | r2 r4 e-8 d8 | r1 | r2 r4 e-8 d8 | r1 | r2 r4 d8 c+8 | r1 | r2 r4 e-8 d8')
    # the theme again an octave down, and the clarinet talking politely over it
    s.sec('A2', VANE4_CH, vc=Mod(Line(VANE4 + VANE4_2), -12), lead='o5 r1 | r4 c4 <b-4 g4 | r1 | r4 b-4 a8 g8 d4 | r1 | r4 b-4 >e-4 d4 | r2 c4 <f+4 | g2. r4 |', bass=b, tick=tick, org=Pad(3, 50, 66, g=.8), str=Pad(3, 55, 72, g=.7), tub='o4 g1 | r1 | r1 | r1 | r1 | r1 | d1 | r1', mk='o3 g1 | r1 | r1 | r1 | r1 | r1 | r1 | r1')
    s.play('A', 'B', 'A2')
    return s


@song
def festival():
    s = Song('festival', 168, 3, 'D', voices=12, reverb=.26)           # Saltry finds its feet: two jigs, the first one the harbour tune at a run
    s.tr('fid', 'violin', 0, -.12, lead=True); s.tr('wh', 'whistle', -2, .15, lead=True); s.tr('con', 'concertina', -6, .3); s.tr('gt', 'lute', -8, -.35); s.tr('bass', 'bass', -4); s.tr('dr', 'frame', -1, .05); s.tr('dul', 'dulcimer', -5, -.3); s.tr('perc', 'crash', -12)
    dr = Kit(.5, frame='x..o..', frametap='..x.xx', shaker='x.ox.o'); dr2 = Kit(.5, frame='x.ox.o', frametap='.x..x.', shaker='xooxoo', clap='...x..')
    gt = Pad(3, 50, 66, 'x.xx.x', stac=True); con = Pad(3, 57, 73, '..x..x', stac=True); b = Bass('R..5..', .5, 33)
    A = 'o5 d8 f+8 a8 a8 f+8 d8 | g8 f+8 e8 c+8 <a8 >c+8 | d8 <b8 g8 b8 >d8 g8 | f+8 e8 d8 <a4 >c+8 | d8 f+8 a8 a8 f+8 d8 | g8 a8 b8 a8 f+8 d8 | e8 f+8 g8 e8 c+8 <a8 | >d4 <a8 >d4. |'
    B = 'o5 a8 b8 >d8 <b8 a8 f+8 | a8 b8 a8 f+8 d8 f+8 | g8 a8 b8 a8 g8 e8 | f+8 g8 f+8 e8 c+8 <a8 | >a8 b8 >d8 <b8 a8 f+8 | g8 f+8 g8 b8 a8 g8 | f+8 a8 f+8 e8 d8 c+8 | d4. d4 r8 |'
    C = 'o4 g8 b8 >d8 g4 d8 | e8 g8 e8 d4 <b8 | >c8 <b8 a8 b8 g8 e8 | a8 b8 a8 f+8 d4 | g8 b8 >d8 g4 d8 | e8 f+8 g8 b4 g8 | a8 g8 f+8 e8 d8 c8 | <b8 g8 g8 g4. |'
    D = 'o5 e4 g8 b4 g8 | a8 g8 f+8 e8 d8 <b8 | >c4 e8 g4 e8 | d8 e8 d8 <b4. | >e4 g8 b4 g8 | a8 b8 a8 g8 f+8 e8 | d8 e8 f+8 a8 f+8 d8 | e8 c+8 e8 <a8 >c+8 e8 |'
    Ac = 'D | A7 | G | D:1.5 A7:1.5 | D | G:1.5 D:1.5 | A7 | D |'; Bc = 'D | D | G:1.5 Em7:1.5 | D:1.5 A7:1.5 | D | G | D:1.5 A7:1.5 | D |'
    Cc = 'G | C:1.5 G:1.5 | Am7:1.5 Em7:1.5 | D7 | G | C:1.5 G:1.5 | D7 | G |'; Dc = 'Em | D | C | G | Em | Am7 | D | A7 |'
    s.sec('A', Ac, fid=A, gt=gt, bass=b, dr=dr)
    s.sec('A2', like='A', wh='o5 a4. f+4. | e4. c+4. | d4. g4. | a4. e4. | f+4. a4. | b4. a4. | g4. e4. | f+4. f+4 r8 |', con=con, dr=dr2)
    s.sec('B', Bc, wh=B, fid='o4 f+4. d4. | f+4. a4. | b4. >e4. | d4. c+4. | <a4. f+4. | b4. g4. | a4. g4. | f+4. f+4 r8 |', gt=gt, bass=b, dr=dr, con=con)
    s.sec('B2', like='B', fid=B, wh=Under(B, 3, 9, up=True), dr=dr2)
    s.sec('C', Cc, key='G', wh=C, gt=gt, bass=b, dr=Kit(.5, frame='x.....', frametap='..x..x', shaker='x.ox.o'), dul='o4 d4. b4. | >c4. <b4. | e4. g4. | f+4. a4. | b4. >d4. | c4. <b4. | >c4. <a4. | b4. g4. |')
    s.sec('C2', like='C', fid=Under(C, 3, 9), con=con, dr=dr2)
    s.sec('D', Dc, key='G', fid=D, wh='o5 b4. g4. | f+4. d4. | e4. g4. | g4. d4. | g4. b4. | >c4. <a4. | f+4. a4. | a4. g4. |', gt=gt, bass=Bass('R..R5.', .5, 33), dr=dr2, con=Pad(3, 57, 73))
    s.sec('A3', like='A', wh=Mod(Line(A), 0, .8), dul=Under(A, 3, 9), con=con, bass=Bass('R.R5.5', .5, 33), dr=dr2, perc=At('crash@0'))
    s.play('A', 'A2', 'B', 'B2', 'C', 'C2', 'D', 'A3')
    return s


@song
def finale():
    s = Song('finale', 132, 3, 'G', reverb=.4, voices=16)
    s.tr('tp', 'trumpet', 0, -.12, lead=True); s.tr('vln', 'violin', 0, .15, lead=True); s.tr('hn', 'horn', -3, -.2, lead=True); s.tr('tub', 'tubular', 1, 0, lead=True); s.tr('low', 'brass', 2, -.25, lead=True); s.tr('gb', 'greatbell', 0, 0, free=True)
    s.tr('str', 'strings', -6, .25); s.tr('ost', 'strings', -5, -.3); s.tr('cho', 'choir', -7, .1); s.tr('bass', 'slap', -3); s.tr('dr', 'kick', -2); s.tr('timp', 'timpani', -7, .2); s.tr('bell', 'handbell', -6, .35); s.tr('perc', 'crash', -5)
    # The silence and the six freed voices before this are effects (voice_* in sfx.py): this opens on Old Mercy, at full strength
    N = NELL_A + NELL_B; CH = NELL_A_CH + NELL_B_CH
    ost = Arp('0 2 3 4 3 2', .5, 55, g=.9); bass = Bass('R.R5.R', .5, 31); dr = Kit(.5, kick='x..x..', snare='..x.xo', hat='x.xoxo'); dr2 = Kit(.5, kick='x..x.x', snare='..x.xx', hat='xoxoxo', toml='.....o')
    # five of the bells' notes lie one to every two bars inside the lullaby, and the sixth is its last note
    PEAL = 'd2.^2. | <b2.^2. | a2.^2. | >e2. | f+2. |' + 'd2.^2. | <b2.^2. | a2. | >e2. | f+2. | g2. |'
    s.sec('N1', CH, tp=N, ost=ost, bass=bass, dr=dr, str=Pad(3, 55, 72), hn='o4 ' + 'b2. | a2. | g2 b4 | f+2. | g2. | g2. | e2. | f+2 a4 | b2. | a2. | g2. | a2 f+4 | e2 g4 | e2. | f+2 a4 | g2. |', gb='o3 g2. |' + 'r2. |' * 7 + 'g2. |' + 'r2. |' * 7, timp=Bass('R...5.', .5, 40), perc=At('crash@0 crash@24'))
    s.sec('Tide', 'Gmaj7 | G/B | D | Em7 | D/F# | Bm7 | C | D7sus:1 D7:2', tub='o5 d2. | <b2. | a2. | >e2. | f+2.^2. | r2. | r2.', hn='o4 r2. | r4 d4 g4 | f+2 a4 | g2 b4 | a4 b4 >d4 | f+2 d4 | e2 d4 | c2 <a4', vln='o5 r4 b4 >d4 | r4 <b4 g4 | r4 f+4 a4 | r4 g4 b4 | >d2 <a4 | b4 a4 f+4 | g4 e4 c4 | d4 e4 f+4', ost=ost, bass=bass, dr=dr, cho=Pad(3, 57, 76), perc=At('crash@0'))
    # his reach falls short once more; the others answer, and theirs lands on the octave
    s.sec('Vane', 'Gm | Cm | Am7b5 | Gm | G | C | Am7:1 D7:2 | D7', key='Gm', low=Mod(Line(VANE + 'r2. |' * 4), -12), tub='o5 ' + 'r2. |' * 4 + 'g2. | r2. | d2. | r2.', tp='o4 ' + 'r2. |' * 4 + 'g4 >g2 | d4 e=2 | c4 <a4 b=4 | >d4 c4 <a4', vln='o5 ' + 'r2. |' * 4 + 'r4 b=4 >d4 | <b=4 >c2 | <a4 f+4 g4 | f+4 a4 >c4', cho=Pad(3, 55, 72), ost=Arp('0 2 3 2 3 2', .5, 50), bass=Bass('R.RR.R', .5, 31), dr=Kit(.5, kick='x..x..', toml='..x.xx'), timp=Bass('R..R.R', .5, 40), perc=At('crash@0 crash@12 swell@20'))
    s.sec('N2', NELL_A_CH + NELL_B_CH.replace('| C |', '| Em/C |', 1), tp=N, vln=Mod(N, 12, .75), hn=Under(N, 5, 12), tub=Mod(Line('o5 ' + PEAL), 0, .8), bell=Mod(N, 12, .55), cho=Pad(4, 57, 76), str=Pad(4, 55, 74), ost=ost, bass=bass, dr=dr2, gb='o3 g2. |' + 'r2. |' * 7 + 'g2. |' + 'r2. |' * 7, timp=Bass('R..5.5', .5, 40), perc=At('crash@0 crash@24'))
    s.sec('Peal', 'G | Em7 | D | C | D/F# | G | Am7 | D7', tub='o5 d2. | <b2. | a2. | >e2. | f+2. | g2. | r2. | r2.', bell='o5 r2. | d4 r4 d4 | <b4 r4 b4 | a4 r4 >c4 | d4 f+4 a4 | b4 >d4 g4 | e4 c4 <a4 | f+4 a4 >c4', tp='o4 b4 >d4 g4 | g4 e4 <b4 | a4 >d4 f+4 | g4 e4 c4 | d4 f+4 a4 | b2. | a4 g4 e4 | d2 c4', vln='o5 r2 b4 | g2 e4 | f+2 a4 | >c2 <g4 | a2 f+4 | g8 a8 b8 >c8 d8 g8 | e2 c4 | <a8 b8 >c8 d8 e8 f+8', hn='o4 d2. | e2. | f+2. | g2. | a2. | b2. | >c2. | <a2.', cho=Pad(3, 57, 76), str=Pad(3, 55, 74), ost=ost, bass=bass, dr=dr2, gb='o3 g2.^2.^2.^2. | r2. | g2. | r2. | r2.', timp=Bass('R..5.5', .5, 40), perc=At('crash@0 crash@15 swell@20'))
    s.play('N1', 'Tide', 'Vane', 'N2', 'Peal', intro=0)
    return s


BELL_G = 'o5 d2. | <b2. | a2. | >e2. | f+2.'


@song
def ending():
    s = Song('ending', 84, 3, 'G', reverb=.48)
    s.tr('lead', 'flute', 0, -.12, lead=True); s.tr('vln', 'violin', 0, .15, lead=True); s.tr('box', 'musicbox', -5, .4); s.tr('harp', 'harp', -5, -.35); s.tr('str', 'strings', -7, .2)
    s.tr('bass', 'cello', -5); s.tr('hn', 'horn', -2, -.2, lead=True); s.tr('tub', 'tubular', 0, 0, lead=True); s.tr('gb', 'greatbell', -2, 0, free=True); s.tr('cho', 'choir', -8, .1); s.tr('timp', 'timpani', -7); s.tr('perc', 'crash', -1)
    harp = Arp('0 2 3 4 3 2', .5, 50, g=.85); b = Bass('R-----', .5, 33)
    N = NELL_A + NELL_B; CH = NELL_A_CH + NELL_B_CH
    # five bells, and this time the sixth answers under them: five notes that were a question in D become a home in G
    s.sec('Bells', 'Gadd9 | G | D/F# | Em7 | Gmaj7 | Gmaj7 | C6 | D7sus', tub=BELL_G + '^2. | r2. | r2.', gb='o3 g2.^2.^2.^2. | g2.^2.^2.^2.', harp=harp, str=Pad(4, 55, 74, g=.8), bass=b)
    s.sec('N1', CH, lead=N, harp=harp, bass=b, str=Pad(3, 54, 72, g=.8))
    s.sec('Mid', 'Em | Bm/D | C | G/B | Am7 | D7 | B7/D# | Em | C | Cm6 | G/D | E7/G# | Am7 | D7sus | D7 | D7', hn='o4 g4. a8 b4 | >d2 <b4 | g4. a8 b4 | >d2. | e4. d8 c4 | <a2 >c4 | <b4. a8 f+4 | g2. | >e4. d8 c4 | <g2 a4 | b4. >c8 d4 | <b2 >e4 | c4. <b8 a4 | g2 >c4 | <a2. | f+2 a4',
          vln='o5 r2. | r4 f+4 b4 | g2. | r4 g4 b4 | >c2 <a4 | f+2. | d+2 f+4 | b2. | >c2 <g4 | e-2 g4 | d2 g4 | g+2 b4 | >e4. d8 c4 | d2 <a4 | >c2 <b4 | a2. ', harp=harp, bass=b, str=Pad(3, 54, 72), box='o6 ' + 'r2. |' * 13 + 'r4 g4 e4 | f+4 d4 c4 | <a4 >c4 d4')
    s.sec('N2', CH, like='N1', lead=None, vln=N, hn=Under(N, 5, 12), box=Mod(N, 12, .55), cho=Pad(4, 57, 76), str=Pad(4, 54, 74), timp='o3 g2. | r2. | r2. | r2. | r2. | r2. | r2. | d4 d4 d4 | g2. | r2. | r2. | r2. | r2. | r2. | d2. | g2.', gb='o3 g2. |' + 'r2. |' * 7 + 'g2. |' + 'r2. |' * 7, perc=At('crash@0 swell@20 crash@24'))
    s.play('Bells', 'N1', 'Mid', 'N2')
    return s


@song
def credits():
    s = Song('credits', 120, 4, 'G', reverb=.36, loop=True)
    s.tr('lead', 'trumpet', -1, -.12, lead=True); s.tr('fid', 'violin', 0, .15, lead=True); s.tr('fl', 'flute', 0, -.1, lead=True); s.tr('rec', 'recorder', 0, .1, lead=True); s.tr('hn', 'horn', -2, .2, lead=True); s.tr('tub', 'tubular', 0, 0, lead=True)
    s.tr('gt', 'lute', -6, -.35); s.tr('harp', 'harp', -5, -.35); s.tr('piz', 'pizz', -6, .35); s.tr('str', 'strings', -8, .2); s.tr('bass', 'bass', -4); s.tr('dr', 'kick', -4); s.tr('box', 'musicbox', -6, .4); s.tr('perc', 'crash', -9); s.tr('gb', 'greatbell', -4, 0, free=True); s.tr('sq', 'p25', -14, .45)
    march = Kit(.5, kick='x...x...', snare='..x...xo', hat='x.xox.xo'); gt = Arp('0 2 3 4 3 2 3 2', .5, 50)
    s.sec('Road', ROAD_A_CH + ROAD_B_CH, key='G', lead=ROAD_A + ROAD_B, gt=gt, bass=Bass('R..R5.R.', .5, 33), dr=march, str=Pad(3, 55, 72), perc=At('crash@0'))
    s.sec('Road2', like='Road', fid='o5 b2 g2 | f+2 d2 | e2 g2 | g2 e4 d4 | d2 g2 | g2 e2 | d2 c2 | <b2. r4', hn=Under(ROAD_A + ROAD_B, 3, 9), sq=Arp('0 2 3 4 3 2 3 2', .25, 67))
    # Saltry, back in its dancing six
    SA = 'o5 d4. a4 f+8 | g4 e8 c+4 <a8 | >d4 <b8 g4 b8 | a4. r4 a8 | b4 >d8 g4 b8 | a4 f+8 d4 f+8 | e4 f+8 g8 e8 c+8 | d4.^4 r8 |'
    s.sec('Salt', 'D | A7/C# | G/B | D/A | G | D/F# | Em7:1.5 A7:1.5 | D', key='D', bar=3, bpm=112, fid=SA, gt=Arp('0 2 4 5 4 2', .5, 50), bass=Bass('R--5--', .5, 33), str=Pad(3, 54, 69), dr=Kit(.5, frame='x..o..', frametap='..x..x', shaker='xooxoo'), fl='o5 ' + 'r2. |' * 3 + 'r4. f+8 g8 a8 | b4. g4. | f+4. a4. | g4. e4. | f+4.^4 r8')
    GA = 'o5 c8 f8 a8 >c8 <a4 f4 | b-8 a8 g8 f8 d4 r4 | c8 f8 a8 >c8 d4 c4 | <g2. r4 | c8 f8 a8 >c8 <a4 >f4 | d8 c8 <b-8 a8 b-4 d4 | g4 b-8 a8 g8 e8 c8 e8 | f2. r4 |'
    s.sec('Gale', 'F | Bb/F | F | C7 | F | Bb | Gm7:2 C7:2 | F', key='F', bpm=132, rec=GA, piz=Pad(3, 57, 74, '..x...x.', stac=True), bass=Bass('R.5.R.5a', .5, 33), dr=Kit(.5, softkick='x...x...', brush='..x...xo', hat='xoxoxoxo'), hn=Under(GA, 3, 9, g=.7))
    # the Vane waltz, forgiven: his tune in the major is simply hers
    s.sec('Turn', 'Cmaj7 | Am7 | D7sus | D7', key='G', bar=3, bpm=88, harp=Arp('0 2 3 4 3 2', .5, 50), str=Pad(3, 55, 72), bass=Bass('R-----', .5, 33), tub='o5 d2. | <b2. | a2. | r2.')
    s.sec('Nell', NELL_A_CH + NELL_B_CH, key='G', bar=3, fl=NELL_A + 'r2. |' * 8, fid='o5 ' + 'r2. |' * 8 + NELL_B, harp=Arp('0 2 3 4 3 2', .5, 50), str=Pad(3, 54, 72), bass=Bass('R-----', .5, 33), box='o6 ' + 'r2. |' * 8 + 'r4 b4 g4 | r4 a4 f+4 | r4 g4 e4 | r4 f+4 d+4 | r4 g4 e4 | r4 e4 c4 | r4 f+4 d4 | r4 d4 <b4', hn='o4 ' + 'r2. |' * 8 + 'b2. | a2. | g2. | f+2 a4 | g2. | a2. | f+2. | g2.')
    END = ROAD_A + 'o4 d8 g4 a8 b4. >d8 | e2. d8 c8 | <a2 g4 e-4 | g2 f+2 |'
    s.sec('Last', ROAD_A_CH + 'G/B | C | Cm6 | D7sus:2 D7:2', key='G', bpm=112, lead=END, gb='o3 ' + 'g1 |' + 'r1 |' * 7, gt=gt, str=Pad(4, 55, 74), bass=Bass('R..R5.R.', .5, 33), dr=march, perc=At('crash@0'), hn=Under(END, 3, 9))
    s.play('Road', 'Road2', 'Salt', 'Gale', 'Turn', 'Nell', 'Last')
    return s


# ---- jingles (they play once) --------------------------------------------------------------------------------

def jingle(name, bpm, bar, key, **kw):
    return Song(name, bpm, bar, key, loop=False, **kw)


@song
def j_item():
    s = jingle('j_item', 132, 4, 'G', reverb=.3)
    s.tr('lead', 'trumpet', 0, -.1, lead=True); s.tr('hn', 'horn', -3, .2); s.tr('str', 'strings', -8, .1); s.tr('bass', 'bass', -4); s.tr('gl', 'glock', -8, .35); s.tr('dr', 'timpani', -5)
    s.sec('A', 'C:2 D:2 | G', lead='o4 {gab}2 {>cde}2 | g2^4 r4', hn='o4 e2 f+2 | b2^4 r4', str=Pad(3, 55, 72), bass=Bass('R---R---', .5, 33), gl='o6 r1 | {gb>d<}4 g4 r2', dr='o3 r1 | g4 r4 r2')
    s.play('A'); return s


@song
def j_keepsake():
    s = jingle('j_keepsake', 96, 3, 'G', reverb=.5)         # a memory: the first breath of the lullaby
    s.tr('lead', 'musicbox', 0, -.1, lead=True); s.tr('fl', 'flute', -4, .15); s.tr('harp', 'harp', -5, .35); s.tr('str', 'strings', -9, -.2)
    s.sec('A', 'G | D/F# | Cmaj7 | G', lead='o5 e4. d8 <b4 | a2 >d4 | g4. f+8 e4 | d2.', fl='o5 r2. | r2. | b2 g4 | b2.', harp=Arp('0 2 3 4 3 2', .5, 50), str=Pad(3, 55, 72))
    s.play('A'); return s


@song
def j_bell():
    s = jingle('j_bell', 104, 4, 'D', reverb=.6, tail=1.2)       # a great bell wakes and the island holds its breath
    s.tr('bell', 'greatbell', 2, 0, lead=True); s.tr('tub', 'tubular', -3, .25, free=True); s.tr('str', 'strings', -6, -.2); s.tr('cho', 'choir', -8, .2); s.tr('harp', 'harp', -7, .4)
    s.sec('A', 'Dadd9 | D', bell='o3 d1^1', tub='o4 d1 | f+2^2', str=Pad(4, 54, 74), cho=Pad(3, 62, 76), harp='o4 r4 {d f+ a}4 {>d e f+}4 a4 | r1')
    s.play('A'); return s


@song
def j_chime():
    s = jingle('j_chime', 120, 4, 'D', reverb=.4)
    s.tr('lead', 'handbell', 0, 0, lead=True); s.tr('harp', 'harp', -4, .3); s.tr('str', 'strings', -8, -.2)
    s.sec('A', 'G:2 A:2 | D', lead='o5 b8 >c+8 d4 c+8 d8 e4 | f+2 r2', harp='o4 {g b >d}4 {g b >d<}4 o4{a >c+ e}4 {a >c+ e<}4 | o5 d2 r2', str=Pad(3, 55, 72))
    s.play('A'); return s


@song
def j_gameover():
    s = jingle('j_gameover', 92, 4, 'Gm', reverb=.5)
    s.tr('lead', 'clarinet', 0, -.1, lead=True); s.tr('str', 'strings', -7, .2); s.tr('vc', 'cello', -4, 0); s.tr('bell', 'tubular', -5, .3)
    s.sec('A', 'Gm:2 Cm/G:2 | Ebmaj7:2 D7sus:1 D7:1 | Gm', lead='o4 b-4. a8 g4 e-4 | d4 g4 a4 f+4 | g1', str=Pad(3, 53, 70), vc='o3 g2 g2 | e-2 d2 | <g1', bell='o4 r1 | r1 | g1')
    s.play('A'); return s


@song
def j_secret():
    s = jingle('j_secret', 150, 4, 'E', reverb=.4)           # two bells whispering
    s.tr('lead', 'celesta', 0, .1, lead=True); s.tr('sq', 'p12', -11, -.4, echo=(.5, .5))
    s.sec('A', 'Emaj7', lead='o5 e8 g+8 >c+8 <b8 >d+8 g+4.', sq='o5 r2 r8 b8 >e8 r8')
    s.play('A'); return s


@song
def j_bossclear():
    s = jingle('j_bossclear', 126, 4, 'G', reverb=.4)
    s.tr('lead', 'trumpet', 0, -.12, lead=True); s.tr('hn', 'horn', -2, .2); s.tr('str', 'strings', -7, .1); s.tr('bass', 'cello', -4); s.tr('timp', 'timpani', -4); s.tr('dr', 'march', -6); s.tr('tub', 'tubular', -5, .35)
    s.sec('A', 'G | Eb:2 F:2 | G/D:2 D7:2 | G', lead='o4 d8 g4 a8 b4. >d8 | e-4. d8 c4 f=4 | d4 <b4 >c4 <a4 | b1', hn='o4 r8 d4 f+8 g4 b4 | g2 a2 | b2 f+2 | g1', str=Pad(3, 55, 72), bass=Bass('R---R---', .5, 33), timp='o3 g4 r4 r4 g4 | r1 | d4 r4 d4 d4 | g1', dr=Kit(.25, march='x..xx.x.x..xx.x.'), tub='o4 r1 | r1 | r1 | b1')
    s.play('A'); return s


@song
def visit():
    s = Song('visit', 100, 3, 'Cm', reverb=.36, bright=1.5)       # Vane arrives: a polite minuet on his own theme; the floor under it is out of tune
    s.tr('lead', 'flute', 0, -.05, lead=True); s.tr('ob', 'clarinet', -1, .15, lead=True); s.tr('vc', 'cello', -3, -.2, lead=True)
    s.tr('hc', 'harpsichord', -9, .3); s.tr('cel', 'celesta', -7, .35); s.tr('piz', 'pizz', -5, -.1); s.tr('str', 'strings', -11, .1)
    s.tr('wrong', 'glass', -13, -.4, free=True); s.tr('low', 'w:tri', -11, 0, free=True); s.tr('dr', 'frametap', -14, .2)
    ch = 'Cm | Fm | Dm7b5 | Cm | Cm/Eb | Ab | G7 | Cm'; th = Mod(Line(VANE + ' ' + VANE_2, 'Gm'), tr=5)
    bass = Bass('R..', 1, 36); hc = Pad(3, 58, 72, 'r4 x4 x4', g=.45)
    s.sec('A', ch, lead=th, piz=bass, hc=hc, wrong='r2. | r2. | r2. | o4 r4 f+2 | r2. | r2. | r2. | r4 f+2')
    s.sec('A2', ch, like='A', vc='o3 e4 d4 c4 | c2 <a4 | >f2 d4 | e4 g4 e4 | g2. | c4 e4 a4 | g4 f4 d4 | e2 c4',
          cel='o5 r2. | r4 a8 g8 f8 c8 | r2. | r4 g8 e8 c8 <g8 | r2. | >r4 c8 e8 a8 e8 | r2. | r4 g8 e8 c4', str=Pad(3, 55, 70), dr=Kit(frametap='o.....'))
    s.sec('B', 'Eb | Bb/D | Ab/C | Eb/G | Fm7 | Bb7 | G7sus | G7', piz=Bass('R.5', 1, 36), hc=hc, str=Pad(3, 55, 70),
          ob='o4 b4 >e4. f8 | f2 <b4 | >c4 e4. c8 | <b2 g4 | a4 >c4 e4 | d4. c8 <b4 | >c2. | <b=2.',
          vc='o3 g2. | f2 d4 | e2 a4 | g2 e4 | f2 a4 | a4 f4 d4 | f2 d4 | d2.', low='r2. | r2. | r2. | r2. | r2. | r2. | o2 a2. | a2.')
    s.sec('C', ch, vc=Mod(Line(VANE + ' ' + VANE_2, 'Gm'), tr=-7), dr=Kit(frametap='o.o...'), str=Pad(3, 58, 74, g=.9),
          cel='o6 r4 e8 d8 c4 | r2. | r4 <a8 f8 d4 | r2. | >r4 e8 d8 c4 | r2. | r4 <b=8 g8 f4 | r2.', low='o2 c2. | d-2. | c2. | f+2. | c2. | d-2. | c2. | f+2.',
          wrong='r2. | r2. | r2. | o4 b=2. | r2. | r2. | r2. | b=2.')
    s.play('A', 'A2', 'B', 'C')
    return s


@song
def chase():
    s = Song('chase', 204, 3, 'Fm', reverb=.2, bright=1.4, voices=11)       # run: a gallop in six that never sits down
    s.tr('lead', 'trumpet', 0, -.05, lead=True); s.tr('vln', 'violin', -1, .15, lead=True); s.tr('horn', 'horn', -3, -.25, lead=True)
    s.tr('str', 'strings', -7, .3); s.tr('vc', 'cello', -4, -.3); s.tr('bass', 'slap', -4); s.tr('ch', 'choir', -11, .1); s.tr('br', 'brass', -8, .3)
    s.tr('dr', 'snare', -7); s.tr('sq', 'p25', -13, -.4)
    gal = Arp('0.1213', .5, 56, g=.6); bass = Bass('R.RR.5', .5, 29, g=.7); hit = Pad(3, 56, 72, "x8' r8 r8 r8 r8 x8'", g=.5)
    dr = Kit(softkick='x..x..', snare='..o.oo', hat='o.oo.o'); full = Kit(kick='x..x..', snare='..oX.o', hat='xooxoo')
    A = 'o4 f4. a4 b8 | >c4. <a4 f8 | >d4. c4 <b8 | >e4. <b4 g8 | '
    ch1 = 'Fm | Fm/Ab | Db | Eb | Ab | Bbm | C7sus | C7'; ch2 = 'Fm | Fm/Ab | Db | Eb | Fm | Bbm | C7 | Fm'
    e1 = 'a4 b8 >c4 e8 | d4. f4 d8 | c2. | <b4. >c4.'; e2 = 'a4 b8 >c4 a8 | b4. a4 f8 | g4 f8 e=4 c8 | f2.'
    s.sec('A', ch1, lead=A + e1, str=gal, bass=bass, dr=dr)
    s.sec('A2', ch2, lead=A + e2, str=gal, bass=bass, dr=full, br=hit, horn='o3 a2. | >c2. | <a2. | b2. | >c2. | d2. | c2. | <a2.')
    s.sec('B', 'Db | Eb | Cm7 | Fm | Db | Eb | Gm7b5 | C7', horn='o4 a2. | b4. >c4. | e2. | c2. | f4. e4 d8 | e4. d4 c8 | d2. | c4. <b4.', str=gal, bass=bass, dr=dr,
          vln='o5 r2. | r2. | r4. g8 a8 b8 | a8 g8 f8 c4. | r2. | r2. | r4. f8 g8 a8 | g8 f8 e=8 c4.')
    s.sec('B2', 'Db | Eb | Cm7 | Fm | Bbm | Db | C7sus | C7', like='B', dr=full, br=hit, horn=None,
          lead='o4 a2. | b4. >c4. | e2. | c2. | f4. d4 <b8 | >f4. a4 f8 | g2. | e=2.', vln='o5 f2. | g4. e4. | g4. b4 g8 | a2. | d4. f4 d8 | a4. f4 d8 | c4 d8 f4 g8 | g2.')
    low = 'o2 f8 g8 a8 b8 a8 g8 | g-8 a8 b8 >d8 <b8 a8 | '
    s.sec('C', 'Fm | Gb | Fm | Gb | Ab | Adim7 | Bbm | C7', vc=low * 2 + 'a8 b8 >c8 e8 c8 <b8 | a=8 >c8 e8 g-8 e8 c8 | <b8 >c8 d8 f8 d8 c8 | c8 d8 e=8 g8 e=8 c8', bass=Bass('R..R..', .5, 29, g=.6),
          br="r2. | r4. o4 d4' <b8 | r2. | r4. >d4' <b8 | >c4. e4. | c4. e4. | d4. f4. | e=4. g4.", dr=Kit(taiko='x..o..', rim='..o.o.'), ch='r2. | r2. | r2. | r2. | o4 e2. | e2. | f2. | g2.', sq=Arp('0.....', .5, 68, g=.4))
    s.sec('A3', ch1, like='A', dr=full, br=hit, ch=Pad(3, 58, 72, g=.95), vln='o5 c2. | f4. e4. | f2. | g4. e4. | e2. | f4. d4. | f2. | e=2.')
    s.sec('A4', ch2, like='A2', ch=Pad(3, 58, 72, g=.95), vln='o5 c2. | f4. e4. | f2. | g4. e4. | c2. | d4. f4. | g4. b4 g8 | a4. f4.')
    s.play('A', 'A2', 'B', 'B2', 'C', 'A3', 'A4')
    return s
