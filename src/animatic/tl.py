"""Provisional timelines of the three policies. One source for the animatic, the sound sketch and the atlas."""
PLATES = ['I. The One', 'II. The Dyad', 'III. Number', 'IV. Form', 'V. Cosmos', 'VI. Change of Basis', 'VII. Matter', 'VIII. The Observer', 'IX. Return']
OLD = [0, 12, 30, 50, 70, 90, 105, 120, 135, 150]          # plate boundaries of the present cut (engine time)
N1_DUR = [14, 22, 24, 28, 30, 22, 24, 28, 22]               # artistic policy: provisional plate lengths
N1_START = [sum(N1_DUR[:i]) for i in range(10)]
N1_LEN = N1_START[-1]

def n1_old(t):                                              # first NOUS time -> engine time
    for i in range(9):
        if t < N1_START[i + 1] or i == 8:
            return OLD[i] + (t - N1_START[i]) * (OLD[i + 1] - OLD[i]) / N1_DUR[i]

def old_n1(o):                                              # engine time -> first NOUS time
    for i in range(9):
        if o < OLD[i + 1] or i == 8:
            return N1_START[i] + (o - OLD[i]) * N1_DUR[i] / (OLD[i + 1] - OLD[i])

# events in engine time (the three films place them on their own timelines)
EVENT_OLD = dict(RING_OPEN=16.5, EXCHANGE_1=20.5, EXCHANGE_2=25.0, SIXTEEN=43.5, GATHERED=50.0, LAST_SOLID=67.0, VESSEL_IN=80.5, TWELFTH=86.6,
                 WINDING_CLOSED=86.2, DIAGONAL=98.4, SWAPPED=104.0, TURNING=111.0, MEETING=115.0, TRIAD_ON=123.5, SEAM_RETURN=131.0,
                 COPY=137.5, UNCOMPUTED=147.0, POINT=149.0)

# recognition policy: per plate, segments ('run', old0, old1, seconds) or ('hold', old, seconds, disclosure id, zoom)
N2 = [
    [('run', 3, 12, 6), ('run', 12, 16.6, 4), ('hold', 16.6, 10, 'D1', None)],
    [('run', 16.6, 25, 10), ('hold', 25, 12, 'D2', None), ('run', 25, 30, 8)],
    [('run', 30, 44, 10), ('hold', 44, 10, 'D3', None), ('run', 44, 50, 8)],
    [('run', 50, 69, 18), ('hold', 69, 12, 'D4', None)],
    [('run', 69, 82, 10), ('hold', 82, 10, 'D5a', None), ('run', 82, 88, 6), ('hold', 88, 6, 'D5b', None), ('run', 88, 90, 4)],
    [('run', 90, 104, 14), ('hold', 104, 14, 'D6', None), ('run', 104, 105, 2)],
    [('run', 105, 117, 12), ('hold', 117, 11, 'D7', None), ('run', 117, 120, 5)],
    [('run', 120, 131.2, 10), ('hold', 131.2, 16, 'D8', (320, 96, 1.9)), ('run', 131.2, 135, 6)],
    [('run', 135, 141, 6), ('hold', 141, 9, 'D9a', None), ('run', 141, 144, 3), ('hold', 144, 9, 'D9b', None), ('run', 144, 149.1, 8), ('hold', 149.1, 8, 'END', None)],
]
N2_SEGS = []                                                # flat: (plate index, kind, start, dur, old0, old1, disclosure, zoom)
_t = 0.0
for _i, _pl in enumerate(N2):
    for _s in _pl:
        if _s[0] == 'run':
            N2_SEGS.append((_i, 'run', _t, float(_s[3]), float(_s[1]), float(_s[2]), None, None)); _t += _s[3]
        else:
            N2_SEGS.append((_i, 'hold', _t, float(_s[2]), float(_s[1]), float(_s[1]), _s[3], _s[4])); _t += _s[2]
N2_LEN = _t
N2_START = [next(s[2] for s in N2_SEGS if s[0] == i) for i in range(9)] + [N2_LEN]

