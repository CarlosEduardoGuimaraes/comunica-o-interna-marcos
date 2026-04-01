import tkinter as tk
from tkinter import ttk, messagebox
import requests


BASE_URL = "https://jsonplaceholder.typicode.com"

class APIClient:
    """Classe responsável por consumir os dados externos com resiliência."""
    
    @staticmethod
    def get_dados(endpoint):
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
            
            response.raise_for_status() 
            
            return response.json()
        except requests.exceptions.Timeout:
            messagebox.showerror("Erro de Rede", "A requisição demorou muito. Verifique sua conexão.")
            return []
        except requests.exceptions.HTTPError as err:
            messagebox.showerror("Erro na API", f"Erro no servidor: {err}")
            return []
        except requests.exceptions.RequestException as err:
            messagebox.showerror("Erro Inesperado", f"Ocorreu um erro de conexão:\n{err}")
            return []

class Model:
    def obter_usuarios(self):
        return APIClient.get_dados("/users")

    def obter_postagens_por_usuario(self, usuario_id):
        return APIClient.get_dados(f"/users/{usuario_id}/posts")

    def obter_comentarios_por_postagem(self, postagem_id):
        return APIClient.get_dados(f"/posts/{postagem_id}/comments")

# tkinter
class DashboardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dashboard de Comunicação Interna - Protótipo")
        self.geometry("1000x600")
        self.model = Model()
        
        self.mapa_usuarios = {}
        self.mapa_postagens = {}

        self.criar_interface()
        self.carregar_usuarios()

    def criar_interface(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_columnconfigure(2, weight=2)
        self.grid_rowconfigure(1, weight=1)

        tk.Label(self, text="Usuários", font=("Arial", 12, "bold")).grid(row=0, column=0, pady=5)
        tk.Label(self, text="Postagens", font=("Arial", 12, "bold")).grid(row=0, column=1, pady=5)
        tk.Label(self, text="Comentários", font=("Arial", 12, "bold")).grid(row=0, column=2, pady=5)

        self.lista_usuarios = tk.Listbox(self, exportselection=False)
        self.lista_usuarios.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.lista_usuarios.bind("<<ListboxSelect>>", self.ao_selecionar_usuario)

        self.lista_postagens = tk.Listbox(self, exportselection=False)
        self.lista_postagens.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        self.lista_postagens.bind("<<ListboxSelect>>", self.ao_selecionar_postagem)

        self.area_comentarios = tk.Text(self, state=tk.DISABLED, wrap=tk.WORD)
        self.area_comentarios.grid(row=1, column=2, sticky="nsew", padx=10, pady=10)

    
    def carregar_usuarios(self):
        usuarios = self.model.obter_usuarios()
        for index, u in enumerate(usuarios):
            self.lista_usuarios.insert(tk.END, u['name'])
            self.mapa_usuarios[index] = u['id']

    def ao_selecionar_usuario(self, event):
        selecao = self.lista_usuarios.curselection()
        if not selecao:
            return
        
        index = selecao[0]
        usuario_id = self.mapa_usuarios[index]
        
        self.lista_postagens.delete(0, tk.END)
        self.mapa_postagens.clear()
        self.limpar_comentarios()

        postagens = self.model.obter_postagens_por_usuario(usuario_id)
        for i, p in enumerate(postagens):
            self.lista_postagens.insert(tk.END, p['title'])
            self.mapa_postagens[i] = p['id']

    def ao_selecionar_postagem(self, event):
        selecao = self.lista_postagens.curselection()
        if not selecao:
            return
        
        index = selecao[0]
        postagem_id = self.mapa_postagens[index]
        
        self.limpar_comentarios()
        
        frases_pt = [
            "Excelente ponto, vamos discutir isso na reunião de amanhã!",
            "Concordo plenamente com a abordagem sugerida.",
            "Alguém já validou isso com o time de Produto?",
            "Ótimo trabalho na documentação deste processo.",
            "Precisamos verificar se isso impacta o roadmap do trimestre.",
            "Pode contar com meu apoio para essa iniciativa!",
            "Enviei um e-mail com mais detalhes sobre os custos."
        ]
        
        comentarios = self.model.obter_comentarios_por_postagem(postagem_id)
        
        self.area_comentarios.config(state=tk.NORMAL)
        if not comentarios:
            self.area_comentarios.insert(tk.END, "Nenhum comentário encontrado.")
        else:
            import random
            for i, c in enumerate(comentarios):
                corpo_pt = frases_pt[i % len(frases_pt)]
                
                texto = f"👤 {c['email'].lower()}\n💬 {corpo_pt}\n{'-'*40}\n"
                self.area_comentarios.insert(tk.END, texto)
        
        self.area_comentarios.config(state=tk.DISABLED)

    def limpar_comentarios(self):
        self.area_comentarios.config(state=tk.NORMAL)
        self.area_comentarios.delete(1.0, tk.END)
        self.area_comentarios.config(state=tk.DISABLED)

if __name__ == "__main__":
    app = DashboardApp()
    app.mainloop()