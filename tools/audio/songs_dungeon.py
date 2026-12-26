"""Dungeons and fights."""
from songbook import song
from score import Song, Line, Mod, Join, Under, Arp, Bass, Pad, Kit, At
from motifs import *


@song
def dungeon1():
    s = Song('dungeon1', 104, 5, 'Am', reverb=.42, bright=1.7)     # Rootbell Hollow: five beats, wood knocking on wood
    s.tr('lead', 'clarinet', 0, -.1, lead=True); s.tr('fl', 'flute', -1, .15, lead=True); s.tr('bn', 'bassoon', -3, -.25, lead=True)
    s.tr('mar', 'marimba', -4, .35); s.tr('kal', 'kalimba', -8, -.4); s.tr('bass', 'pizz', -2, 0); s.tr('pad', 'strings', -12, .1)
    s.tr('dr', 'wood', 1, .3); s.tr('bell', 'bell', -8, .3, free=True); s.tr('perc', 'taiko', -8)
    mar = Arp('0.2.31.2.4', .5, 57, g=.9); dr = Kit(.5, woodl='x..x..x...', wood='..o..o..oo', shaker='x.o.x.o.x.'); bass = Bass('R..5..R.5.', .5, 33)
    ch = 'Am | Fmaj7 | Dm | E7 | Am | F | Bm7b5:3 E7:2 | Am'
    A = 'o4 a4. b8 >c4 <b4 a4 | >c4. <a8 f4 e4 c4 | d4 f4 a4 >c4 <b8 a8 | g+2 e4 b2 | a4. b8 >c4 d4 e4 | f4. e8 c4 <a4 >c4 | d4 c4 <b4 g+4 b4 | a2.^2 |'
    s.sec('A', ch, lead=A, mar=mar, bass=bass, dr=dr)
    s.sec('A2', like='A', pad=Pad(3, 52, 70), kal=Arp('.4.3.5.4.3', .5, 57), perc=Kit(.5, taiko='x.....x...'),
          fl='o5 e2. r2 | r2 c4 f4 a4 | f2. d2 | r4 b4 g+4 e4 d4 | c2. e2 | a4. g8 f4 c4 r4 | f2. e2 | c2.^2')
    s.sec('B', 'Dm | Am/C | Bb | F | Gm | Dm/F | E7sus | E7', key='Dm', bn='o3 d4 f4 a4 f4 d4 | e4 a4 >c4 <a4 e4 | d4 f4 b-4 >d4 c4 | <a2. f2 | g4 b-4 >d4 <b-4 g4 | f4 a4 >d4. c8 <a4 | b=2 a4 e2 | g+2. b2',
          fl='o5 r1 a4 | g2. e2 | r1 f4 | c2. r2 | r1 b-4 | a2. f2 | e2. d2 | b=2. g+2', lead=None, mar=Arp('0.2.3.2.1.', .5, 57, g=.75), bass=Bass('R.....R...', .5, 33), pad=Pad(3, 52, 70), dr=Kit(.5, woodl='x.....x...', wood='....o....o'))
    s.sec('C', 'Fmaj7 | Fmaj7 | Am | Am | Dm7 | F/C | Bm7b5 | E7', bell='o5 d2.^2 | <b-2.^2 | a2.^2 | >e2.^2 | f2.^2 | r1^4 | r1^4 | r1^4',
          mar=Arp('0...2...3.', .5, 57), bass=Bass('R.........', .5, 33), pad=Pad(3, 52, 69, g=.8), dr=Kit(.5, woodl='x.........', shaker='......x.o.'),
          lead='o4 r1^4 | r2 c4 e4 a4 | >c2. <b2 | a2. r2 | r4 d4 f4 a4 >c4 | <a2. f2 | d4 f4 a4 >d4 c4 | <b2. g+2')
    s.play('A', 'A2', 'B', 'C')
    return s


@song
def dungeon2():
    s = Song('dungeon2', 138, 3.5, 'Dm', reverb=.26)        # the Galeworks: a seven-beat machine with one cog short
    s.tr('lead', 'whistle', 0, -.1, lead=True); s.tr('org', 'organ', -2, .1, lead=True); s.tr('gear', 'pizz', -4, .35); s.tr('sq', 'p25', -13, -.45); s.tr('sq2', 'p12', -15, .45)
    s.tr('bass', 'slap', -3); s.tr('dr', 'wood', 0, .2); s.tr('kit', 'kick', -4); s.tr('str', 'strings', -10, -.2); s.tr('fx', 'gust', -11, .2)
    gear = Arp('0232423', .5, 57, g=.9); bass = Bass('R.R.5.8', .5, 33)
    dr = Kit(.5, wood='x.x.x.o', woodl='...o..x', chain='......o'); kit = Kit(.5, kick='x...x..', rim='..x...x', hat='xoxoxoo'); sq = Arp('02302302342032', .25, 69)
    ch = 'Dm | Dm | C/D | Bb | Gm | Gm/F | A7sus | A7'
    A = 'o5 d2 a4. | g4 f4 e4 d8 | e2 g4. | f4. d4 <b-4 | >d2 g4. | b-4 a4 g4 f8 | e2 d4. | c+4. e4 a4 | '
    s.sec('I', 'Dm | Dm | Dm | Dm', gear=gear, dr=dr, bass=Bass('R......', .5, 33), fx=At('gust@0'))
    s.sec('A', ch, lead=A, gear=gear, bass=bass, dr=dr, kit=kit)
    s.sec('A2', 'Dm | Dm | C/D | Bb | Gm | Gm/F | Em7b5:2 A7:1.5 | Dm', like='A', org=Pad(3, 53, 70), sq=sq, lead='''o5 d2 a4. | g4 f4 e4 d8 | e2 g4. | f4. b-4 >d4 | d2 <b-4. | g4 a4 b-4 >d8 | <b-4 g4 e4 c+8 | d2^4. |''')
    s.sec('B', 'F | C/E | Gm | Dm | Bb | F/A | Gm7 | A7', like='A', lead=None, org='o4 a4 >c4 f4. | e4 g4 c4. | d4. <b-4 g4 | a2^4. | >d4 f4 b-4. | a4 f4 c4. | <b-4 >d4 f4. | e4. c+4 <a4', str=Pad(3, 53, 70), sq2=Arp('0.2.3.4', .5, 69), kit=Kit(.5, kick='x..x.x.', snare='..o...x', hat='xoxoxoo'), gear=Arp('.2.3.2.', .5, 57))
    s.sec('C', 'Eb | Eb | Dm | Dm | Eb | F | Gm | A7sus:1.5 A7:2', gear=gear, bass=Bass('R...R..', .5, 33), dr=dr, kit=Kit(.5, kick='x......', rim='....x..'), str=Pad(3, 55, 72), fx=At('gust@0 gust@14'),
          lead='o5 g2 b-4. | >e-4 d4 <b-4. | a2 f4. | d2^4. | g4 b-4 >e-4. | f4 e-4 c4. | <b-4 a4 g4. | a4. g4 e4', sq=Arp('0.2.3.4.3.2.1.', .25, 69))
    s.play('I', 'A', 'A2', 'B', 'C', 'A2', intro=1)
    return s


