"""The tunes everything else is made from.

TIDEBELL  one note per bell: Sorrel D, Agnes B, Low A, Marl E, Ione F#. It falls like the ebb, then leaps and climbs back.
          On its own it sounds like D. Old Mercy, the sixth bell, is a low G: only when she rings do the five notes find
          their real home (5 3 2 6 7 of G). That chord is saved for the end of the game.
NELL      a lullaby in G, three beats to the bar. It opens E-D-B-A-D, so the first four bells are hidden inside it.
LAMENT    (VANE_A) the same lullaby in the minor: father and daughter share one tune.
VANE      his own theme. A short note, then a reach for the octave that falls a semitone short, and a slow slide back to
          where it began. It keeps its shape in three (VANE) and in four (VANE4). In `finale` the reach lands at last.
ROAD      the Bellfield tune (short-long-short, a leap of a fourth, then a reach for the top).
"""
TIDE = 'd2. | <b2. | a2. | >e2. | f+2.'                     # one bell to a bar of three
TIDE4 = 'd4 <b4 a4. >e8 | f+1'                              # peal in four

NELL_A = 'e4. d8 <b4 | a2 >d4 | g4. f+8 e4 | d2. | e4. f+8 g4 | d4 <b2 | >c4. <b8 a4 | a2 >d4 |'
NELL_A_CH = 'G | D/F# | Em7 | Bm7 | C | G/B | Am7 | D |'
NELL_B = 'e4. d8 <b4 | a2 >d4 | g4. a8 b4 | a4 f+4 b4 | >c4. <b8 g4 | e4. g8 a4 | b4. a8 f+4 | g2. |'
NELL_B_CH = 'G | D/F# | C | B7/D# | Cmaj7 | Am7 | D7 | G |'

VANE_A = 'c4. <b-8 g4 | f2 b-4 | >e-4. d8 c4 | <b-2. | >c4. d8 e-4 | <b-4 g2 | a-4. g8 f4 | f+2 a4 |'       # G minor, a third lower, turned dark at the end
VANE_A_CH = 'Gm | Bb/F | Cm7 | Gm/Bb | Ab | Eb/G | Fm7 | D7 |'

ROAD_A = 'o4 d8 g4 a8 b4. >d8< | a2. f+8 g8 | a8 b4 g8 e4. d8 | e2 g4 a4 |'
ROAD_B = 'o4 d8 g4 a8 b4. >d8 | e2. d8 c8 | <b4 a8 g8 a4 f+4 | g2. r4 |'
ROAD_A_CH = 'G | D/F# | Em7 | C Cadd9 |'
ROAD_B_CH = 'G/B | C | G/D:2 D7:2 | G |'

VANE = 'o4 g4 >f+2 | d4 e-2 | c4 <a4 b-4 | g2. |'
VANE_2 = 'b-4 >a2 | f+4 g2 | e-4 d4 <a4 | b-2. |'                # follows on from VANE
VANE_CH = 'Gm | Cm | Am7b5 | Gm | Gm/Bb | Eb | D7 | Gm |'
VANE4 = 'o4 g4 >f+2. | d4 e-2. | c4 <a4 b-4 f+4 | g1 |'
VANE4_2 = 'b-4 >a2. | f+4 g2. | e-4 d4 <b-4 a4 | b-1 |'
VANE4_CH = 'Gm | Cm | Am7b5:3 D7:1 | Gm | Gm/Bb | Eb | D7sus:1 D7:3 | Gm |'
