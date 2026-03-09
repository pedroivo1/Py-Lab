import tkinter as tk

class PartitionGraph(tk.Canvas):
    def __init__(self, parent, on_right_click):
        super().__init__(parent, bg="white", height=120)
        self.bind("<Configure>", self.desenhar)
        self.bind("<Button-3>", on_right_click)
        self.particoes = []
        self.tamanho_total = 0
        self.cores_particoes = ["#3498db", "#9b59b6", "#e67e22", "#2ecc71", "#e74c3c", "#1abc9c", "#f1c40f", "#34495e"]

    def atualizar_dados(self, particoes, tamanho_total):
        self.particoes = particoes
        self.tamanho_total = tamanho_total
        self.desenhar()

    def desenhar(self, event=None):
        self.delete("all")
        if not self.particoes or self.tamanho_total == 0: return
        
        largura_total = self.winfo_width() - 20
        if largura_total <= 0: return  
        
        espacamento = 6
        largura_util = largura_total - (len(self.particoes) - 1) * espacamento
        x_atual = 10

        for idx, p in enumerate(self.particoes):
            tamanho = p.get("size", 0)
            usado = p.get("used", 0)
            fs = p.get("fs", "unallocated")
            largura_bloco = (tamanho / self.tamanho_total) * largura_util
            cor_base = self.cores_particoes[idx % len(self.cores_particoes)] if fs != "unallocated" else "#bdc3c7"
            
            self.create_rectangle(x_atual, 10, x_atual + largura_bloco, 90, fill="#f9f9f9" if fs == "unallocated" else "white", outline=cor_base, width=2 if fs == "unallocated" else 3)
            
            if fs != "unallocated" and tamanho > 0:
                self.create_rectangle(x_atual, 10, x_atual + ((usado / tamanho) * largura_bloco), 90, fill=cor_base, outline="")

            if largura_bloco > 85:
                self.create_text(x_atual + largura_bloco / 2, 50, text=f"{p.get('partition', '')}\n{tamanho:.2f} GiB", justify="center")

            x_atual += largura_bloco + espacamento