@song
def dungeon3():
    s = Song('dungeon3', 63, 4, 'Bm', reverb=.55)           # the Drowned Cloister: an office still being sung under water
    s.tr('lead', 'ooh', 0, 0, lead=True); s.tr('org', 'organ', -7, -.15); s.tr('cho', 'choir', -8, .2); s.tr('harp', 'harp', -5, .35); s.tr('ob', 'oboe', -2, -.15, lead=True)
    s.tr('bass', 'cello', -5); s.tr('bell', 'tubular', -5, .3, free=True); s.tr('drip', 'celesta', -10, -.45, free=True)
    ch = 'Bm | F#m/A | G | D/F# | Em | Bm/D | C#m7b5 | F#sus4:2 F#:2'
    A = 'o4 f+2 b4. a8 | a2 f+2 | b4 >c+4 d4 <b4 | a2. r4 | g4 a4 b4 >e4 | d4. c+8 <b4 f+4 | e4 g4 b4 a4 | b2 a+2 |'
    harp = Arp('0 2 3 4 5 4 3 2', .5, 47, g=.85)
    s.sec('A', ch, lead=A, org=Pad(3, 54, 71), bass=Bass('R-------', .5, 35), harp=harp, bell='o4 b1 | r1 | r1 | r1 | b1 | r1 | r1 | r1')
    s.sec('B', 'G | A | F#m7 | Bm | Em7 | A7 | Dmaj7 | C#7:2 F#7:2', cho=Pad(4, 54, 74), bass=Bass('R---5---', .5, 35), harp=harp,
          ob='o5 d4. c+8 <b4 g4 | >e4. d8 c+4 <a4 | >c+4 <a4 f+4 e4 | f+2. b4 | >d4. e8 d4 <b4 | >c+4. d8 e4 g4 | f+4. e8 d4 c+4 | e+4 c+4 <a+2 |', drip='o6 r1 | r2 r4 e8 r8 | r1 | r4 d8 r8 r2 | r1 | r2 g8 r8 r4 | r1 | r1')
    s.sec('A2', 'Bm | F#m/A | G | D/F# | Em | Bm/D | Em7:2 F#7:2 | Bm', like='A', cho=Under(A, 3, 9), ob='o5 r1 | r4 c+4 d4 c+4 | <b2 >g2 | f+2. r4 | e2 b2 | b2 f+2 | g2 e2 | d2. r4',
          lead='o4 f+2 b4. a8 | a2 f+2 | b4 >c+4 d4 <b4 | a2. r4 | g4 a4 b4 >e4 | d4. c+8 <b4 f+4 | g4 b4 a+4 >c+4 | <b2. r4 |')
    s.play('A', 'B', 'A2')
    return s


@song
def dungeon4():
    s = Song('dungeon4', 116, 4, 'Gm', reverb=.3, bright=1.6)          # the Kilnheart: bellows, chains, a work song in the brass
    s.tr('lead', 'trumpet', 0, -.1, lead=True); s.tr('hn', 'horn', 0, .15, lead=True); s.tr('low', 'brass', -4, -.25); s.tr('ost', 'cello', -4, .3); s.tr('bass', 'slap', -2)
    s.tr('dr', 'kick', -2); s.tr('met', 'anvil', 1, .35); s.tr('fx', 'steam', -5, -.4); s.tr('str', 'strings', -8, .2); s.tr('sq', 'p25', -15, -.45)
    dr = Kit(kick='x..x....x.x.....', snare='....x.......x..o', hat='x.xox.xox.xox.xo'); met = Kit(anvil='x.....x.....o...', chain='..o.......o.....', anvill='............x...')
    ost = Arp('0 0 3 0 2 0 1 0', .5, 43, g=.9); bass = Bass('R..R..5.R.R...8.', .25, 31); fx = At('steam@7 steam@15 steam@23 steam@31')
    A = 'o4 g4 b-8 >c8 d4 <g4 | f4. g8 e-4 d4 | g4 b-8 >c8 d4 f4 | e-4 d8 c8 <a4 r4 | '
    ch = 'Gm | Gm/F | Eb | D7 | Gm | Bb/F | Cm7:2 D7:2 | Gm'
    s.sec('I', 'Gm | Gm', ost=ost, met=met, dr=Kit(kick='x.......x.......'), fx=At('steam@3 steam@7'))
    s.sec('A', 'Gm | Gm/F | Eb | D7 | Gm | Bb/F | Cm7:2 D7:2 | Gm', lead=None, hn=A + 'g4 b-8 >c8 d4 g4 | f4. e-8 d4 <b-4 | >c4 <b-8 g8 f+4 a4 | g2. r4', ost=ost, bass=bass, dr=dr, met=met, fx=fx)
    s.sec('A2', like='A', hn=Under(A + 'g4 b-8 >c8 d4 g4 | f4. e-8 d4 <b-4 | >c4 <b-8 g8 f+4 a4 | g2. r4', 3, 9), lead=A + 'g4 b-8 >c8 d4 g4 | f4. e-8 d4 <b-4 | >c4 <b-8 g8 f+4 a4 | g2. r4', low=Pad(3, 46, 62, 'x..x..x.', stac=True))
    s.sec('B', 'Cm | F7 | Bb | Ebmaj7 | Am7b5 | D7 | Gm | G7', key='Gm', str='o5 e-4. d8 c4 g4 | f4. e-8 c4 <a4 | >d4. c8 <b-4 f4 | g2 b-4 >d4 | c4. <b-8 a4 e-4 | f+4 a4 >c4 e-4 | d2 <b-2 | b=2 >d4 f4', hn='o4 r1 | c2 e-2 | d2. r4 | r2 g4 b-4 | a2. r4 | d2 f+2 | g2. r4 | g2 f2',
          ost=Arp('0 2 3 2 4 2 3 2', .5, 43, g=.8), bass=Bass('R--RR-5-', .5, 31), dr=Kit(kick='x.......x.x.....', snare='....x.......x...', hat='x.o.x.o.x.o.x.o.'), met=Kit(anvil='x...............'), low=None)
    s.sec('C', 'Ab | Gm | Ab | Gm | Fm | Eb | Am7b5 | D7', low='o3 a-4 >c4 e-4 c4 | <b-4 >d4 g4 d4 | <a-4 >c4 e-4 a-4 | g2. r4 | <a-4 >c4 f4 c4 | <g4 b-4 >e-4 <b-4 | a4 >c4 e-4 g4 | f+2 d2', ost=ost, bass=Bass('R...R...', .5, 31), fx=fx, dr=Kit(kick='x..x..x.x..x..x.', tomm='............x.xx'), met=met, sq=Arp('0 2 3 2', .25, 67))
    s.play('I', 'A', 'A2', 'B', 'C', intro=1)
    return s