def n2_seg(t):
    for s in N2_SEGS:
        if t < s[2] + s[3]:
            return s
    return N2_SEGS[-1]

EASE = 2.0                                                  # seconds over which a run gathers speed after a hold, and loses it into one
def n2_run(s, t):
    """Engine time on the run s at second NOUS time t. The speed is steady, except that it rises from rest after a hold and falls to rest into one."""
    k = N2_SEGS.index(s); D = s[3]; x = min(D, max(0.0, t - s[2]))
    a = min(EASE, D / 2) if k > 0 and N2_SEGS[k - 1][1] == 'hold' else 0.0
    b = min(EASE, D / 2) if k + 1 < len(N2_SEGS) and N2_SEGS[k + 1][1] == 'hold' else 0.0
    q = lambda z: z ** 3 - z ** 4 / 2                         # distance covered while the speed rises by a smoothstep, on [0, 1]
    if x < a: d = a * q(x / a)
    elif x <= D - b: d = a / 2 + (x - a)
    else: z = (x - (D - b)) / b; d = a / 2 + (D - b - a) + b * (z - q(z))
    return s[4] + (s[5] - s[4]) * d / (D - a / 2 - b / 2)

# analytical policy, version 2: one continuous visual argument. Orientation first; no blank cards; a map that fills.
PARTS = ['I. How does complexity become possible?', 'II. Where can such a structure live?', 'III. How can motion decide and remember?', 'IV. What can a return read?', 'V. What can be done with what is kept?', 'VI. What can one architecture compute, and make?']
Q = [
 dict(n=0, part=-1, title='', prov='', beats=[
   (12, 'p1', 'Something is written. A rule changes it. Something is read.'),
   (20, 'p2', 'The same three acts: on a dial, in turning water, in a lattice of states.'),
   (16, 'p3', 'Most of what a carrier does, no reading ever sees. What a reading keeps is small, and it is the whole of the answer.'),
   (18, 'p4', 'This film builds that picture one piece at a time. The map in the corner fills as it does.'),
   (8, 'p5', 'Begin with the least thing that can be written.')]),
 dict(n=1, part=0, title='What is the least that can be told apart?', prov='Counting', beats=[
   (4, 'title', ''), (9, 'case', 'One mark: on, or off.'), (5, 'found', 'One distinction. By itself it says almost nothing.'), (4, 'open', 'What of several?')]),
 dict(n=2, part=0, title='What do distinctions make together?', prov='Counting', beats=[
   (4, 'title', ''), (12, 'case', 'Two marks have four joint states: the corners of a square.'), (14, 'show', 'A third mark doubles them to a cube. A fourth, to sixteen.'),
   (14, 'seedA', 'Give each corner an address, one digit to a mark. Corners are as far apart as the digits in which they differ, and each mark cuts the space in half.'),
   (10, 'xreg', 'Marks kept in a row are a register. What it holds names one corner, and changing one digit moves the state along one edge.'),
   (6, 'found', 'Each mark doubles what can be written.'), (4, 'open', 'How fast does this grow?')]),
 dict(n=3, part=0, title='How large does a description become?', prov='Counting', beats=[
   (4, 'title', ''), (14, 'show', 'Listed in a table: one row for every state.'), (12, 'seedB', 'Some tables are a sum of one part for each mark. Most are not.'), (6, 'found', 'For n marks, 2ⁿ rows. At ten marks, 1024.'), (4, 'open', 'Too much to follow. What does a reading need from it?')]),
 dict(n=4, part=0, title='What does a reading keep?', prov='A0(c)', beats=[
   (5, 'title', 'Back to two marks.'), (9, 'case', 'The reading asks of each state how many marks are on.'), (4, 'hold', ''),
   (15, 'show', 'One on, either way round: the same answer. Fold the square along its diagonal and those two corners meet. Three levels remain.'),
   (8, 'found', 'A reading sorts states into classes and cannot see inside one. No record of its answers is smaller than the number of classes.'), (5, 'open', 'Can the levels be followed without the states?')]),
 dict(n=5, part=0, title='When can what is kept evolve by itself?', prov='A0(a) · A0(b) · A0(d)', beats=[
   (5, 'title', 'Give the states a step.'), (10, 'case', 'First step: exchange the two marks. Each level goes to one level. The levels have a rule of their own.'),
   (4, 'hold', ''),
   (14, 'show', 'Flip the first mark instead. The two states on level one go to different levels. The level is torn, and no rule exists.'),
   (34, 'show2', ''),
   (10, 'seedC', 'Two steps taken as one are again a step, and the kept rule taken twice keeps pace with them.'),
   (16, 'xa0', 'As a machine: a register that holds one of twelve states, a reading that keeps one of three, and a small register stepped by its own rule. The small one never consults the large one.'),
   (14, 'xa0f', 'Read which half of the dial instead, and no rule of its own exists. The small register cannot be stepped alone: at every step it must consult the large one.'),
   (12, 'show3', 'Two good shadows, of three and of four, lose nothing: every count is one pair.'),
   (14, 'xcrt', 'As a machine: one register of twelve, or two small ones stepped side by side, neither waiting for the other. The table carries each state across, and back.'),
   (12, 'show4', 'Where classes stay together, the short road gives the same answer as the long one, at every time.'),
   (16, 'xkinds', 'One system, four ways: held whole; written in other coordinates, and brought back; read, so that only classes remain; or kept with a rule of its own, the whole still beneath it.'),
   (6, 'found', 'What is kept runs by itself exactly when states of one class stay together.'), (5, 'open', 'This is arithmetic. Is there a physical motion with a step that returns?')]),
 dict(n=6, part=1, title='What motion returns to itself?', prov='A1 · A2 · A3 · A4', beats=[
   (6, 'title', 'The hand of the dial becomes a parcel of water.'), (25, 'case', ''),
   (4, 'hold', ''), (16, 'show', 'On one ring the water is still. It divides the midplane into equal areas: as much rises inside it as falls outside.'),
   (16, 'show2', 'One function fixes the wall and every surface within. A mirror plane divides the vessel into two sheets.'),
   (16, 'xves', 'As a machine the vessel is an interior: a state, a rule that advances it, a wall, and one place of reading. The water returns, and nothing in that description has changed.'),
   (10, 'found', 'A carrier with a step that returns, at every viscosity. Here the wall is a surface the water slides along.'), (6, 'open', 'What keeps it turning?')]),
 dict(n=7, part=1, title='What turns it, and what only presses on it?', prov='A6 · A7 · A8', beats=[
   (5, 'title', ''), (10, 'case', 'A liquid that is the same throughout, in a field that grows outward.'), (4, 'hold', ''),
   (9, 'show', 'It does not turn. The force is a pure push: the pressure changes and nothing else.'),
   (13, 'show2', 'Warm it from below. The liquid is now uneven, the two gradients cross, and the force twists about the axis the water turns on.'),
   (6, 'found', 'A twist in the right direction: a driving term, not yet a flow.'), (4, 'open', 'One vessel repeats itself. What do several do?')]),
 dict(n=8, part=1, title='How do many parts fall into order, and what reveals it?', prov='A5 · A9 · A17 · A14(d)', beats=[
   (5, 'title', ''), (14, 'case', 'A parcel moves two ways at once: round its surface, and round the axis.'), (4, 'hold', ''),
   (12, 'show', 'The path closes only when the two motions are in a ratio of whole numbers. Here three to four, like the two dials.'),
   (37.4, 'show3', ''),
   (18, 'xex', 'Without the pendulums one map remains. As a machine it is two operations: two cells exchange what they hold, or one cell alone changes sign. The coordinates decide which.'),
   (18, 'xsim', 'To simulate the pendulums a machine follows their motion, instant by instant. To express their structure it carries out the map. The two agree at the ends.'),
   (17, 'show2', 'Twelve vessels in a ring have such coordinates too. They fall on seven levels; with the right couplings, the odd numbers 1 to 13.'),
   (18, 'xmodes', 'As a machine: twelve cells that each wait on their neighbours, or twelve channels that wait on no one. The change of coordinates is exact, and can be undone.'),
   (9, 'found', 'An exact exchange, the step of exchanging two marks, done by water; and coordinates in which every part moves alone.'), (6, 'open', 'Exchanging moves marks. Where is a decision made?')]),
 dict(n=9, part=2, title='Where does a continuous motion make a discrete decision?', prov='A10 · A11 · A13', beats=[
   (5, 'title', ''), (45.6, 'show', ''),
   (22, 'xgate', 'As a machine: the level becomes a digit, and digits feed further junctions. Four ideal junctions give the units; the twos, (t − y)/2, can be drawn as a fifth.'),
   (11, 'tree', 'Sixteen settings of the bias are a program: one for each state of four marks.'),
   (9, 'seedD', 'The network is a tree: one path from its root to each row of the program.'),
   (7, 'found', 'A fixed network of such meetings computes any function. Writing is setting the bias.'), (5, 'open', 'A reading forgets. Must a computation?')]),
 dict(n=10, part=2, title='Can it compute without forgetting?', prov='A14 · A15 · A16 · A19 · Cor. 8.1', beats=[
   (5, 'title', ''), (12, 'case', 'A small program on four wires. The input opens and closes exchanges.'),
   (16, 'xctl', 'One exchange is an operation. Two make a process, and their order is part of it: the other order gives another result. A digit can decide whether an exchange happens at all.'),
   (20, 'show', 'Run it, copy the answer, run it back. Every wire as it was, and the answer in one fresh bit.'),
   (14, 'xmem', 'As a machine: cells that work, and one cell that keeps. The work is run and undone, and run again. The kept cell is not touched, and can be read later.'),
   (16, 'cards', ''),
   (14, 'xrev', 'Nothing is erased: a statement about the map, apart from energy and work. Every state comes from one state, so each step can be retraced. Where two go to one, it cannot.'),
   (9, 'seedE', 'From here on, inside is drawn to the left of a wall and outside to the right.'),
   (7, 'found', 'An exchange can be undone. The answer stays and everything else is restored.'), (5, 'open', 'Is this about water, or about structure?')]),
 dict(n=11, part=2, title='Does the answer depend on the material?', prov='A18(c) · A20', beats=[
   (3, 'title', ''), (8, 'case', 'One exchange, carried by water, by pendulums, by a lattice of states.'),
   (7, 'show', 'Carriers that hold the same kept state in the same way compute the same map.'),
   (14, 'xfde', 'Each carrier has its own way to write, to turn and to read. Followed through any one of them, the result is the same function.'),
   (4, 'found', 'The answer belongs to the kept state, not to the material.'), (3, 'open', 'So far an ideal machine. What does one real turn register?')]),
 dict(n=12, part=3, title='What does a return carry?', prov='A12', beats=[
   (6, 'title', 'One turn, and what a reading at its end registers.'),
   (22, 'b1', 'Along a turn the pair’s inertia and its coupling vary. The second half repeats the first with the coupling reversed.'),
   (22, 'b2', 'Every interior surface of the vessel has such a pair. At the half turn its two constituents exchange.'),
   (22, 'b3', 'Three oscillations press on the pair. The third phase is the sum of the other two, plus an offset ψ.'),
   (24, 'b4', 'No two of the three show ψ. Averaged over the free phases, every pair looks the same for every ψ.'),
   (18, 'b5', 'First, a reference: the return there would be at uniform speed with a linear restoring force.'),
   (22, 'b6', 'The true return minus the reference, to leading order as the inverse speed α becomes small. Smaller terms are left out.'),
   (46.6, 'b7', ''),
   (16, 'b8', 'Now a small twist about the axis.'),
   (26, 'b9', 'The write. Three independent phases have no triple relation. The twist makes one appear, with K and the opposite sign.'),
   (20, 'b10', 'The same data in unshifted coordinates: at this order the relation is absent.'),
   (22, 'b11', 'One coefficient of the turn’s shape stands in both. Every other factor differs.'),
   (20, 'b12', 'If the inertia does not vary along the turn, K is zero and both channels are silent.')]),
 dict(n=17, part=3, title='', prov='', beats=[
   (8, 't1', 'One turn, one seam, one constant of its shape.'),
   (10, 't2', 'Take the water away. A circle, a seam, and the constant that stands in front of what the seam reads.'),
   (16, 'ti', 'Beside what the turn kept stand the instruments made on the way, on marks and dials, pendulums and water alike.'),
   (6, 't3', 'An interior, a wall, and a reading at the wall.')]),
 dict(n=14, part=4, title='How much must be seen from outside?', prov='A20(b) · A21', beats=[
   (4, 'title', ''), (14.5, 'xo14', 'Inside goes a register and its step, set now to thirty-five states. At the wall, the reading keeps one of seven.'),
   (79.5, 'v7', ''), (5, 'open', 'If the kept state can be carried, what can be done on it?')]),
 dict(n=15, part=4, title='Must every candidate be tried?', prov='A22(b) · A26(b)', beats=[
   (4, 'title', ''), (13, 'xo15', 'Two registers side by side span a table: every state is one pair. Let each hold eight.'),
   (94, 'v8', ''), (5, 'open', 'One holder can search this way. How do many share one space?')]),
 dict(n=16, part=4, title='Can many hold one space and one record?', prov='A23(a) · A24(a)', beats=[
   (4, 'title', ''), (12, 'xo16', 'The states of a register lie in a row, and each mark halves it. Five marks: thirty-two states, one space to be shared.'),
   (88, 'v9', ''), (5, 'open', 'A record can be shared. What of a quantity that must add up?')]),
 dict(n=18, part=4, title='Can a total be kept exactly?', prov='A24(b)', beats=[
   (4, 'title', ''),
   (20, 'cons', 'Each round a budget is shared by weight. Shares below a whole unit are carried, and what does not divide waits to be shared. At every round, what is held is what came in.'),
   (5, 'found', 'Whole units, carries and what waits rise together by exactly what came in. No remainder is lost.'), (4, 'open', 'A total is one number. What of the ways a network closes?')]),
 dict(n=19, part=4, title='What names the ways a network closes?', prov='A26(a)', beats=[
   (4, 'title', ''),
   (26, 'cyc', 'Eight points, each pair joined: twenty-eight edges. Seven reach every point and close nothing. Each of the other twenty-one closes a cycle. Add four: shared edges cancel.'),
   (5, 'found', 'Twenty-eight edges less a tree of seven: twenty-one independent cycles, one digit for each.')]),
 dict(n=13, part=4, title='The whole, once more', prov='', beats=[
   (14, 'recap', 'Written, turned, read; and what is kept runs by itself.')]),
 dict(n=20, part=4, title='', prov='', beats=[
   (24, 'arch', 'The mark is the state a cell holds. Two marks are a register. The fold is the reading at a boundary. The exchange is a step in an ordered process. Together: one architecture.')]),
 # the final culmination (brief 25): the general machine, its other organizations, and what a small rule makes. Mathematics: aq/machines.py
 dict(n=21, part=5, title='What is a machine, in general?', prov='the Turing machine', beats=[
   (4, 'title', ''),
   (18, 'tm1', 'Marks in a row with no last cell: a tape. A reading that stands at one cell. A small register that keeps a state. And a table.'),
   (24, 'tm2', 'Each step reads one symbol, finds the row for this state and symbol, writes, moves, and changes state. Eleven becomes twelve; with no row left, the machine stops.'),
   (14, 'tm3', 'State, place and tape together are one configuration. One step is one map, and a run is that map taken again and again.'),
   (6, 'found', 'A tape, a reading, a kept state, a table: one map on whole configurations, repeated.'), (4, 'open', 'Must a machine be organized this way?')]),
 dict(n=22, part=5, title='What makes a machine general?', prov='A13 · A14 · A0', beats=[
   (4, 'title', ''),
   (20, 'uni1', 'A table is a function of a fixed number of marks, and the fixed network can hold any such function. A machine adds a kept state, a repeated step, and a row with no last cell.'),
   (22, 'uni2', 'The same parts another way: the reading stays in one place and the row is carried past it, as water past a seam. Set aside what each step overwrites, and every step can be retraced.'),
   (24, 'uni3', 'Step, then translate; or translate, then step: the same. Squares side by side follow a whole run, and nothing in them depends on which table is used.'),
   (7, 'found', 'Given a row that can always be extended, the two organizations do the same work, step for step, whatever the table.'), (4, 'open', 'Equal in what they compute. Must they be arranged alike?')]),
 dict(n=23, part=5, title='Can one computation take two arrangements?', prov='a reversible automaton', beats=[
   (4, 'title', ''),
   (26, 'ca1', 'Five marks in a row, closed into a ring. A cell’s next state is its own state before, combined with its two neighbours now: on when an odd number of the three are on.'),
   (30, 'ca2', 'Written on a tape: before, now, and room for next. One reading travels. It takes a cell’s state before, walks to its two neighbours, carries what it read, and writes. Then the next cell.'),
   (20, 'ca3', 'Or let the arrangement be the rule: each cell is joined to its own state before and to its two neighbours. One generation is five results together: a fact about the rule, not about a device.'),
   (16, 'ca4', 'The automaton is the rule and its complete state. The tape and the ring are two ways to hold it and carry it out, and they write the same generations.'),
   (20, 'ca5', 'Two layers hold everything. From now and next, the same operation gives back before; taken again and again it returns to the first two rows.'),
   (7, 'found', 'One rule, one complete state, two arrangements; and because the state is complete, every generation can be retraced.'), (4, 'open', 'What can a small rule make of a long row?')]),
 dict(n=24, part=5, title='What can one small rule make?', prov='a reversible rule', beats=[
   (4, 'title', ''),
   (18, 'r1', 'A cell and its two neighbours: three marks, eight joint states, the corners of the cube again. A table gives each corner a digit, and the rule adds in the cell’s own state before.'),
   (22, 'r2', 'One cell on, in a long row; the row before it is empty. The rule is fixed; only the rows change. Each generation is written beneath the last.'),
   (20, 'r3', 'The same two arrangements: a reading that travels a tape of symbols, and a lattice that holds the rule at every cell. One rule and one beginning govern both: they write the same rows.'),
   (18, 'r4', 'Nothing here is drawn by hand. Every cell comes from the three above it and the one above those, and the figure is what that repetition makes.'),
   (20, 'r5', ''),
   (20, 'r6', 'The last two rows are the complete state. The same rule, applied to them, gives the row before. Nothing was erased in making the figure, so all of it can be taken back.'),
   (18, 'ret', '')]),
]
BRIDGE = 6.0

def logos_schedule():
    """Flat list of (start, dur, kind, question, beat index, words)."""
    out, t = [], 0.0
    for q in Q:
        for i, b in enumerate(q['beats']):
            out.append((t, float(b[0]), b[1], q, i, b[2])); t += b[0]
    return out, t
LOGOS, LOGOS_LEN = logos_schedule()
T_N1, T_B1, T_LOGOS, T_B2, T_N2 = 0.0, N1_LEN, N1_LEN + BRIDGE, N1_LEN + BRIDGE + LOGOS_LEN, N1_LEN + 2 * BRIDGE + LOGOS_LEN
TOTAL = T_N2 + N2_LEN
if __name__ == '__main__':
    print('N1 %.0f  LOGOS %.0f  N2 %.0f  TOTAL %.0f s = %d:%02d' % (N1_LEN, LOGOS_LEN, N2_LEN, TOTAL, TOTAL // 60, TOTAL % 60))
    print(' '.join('%d:%d' % (q['n'], sum(b[0] for b in q['beats'])) for q in Q))
