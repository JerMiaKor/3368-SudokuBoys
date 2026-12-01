import random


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

  for i in range(box_row, box_row + 3):
    for j in range(box_col, box_col + 3):
      if board[i][j] == num and (i, j) != pos:
        return False
  return True


def backtrack(board):
    find = find_empty(board)
    if find is None: #once board is not empty, returns completed board
        return board

    row, col = find
    numbers = list(range(1, 10))
    random.shuffle(numbers)

    for i in numbers:
      if valid(board, i, (row, col)): #searches board for an empty spot and places a valid number
          board[row][col] = i
          result = backtrack(board)

          if result is not None:
            return result

          board[row][col] = 0 #if current path results in a incorrect board, returns up by replacing the spot with a zero
    return None

"""Make sure that the board is valid with only one solution. If you really wanted to, you could add more solutions to be possible
by increasing the solution number 'solCount'. """
def solNum(board, solCount = 1, count = 0):
    find = find_empty(board)
    if find is None:
        return count + 1

    row, col = find

    for num in range(1, 10):
        if valid(board, num, (row, col)):
            board[row][col] = num
            count = solNum(board, solCount, count)
            board[row][col] = 0

            if count >= solCount:
                return solCount

    return count

#hits per difficulty
difficultyTypes = {
    "easy": 39,
    "medium": 32,
    "hard": 26,
}

"""as the baord is run through, remove the hints and """
def clueCounting(solved, boardHints):
    puzzleMap = [row[:] for row in solved]
    cells = [(rowN, colN) for rowN in range(9) for colN in range(9)]
    random.shuffle(cells)

    hintsBuild = 81 #81 cells in a board

    for rowN, colN in cells:
        if hintsBuild <= boardHints:
            break

        secondary = puzzleMap[rowN][colN]
        puzzleMap[rowN][colN] = 0

        """If the puzzle still is able to have one solution, you can keep
        this variable"""
        if solNum([row[:] for row in puzzleMap], solCount=2) == 1:
            hintsBuild -= 1
        else:
            puzzleMap[rowN][colN] = secondary

    return puzzleMap

#Generate the sudoku puzzle based on difficulty
def sudokuGen(difficulty = "medium"):
    comparator = difficulty.strip().lower()
    if comparator not in difficultyTypes:
        raise ValueError(
            f"Unknown difficulty '{difficulty}'. Choose from: {', '.join(difficultyTypes)}"
        ) #Associate difficulty with the difficulties in 'difficultyTypes' (easy, medium, hard)

    solved = backtrack([[0 for _ in range(9)] for _ in range(9)])
    puzzleMap = clueCounting(solved, difficultyTypes[comparator]) 
    return puzzleMap

def showSolved(): #Forced split in function, running on the design of my code did not allow for a double return
    solved = backtrack([[0 for _ in range(9)] for _ in range(9)])
    print("\n\nSolved board:\n")
    for row in solved:
        print(row)
    return solved
"""
#EXAMPLE USAGE
hardboard = sudokuGen("hard")
for row in hardboard:
    print(row)

print("\n\nHard board:\n")
#Example with finished
mediumboard = sudokuGen("medium")
for row in mediumboard:
    print(row)
"""