@song
def dungeon5():
    s = Song('dungeon5', 92, 4, 'C#m', reverb=.48)          # the ice observatory: orbits of three against four
    s.tr('lead', 'celesta', 1, -.1, lead=True); s.tr('vln', 'violin', -2, .15, lead=True); s.tr('gl', 'glass', -7, .2); s.tr('orb', 'musicbox', -8, .4); s.tr('bass', 'w:tri', -4)
    s.tr('pad', 'strings', -11, -.25); s.tr('dr', 'triangle', -9, .35); s.tr('sq', 'p12', -15, -.45, echo=(.75, .5)); s.tr('vc', 'cello', -7, -.2); s.tr('tick', 'woodl', -9, -.3)
    orb = Arp('0.2.4.3.5.2.', .25, 64, g=.8); orb = Arp('0 2 4 3 5 2', .5, 64, g=.85); tick = Kit(.5, woodl='x.......', wood='..o.o.o.')
    ch = 'C#m | Amaj7 | F#m7 | G#7sus | C#m | E/B | A | G#7'
    A = 'o5 g+4. e8 c+4 g+4 | a4 g+4 e2 | f+4. e8 c+4 <a4 | b2. r4 | >g+4. e8 c+4 g+4 | b4 >c+8 <b8 g+4 e4 | c+4 e4 a4 >c+4 | <b+2 g+2 |'
    s.sec('A', ch, lead=A, orb=orb, bass=Bass('R---5---', .5, 37), gl=Pad(3, 61, 77), tick=tick, dr=Kit(.5, triangle='x.......'))
    s.sec('B', 'F#m7 | B | Emaj7 | C#m | D#m7b5 | G#7 | C#m | C#7', like='A', lead=None, pad=Pad(3, 56, 73), gl=None, vln='o5 a4. g+8 f+4 c+4 | d+4 f+4 b2 | g+4. f+8 e4 <b4 | >c+2. r4 | f+4. a8 >c+4 <a4 | g+4 f+4 d+4 <b+4 | >e4. d+8 c+4 e4 | e+2 g+2', vc='o3 r1 | r2 f+2 | g+2. r4 | r2 e2 | a2 f+2 | b+2 g+2 | g+2. r4 | b2 e+2')
    s.sec('C', 'Dmaj7 | Dmaj7 | C#m | C#m | Dmaj7 | Bm6 | G#7sus | G#7', gl=Pad(3, 61, 77), pad=Pad(3, 54, 70, g=.7), bass=Bass('R-------', .5, 37), orb=Arp('0 2 4 5 4 2', .5, 61, g=.85), dr=Kit(.5, triangle='x.....x.'),
          lead='o5 f+4 a4 >c+2 | <a4 f+4 d=2 | e4 g+4 >c+2 | <b4 g+4 e2 | f+4 a4 >d=2 | c+4 <b4 g+2 | f+4 g+4 b4 >c+4 | <b+2. r4', sq='o6 r1 | r2 c+8 <a8 f+8 r8 | r1 | r2 g+8 e8 c+8 r8 | r1 | r1 | r1 | r1')
    s.play('A', 'B', 'C')
    return s


@song
def dungeon6():
    s = Song('dungeon6', 108, 3, 'Em', reverb=.45)          # the Carillon: every tune on the island, wound up and set turning
    s.tr('tub', 'tubular', 0, .1, lead=True); s.tr('lead', 'violin', 0, -.15, lead=True); s.tr('hn', 'horn', 0, .15, lead=True); s.tr('cel', 'celesta', -6, .4); s.tr('org', 'organ', -11, 0)
    s.tr('str', 'strings', -8, -.25); s.tr('bass', 'cello', -3); s.tr('bs2', 'bass', -6); s.tr('dr', 'kick', -5); s.tr('tick', 'wood', -8, .3); s.tr('cho', 'choir', -9, .1); s.tr('gb', 'greatbell', -6, 0, free=True); s.tr('perc', 'crash', -8)
    tick = Kit(.5, woodl='x.....', wood='..o.o.'); cel = Arp('0 2 4 3 4 2', .5, 64, g=.9); st = Arp('0 2 3 2 3 2', .5, 52, g=.9)
    b1 = Bass('R-----', .5, 28); dr = Kit(.5, kick='x..x..', rim='..x.x.', hat='xoxoxo')
    s.sec('I', 'Em | Em | Em | Em', cel=cel, tick=tick, gb='o3 e2. | r2. | r2. | r2.')
    s.sec('Tide', 'D | Bm | A | A | D | D | Em | Bm7', key='D', tub='o5 d2. | <b2. | a2. | >e2. | f+2.^2. | e2. | d2.', cel=cel, tick=tick, str=Pad(3, 54, 71), bass=b1)
    # the clockwork tune: the bells' five notes run at double speed under a new melody
    W = 'o5 e4. d8 <b4 | >g4. f+8 e4 | c4 e4 a4 | f+2. | b4. a8 g4 | e4. f+8 g4 | f+4 e4 d+4 | e2. |'
    s.sec('W', 'Em | Em/D | Am/C | B7 | G/B | C | B7 | Em', lead=W, str=st, bass=b1, bs2=Bass('R..5..', .5, 28), dr=dr, tick=tick, cel=cel)
    s.sec('Road', 'G | D/F# | Em7 | C | G/D | D7 | C/E | B7sus:1 B7:2', key='G', hn='o4 g4. a8 b4 | >d4. c8 <a4 | b4. >d8 e4 | <g2 e4 | g4 b4 >d4 | c4 <a4 f+4 | g4. a8 >c4 | <b2 a4', lead=None, str=st, bass=b1, bs2=Bass('R..5..', .5, 28), dr=dr, cel=cel, tick=tick)
    s.sec('Vane', VANE_A_CH, key='Gm', lead=Mod(Line(VANE_A), 0), cho=Pad(3, 55, 72), bass=b1, tick=tick, org=Pad(3, 55, 70), dr=Kit(.5, kick='x.....'), gb='o3 g2. | r2. | r2. | r2. | r2. | r2. | r2. | r2.')
    s.sec('Nell', 'G | D/F# | Em7 | Bm7 | C | G/B | Am7 | B7sus:1 B7:2', key='G', cel='o6 e4. d8 <b4 | a2 >d4 | g4. f+8 e4 | d2. | e4. f+8 g4 | d4 <b2 | >c4. <b8 a4 | b2 r4', str=Pad(3, 55, 72), bass=b1, tick=tick, hn='o4 r2. | r2 f+4 | b2. | a2 f+4 | g2. | r4 d4 g4 | e2. | f+2.')
    s.sec('All', 'Em | Em/D | Am/C | B7 | G/B | C | B7 | Em', key='Em', lead=W, tub=Mod(Line('o4 b2. | g2. | e2. | b2. | >d2.^4 r2 | <b2. | b2.'), 0), str=st, cho=Pad(3, 55, 72), bass=b1, bs2=Bass('R..5..', .5, 28), dr=Kit(.5, kick='x..x..', snare='..o.x.', hat='xoxoxo'), cel=cel, tick=tick, perc=At('crash@0'), hn=Under(W, 5, 12))
    s.play('I', 'Tide', 'W', 'Road', 'W', 'Vane', 'Nell', 'All', intro=1)
    return s


