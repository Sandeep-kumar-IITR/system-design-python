from dataclasses import dataclass
from enum import Enum



class Symbol(Enum):
    CROSS = 1
    ZERO = 2
    EMPTY=0

@dataclass
class Player:
    name :str
    symbol: Symbol


@dataclass
class Board:
    row:int
    col:int
    board: list[list[Symbol]]

    def __init__(self,row,col):
        self.row = row
        self.col = col
        self.board = [[Symbol.EMPTY for _ in range(self.col)] for _ in range(self.row)]

    def getSymbol(self,row:int,col:int)->Symbol:
        return self.board[row][col]

    def setSymbol(self,row:int,col:int,symbol:Symbol)->None:
        self.board[row][col] = symbol

    def isEmpty(self,row:int,col:int)->bool:
        return self.board[row][col]==Symbol.EMPTY

    def isDraw(self)-> bool:

        for _ in range(self.col):
            for i_ in range(self.row):
                if self.board[_][i_] == Symbol.EMPTY:
                    return False
        return True
    def isWin(self,symbol)->bool:

        for _ in range(self.row):
            if self.board[_][0]==symbol and self.board[_][1]==symbol and self.board[_][2]==symbol:
                return True
            
        for _ in range(self.col):
            if self.board[0][_]==symbol and self.board[1][_]==symbol and self.board[2][_]==symbol:
                return True

        if self.board[0][0]==symbol and self.board[1][1]==symbol and self.board[2][2]==symbol:
            return True
        if self.board[0][2]==symbol and self.board[1][1]==symbol and self.board[2][0]==symbol:
                    return True
        return False

    def printBoard(self):
        for _ in range(self.row):
            for i_ in range(self.col):
                print(self.board[_][i_].name , end= " ")
            print()
            


@dataclass
class Game:
    players: list[Player]
    board : Board
    turn:int
    gameOver:bool

    def __init__(self):
        self.board = Board(3,3)
        self.players = []
        pla1 = Player("player1" , Symbol.CROSS)
        pla2 = Player("player2" , Symbol.ZERO)
        self.players.append(pla1)
        self.players.append(pla2)

        self.turn = 0
        self.gameOver = False

    def nextTurn(self):
        self.turn = (self.turn +1)%2

    def isGameOver(self)->bool:
        

        if(self.board.isWin(self.players[self.turn].symbol)):
            print(f"Player {self.turn} win ")
            self.gameOver = True
            return True
        if(self.board.isDraw()):
            print("oops Game draw lets strat new game ")
            self.gameOver = True
            return True
        return False
    def startGame(self):
        self.board = Board(3,3)
        self.turn = 0
        self.gameOver = False
        self.board.printBoard()

        print(f"Hey Player {self.turn} its your turn")

    def makeMove(self , row,col):
        if self.board.getSymbol(row,col) != Symbol.EMPTY:
            print( "invalid move ")
            return False
        self.board.setSymbol(row,col,self.players[self.turn].symbol)
        self.board.printBoard()
        if self.isGameOver():
            print("game over")
            return True
        self.nextTurn()
        return True




if __name__ == "__main__":

    game = Game()
    game.startGame()
    while(not game.gameOver):
        r = int(input("enter_row : "))
        c = int(input("enter_col : "))
        game.makeMove(r,c)















