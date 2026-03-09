import tkinter as tk
from tkinter import ttk

class DialogoRedimensionamento(tk.Toplevel):
    def __init__(self, parent, particao, prev_unalloc, next_unalloc):
        super().__init__(parent)
        self.title(f"Resize/Move {particao['partition']}")
        self.geometry("450x250")
        self.transient(parent)
        self.grab_set()

        self.resultado = None
        self.tamanho_minimo = particao.get("used", 0.1)
        self.tamanho_original = particao["size"]
        self.espaco_antes_orig = prev_unalloc["size"] if prev_unalloc else 0
        self.espaco_depois_orig = next_unalloc["size"] if next_unalloc else 0
        self.tamanho_maximo = self.tamanho_original + self.espaco_antes_orig + self.espaco_depois_orig

        self.configurar_ui()

    def configurar_ui(self):
        ttk.Label(self, text=f"Minimum size: {self.tamanho_minimo:.2f} GiB").place(x=20, y=10)
        ttk.Label(self, text=f"Maximum size: {self.tamanho_maximo:.2f} GiB").place(x=250, y=10)

        ttk.Label(self, text="Free space preceding (GiB):").place(x=50, y=60)
        self.var_antes = tk.DoubleVar(value=self.espaco_antes_orig)
        tk.Spinbox(self, from_=0, to=self.tamanho_maximo, increment=1, textvariable=self.var_antes, width=10, command=self.atualizar_valores).place(x=250, y=60)

        ttk.Label(self, text="New size (GiB):").place(x=50, y=100)
        self.var_novo = tk.DoubleVar(value=self.tamanho_original)
        tk.Spinbox(self, from_=self.tamanho_minimo, to=self.tamanho_maximo, increment=1, textvariable=self.var_novo, width=10, command=self.atualizar_valores).place(x=250, y=100)

        ttk.Label(self, text="Free space following (GiB):").place(x=50, y=140)
        self.var_depois = tk.DoubleVar(value=self.espaco_depois_orig)
        tk.Spinbox(self, from_=0, to=self.tamanho_maximo, increment=1, textvariable=self.var_depois, width=10, state="disabled").place(x=250, y=140)

        btn_frame = ttk.Frame(self)
        btn_frame.place(relx=1.0, rely=1.0, x=-10, y=-10, anchor="se")
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Resize/Move", command=self.confirmar).pack(side="left")

    def atualizar_valores(self, *args):
        try:
            antes = self.var_antes.get()
            novo = self.var_novo.get()
            if novo < self.tamanho_minimo: novo = self.tamanho_minimo
            if antes < 0: antes = 0
            depois = self.tamanho_maximo - (antes + novo)
            if depois < 0:
                novo = self.tamanho_maximo - antes
                depois = 0
                self.var_novo.set(novo)
            self.var_depois.set(round(depois, 2))
        except ValueError:
            pass

    def confirmar(self):
        self.resultado = (self.var_antes.get(), self.var_novo.get(), self.var_depois.get())
        self.destroy()