@song
def miniboss():
    s = Song('miniboss', 164, 4, 'Am', reverb=.24)
    s.tr('lead', 'trumpet', -1, -.1, lead=True); s.tr('vln', 'violin', 0, .15, lead=True); s.tr('ost', 'strings', -1, .3); s.tr('bass', 'slap', -2); s.tr('dr', 'kick', -1)
    s.tr('br', 'brass', -5, -.25); s.tr('sq', 'p25', -13, -.45); s.tr('timp', 'timpani', -6, .2); s.tr('perc', 'crash', -6)
    dr = Kit(.5, kick='x..x.x..', snare='..x...x.', hat='xoxoxoxo'); bass = Bass('RR8RR5aR', .5, 33); ost = Arp('0 3 2 3 1 3 2 3', .5, 57, g=.9)
    A = 'o4 a4 >c8 d8 e4 <a4 | >f4 e8 d8 e2 | <a4 >c8 d8 e4 g4 | f+4 d4 <b2 | '
    s.sec('I', 'Am | F:2 E:2', br=Pad(3, 52, 67, 'x..x..x.', stac=True), bass=Bass('R..R..R.', .5, 33), dr=Kit(.5, kick='x..x..x.', snare='x..x..xx'), perc=At('crash@0'), timp=Bass('R..R..R.', .5, 40))
    s.sec('A', 'Am | F | Am/C | B7 | F | G | E7 | Am', lead=A + 'a4 >c8 <a8 >f4 c4 | <b4 >d8 <b8 >g4 f4 | e4 d8 <b8 g+4 b4 | a2. r4', ost=ost, bass=bass, dr=dr, br=Pad(3, 52, 67, 'x.....x.', stac=True))
    s.sec('A2', like='A', vln='o5 e2 c4 e4 | a2 g+4 a4 | e2 a4 >c4 | <b2 a4 f+4 | a2 f4 a4 | b2 d4 g4 | g+2 e4 d4 | c2. r4', sq=Arp('0 2 3 4 3 2', .25, 69), perc=At('crash@0'))
    s.sec('B', 'Dm | Am | Bb | F | Dm | Bbmaj7 | Bdim7 | E7', vln='o5 f4. e8 d4 <a4 | >c4. d8 e2 | d4. c8 <b-4 >f4 | a2. r4 | d4 f4 a4 >d4 | <b-4 a4 f4 d4 | g+4 f4 d4 <b4 | g+4 b4 >d4 e4', ost=Arp('0 2 3 2 4 2 3 2', .5, 57), bass=Bass('R.R5R.R5', .5, 33), dr=Kit(.5, kick='x.x.x.x.', snare='..o...x.', ride='x.x.x.x.'),
          br='o3 d2. r4 | e2. r4 | f2. r4 | f2. r4 | d2 f2 | d2 f2 | f1 | e1')
    s.sec('C', 'Ab | Eb/G | Ab | E7', br='o3 a-4 a-8 >c8 e-4 c4 | <b-4 b-8 >e-8 g4 e-4 | c4 c8 e-8 a-4 >c4 | <b=2 g+2', ost=ost, bass=Bass('R..R..R.', .5, 33), dr=Kit(.5, kick='x..x..x.', snare='x..x..xx', hat='xxxxxxxx'), timp=Bass('R..R..R.', .5, 40), perc=At('crash@0 crash@8'))
    s.play('I', 'A', 'A2', 'B', 'C', 'A2', 'B', intro=1)
    return s


@song
def boss():
    s = Song('boss', 152, 3.5, 'Em', reverb=.28)            # seven-eight, the Tidebells' notes hammered flat in the low brass
    s.tr('lead', 'violin', 1, -.12, lead=True); s.tr('tp', 'trumpet', -1, .12, lead=True); s.tr('low', 'brass', -2, -.3, lead=True); s.tr('ost', 'strings', -1, .3); s.tr('bass', 'slap', -2)
    s.tr('dr', 'kick', -1); s.tr('cho', 'choir', -8, .1); s.tr('sq', 'p25', -13, -.45); s.tr('timp', 'timpani', -5, .2); s.tr('bell', 'tubular', -5, .3, free=True); s.tr('perc', 'crash', -6)
    dr = Kit(.5, kick='x..x.x.', snare='..x...x', hat='xoxxoxo'); ost = Arp('0202321', .5, 52, g=.95); bass = Bass('R.R8R.5', .5, 28)
    A = 'o4 e4 g8 b4 >e4 | d4 <b8 a4 b4 | >c4 <b8 a4 g4 | f+2 b4. | e4 g8 b4 >e4 | g4 f+8 e4 <b4 | >c4 e8 d+4 f+4 | e2^4. |'
    s.sec('I', 'Em | Em | F/E | F/E', ost=ost, bass=Bass('R.....R', .5, 28), dr=Kit(.5, kick='x..x.x.', toml='..x...x'), timp=Bass('R..R.R.', .5, 40), perc=At('crash@0'), bell='o4 e2^4. | r2^4. | f=2^4. | r2^4.')
    s.sec('A', 'Em | G/D | Am/C | B7 | Em | C | Am7:1.5 B7:2 | Em', lead=Mod(A, 0), ost=ost, bass=bass, dr=dr)
    s.sec('A2', like='A', tp=Under(A, 3, 9), low=Pad(3, 47, 62, 'x..x.x.', stac=True), sq=Arp('0232 4232 3232 12', .25, 64), perc=At('crash@0'))
    s.sec('B', 'C | D | Bm | Em | C | A/C# | B7sus | B7', lead=None, tp='o5 g4. e4 c4 | f+4. d4 <a4 | b4. >d4 f+4 | e2^4. | g4. a4 b4 | a4. e4 c+4 | e4. f+4 b4 | a4. f+4 d+4', cho=Pad(3, 55, 72), ost=Arp('0232423', .5, 52), bass=Bass('R..R.R.', .5, 28), dr=Kit(.5, kick='x..x.x.', snare='..x.o.x', ride='x.xx.x.'), timp=Bass('R......', .5, 40))
    s.sec('C', 'Fmaj7 | Fmaj7 | Em | Em | F | Gm | Am | B7', low='o3 a2^4. | f=2^4. | e2^4. | b2^4. | >c4. <a4 f=4 | b-4. g4 d4 | >c4. e4 <a4 | b4. >d+4 f+4', lead='o5 r2^4. | r4. e4 c4 | <b2^4. | r4. >e4 g4 | a4. f=4 c4 | b-4. g4 d4 | >c4. <b4 a4 | b2^4.', ost=ost, bass=Bass('R.....R', .5, 28), dr=Kit(.5, kick='x..x.x.', toml='..x...x', hat='xxxxxxx'), cho=Pad(3, 55, 72), bell='o4 d=2^4. | r2^4. | <b2^4. | r2^4. | a2^4. | b-2^4. | >e2^4. | f+2^4.', perc=At('swell@24'))
    s.play('I', 'A', 'A2', 'B', 'C', 'A2', intro=1)
    return s


