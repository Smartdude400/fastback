"""Where everything in the shrine stands. Metres; x to the right, y up, z towards the entrance (you arrive looking along -z). The hall is the game's own long one, 68 x 188 m, over a pit; walls make two narrow lanes of it: out on the right, back on the left.
room_build.py makes room.blend from this; after that the .blend counts. Blocks are 4 x 4 m and named by the middle of their cell (multiples of 4)."""
LIFT,TERMINAL,STAGE=(8.,0.,82.),(14.,0.,68.),(-10.,4.,78.)       # where you arrive, the rune stand, the monk (he looks towards -z)
GATE=(-10.,4.,60.); BAY=(-10.,4.,50.)                            # the car standing in the bay opens the gate to the monk
PLATE_DEEP=.2                                                    # the pressure plate in the bay is let into the floor this far, so the car rolls over its edge
TIME=150                                                         # seconds from the start line to the last door; after that the door is shut
START_LINE=(8.,0.,54.)
# floors: cells x from, to, z from, z to (middles), height
FLOORS=dict(court=(4,16,60,88,0),t1=(8,12,-68,-60,2),t2=(-12,-8,-68,-60,4),landing=(-12,-8,-24,-8,4),pad1=(-12,-8,16,24,4),finish=(-16,-4,44,88,4))
ROAD0=[(8,z) for z in(56,52,48)]+[(12,z) for z in(48,44,40)]+[(16,z) for z in(40,36,32,28)]+[(12,z) for z in(28,24,20,16,12,4,-8)]          # height 0: the crooked road, the first door, up to the slope
ROAD2=[(12,z) for z in(-16,-28,-32,-36,-40,-44,-48,-52,-56)]+[(4,-64)]                       # height 2
ROAD4=[(-4,-64)]+[(-12,z) for z in(-56,-52,-48,-44,-40)]+[(-12,40)]                          # height 4
SLOPES=[((12,-12),0,0),((0,-64),2,3),((-12,-36),4,2),((-12,-32),6,2)]                        # middle (x,z), height at the foot, which way it rises: 0 = -z, 1 = +x, 2 = +z, 3 = -x
BEAMS=[(-8,-6,14,4),(-12,26,34,4)]                               # 3 m wide: x of the middle, z from, z to, height
SINKING=[((12,0),0,1),((12,-4),0,1),((12,-20),2,0),((12,-24),2,0)]          # pieces of road that sink and come back: cell, height, beat
PRESS=((12,8),0,1)                                               # a block that rises out of the road behind the first door: cell, height, beat. The same beat as the two pieces behind it: when it is down, they are up, so it is one run of 20 m
LAST_DOOR=((-12,36),4)                                           # the block that is open only while the time runs; it rises when the time is up
BEAT=10.                                                         # seconds up, seconds down, moving included
SINK_SPEED,PRESS_SPEED=.06,.06                                    # how fast those blocks move, in metres per thirtieth of a second: .06 = 1.8 m a second. The game's slow blocks use .05 to .15; its doors .4 to 1.5, which throws everything off that stands on them
DOORS=[(56,1,8,0),(12,1,12,0),(-32,1,12,2),(40,-1,-12,4)]        # walls across a lane: z, lane (1 right, -1 left), cell of the door, height of its floor
WINDOW=(-28,-1,(-12,-8),4)                                       # the wall with the opening to jump through
JUMP=4                                                           # metres of nothing between ramp (z -30, height 8) and landing (z -26, height 4)
SINK_DEEP=5                                                      # how far the sinking pieces go down; a car on one rides down and comes up again with it
LAMPS=[(3.,62.,0),(17.,76.,0),(5.2,57.,0),(-16.8,56.,4),(-3.2,56.,4),(-16.8,46.,4),(-3.2,46.,4),(13.6,-69.6,2),(-13.6,-69.6,4),(-6.5,-21.4,4),(-13.5,-6.6,4),(-6.5,25.5,4),(-13.5,14.5,4)]          # blue bud lamps (x, z, height)
PILLARS=[(3.5,87,0,1.5708),(12.5,87,0,0.),(3.5,78.5,0,3.1416),(12.5,78.5,0,-1.5708)]          # carved pillars round the lift (x, z, height, turn)
WAY=[(8,0,66),(8,0,50),(12,0,46),(12,0,42),(16,0,38),(16,0,30),(12,0,26),(12,0,-8),(12,2,-16),(12,2,-60),(8,2,-64),(-8,4,-64),(-12,4,-60),(-12,4,-38),(-12,8,-30),(-10,4,-20),(-8,4,-8),(-8,4,20),(-12,4,20),(-12,4,48),(-10,4,50)]
