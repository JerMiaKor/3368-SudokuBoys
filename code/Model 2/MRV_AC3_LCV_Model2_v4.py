"""
HOW TO RUN:
everything in this code should be runnable as long as the board.py file is in the same folder as this file.
To clarify possible confusions:
- completed board # appears after it says a solution was found
- The times in this example are grouped by their difficulty, AND their type (random and set)
"""

import time #time our runs
from board import sudokuGen #import the python file that creates the sudoku boards
from collections import deque #for AC-3

""" Incorporated parts of model 1 backtracking"""
def find_empty(board): #checks for if the number is a zero (empty)
  for i in range(len(board)):
    for j in range(len(board[0])):
      if board[i][j] == 0:
        return (i, j)
  return None

def valid(board, num, pos): #checks for valid numbers within the row, col, and box
  for i in range(len(board[0])):
    if board[pos[0]][i] == num and pos[1] != i:
      return False
  for j in range(len(board)):
    if board[j][pos[1]] == num and pos[0] != j:
      return False
  box_row = 3*(pos[0]//3)
  box_col = 3*(pos[1]//3)
  box_end_row = box_row + 3
  box_end_col = box_col + 3

  for i in range(box_row, box_end_row):
    for j in range(box_col, box_end_col):
      if board[i][j] == num and (i, j) != pos:
        return False
  return True

def solution(board):
  if len(board) != 9:
    return False
  for row in board:
    if len(row) != 9:
      return False

  find = find_empty(board)
  if find is not None:
    return False

  for i in range(len(board)):
    for j in range(len(board[0])):
      if not valid(board, board[i][j], (i,j)):
        return False
      if not (1<= board[i][j]<=9):
        return False
  return True

""" Beginning of Model 2"""
#row col celling
cells = [(row, col) for row in range(9) for col in range(9)]

#looking at the rows and cols from a cell and the 3x3 on top of it.
def locRegionals():
    region = {}
    for (row, col) in cells:
        loc = set()

        #row and col same check
        for i in range(9):
            loc.add((row, i)) #rowmatch
            loc.add((i, col)) #colmatch

        #3x3s
        minirow, minicol = 3 * (row // 3), 3 * (col // 3)
        for i in range(minirow, minirow + 3):
            for j in range(minicol, minicol + 3):
                loc.add((i, j))
        #dont count the cell itself
        loc.discard((row, col))
        region[(row, col)] = loc


    return region


#The cells by its 20 peers
regionals = locRegionals()


"""setup our domains for the cells we got using the clues, and possible digits in zeroes
(just a start for the actual additions forward/AC3) """
def domaining(board):
    return {(row, col): ({board[row][col]} if board[row][col] else set(range(1, 10))) for (row, col ) in cells}

"""Forward Checking implementation
 We place a value ('val') in every single cell variable ('var')
 No variables in region can be the value of the current cell."""
def fwd_check(domains, var, val):
    changes = []
    for loc in regionals[var]:
        if val in domains[loc]:
            if len(domains[loc]) == 1:
                #if this happens the only value left in the region is the val, but its taken by the main cell already.
                return None
            domains[loc].discard(val) #kill unusable values (current 'val')
            changes.append(loc) #keep the changes remembered
    return changes

"""Helper for AC-3 main function later, it contrls the constraints for xi and xj (supposed to be xi != xj)
domain values are capable iff xj has a different value from x.
This returns True if xi has a value removed."""
def xConstraint(domains, xi, xj):
    domainj = domains[xj]
    if len(domainj) == 1:
        (v,) = domainj
        if v in domains[xi]:
            domains[xi].discard(v)
            return True
    return False


"""Arc consistency function, runs using the xi, xj from previous function
for queuing arcs and detecting whether or not the domain of xi shrinks, and
then re checking neighbors of xk and xj when more restrictions take place."""
def arcConsist(domains, queue=None):
    if queue is None: #Do ordered pair for the entirety of the arc (81 cells and their 20 peers -> 81 x 20 = 1620 arcs)
        #queue is meant to be starting arcs,
        queue = deque((xi, xj) for xi in cells for xj in regionals[xi])

    while queue:
        xi, xj = queue.popleft()

        if xConstraint(domains, xi, xj):
            if not domains[xi]:
                return False

            for xk in regionals[xi]:
                if xk != xj:
                    queue.append((xk, xi))
    return True


""" IMPLEMENTATION OF THE SEARCH"""

"""Finally solving the Sudoku board, it will return your solution and its statistics or None
This takes in the board and the three additions from this model, Minimum Remining Value, Forward Checking,
and Arc Consistency 3. If left unchanged they will all be active."""

def solve(board, MRV=True, FC=True, AC3=True, LCV=True):
    trackStats = {"Nodes": 0, "Backtracks": 0} #measure info of search
    board = [row[:] for row in board] #dont modify the original boards, make your own
    useDomains = FC or AC3 #dont worry about domains unless Forward Checking or Arc Consistency 3 is active.

    def candidates(domains, loc):
        if useDomains:
            return domains[loc] #use respective strat

        return {v for v in range(1, 10) if valid(board, v, loc)}

    """FINAL MODEL VER ADDITION LCV
    LCV orders variables candidates by how many options can be removed so the variable with
    least options remaining for its neighbors"""
    def leastConstraintV(domains, var):
        def kick(val):
            count = 0
            for loc in regionals[var]:
                if board[loc[0]][loc[1]] == 0 and val in candidates(domains, loc):
                    count += 1;
                return count
        return sorted(candidates(domains, var), key=lambda v: (kick(v), v))


    def search(domains):
        trackStats["Nodes"] += 1 #count the cells > node of search tree

        noval = [col for col in cells if board[col[0]][col[1]] == 0] #gather unassigned region
        if not noval:
            return True # if there isn't an empty cell/region then its great!


        """MRV implementation. The minimum remaining value heuristic makes it so the cell that has the least amount of possible values left is the one chosen in order to find failures quicker. mrvCalc checks cell for candidates per cell"""
        def mrvCalc(cell):
            candidateCount = len(candidates(domains, cell))
            emptyPeers = sum(1 for loc in regionals[cell] if board[loc[0]][loc[1]] == 0)
            return (candidateCount, -emptyPeers)


        if MRV:
             var = min(noval, key=mrvCalc)
        else:
            var = noval[0] #no mrv, just first cell

        row, col = var

        #LCV T/F Check
        if LCV:
            values = leastConstraintV(domains, var)
        else:
            values = sorted(candidates(domains, var))

        #candidate testing
        for val in values:
            new = None #branching domains placeholder

            if useDomains:  #copy the domains in case of pruning
                new = {k: set(v) for k, v in domains.items()}
                new[var] = {val} #domain = val
                setting = True #ph
                changed = [loc for loc in regionals[var]]

                #
                if FC:
                    #forwarc checking engaged in solve
                    changed = fwd_check(new, var, val)
                    setting = changed is not None # no more available choices


                """forward checking removed the value from the region so when the arcs
                find nothing they don't have to do anything else. They will instead point to
                forward checked changed peers in region."""
                if setting and AC3:
                    if FC:
                        queue = deque((quepos, loc) for loc in changed for quepos in regionals[loc])
                    else:
                        #Triggers when there is no forward checking, but AC-3 does it itself normally
                        queue = deque((loc, var) for loc in regionals[var])
                    setting = arcConsist(new, queue)

                #Propagation has shown our value isn't going to work, move on
                #without recursing more.

                if not setting:
                    trackStats["Backtracks"] += 1
                    continue

            #set value, keep going
            board[row][col] = val
            if search(new):
                return True #found solution

            #search failure, undo val
            board[row][col] = 0
            trackStats["Backtracks"] += 1
        return False #all values didn't work, backtrack required.


        #configs before actually searching
    domains = None
    if useDomains:
        domains = domaining(board) #empties 1-9, gives v

        #run arc consistency on board, if it fails, unsolvable.
        if AC3:
            if not arcConsist(domains):
                return None, trackStats
        #Forward Checking only active, gives clues so empty cells domains are shown in starting nums
        else:
            for (row, col) in cells:
                if board[row][col] and fwd_check(domains, (row, col), board[row][col]) is None:
                    return None, trackStats #conflict > unsolvable
    return (board, trackStats) if search(domains) else (None, trackStats)



#function for solving the boards
def runTests(board, MRV=True, FC=True, AC3=True, LCV=True):
    startTime = time.perf_counter()
    result, stats = solve(board, MRV=MRV, FC=FC, AC3=AC3, LCV=LCV)
    endTime = time.perf_counter()
    elapsed = endTime - startTime
    if result is not None:
        for row in result:
            print(row)
        print(f'Valid solution: {solution(result)}, {stats} in {elapsed:.4f} seconds \n MRV = {MRV}, Forward Checking = {FC}, Arc Consistency 3 = {AC3}, LCV = {LCV} \n')
    else:
        print(f'No solution found. Searched for {elapsed:.4f} seconds')


#Basic Functionality
easy1 = sudokuGen('easy')
medium1 = sudokuGen('medium')
hard1 = sudokuGen('hard')

runTests(easy1, True, True, False, False)
runTests(medium1, True, False, True, False)
runTests(hard1, True, True, True, True)

"""MATCHING MY ANALYSIS PAPER FOR TEST 




for i in range(100):
    print('\n')
    runTests(sudokuGen('hard'), True, True, True, True) #just change name to corresponding board
    print(f"\nBOARD #{i + 1} COMPLETED")
timerEnd = time.perf_counter()
"""