@song
def vane():
    s = Song('vane', 168, 3, 'Gm', reverb=.4)               # Vane's waltz: grief that never stops turning, bells on every wrong beat
    s.tr('lead', 'violin', 1, -.12, lead=True); s.tr('vc', 'cello', 0, .15, lead=True); s.tr('hn', 'horn', -1, .1, lead=True); s.tr('str', 'strings', -7, .3)
    s.tr('bass', 'cello', -3, tr=0); s.tr('bs2', 'bass', -5); s.tr('tub', 'tubular', -3, .3, free=True); s.tr('bell', 'handbell', -3, -.35, free=True); s.tr('cho', 'choir', -7, .1); s.tr('dr', 'kick', -4); s.tr('perc', 'crash', -7); s.tr('timp', 'timpani', -6, .2)
    wz = Pad(3, 55, 71, '..x.x.', stac=True); b = Bass('R-..5.', .5, 31); dr = Kit(.5, kick='x.....', brush='..x.x.', hat='o.o.o.')
    tub = 'o4 r2 g4 | r2. | r2 e-4 | r2. | r2 >d4 | r2. | r2 <f+4 | r2. | r2 >c4 | r2. | r2 <b-4 | r2. | r2 a4 | r2. | r2 g4 | r2. |'
    T = VANE + VANE_2 + 'o5 g4 e-4 c4 | a2 g4 | f4 d4 <b-4 | >g2. | e-4 c4 <a4 | >d4 c4 <a4 | b-4 >d4 g4 | f+2. |'
    ch = VANE_CH + 'Cm | F7 | Bb | Eb | Am7b5 | D7 | Gm | D7 |'
    L = VANE_A + '>c4. <b-8 g4 | f2 b-4 | >e-4. d8 c4 | <b-2. | >c4 e-4 g4 | b-4. a-8 g4 | f+4 d4 <a4 | g2. |'
    ch2 = VANE_A_CH + 'Gm | Bb/F | Cm7 | Gm/Bb | Cm | Eb/Bb | D7 | Gm |'
    s.sec('I', 'Gm | Gm | Ab/G | D7/G', tub='o4 g2. | r2. | a-2. | f+2.', bass=Bass('R-----', .5, 31), str=wz, perc=At('swell@8'))
    s.sec('A', ch, lead=T, str=wz, bass=b, dr=dr, tub=tub)
    s.sec('A2', like='A', vc='o3 r4 b-4 >d4 | r4 <g4 >c4 | e-2 d4 | <b-4 a4 g4 | r4 >d4 g4 | r4 <b-4 >e-4 | c2 <f+4 | g4 b-4 >d4 | e-2. | c2 e-4 | d2. | <b-2 >e-4 | c2. | <a2 >c4 | d2 <b-4 | a2. |',
          hn='o4 ' + 'r2. |' * 8 + 'c2. | e-2. | d2. | e-2. | c2. | f+2. | g2. | a2. |', bs2=Bass('R...5.', .5, 31), dr=Kit(.5, kick='x..x..', snare='..o.x.', hat='o.o.o.'), bell=Mod(Line(VANE + VANE_2 + 'r2. |' * 8), 12, .5), perc=At('crash@0 crash@24'))
    # under it, his daughter's lullaby in the minor
    s.sec('L', ch2, vc=Mod(Line(L), -12), hn='o4 g2. | f2. | g2. | d2. | e-2 a-4 | g2. | f2 c4 | d2. | g2. | f2. | g2. | b-2. | g2. | e-2. | f+2. | g2. |', str=wz, bass=b, dr=dr, cho=Pad(3, 55, 72, g=.7))
    # his daughter's tune, turned to minor and never allowed its last bar
    s.sec('B', 'Eb | Bb/D | Cm7 | Gm | Ab | Eb/G | Fm7 | Bb7sus | Eb | Bb/D | Ab | G7/B | Cm | Cm/Bb | Am7b5 | D7', key='Eb', str=Pad(3, 55, 72), bass=Bass('R---5.', .5, 31), dr=Kit(.5, kick='x.....', triangle='x...x.'),
          bell='o6 c4. <b-8 g4 | f2 b-4 | >e-4. d8 c4 | <b-2. | >c4. d8 e-4 | <b-4 g2 | a-4. g8 f4 | f2 b-4 | >c4. <b-8 g4 | f2 b-4 | >e-4. f8 g4 | f4 d4 g4 | e-2. | c2. | <a=2. | f+2. |',
          hn=Mod(Line('o4 g2. | f2 b-4 | g2. | d2. | e-2 a-4 | g2 e-4 | a-2. | b-2 f4 | g2. | f2 b-4 | >c2. | <b=2 g4 | >c4. <b-8 g4 | e-2. | a=4. g8 e-4 | d2. |'), 0, .75))
    s.sec('C', 'Gm | Eb/G | Am7b5/G | D7 | Cm/G | Gm | Ab | D7 | Gm/Bb | Cm | Eb/Bb | Am7b5 | D7sus | D7 | D7 | D7', cho=Pad(3, 55, 73), lead='o5 r2. | g4 b-4 >e-4 | c4 <a4 g4 | f+2. | g4 e-4 c4 | d2 <b-4 | >e-4 c4 <a-4 | f+2 a4 | >d4 b-4 g4 | e-4 g4 >c4 | <b-2 g4 | e-4 c4 <a4 | >g2. | f+2. | d2 e-4 | d2 <f+4',
          vc='o3 g4 b-4 >d4 | e-2. | c2. | <a2. | >c2. | <b-2. | a-2. | a2. | b-2 g4 | >c2. | e-2. | <a2 >c4 | d2. | c2. | <a2. | f+2.', bass=Bass('R--R5.', .5, 31), timp=Bass('R...R.', .5, 40), dr=Kit(.5, kick='x..x..', snare='....x.', toml='..o..o'), tub='o4 d2. | r2. | r2. | d2. | r2. | d2. | r2. | d2. | r2. | r2. | r2. | r2. | d2. | r2. | d2. | r2.', perc=At('crash@0 swell@44'))
    # and his theme with everything he has
    s.sec('End', VANE_CH, lead=Mod(Line(VANE + VANE_2), 12, .8), hn=Line(VANE + VANE_2), vc=Mod(Line('o3 g2 a4 | b-2 >c4 | e-2 c4 | <b-2. | >d2. | e-2 <b-4 | >c2 <f+4 | g2. |'), 0, .7), cho=Pad(3, 55, 73), str=wz, bass=Bass('R--R5.', .5, 31), bs2=Bass('R...5.', .5, 31),
          timp=Bass('R...R.', .5, 40), dr=Kit(.5, kick='x..x..', snare='..o.x.', hat='o.o.o.', toml='.....o'), tub='o4 g2. | r2. | e-2. | r2. | >d2. | r2. | <f+2. | r2. |', perc=At('crash@0 crash@12'))
    s.play('I', 'A', 'A2', 'L', 'B', 'C', 'End', intro=1)
    return s


