import tkinter as tk
from tkinter import messagebox
import requests

def get_new_word():
    try:
        # 랜덤 단어 하나를 가져오기
        word_url = "https://random-word-api.herokuapp.com/word?number=1"
        word_res = requests.get(word_url)
        if word_res.status_code != 200: return None, None
        
        word = word_res.json()[0]

        # 가져온 단어의 뜻을 사전 API에서 검색
        dict_url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        dict_res = requests.get(dict_url)
        
        if dict_res.status_code == 200:
            data = dict_res.json()[0]
            meaning = data['meanings'][0]['definitions'][0]['definition']
            return word, meaning
        else:
            return get_new_word()
            
    except Exception as e:
        return None, None

def update_ui():
    lbl_word.config(text="로딩중...")
    lbl_meaning.config(text="새로운 단어 찾는중...")
    root.update()

    word, meaning = get_new_word()
    
    if word:
        lbl_word.config(text=word.upper())
        lbl_meaning.config(text=meaning)
    else:
        messagebox.showerror("Error", "데이터를 가져올 수 없습니다.")

# ================= UI =================
root = tk.Tk()
root.title("영단어 공부")
root.geometry("300x300")
root.configure(bg="#F8F9FA")

# 단어 표시
lbl_word = tk.Label(root, text="", font=("Arial", 24, "bold"), bg="#F8F9FA", fg="#2C3E50")
lbl_word.pack(pady=10)

# 뜻 표시
lbl_meaning = tk.Label(root, text="", font=("Arial", 11), bg="#F8F9FA", wraplength=320, justify="center")
lbl_meaning.pack(pady=20)

# 다음 단어 버튼 
btn_next = tk.Button(root, text="새로운 단어 가져오기", width=20, height=2, command=update_ui, bg="#3498DB", fg="white", relief="flat")
btn_next.pack(pady=20)

# 첫 실행
update_ui()

root.mainloop()