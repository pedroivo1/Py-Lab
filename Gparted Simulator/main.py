import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import json
import os
from graph import PartitionGraph
from table import PartitionTable

class GPartedSimulator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador de Partições - Edição Interativa")
        self.geometry("900x550")
        self.arquivo_json = "data.json"
        self.icones_cache = {}
        self.cores_particoes = ["#3498db", "#9b59b6", "#e67e22", "#2ecc71", "#e74c3c", "#1abc9c", "#f1c40f", "#34495e"]
        self.operacoes_pendentes = 0
        
        self.carregar_dados()
        self.configurar_interface()

    def carregar_dados(self):
        if os.path.exists(self.arquivo_json):
            with open(self.arquivo_json, "r", encoding="utf-8") as f:
                self.dados_disco = json.load(f)
        else:
            self.dados_disco = {"disk_name": "Unknown", "disk_model": "Unknown", "total_size_gib": 0.0, "partitions": []}
            
        # Cria uma cópia independente das partições para edição em memória
        self.particoes = [dict(p) for p in self.dados_disco.get("partitions", [])]
        self.tamanho_total = self.dados_disco.get("total_size_gib", 0.0)

    def salvar_dados(self):
        self.dados_disco["partitions"] = self.particoes
        with open(self.arquivo_json, "w", encoding="utf-8") as f:
            json.dump(self.dados_disco, f, indent=4)

    def obter_blocos_completos(self):
        blocos = []
        posicao_atual = 0.0
        particoes_ordenadas = sorted(self.particoes, key=lambda x: x.get("start", 0.0))

        for p in particoes_ordenadas:
            inicio = p.get("start", 0.0)
            if inicio > posicao_atual + 0.01:
                blocos.append({
                    "partition": "unallocated", "fs": "unallocated", "mount": "",
                    "start": posicao_atual, "size": inicio - posicao_atual, "used": 0.0, "flags": ""
                })
            blocos.append(p)
            posicao_atual = inicio + p.get("size", 0.0)

        if posicao_atual < self.tamanho_total - 0.01:
            blocos.append({
                "partition": "unallocated", "fs": "unallocated", "mount": "",
                "start": posicao_atual, "size": self.tamanho_total - posicao_atual, "used": 0.0, "flags": ""
            })
        return blocos

    def gerar_icone_cor(self, hex_color):
        if hex_color not in self.icones_cache:
            img = tk.PhotoImage(width=14, height=14)
            img.put(hex_color, to=(0, 0, 13, 13))
            self.icones_cache[hex_color] = img
        return self.icones_cache[hex_color]

    def configurar_interface(self):
        # Barra de ferramentas
        toolbar_frame = ttk.Frame(self)
        toolbar_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(toolbar_frame, text="Aplicar Alterações", command=self.aplicar_mudancas).pack(side="left", padx=2)
        ttk.Button(toolbar_frame, text="Descartar", command=self.descartar_mudancas).pack(side="left", padx=2)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.aba_principal = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_principal, text="Visão Geral")

        info_disco = f"Disco: {self.dados_disco.get('disk_name', '')} - {self.dados_disco.get('disk_model', '')} ({self.tamanho_total:.2f} GiB)"
        ttk.Label(self.aba_principal, text=info_disco, font=("Arial", 10, "bold")).pack(pady=5, padx=10, anchor="w")

        self.grafico = PartitionGraph(self.aba_principal, self.menu_canvas)
        self.grafico.pack(fill="x", padx=10, pady=5)

        self.tabela = PartitionTable(self.aba_principal, self.mostrar_menu, self.editar_particao)
        self.tabela.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.menu_contexto = tk.Menu(self, tearoff=0)
        self.menu_contexto.add_command(label="New", command=self.nova_particao)
        self.menu_contexto.add_command(label="Delete", command=self.excluir_particao)
        self.menu_contexto.add_command(label="Resize/Move", command=self.editar_particao)

        # Barra de Status
        status_frame = ttk.Frame(self)
        status_frame.pack(fill="x", side="bottom", pady=2)
        self.status_label = ttk.Label(status_frame, text="0 operations pending", foreground="#34495e")
        self.status_label.pack(side="left", padx=10)

        self.atualizar_interface()

    def registrar_operacao(self):
        self.operacoes_pendentes += 1
        self.status_label.config(text=f"{self.operacoes_pendentes} operations pending", foreground="red")

    def aplicar_mudancas(self):
        if self.operacoes_pendentes == 0:
            return
        self.salvar_dados()
        self.operacoes_pendentes = 0
        self.status_label.config(text="0 operations pending", foreground="#34495e")
        messagebox.showinfo("Sucesso", "Todas as operações foram consolidadas no disco físico.")

    def descartar_mudancas(self):
        if self.operacoes_pendentes == 0:
            return
        if messagebox.askyesno("Confirmação", "Deseja reverter todas as alterações pendentes?"):
            self.carregar_dados()
            self.operacoes_pendentes = 0
            self.status_label.config(text="0 operations pending", foreground="#34495e")
            self.atualizar_interface()

    def preparar_menu(self, idx, blocos):
        if idx is None or idx >= len(blocos): return False
        is_unalloc = blocos[idx].get("fs") == "unallocated"
        self.menu_contexto.entryconfig("New", state="normal" if is_unalloc else "disabled")
        self.menu_contexto.entryconfig("Delete", state="disabled" if is_unalloc else "normal")
        self.menu_contexto.entryconfig("Resize/Move", state="disabled" if is_unalloc else "normal")
        return True

    def menu_canvas(self, event):
        blocos = self.obter_blocos_completos()
        largura_total = self.grafico.winfo_width() - 20
        espacamento = 6
        largura_util = largura_total - (len(blocos) - 1) * espacamento
        x_atual = 10
        
        for idx, p in enumerate(blocos):
            largura_bloco = (p.get("size", 0) / self.tamanho_total) * largura_util
            if x_atual <= event.x <= x_atual + largura_bloco:
                self.selecionar_na_arvore(idx)
                if self.preparar_menu(idx, blocos):
                    self.menu_contexto.tk_popup(event.x_root, event.y_root)
                return
            x_atual += largura_bloco + espacamento

    def mostrar_menu(self, event):
        item = self.tabela.identify_row(event.y)
        if item:
            self.tabela.selection_set(item)
            idx = int(self.tabela.item(item, "values")[0])
            blocos = self.obter_blocos_completos()
            if self.preparar_menu(idx, blocos):
                self.menu_contexto.tk_popup(event.x_root, event.y_root)

    def selecionar_na_arvore(self, idx):
        for item in self.tabela.get_children():
            if int(self.tabela.item(item, "values")[0]) == idx:
                self.tabela.selection_set(item)
                return

    def atualizar_interface(self):
        blocos = self.obter_blocos_completos()
        self.tabela.popular(blocos, self.cores_particoes, self.gerar_icone_cor)
        self.grafico.atualizar_dados(blocos, self.tamanho_total)

    def nova_particao(self):
        idx = self.tabela.obter_selecao()
        blocos = self.obter_blocos_completos()
        if idx is None or blocos[idx].get("fs") != "unallocated": return
        
        bloco = blocos[idx]
        tamanho = simpledialog.askfloat("Nova Partição", "Dimensão do volume (GiB):", minvalue=0.1, maxvalue=bloco['size'])
        if tamanho:
            novo_nome = simpledialog.askstring("Nova Partição", "Identificador do volume:")
            if novo_nome:
                self.particoes.append({
                    "partition": novo_nome, "fs": "ext4", "mount": "",
                    "start": bloco["start"], "size": tamanho, "used": 0.01, "flags": ""
                })
                self.registrar_operacao()
                self.atualizar_interface()

    def excluir_particao(self):
        idx = self.tabela.obter_selecao()
        blocos = self.obter_blocos_completos()
        if idx is None or blocos[idx].get("fs") == "unallocated": return
        
        alvo = blocos[idx]["partition"]
        self.particoes = [p for p in self.particoes if p.get("partition") != alvo]
        self.registrar_operacao()
        self.atualizar_interface()

    def editar_particao(self, event=None):
        pass # Operação de redimensionamento sob análise técnica.

if __name__ == "__main__":
    app = GPartedSimulator()
    app.mainloop()