@song
def lull():
    s = Song('lull', 144, 4, 'Cm', reverb=.4, bright=1.6, voices=12)   # the Silence wearing a coat of voices; the bells keep trying to come back in
    s.tr('low', 'brass', 3, -.2, lead=True); s.tr('lo5', 'brass', -2, .3); s.tr('lo3', 'horn', -3, -.4); s.tr('lead', 'strings', 1, .1, lead=True); s.tr('tub', 'tubular', 1, 0, lead=True); s.tr('cho', 'choir', -5, .15); s.tr('mk', 'murk', -8); s.tr('ost', 'strings', -5, .3)
    s.tr('bass', 'slap', -2); s.tr('dr', 'taiko', -2); s.tr('kit', 'kick', -2); s.tr('org', 'organ', -9, -.2); s.tr('hn', 'horn', 0, .15, lead=True); s.tr('perc', 'crash', -6); s.tr('sq', 'p12', -14, -.45); s.tr('timp', 'timpani', -5, .2)
    dr = Kit(taiko='X..x..x.X..x.xx.'); kit = Kit(.5, kick='x..x..x.', snare='....x...', hat='xoxoxoxo'); ost = Arp('00300203', .5, 48, g=.95); bass = Bass('RR.RR.R5', .5, 24)
    s.sec('I', 'Cm | Cm | Db/C | Db/C', mk='o3 c1^1^1^1', dr=dr, ost=ost, bass=Bass('R..R..R.', .5, 24), perc=At('crash@0'))
    # his theme, a coat's worth of voices dragged along under it: every note carries the same minor chord, over a bass that will not move
    V = Mod(Line(VANE4 + VANE4_2, 'Gm'), -19); vch = 'Cm:1 Bm/C:3 | Gm/C:1 Abm/C:3 | Fm/C:1 Dm/C:1 Ebm/C:1 Bm/C:1 | Cm | Ebm/C:1 Dm/C:3 | Bm/C:1 Cm:3 | Abm/C:1 Gm/C:1 Ebm/C:1 Dm/C:1 | Ebm/C'
    big = dict(low=V, lo5=Mod(V, -5), lo3=Mod(V, 3), cho=Pad(3, 55, 72), ost=ost, bass=Bass('RR.RR.RR', .5, 24), dr=dr, kit=kit)
    s.sec('T', vch, mk='o3 c1^1 | r1 | r1 | c1^1 | r1 | r1', perc=At('crash@0 crash@16'), **big)
    s.sec('T2', vch, like='T', lead='o5 g4 f+2 b=4 | b-4 a-2 b=4 | >c4 <a=4 b-4 f+4 | g2. e-4 | g-4 f4 a=4 >d4 | <b=4 >c2. | <b=4 b-4 g-4 f4 | g-1', timp=Bass('R..R..R.', .5, 36), sq=Arp('0 2 3 4 3 2', .25, 60, g=.8))
    s.sec('A', 'Cm | Ab/C | Fm/C | G7 | Cm | Ebm | Db | G7', low='o3 c4. e-8 g4 a-4 | g4 e-4 c2 | f4. a-8 >c4 d-4 | <b=2 g2 | >c4. <b-8 g4 e-4 | g-4 e-4 b-2 | a-4 f4 d-4 a-4 | g2 b=2', cho=Pad(3, 55, 72), ost=ost, bass=bass, dr=dr, kit=kit,
          lead='o5 e-2. d4 | c2 e-4 a-4 | a-2. f4 | d2 g4 f4 | e-2 g4 >c4 | <b-4 g-4 e-2 | f4 a-4 >d-4 <a-4 | g4 f4 d4 <b=4', perc=At('crash@0 crash@16'))
    # the bells' tune, bent flat and answered by nothing
    s.sec('B', 'Cm | Cm | Abm/Cb | Abm/Cb | Fm | Fm | Dbmaj7 | G7', tub='o5 d2 <b-2 | a-2 r2 | r2 e-2 | r1 | >d-2 <b-2 | a-2 r2 | r2 >f2 | d2 r2', mk='o3 c1^1 | r1 | r1 | c1^1 | r1 | r1', cho=Pad(3, 54, 71), org=Pad(3, 48, 63), bass=Bass('R.......', .5, 24), dr=Kit(taiko='X.......x.......'), perc=At('swell@28'))
    # one breath of daylight: the same tune the right way up
    s.sec('Light', 'D | Bm | A | A/G | D/F# | G | Em7 | A7sus', key='D', tub='o5 d2 <b2 | a2. r4 | r1 | >e2 r2 | f+1 | r1 | r1 | r1', hn='o4 r1 | r2 d4 f+4 | a2. >c+4 | e2. d8 c+8 | d2 <a4 f+4 | b4. a8 g4 b4 | >e4. d8 <b4 g4 | a2 b4 >c+4',
          lead='o5 f+1 | d2 f+4 b4 | a2. e4 | c+2. e4 | a2 f+4 d4 | g2 b2 | g4. f+8 e4 g4 | d2 e2', ost=Arp('0 2 3 4 5 4 3 2', .5, 57), bass=Bass('R---5-8-', .5, 28), kit=Kit(.5, kick='x...x...', snare='..x...x.', ride='x.x.x.x.'), timp=Bass('R.......', .5, 40), perc=At('crash@0'))
    s.sec('Fall', 'Ab | Fm | Db | G7', key='Cm', lead='o5 c2 e-2 | <a-2 >c2 | f2 d-2 | d2 <b=2', low='o3 a-2 >c2 | <f2 a-2 | d-2 f2 | g1', cho=Pad(3, 55, 72), bass=Bass('R..R..R.', .5, 24), dr=dr, perc=At('crash@0 swell@13'), timp=Bass('R..R..R.', .5, 40))
    s.play('I', 'T', 'A', 'B', 'Light', 'Fall', 'T2', intro=1)
    return s


