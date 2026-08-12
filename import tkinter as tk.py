import tkinter as tk

janela = tk.Tk()

texto = tk.Label(janela, text="")
texto.pack()

def cumprimentar():
    texto.config(text="Oi!\nE ai vey, comé q ce ta?")

botao = tk.Button(
    janela,
    text="Cumprimentar",
    command=cumprimentar
)
botao.pack()

janela.mainloop()