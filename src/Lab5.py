import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import pickle
import os

#登入功能
def login():
    user = entry_user.get() #取得登入者輸入的帳號
    pwd = entry_pwd.get()  #取得登入者輸入的密碼
    
    #嘗試從pickle檔中讀取用戶資訊
    try:
        with open('user_info.pickle', 'rb') as f:
            user_info = pickle.load(f)
    except FileNotFoundError:
        user_info = {}
        
    #檢查帳號是否存在
    if user in user_info: #帳號存在
        if pwd == user_info[user]: #密碼輸入正確 登入成功
            messagebox.showinfo(title = 'Successful', message = 'Log in successfully')
        else:                      #密碼輸入錯誤 登入失敗
            messagebox.showerror(title = "Wrong", message = 'Password incorrect')
    
    else:
        #若帳號不存在 提示用戶是否要註冊
        is_signup = messagebox.askyesno(title = '', message = 'Do you want to create an account by your input?')
        if is_signup: #按'Y' 決定直接註冊帳號密碼
            user_info[user] = pwd
            with open('user_info.pickle', 'wb') as f:
                pickle.dump(user_info, f)
            messagebox.showinfo('successfully', 'Sign up successfully')
            
#註冊功能
def sign_up():
    global entry_new_user, entry_new_pwd, entry_pwd_confirm, window_signup #global variables

    #創建註冊視窗
    window_signup = tk.Toplevel(window)
    window_signup.title('Sign up')
    window_signup.geometry('300x200')
    
    #設置註冊視窗的各個元件
    tk.Label(window_signup, text = 'user name:').pack() #user name
    entry_new_user = tk.Entry(window_signup) #抓入 new user
    entry_new_user.pack()
    
    tk.Label(window_signup, text = 'password:').pack() #password
    entry_new_pwd = tk.Entry(window_signup, show = '*') #抓入 new pwd，並把顯示設定'*'
    entry_new_pwd.pack()
    
    tk.Label(window_signup, text = 'comfirm password:').pack() #confirm password
    entry_pwd_confirm = tk.Entry(window_signup, show = '*') #再次確認 pwd(confirm)
    entry_pwd_confirm.pack()
    
    #sign up button
    btn_confirm = tk.Button(window_signup, text = 'Sign up', command = save_info) #sign up button
    btn_confirm.pack()
    
def save_info():
    new_user = entry_new_user.get() #取得新的用戶名
    new_pwd = entry_new_pwd.get()   #取得新的密碼
    new_pwd_confirm = entry_pwd_confirm.get() #確認密碼
        
    #檢查pickle檔是否存在
    if os.path.exists('user_info.pickle'):
        with open('user_info.pickle', 'rb') as f:
            try:
                user_info = pickle.load(f)
            except EOFError: #檔案存在但是空白
                user_info = {}
    else: #檔案不存在
        user_info = {}
            
    #判斷帳號是否已經被註冊
    if new_user in user_info:
        messagebox.showerror('error', 'User name already exists!')
    #判斷兩次的密碼是否輸入相同
    elif new_pwd != new_pwd_confirm:
        messagebox.showerror('error', 'Passwords do not match!')
    else:
        #儲存新的用戶資訊
        user_info[new_user] = new_pwd
        with open('user_info.pickle','wb') as f:
            pickle.dump(user_info, f)
        messagebox.showinfo('successful', 'Sign up successfully')
        window_signup.destroy()

if __name__ == '__main__':
    #創建主視窗
    window = tk.Tk()
    window.title('Welcome to  Login')
    window.geometry('400x600')
    
    #加入圖片
    image_path = './nctu.png'
    image = Image.open(image_path)
    photo = ImageTk.PhotoImage(image)
    label_image = tk.Label(window, image = photo)
    label_image.pack(pady = 10) #用pady來增加上下邊距

    #創建主視窗的各個元件
    tk.Label(window, text = 'user:').pack()
    entry_user = tk.Entry(window)
    entry_user.pack()

    tk.Label(window, text = 'password:').pack()
    entry_pwd = tk.Entry(window, show = '*')
    entry_pwd.pack()

    btn_login = tk.Button(window, text = 'log in', command = login) #按 'Log in' button 會跳到 login函數
    btn_login.pack()

    btn_signup = tk.Button(window, text = 'sign up', command = sign_up) #按 'sign up' button 會跳到 sign_up 函數
    btn_signup.pack()

    window.mainloop()
        
        
            