@song
def ismere():
    s = Song('ismere', 96, 3, 'Bbm', reverb=.48, bright=1.3, voices=11)      # the wreck: the ferry's own waltz, under water and leaning to one side
    s.tr('lead', 'concertina', 0, -.1, lead=True, detune=.12); s.tr('cel', 'celesta', -2, .3, lead=True, echo=True); s.tr('vc', 'cello', -1, -.25, lead=True)
    s.tr('pno', 'piano', -7, .15); s.tr('bass', 'bass', -5); s.tr('org', 'organ', -12, .1, detune=-.1); s.tr('ooh', 'ooh', -9, -.1)
    s.tr('bell', 'tubular', -9, .2, free=True); s.tr('low', 'w:tri', -10, 0, free=True); s.tr('dr', 'softkick', -10)
    tilt = Pad(3, 56, 70, 'r4 x4 x8 r8', g=.7); lean = Pad(3, 56, 70, 'r4. x4 x8', g=.7)
    ch = 'Bbm | Gb/Bb | Ebm/Bb | F7/A | Bbm/Ab | Gm7b5 | Gbmaj7 | F7'; ch2 = 'Bbm | Gb/Bb | Ebm/Bb | F7/A | Bbm/Ab | Ebm6/Gb | F7 | Bbm'
    t1 = 'o4 f4. g8 f4 | b4 >d2< | b4. a8 g4 | f2 e4 | d4. e8 f4 | >d4 <b2 | a4 f4 d4 | e2. | '
    t2 = 'o4 f4. g8 f4 | b4 >d2< | b4. >c8 d4 | e4 c4 <a=4 | >d4. c8 <b4 | g4 >c2 | <a=4 >c4 <e4 | b2. | '
    s.sec('A', ch, lead=t1, pno=tilt, bass=Bass('R..', 1, 33), dr=Kit(softkick='o.....'))
    s.sec('A2', ch2, like='A', lead=t2, pno=lean, org=Pad(3, 53, 67), cel='o5 r2. | r4 g8 b8 >d8 <b8 | r2. | r2. | r4 f8 d8 <b8 >d8 | r2. | r2. | r4 b8 f8 d8 <b8')
    s.sec('B', 'Gb | Db/F | Ebm7 | Bbm/Db | Cb | Gb/Bb | Cm7b5 | F7', lead=None, cel='o5 b4. a8 g4 | a4 f2 | g4. f8 e4 | f4 d2 | e4. d8 c-4 | d4 <b2 | >e4 g4 b4 | a=2.', ooh=Pad(3, 54, 70, g=.95), bass=Bass('R..', 1, 33),
          pno=Arp('0.2.1.', .5, 54, g=.7), bell='o4 r2. | r2. | r2. | r2. | c-2. | r2. | r2. | f2.', low='o2 g2. | r2. | e2. | r2. | c-2. | r2. | c2. | f2.')
    s.sec('C', 'Bbm | A7 | Abm | G7b9 | Gb | F7 | Bbm:3 | F7sus', vc='o3 f4. g8 f4 | e2. | e-4. f8 e-4 | d=2. | d-4. e8 d4 | c4. d8 e4 | f4. g8 b4 | b2 a=4'.replace('| e2. | e-4', '| e=2. | e-4'),
          ooh=Pad(3, 54, 70, g=.95), low='o2 b2. | a=2. | a-2. | g=2. | g-2. | f2. | <b2. | >f2.', bell='o4 r2. | r2. | r2. | r2. | r2. | r2. | f2. | r2.',
          cel=Arp('..2.1.', .5, 68, g=.6), pno=None, dr=Kit(softkick='o..o..'))
    s.sec('A3', ch2, like='A2', vc='o3 d2. | d2 b4 | g2. | a=2. | f2 d4 | e2 g4 | f2 e4 | d2.', ooh=Pad(3, 54, 70), bell='o4 b2. | r2. | r2. | r2. | r2. | r2. | r2. | b2.')
    s.play('A', 'A2', 'B', 'C', 'A3')
    return s


@song
def quiethouse():
    s = Song('quiethouse', 72, 3, 'F#m', reverb=.4, bright=1.25, lufs=-20.)      # his daughter's music box, a clock, and nobody speaking
    s.tr('box', 'musicbox', 0, .1, lead=True, echo=True); s.tr('pno', 'piano', -4, -.2, lead=True); s.tr('clock', 'wood', -10, .35); s.tr('ooh', 'ooh', -12, -.1)
    s.tr('vc', 'cello', -7, -.3); s.tr('low', 'w:tri', -14, 0, free=True); s.tr('gl', 'glass', -12, -.4, free=True)
    th = Mod(Line(VANE + ' ' + VANE_2, 'Gm'), tr=11); ch = 'F#m | Bm | G#m7b5 | F#m | F#m/A | D | C#7 | F#m'; tick = Kit(1, wood='o..', woodl='.o.')
    s.sec('A', ch, box=th, clock=tick)
    s.sec('B', ch, like='A', box='o5 r4 e+2 | c4 d2 | r2. | f2. | r4 >g2 | r2. | <d4 c4 r4 | r2.', pno='o3 f2. | r2. | d2. | r2. | a2. | r2. | c2. | f2.')
    s.sec('C', 'D | A/C# | Bm7 | F#m/A | G#m7b5 | C#7 | F#m | C#7sus', pno='o4 f4. e8 d4 | e4 c2 | d4. c8 <b4 | >c4 <a2 | b4 >d4 f4 | e+2 c4 | f2. | r2.', ooh=Pad(2, 57, 70, g=.8), clock=tick, low='o2 d2. | c2. | <b2. | a2. | >g2. | c2. | f2. | c2.', gl='o6 r2. | r2. | r2. | c2. | r2. | r2. | r2. | r2.')
    s.sec('D', ch, clock=Kit(1, wood='o.....', woodl='....o.'), vc=Mod(th, tr=-24), box='o5 r2. | r2. | r2. | r4 c8 f8 a4 | r2. | r2. | r2. | r4 c8 <a8 f4', ooh=Pad(2, 57, 70, g=.7))
    s.play('A', 'B', 'C', 'D')
    return s


