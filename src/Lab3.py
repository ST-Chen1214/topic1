import tkinter as tk
from tkinter import messagebox

#create board
def create_board():
    for i in range(3):
        for j in range(3):
            button = tk.Button(window, text="",font=("Arial",50),
                               height = 2, width = 6,
                               command=lambda row = i, col = j: handle_click(row,col))
            button.grid(row=i, column=j, sticky="nsew")
            
#handle button clicks
def handle_click(row, col):
    global current_player
    global board
    
    #check which button has been clicked and change player
    if board[row][col] == 0:
        if current_player == 1 :
            #設定board值
            board[row][col] = 'X' #設定該玩家為1
            current_player = 2 #切換玩家
        else:
            #設定board值
            board[row][col] = '@' #設定該玩家為2
            current_player = 1 #切換玩家
        #change text on button to show 0 or X
            #顯示 0 X
        button = window.grid_slaves(row = row, column = col)[0]
        button.config(text=board[row][col], state=tk.DISABLED) #顯示 0 X 並禁用按鈕
        check_winner()
        
#check for a winner or a tie
def check_winner():
    winner = None
    
    winner_path = []
    #check rows
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] != 0:
            winner = board[i][0]
            winner_path = [(i,0),(i,1),(i,2)]
    #check columns
    for i in range(3):
        if board[0][i] == board[1][i] == board[2][i] != 0:
            winner = board[0][i]
            winner_path = [(0,i),(1,i),(2,i)]
    #check diagonals
    if board[0][0] == board[1][1] == board[2][2] != 0:
        winner = board[0][0]
        winner_path = [(0,0),(1,1),(2,2)]
    if board[0][2] == board[1][1] == board[2][0] != 0:
        winner = board[0][2]
        winner_path = [(0,2),(1,1),(2,0)]
    #check if tie
    if not winner and all(cell != 0 for row in board for cell in row):
            winner = "tie"
    if winner:
        declare_winner(winner, winner_path)
        
#declare the winner and ask to restart the game
def declare_winner(winner, winner_path):
    if winner == "tie":
        #遊戲平手 改變board 顏色
        for i in range(3):
            for j in range(3):
                button = window.grid_slaves(row = i, column = j)[0]
                button.config(bg='red') #全部按鈕變紅色
        result = "It's a tie! Do you want to restart the game?"
    else:
        #有勝負 標出勝利者的連線顏色
        for row,col in winner_path:
            button = window.grid_slaves(row=row, column=col)[0]
            button.config(bg='green')
        result = f"play {winner} wins! Do you want to restart the game?"
    
    #ask if the player wants to continue
         #視窗詢問玩家是否繼續遊戲
    answer = tk.messagebox.askyesno(title = "Game Over",message =  result)
    
    if answer:
        #play another round
        global board
        board = [[0,0,0],[0,0,0],[0,0,0]]
        
        for i in range (3):
            for j in range(3):
                button = window.grid_slaves(row=i,column=j)[0]
                button.config(text="",bg=default_bg_color,state=tk.NORMAL)
                
        global current_player
        current_player =1
    else:
        window.destroy()

if __name__ == '__main__':
    #create main window
    window = tk.Tk()
    window.title("Lab3 Tic-Tac-Toe")
    
    default_bg_color = tk.Button(window, text="").cget("bg")
    
    #create game board
    
    create_board()
    
    #Initialize varibles
    # 0 represents having not used
    board = [[0,0,0],
             [0,0,0],
             [0,0,0]]
    current_player =1
    
    window.mainloop()
