import tkinter as tk

def set_display_text(text):
    var.set(text)
    
def Click(num):
    #value after you click the button
    current_text = var.get()
    if current_text == '0' or current_text == 'ERROR':
        set_display_text(num)
    else:
        set_display_text(current_text + num)
    
def Clear():
    #reset to 0 after clicking 'c'
    set_display_text('0')
    
def Calculate():
    expression = var.get()
    
    #handling negative mul
    if expression[0] == '-':
        is_negative = True
        expression = expression[1:]
    else:
        is_negative = False
    
    #尋找operator的位置
    operator_index = next((i for i, char in enumerate(expression) if char in '+-*/'),None)
    if operator_index is None:
        set_display_text('ERROR')
        return
    
    #分割表達式 兩個operands 一個operator
    A = expression[:operator_index]
    operator = expression[operator_index]
    B = expression[operator_index+1:]
    
    #change operands into integer and calculate
    try:
        A = int(A) * (-1 if is_negative else 1)
        B = int(B)
    except ValueError:
        set_display_text('ERROR')
        return
    
    if operator == '+':
        result = A + B
    elif operator == '-':
        result = A - B
    elif operator == '*':
        result = A * B
    elif operator == '/':
        if B == 0:
            set_display_text('ERROR') # /0 顯示ERROR
            return
        result = A // B #整數除法
    else:
        set_display_text('ERROR')
        return
    
    set_display_text(str(result))


    
if __name__ == '__main__':
    window = tk.Tk()
    window.title("Lab4")
    
    f1 = tk.Frame(window)
    f2 = tk.Frame(window)
    f1.pack()
    f2.pack()
    
    #display.set()
    var = tk.StringVar()
    var.set('0') #初始顯示0
    display = tk.Label(f1, textvariable=var, height=3,font=('Arial', 24))
    display.pack()
    
    
    
    #set button 0~9, plus(+), minus(-), divide(/), multiply(*), equal(=), clear(c)
    btn_texts = [
        '7', '8', '9', '*',
        '4', '5', '6', '-',
        '1', '2', '3', '+',
        '0', 'C', '=', '/'
    ]
    
    row = 0
    col = 0

    for t in btn_texts:
        if t in '0123456789':
            cmd = lambda x=t: Click(x)
        elif t == 'C':
            cmd = Clear
        elif t == '=':
            cmd = Calculate
        else:
            cmd = lambda x=t: Click(x)
    
    
    
        tk.Button(f2, text = t, borderwidth=5, width=6, height=2, command=cmd).grid(column=col, row=row)
    
        col += 1
        if col > 3:
            col = 0
            row += 1
    
    window.mainloop()