@song
def vigil():
    s = Song('vigil', 116, 3, 'Em', reverb=.36, bright=1.35, voices=12)      # Nell alone, walking through the night of the ferry
    s.tr('lead', 'recorder', 0, .05, lead=True); s.tr('vc', 'cello', -1, -.25, lead=True); s.tr('harp', 'harp', -5, .3); s.tr('piz', 'pizz', -5, 0)
    s.tr('str', 'strings', -11, .15); s.tr('bell', 'tubular', -8, -.35, free=True); s.tr('dr', 'frame', -7, .1); s.tr('tp', 'timpani', -9); s.tr('ch', 'choir', -11, 0)
    lam = Mod(Line(VANE_A, 'Gm'), tr=9); lch = 'Em | G/D | Am7 | Em/G | F | C/E | Dm7 | B7'
    run = Arp('012321', .5, 52, g=.75); dr = Kit(frame='x..o..', frametap='..o.oo')
    s.sec('A', lch, lead=lam, harp=run, piz=Bass('R..', 1, 28), dr=dr)
    s.sec('A2', 'Em | G/D | Am7 | Em/G | F | C/E | F#m7b5:2 B7:1 | Em', like='A', lead='o4 a4. g8 e4 | d2 g4 | >c4. <b8 a4 | g2. | a4. b8 >c4 | <g4 e2 | a4. g8 f4 | e2.',
          vc='o3 g2. | b2 g4 | e2 a4 | b2. | a2 f=4 | g2 e4 | e2 d+4 | e2.', str=Pad(3, 55, 71), bell='o4 e2. | r2. | r2. | r2. | r2. | r2. | r2. | e2.')
    s.sec('B', NELL_B_CH, key='G', lead=NELL_B, harp=Arp('0.2.3.', .5, 50), str=Pad(3, 55, 71), vc='o3 g2. | f+2. | e2 g4 | f+2 a4 | g2 e4 | e2 c4 | d2 c4 | <b2.', piz=Bass('R.5', 1, 31), bell='o4 ' + TIDE + ' | r2. | r2. | r2.')
    s.sec('C', 'Em | Em/D | C#m7b5 | Cmaj7 | Am6 | Em/G | F#7 | B7', vc='o3 e4 g4 b4 | >d4 c4 <b4 | >e4 d4 <b4 | b4 g4 e4 | a4 >c4 e4 | <b4 g4 e4 | f4 a+4 >c+4 | <b4 a4 f4', harp=Arp('012345', .5, 50, g=.8), piz=Bass('R.R', 1, 28), ch=Pad(3, 57, 72),
          dr=Kit(frame='x.ox.o', taiko='x.....'), tp='o2 e2 e4 | r2. | e2 e4 | r2. | a2 a4 | r2. | f2 f4 | b4 b4 b4', lead='o5 r2. | r2. | r2. | r4 b4 g4 | e2 c4 | <b2 >e4 | c+2 <a+4 | b2.')
    s.sec('A3', lch, like='A2', lead=lam, vc=Under(lam, 5, 12, g=.8), ch=Pad(3, 57, 72, g=.8), dr=Kit(frame='x.ox.o', frametap='.o..oo'), bell='o4 e2. | r2. | r2. | r2. | r2. | r2. | r2. | <b2.')
    s.play('A', 'A2', 'B', 'C', 'A3')
    return s


@song
def underbell():
    s = Song('underbell', 60, 5, 'D', reverb=.6, bright=1.35, voices=14, lufs=-18.)      # under everything, the first bell ever cast; nothing here but bronze. The five tide bells, backwards
    s.tr('lead', 'tubular', 0, .1, lead=True, free=True); s.tr('hand', 'handbell', -4, -.3, free=True, echo=True); s.tr('great', 'greatbell', -2, 0, free=True); s.tr('gl', 'glass', -9, .4, free=True)
    s.tr('gk', 'glock', -9, -.45, free=True); s.tr('cel', 'celesta', -8, .3, free=True); s.tr('gong', 'gong', -10, .1)
    ch = 'D5 | D5 | D5 | D5 | D5 | D5'
    s.sec('A', ch, great='o2 d1^4 | r1^4 | d1^4 | r1^4 | d1^4 | <a1^4', lead='o4 r1^4 | f2 e2. | <a1^4 | r1^4 | b2 >d2. | r1^4', gk='o6 r1^4 | r1^4 | r2. f4 e4 | r1^4 | r1^4 | r2 <b4 >d2')
    s.sec('B', ch, great='o2 d1^4 | r1^4 | g1^4 | r1^4 | a+1^4 | <a1^4', lead='o4 f2 e2 <a4 | r4 b2 >d2 | f4 e4 <a4 b4 >d4 | r1^4 | f2 e2 c4 | <a1^4', hand='o5 r2. f4 e4 | <a4 r2 b4 >d4 | r1^4 | f4 e4 <a4 b4 >d4 | r1^4 | r4 f4 e4 <a2',
          cel='o5 r1^4 | r1^4 | d8 <b8 a8 >e8 f8 r8 r2 | r1^4 | r2 a+8 e8 c8 r8 r4 | r1^4')
    s.sec('C', ch, great='o2 f1^4 | r1^4 | c=1^4 | r1^4 | g+1^4 | d1^4', lead='o4 b-2 a-2. | >d-1^4 | <g2 f=2. | c=1^4 | d2 e2. | f1^4', gl='o5 r2 d-2. | r1^4 | r2 b-2. | r1^4 | r2 g+2. | r1^4', hand='o5 r1^4 | f=4 e-4 <a-4 b-4 >d-4 | r1^4 | e=4 d4 <g4 a4 >c=4 | r1^4 | f4 e4 <a4 b4 >d4', gong=At('gong@0 gong@20'))
    s.sec('D', ch, great='o2 g1^4 | r1^4 | g1^4 | r1^4 | d1^4 | <a1^4', lead='o4 d2 <b2. | a2 >e2. | f1^4 | r1^4 | f2 e2. | <a2 b2 >d4', cel='o5 r2 d8 <b8 a8 >e8 f4 | r1^4 | r2 d8 <b8 a8 >e8 f4 | r1^4 | r2. f8 e8 <a8 b8 | r1^4', gk='o6 r1^4 | r1^4 | r4 d4 <b4 a4 >e4 | f1^4 | r1^4 | r1^4', gl='o5 r1^4 | r1^4 | b1^4 | r1^4 | a1^4 | r1^4')
    s.play('A', 'B', 'C', 'D')
    return s
