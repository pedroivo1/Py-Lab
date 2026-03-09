from tkinter import ttk
import tkinter as tk

class PartitionTable(ttk.Treeview):
    def __init__(self, parent, on_right_click, on_double_click):
        colunas = ("ID", "Partition", "File System", "Mount Point", "Size", "Used", "Flags")
        super().__init__(parent, columns=colunas, show="tree headings")
        
        self.heading("#0", text="")
        self.column("#0", width=40, stretch=False, anchor="center")
        
        larguras_colunas = {"ID": 40, "Partition": 150, "File System": 100, "Mount Point": 100, "Size": 90, "Used": 90, "Flags": 100}
        
        for col in colunas:
            self.heading(col, text=col)
            self.column(col, anchor="center", stretch=True, minwidth=60, width=larguras_colunas.get(col, 100))
            
        self.bind("<Button-3>", on_right_click)
        self.bind("<Double-1>", on_double_click)

    def popular(self, particoes, cores_particoes, gerar_icone):
        self.delete(*self.get_children())
        for idx, p in enumerate(particoes):
            fs = p.get("fs", "")
            cor_base = cores_particoes[idx % len(cores_particoes)] if fs != "unallocated" else "#bdc3c7"
            icone = gerar_icone(cor_base)
            valores = (idx, p.get("partition", ""), fs, p.get("mount", ""), f"{p.get('size', 0):.2f} GiB", f"{p.get('used', 0):.2f} GiB" if fs != "unallocated" else "---", p.get("flags", ""))
            self.insert("", tk.END, text="", image=icone, values=valores)

    def obter_selecao(self):
        selecao = self.selection()
        if not selecao: return None
        return int(self.item(selecao[0], "values")[0])