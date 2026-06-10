
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import Database
from config import Config


CORES = {
    'primary': "#2c3e50",
    'secondary': "#34495e",
    'success': "#27ae60",
    'danger': "#e74c3c",
    'warning': "#f39c12",
    'info': "#3498db",
    'light': "#ecf0f1",
    'dark': "#2c3e50",
    'white': "#ffffff",
    'gray': "#95a5a6"
}

class SistemaAlmoxarifado:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{Config.APP_NAME} - Controle de Estoque")
        self.root.geometry("1300x750")
        self.root.configure(bg=CORES['light'])
        
        
        Database.initialize_database()
        
       
        self.usuario_atual = None
        self.usuario_id = None
        
      
        self.pagina_atual = 1
        self.total_paginas = 1
        
       
        self.mostrar_login()
    
    def mostrar_login(self):
        """Tela de login"""
        self.limpar_tela()
        
       
        frame_login = tk.Frame(self.root, bg=CORES['white'], relief="raised", bd=2)
        frame_login.place(relx=0.5, rely=0.5, anchor="center", width=450, height=350)
        
        
        titulo = tk.Label(frame_login, text="🏭 Sistema de Almoxarifado", 
                         font=("Arial", 20, "bold"), bg=CORES['white'], fg=CORES['primary'])
        titulo.pack(pady=20)
        
        tk.Label(frame_login, text=f"Version {Config.APP_VERSION} - SQLite", 
                font=("Arial", 10), bg=CORES['white'], fg=CORES['gray']).pack()
        
        
        tk.Label(frame_login, text="Usuário:", font=("Arial", 12), bg=CORES['white']).pack(pady=(20,5))
        self.entry_login = tk.Entry(frame_login, font=("Arial", 12), width=30, relief="solid", bd=1)
        self.entry_login.pack(pady=5)
        
       
        tk.Label(frame_login, text="Senha:", font=("Arial", 12), bg=CORES['white']).pack(pady=5)
        self.entry_senha = tk.Entry(frame_login, show="*", font=("Arial", 12), width=30, relief="solid", bd=1)
        self.entry_senha.pack(pady=5)
        
        
        btn_entrar = tk.Button(frame_login, text="Entrar", command=self.login,
                              bg=CORES['success'], fg=CORES['white'], font=("Arial", 12, "bold"),
                              width=20, height=1, cursor="hand2")
        btn_entrar.pack(pady=20)
        
       
        self.entry_login.bind('<Return>', lambda e: self.login())
        self.entry_senha.bind('<Return>', lambda e: self.login())
    
    def login(self):
        """Autenticar usuário no banco de dados"""
        login = self.entry_login.get()
        senha = self.entry_senha.get()
        
        query = "SELECT id, nome, login, tipo FROM usuarios WHERE login = ? AND senha = ?"
        result = Database.execute_query(query, (login, senha), fetch=True)
        
        if result and len(result) > 0:
            self.usuario_atual = result[0]
            self.usuario_id = result[0]['id']
            self.mostrar_dashboard()
        else:
            messagebox.showerror("Erro", "Usuário ou senha inválidos!")
    
    def mostrar_dashboard(self):
        """Dashboard principal"""
        self.limpar_tela()
        
       
        frame_top = tk.Frame(self.root, bg=CORES['primary'], height=70)
        frame_top.pack(fill="x")
       
        titulo = tk.Label(frame_top, text="Controle de Almoxarifado - Sistema de Gestão de Estoque", 
                         font=("Arial", 18, "bold"), bg=CORES['primary'], fg=CORES['white'])
        titulo.pack(side="left", padx=20, pady=15)
        
        
        frame_user = tk.Frame(frame_top, bg=CORES['primary'])
        frame_user.pack(side="right", padx=20)
        
        icon_user = tk.Label(frame_user, text="👤", font=("Arial", 14), bg=CORES['primary'], fg=CORES['white'])
        icon_user.pack(side="left")
        
        info_user = f"{self.usuario_atual['nome']}\n({self.usuario_atual['tipo'].upper()})"
        lbl_user = tk.Label(frame_user, text=info_user, font=("Arial", 10),
                           bg=CORES['primary'], fg=CORES['white'])
        lbl_user.pack(side="left", padx=5)
        
        
        btn_sair = tk.Button(frame_top, text="Sair", command=self.logout,
                            bg=CORES['danger'], fg=CORES['white'], font=("Arial", 10, "bold"),
                            cursor="hand2")
        btn_sair.pack(side="right", padx=20, pady=15)
        
       
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        
        style = ttk.Style()
        style.configure("TNotebook.Tab", font=("Arial", 10, "bold"), padding=[10, 5])
        
        
        self.frame_produtos = tk.Frame(self.notebook, bg=CORES['light'])
        self.notebook.add(self.frame_produtos, text="📦 Produtos")
        self.mostrar_produtos()
        
       
        self.frame_movimentacoes = tk.Frame(self.notebook, bg=CORES['light'])
        self.notebook.add(self.frame_movimentacoes, text="📊 Movimentações")
        self.mostrar_movimentacoes()
        
       
        if self.usuario_atual['tipo'] == 'admin':
            self.frame_usuarios = tk.Frame(self.notebook, bg=CORES['light'])
            self.notebook.add(self.frame_usuarios, text="👥 Usuários")
            self.mostrar_usuarios()
    
    def mostrar_produtos(self):
        """Mostrar interface de produtos"""
        
        frame_filtros = tk.Frame(self.frame_produtos, bg=CORES['white'], relief="raised", bd=1)
        frame_filtros.pack(fill="x", padx=10, pady=10)
        
        tk.Label(frame_filtros, text="🔍 Filtros:", font=("Arial", 10, "bold"),
                bg=CORES['white']).pack(side="left", padx=10)
        
        tk.Label(frame_filtros, text="Nome:", bg=CORES['white']).pack(side="left", padx=5)
        self.entry_filtro_nome = tk.Entry(frame_filtros, width=25)
        self.entry_filtro_nome.pack(side="left", padx=5)
        
        btn_filtrar = tk.Button(frame_filtros, text="Filtrar", command=self.filtrar_produtos,
                               bg=CORES['info'], fg=CORES['white'], cursor="hand2")
        btn_filtrar.pack(side="left", padx=5)
        
        btn_limpar = tk.Button(frame_filtros, text="Limpar", command=self.limpar_filtros,
                              bg=CORES['gray'], fg=CORES['white'], cursor="hand2")
        btn_limpar.pack(side="left", padx=5)
        
        btn_atualizar = tk.Button(frame_filtros, text="🔄 Atualizar", command=self.carregar_produtos,
                                 bg=CORES['success'], fg=CORES['white'], cursor="hand2")
        btn_atualizar.pack(side="left", padx=5)
        
        
        frame_acoes = tk.Frame(self.frame_produtos, bg=CORES['light'])
        frame_acoes.pack(fill="x", padx=10, pady=5)
        
        btn_adicionar = tk.Button(frame_acoes, text="➕ Adicionar Produto", command=self.adicionar_produto,
                                 bg=CORES['success'], fg=CORES['white'], font=("Arial", 10, "bold"),
                                 cursor="hand2", width=18)
        btn_adicionar.pack(side="left", padx=5)
        
        if self.usuario_atual['tipo'] == 'admin':
            btn_excluir = tk.Button(frame_acoes, text="🗑️ Excluir Produto", command=self.excluir_produto,
                                   bg=CORES['danger'], fg=CORES['white'], font=("Arial", 10, "bold"),
                                   cursor="hand2", width=18)
            btn_excluir.pack(side="left", padx=5)
        
       
        frame_tree = tk.Frame(self.frame_produtos, bg=CORES['light'])
        frame_tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        
        scroll_y = ttk.Scrollbar(frame_tree)
        scroll_y.pack(side="right", fill="y")
        
        scroll_x = ttk.Scrollbar(frame_tree, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")
        
        self.tree_produtos = ttk.Treeview(frame_tree, 
                                          columns=("ID", "Nome", "Quantidade", "Preço", "Data", "Atualização"), 
                                          show="headings", 
                                          yscrollcommand=scroll_y.set,
                                          xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.tree_produtos.yview)
        scroll_x.config(command=self.tree_produtos.xview)
        
        
        self.tree_produtos.heading("ID", text="ID")
        self.tree_produtos.heading("Nome", text="Nome do Produto")
        self.tree_produtos.heading("Quantidade", text="Quantidade")
        self.tree_produtos.heading("Preço", text="Preço Unitário")
        self.tree_produtos.heading("Data", text="Data Cadastro")
        self.tree_produtos.heading("Atualização", text="Última Atualização")
        
        self.tree_produtos.column("ID", width=60)
        self.tree_produtos.column("Nome", width=350)
        self.tree_produtos.column("Quantidade", width=100)
        self.tree_produtos.column("Preço", width=120)
        self.tree_produtos.column("Data", width=150)
        self.tree_produtos.column("Atualização", width=150)
        
        self.tree_produtos.pack(fill="both", expand=True)
        
       
        frame_operacoes = tk.Frame(self.frame_produtos, bg=CORES['white'], relief="raised", bd=1)
        frame_operacoes.pack(fill="x", padx=10, pady=10)
        
        tk.Label(frame_operacoes, text="📦 Operações de Estoque", font=("Arial", 12, "bold"),
                bg=CORES['white']).pack(pady=5)
        
        frame_botoes = tk.Frame(frame_operacoes, bg=CORES['white'])
        frame_botoes.pack(pady=10)
        
        btn_entrada = tk.Button(frame_botoes, text="📥 Registrar Entrada", command=self.registrar_entrada,
                               bg=CORES['success'], fg=CORES['white'], font=("Arial", 11, "bold"),
                               cursor="hand2", width=20, height=2)
        btn_entrada.pack(side="left", padx=20)
        
        btn_saida = tk.Button(frame_botoes, text="📤 Registrar Saída", command=self.registrar_saida,
                             bg=CORES['warning'], fg=CORES['white'], font=("Arial", 11, "bold"),
                             cursor="hand2", width=20, height=2)
        btn_saida.pack(side="left", padx=20)
        
        
        frame_paginacao = tk.Frame(self.frame_produtos, bg=CORES['light'])
        frame_paginacao.pack(fill="x", padx=10, pady=5)
        
        btn_anterior = tk.Button(frame_paginacao, text="◀ Anterior", command=self.pagina_anterior,
                                bg=CORES['info'], fg=CORES['white'], cursor="hand2")
        btn_anterior.pack(side="left", padx=5)
        
        self.lbl_pagina = tk.Label(frame_paginacao, text="Página 1", bg=CORES['light'], 
                                   font=("Arial", 10))
        self.lbl_pagina.pack(side="left", padx=10)
        
        btn_proxima = tk.Button(frame_paginacao, text="Próxima ▶", command=self.proxima_pagina,
                               bg=CORES['info'], fg=CORES['white'], cursor="hand2")
        btn_proxima.pack(side="left", padx=5)
        
      
        self.carregar_produtos()
    
    def carregar_produtos(self):
        """Carregar produtos do banco de dados com paginação"""
        offset = (self.pagina_atual - 1) * Config.ITENS_POR_PAGINA
        
        query = f"""
            SELECT id, nome, quantidade, preco, 
                   strftime('%d/%m/%Y %H:%M', data_cadastro) as data_cadastro,
                   strftime('%d/%m/%Y %H:%M', data_atualizacao) as data_atualizacao
            FROM produtos
            ORDER BY id DESC
            LIMIT {Config.ITENS_POR_PAGINA} OFFSET {offset}
        """
        
        produtos = Database.execute_query(query, fetch=True)
        
        if produtos is not None:
            
            for item in self.tree_produtos.get_children():
                self.tree_produtos.delete(item)
            
            for produto in produtos:
                
                tags = ()
                if produto['quantidade'] < 10 and produto['quantidade'] > 0:
                    tags = ('baixo_estoque',)
                elif produto['quantidade'] == 0:
                    tags = ('zerado',)
                
                self.tree_produtos.insert("", "end", values=(
                    produto['id'],
                    produto['nome'],
                    produto['quantidade'],
                    f"R$ {produto['preco']:.2f}",
                    produto['data_cadastro'],
                    produto['data_atualizacao']
                ), tags=tags)
            
           
            self.tree_produtos.tag_configure('baixo_estoque', background='#ffe6e6')
            self.tree_produtos.tag_configure('zerado', background='#ffcccc')
            
           
            count_query = "SELECT COUNT(*) as total FROM produtos"
            total = Database.execute_query(count_query, fetch=True)
            if total:
                self.total_paginas = (total[0]['total'] + Config.ITENS_POR_PAGINA - 1) // Config.ITENS_POR_PAGINA
                self.lbl_pagina.config(text=f"Página {self.pagina_atual} de {self.total_paginas}")
    
    def pagina_anterior(self):
        """Ir para página anterior"""
        if self.pagina_atual > 1:
            self.pagina_atual -= 1
            self.carregar_produtos()
    
    def proxima_pagina(self):
        """Ir para próxima página"""
        if self.pagina_atual < self.total_paginas:
            self.pagina_atual += 1
            self.carregar_produtos()
    
    def filtrar_produtos(self):
        """Filtrar produtos por nome"""
        nome_filtro = self.entry_filtro_nome.get()
        
        if nome_filtro:
            query = """
                SELECT id, nome, quantidade, preco, 
                       strftime('%d/%m/%Y %H:%M', data_cadastro) as data_cadastro,
                       strftime('%d/%m/%Y %H:%M', data_atualizacao) as data_atualizacao
                FROM produtos
                WHERE nome LIKE ?
                ORDER BY id DESC
            """
            produtos = Database.execute_query(query, (f'%{nome_filtro}%',), fetch=True)
        else:
            self.carregar_produtos()
            return
        
        if produtos:
            for item in self.tree_produtos.get_children():
                self.tree_produtos.delete(item)
            
            for produto in produtos:
                self.tree_produtos.insert("", "end", values=(
                    produto['id'],
                    produto['nome'],
                    produto['quantidade'],
                    f"R$ {produto['preco']:.2f}",
                    produto['data_cadastro'],
                    produto['data_atualizacao']
                ))
    
    def limpar_filtros(self):
        """Limpar filtros"""
        self.entry_filtro_nome.delete(0, tk.END)
        self.pagina_atual = 1
        self.carregar_produtos()
    
    def adicionar_produto(self):
        """Adicionar novo produto"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Adicionar Produto")
        dialog.geometry("450x350")
        dialog.configure(bg=CORES['white'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="➕ Novo Produto", font=("Arial", 16, "bold"),
                bg=CORES['white'], fg=CORES['primary']).pack(pady=15)
        
        frame_form = tk.Frame(dialog, bg=CORES['white'])
        frame_form.pack(pady=10)
        
        tk.Label(frame_form, text="Nome do Produto:", bg=CORES['white'], font=("Arial", 11)).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        entry_nome = tk.Entry(frame_form, width=35, font=("Arial", 11))
        entry_nome.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(frame_form, text="Quantidade Inicial:", bg=CORES['white'], font=("Arial", 11)).grid(row=1, column=0, pady=10, padx=10, sticky="w")
        entry_qtd = tk.Entry(frame_form, width=35, font=("Arial", 11))
        entry_qtd.grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(frame_form, text="Preço Unitário (R$):", bg=CORES['white'], font=("Arial", 11)).grid(row=2, column=0, pady=10, padx=10, sticky="w")
        entry_preco = tk.Entry(frame_form, width=35, font=("Arial", 11))
        entry_preco.grid(row=2, column=1, pady=10, padx=10)
        
        def salvar():
            nome = entry_nome.get().strip()
            try:
                quantidade = int(entry_qtd.get())
                preco = float(entry_preco.get())
                
                if not nome:
                    messagebox.showerror("Erro", "Nome do produto é obrigatório!")
                    return
                
                if quantidade < 0:
                    messagebox.showerror("Erro", "Quantidade não pode ser negativa!")
                    return
                
                if preco < 0:
                    messagebox.showerror("Erro", "Preço não pode ser negativo!")
                    return
                
               
                query = """
                    INSERT INTO produtos (nome, quantidade, preco) 
                    VALUES (?, ?, ?)
                """
                produto_id = Database.execute_query(query, (nome, quantidade, preco))
                
                if produto_id:
                    
                    self.registrar_movimentacao('entrada', produto_id, nome, quantidade, "Produto cadastrado")
                    
                    messagebox.showinfo("Sucesso", "Produto adicionado com sucesso!")
                    dialog.destroy()
                    self.pagina_atual = 1
                    self.carregar_produtos()
                
            except ValueError:
                messagebox.showerror("Erro", "Quantidade e Preço devem ser números válidos!")
        
        frame_botoes = tk.Frame(dialog, bg=CORES['white'])
        frame_botoes.pack(pady=20)
        
        btn_salvar = tk.Button(frame_botoes, text="Salvar", command=salvar,
                              bg=CORES['success'], fg=CORES['white'], font=("Arial", 11, "bold"),
                              cursor="hand2", width=15)
        btn_salvar.pack(side="left", padx=10)
        
        btn_cancelar = tk.Button(frame_botoes, text="Cancelar", command=dialog.destroy,
                                bg=CORES['danger'], fg=CORES['white'], font=("Arial", 11, "bold"),
                                cursor="hand2", width=15)
        btn_cancelar.pack(side="left", padx=10)
    
    def excluir_produto(self):
        """Excluir produto selecionado"""
        if self.usuario_atual['tipo'] != 'admin':
            messagebox.showerror("Erro", "Apenas administradores podem excluir produtos!")
            return
        
        selecionado = self.tree_produtos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um produto para excluir!")
            return
        
        item = self.tree_produtos.item(selecionado[0])
        produto_id = item['values'][0]
        produto_nome = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"Tem certeza que deseja excluir o produto '{produto_nome}'?"):
            query = "DELETE FROM produtos WHERE id = ?"
            if Database.execute_query(query, (produto_id,)):
                messagebox.showinfo("Sucesso", "Produto excluído com sucesso!")
                self.carregar_produtos()
    
    def registrar_entrada(self):
        """Registrar entrada de produto"""
        selecionado = self.tree_produtos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um produto!")
            return
        
        item = self.tree_produtos.item(selecionado[0])
        produto_id = item['values'][0]
        produto_nome = item['values'][1]
        estoque_atual = item['values'][2]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Registrar Entrada")
        dialog.geometry("450x320")
        dialog.configure(bg=CORES['white'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="📥 Registrar Entrada de Estoque", font=("Arial", 16, "bold"),
                bg=CORES['white'], fg=CORES['success']).pack(pady=15)
        
        frame_info = tk.Frame(dialog, bg=CORES['white'], relief="solid", bd=1)
        frame_info.pack(pady=10, padx=20, fill="x")
        
        tk.Label(frame_info, text=f"Produto: {produto_nome}", font=("Arial", 13),
                bg=CORES['white']).pack(pady=8)
        
        lbl_estoque = tk.Label(frame_info, text=f"Estoque atual: {estoque_atual} unidades", 
                               font=("Arial", 12), bg=CORES['white'], fg=CORES['info'])
        lbl_estoque.pack(pady=8)
        
        tk.Label(dialog, text="Quantidade a adicionar:", bg=CORES['white'], 
                font=("Arial", 12)).pack(pady=10)
        entry_qtd = tk.Entry(dialog, width=20, font=("Arial", 14), justify="center")
        entry_qtd.pack(pady=5)
        
        def confirmar():
            try:
                quantidade = int(entry_qtd.get())
                if quantidade <= 0:
                    messagebox.showerror("Erro", "Quantidade deve ser maior que zero!")
                    return
                
               
                query = "UPDATE produtos SET quantidade = quantidade + ?, data_atualizacao = CURRENT_TIMESTAMP WHERE id = ?"
                Database.execute_query(query, (quantidade, produto_id))
                
                
                self.registrar_movimentacao('entrada', produto_id, produto_nome, quantidade, "Entrada de estoque")
                
                messagebox.showinfo("Sucesso", 
                    f"✅ Entrada registrada com sucesso!\n\n"
                    f"Produto: {produto_nome}\n"
                    f"Quantidade adicionada: {quantidade}\n"
                    f"Novo estoque: {estoque_atual + quantidade}")
                
                dialog.destroy()
                self.carregar_produtos()
                self.carregar_movimentacoes()
                
            except ValueError:
                messagebox.showerror("Erro", "Digite uma quantidade válida!")
        
        btn_confirmar = tk.Button(dialog, text="Confirmar Entrada", command=confirmar,
                                 bg=CORES['success'], fg=CORES['white'], font=("Arial", 12, "bold"),
                                 cursor="hand2", width=20, height=2)
        btn_confirmar.pack(pady=20)
        
        entry_qtd.bind('<Return>', lambda e: confirmar())
    
    def registrar_saida(self):
        """Registrar saída de produto com validação de estoque"""
        selecionado = self.tree_produtos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um produto!")
            return
        
        item = self.tree_produtos.item(selecionado[0])
        produto_id = item['values'][0]
        produto_nome = item['values'][1]
        estoque_atual = item['values'][2]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Registrar Saída")
        dialog.geometry("450x380")
        dialog.configure(bg=CORES['white'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="📤 Registrar Saída de Estoque", font=("Arial", 16, "bold"),
                bg=CORES['white'], fg=CORES['warning']).pack(pady=15)
        
        frame_info = tk.Frame(dialog, bg=CORES['white'], relief="solid", bd=1)
        frame_info.pack(pady=10, padx=20, fill="x")
        
        tk.Label(frame_info, text=f"Produto: {produto_nome}", font=("Arial", 13),
                bg=CORES['white']).pack(pady=8)
        
        lbl_estoque = tk.Label(frame_info, text=f"Estoque disponível: {estoque_atual} unidades", 
                               font=("Arial", 12, "bold"), bg=CORES['white'], fg=CORES['info'])
        lbl_estoque.pack(pady=8)
        
        tk.Label(dialog, text="Quantidade a retirar:", bg=CORES['white'], 
                font=("Arial", 12)).pack(pady=10)
        entry_qtd = tk.Entry(dialog, width=20, font=("Arial", 14), justify="center")
        entry_qtd.pack(pady=5)
        
        # Observação
        tk.Label(dialog, text="Observação (opcional):", bg=CORES['white'], 
                font=("Arial", 10)).pack(pady=5)
        entry_obs = tk.Entry(dialog, width=40, font=("Arial", 10))
        entry_obs.pack(pady=5)
        
        def confirmar():
            try:
                quantidade = int(entry_qtd.get())
                observacao = entry_obs.get() or "Saída de estoque"
                
                if quantidade <= 0:
                    messagebox.showerror("Erro", "Quantidade deve ser maior que zero!")
                    return
                
                
                if quantidade > estoque_atual:
                    messagebox.showerror("Erro", 
                        f"❌ Saída não permitida: estoque insuficiente!\n\n"
                        f"📦 Disponível: {estoque_atual} unidades\n"
                        f"📤 Solicitado: {quantidade} unidades\n"
                        f"⚠️ Faltam: {quantidade - estoque_atual} unidades")
                    return
                
                
                novo_estoque = estoque_atual - quantidade
                query = "UPDATE produtos SET quantidade = ?, data_atualizacao = CURRENT_TIMESTAMP WHERE id = ?"
                Database.execute_query(query, (novo_estoque, produto_id))
                
                
                self.registrar_movimentacao('saida', produto_id, produto_nome, quantidade, observacao)
                
                messagebox.showinfo("Sucesso", 
                    f"✅ Saída registrada com sucesso!\n\n"
                    f"📦 Produto: {produto_nome}\n"
                    f"📤 Quantidade retirada: {quantidade}\n"
                    f"📊 Novo estoque: {novo_estoque}\n"
                    f"👤 Responsável: {self.usuario_atual['nome']}")
                
                dialog.destroy()
                self.carregar_produtos()
                self.carregar_movimentacoes()
                
            except ValueError:
                messagebox.showerror("Erro", "Digite uma quantidade válida!")
        
        btn_confirmar = tk.Button(dialog, text="Confirmar Saída", command=confirmar,
                                 bg=CORES['warning'], fg=CORES['white'], font=("Arial", 12, "bold"),
                                 cursor="hand2", width=20, height=2)
        btn_confirmar.pack(pady=20)
        
        entry_qtd.bind('<Return>', lambda e: confirmar())
    
    def registrar_movimentacao(self, tipo, produto_id, produto_nome, quantidade, observacao):
        """Registrar movimentação no histórico"""
        
        query_estoque = "SELECT quantidade FROM produtos WHERE id = ?"
        estoque = Database.execute_query(query_estoque, (produto_id,), fetch=True)
        estoque_resultante = estoque[0]['quantidade'] if estoque else 0
        
        
        query = """
            INSERT INTO movimentacoes (tipo, produto_id, produto_nome, quantidade, 
                                     estoque_resultante, usuario_id, usuario_nome, observacao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (tipo, produto_id, produto_nome, quantidade, estoque_resultante,
                 self.usuario_id, self.usuario_atual['nome'], observacao)
        
        Database.execute_query(query, params)
    
    def mostrar_movimentacoes(self):
        """Mostrar histórico de movimentações"""
        
        frame_tree = tk.Frame(self.frame_movimentacoes, bg=CORES['light'])
        frame_tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(frame_tree)
        scroll_y.pack(side="right", fill="y")
        
        scroll_x = ttk.Scrollbar(frame_tree, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")
        
        self.tree_movimentacoes = ttk.Treeview(frame_tree, 
                                               columns=("ID", "Tipo", "Produto", "Quantidade", "Usuário", "Data", "Observação"),
                                               show="headings", 
                                               yscrollcommand=scroll_y.set,
                                               xscrollcommand=scroll_x.set)
        
        scroll_y.config(command=self.tree_movimentacoes.yview)
        scroll_x.config(command=self.tree_movimentacoes.xview)
        
        
        self.tree_movimentacoes.heading("ID", text="ID")
        self.tree_movimentacoes.heading("Tipo", text="Tipo")
        self.tree_movimentacoes.heading("Produto", text="Produto")
        self.tree_movimentacoes.heading("Quantidade", text="Quantidade")
        self.tree_movimentacoes.heading("Usuário", text="Usuário")
        self.tree_movimentacoes.heading("Data", text="Data/Hora")
        self.tree_movimentacoes.heading("Observação", text="Observação")
        
        self.tree_movimentacoes.column("ID", width=60)
        self.tree_movimentacoes.column("Tipo", width=100)
        self.tree_movimentacoes.column("Produto", width=250)
        self.tree_movimentacoes.column("Quantidade", width=100)
        self.tree_movimentacoes.column("Usuário", width=150)
        self.tree_movimentacoes.column("Data", width=160)
        self.tree_movimentacoes.column("Observação", width=200)
        
        self.tree_movimentacoes.pack(fill="both", expand=True)
        
        self.carregar_movimentacoes()
    
    def carregar_movimentacoes(self):
        """Carregar movimentações do banco de dados"""
        query = """
            SELECT id, tipo, produto_nome, quantidade, usuario_nome, 
                   strftime('%d/%m/%Y %H:%M:%S', data_hora) as data_hora,
                   observacao
            FROM movimentacoes
            ORDER BY data_hora DESC
            LIMIT 200
        """
        
        movimentacoes = Database.execute_query(query, fetch=True)
        
        if movimentacoes:
            for item in self.tree_movimentacoes.get_children():
                self.tree_movimentacoes.delete(item)
            
            for mov in movimentacoes:
                tipo_texto = "📥 ENTRADA" if mov['tipo'] == 'entrada' else "📤 SAÍDA"
                tag = 'entrada' if mov['tipo'] == 'entrada' else 'saida'
                
                self.tree_movimentacoes.insert("", "end", values=(
                    mov['id'],
                    tipo_texto,
                    mov['produto_nome'],
                    mov['quantidade'],
                    mov['usuario_nome'],
                    mov['data_hora'],
                    mov['observacao'] or "-"
                ), tags=(tag,))
            
            
            self.tree_movimentacoes.tag_configure('entrada', background='#e6ffe6')
            self.tree_movimentacoes.tag_configure('saida', background='#ffe6e6')
    
    def mostrar_usuarios(self):
        """Mostrar interface de gerenciamento de usuários (apenas admin)"""
        frame_botoes = tk.Frame(self.frame_usuarios, bg=CORES['light'])
        frame_botoes.pack(fill="x", padx=10, pady=10)
        
        btn_adicionar = tk.Button(frame_botoes, text="➕ Adicionar Usuário", command=self.adicionar_usuario,
                                 bg=CORES['success'], fg=CORES['white'], cursor="hand2", width=18)
        btn_adicionar.pack(side="left", padx=5)
        
        btn_excluir = tk.Button(frame_botoes, text="🗑️ Excluir Usuário", command=self.excluir_usuario,
                               bg=CORES['danger'], fg=CORES['white'], cursor="hand2", width=18)
        btn_excluir.pack(side="left", padx=5)
        
        # Treeview para usuários
        frame_tree = tk.Frame(self.frame_usuarios, bg=CORES['light'])
        frame_tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(frame_tree)
        scroll_y.pack(side="right", fill="y")
        
        self.tree_usuarios = ttk.Treeview(frame_tree, columns=("ID", "Nome", "Login", "Tipo", "Data Cadastro"),
                                          show="headings", yscrollcommand=scroll_y.set)
        scroll_y.config(command=self.tree_usuarios.yview)
        
        self.tree_usuarios.heading("ID", text="ID")
        self.tree_usuarios.heading("Nome", text="Nome")
        self.tree_usuarios.heading("Login", text="Login")
        self.tree_usuarios.heading("Tipo", text="Tipo")
        self.tree_usuarios.heading("Data Cadastro", text="Data Cadastro")
        
        self.tree_usuarios.column("ID", width=50)
        self.tree_usuarios.column("Nome", width=200)
        self.tree_usuarios.column("Login", width=150)
        self.tree_usuarios.column("Tipo", width=100)
        self.tree_usuarios.column("Data Cadastro", width=150)
        
        self.tree_usuarios.pack(fill="both", expand=True)
        
        self.carregar_usuarios()
    
    def carregar_usuarios(self):
        """Carregar usuários do banco de dados"""
        query = """
            SELECT id, nome, login, tipo, 
                   strftime('%d/%m/%Y %H:%M', data_cadastro) as data_cadastro
            FROM usuarios
            ORDER BY id
        """
        
        usuarios = Database.execute_query(query, fetch=True)
        
        if usuarios:
            for item in self.tree_usuarios.get_children():
                self.tree_usuarios.delete(item)
            
            for usuario in usuarios:
                self.tree_usuarios.insert("", "end", values=(
                    usuario['id'],
                    usuario['nome'],
                    usuario['login'],
                    usuario['tipo'].upper(),
                    usuario['data_cadastro']
                ))
    
    def adicionar_usuario(self):
        """Adicionar novo usuário"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Adicionar Usuário")
        dialog.geometry("400x400")
        dialog.configure(bg=CORES['white'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="👤 Novo Usuário", font=("Arial", 16, "bold"),
                bg=CORES['white'], fg=CORES['primary']).pack(pady=15)
        
        frame_form = tk.Frame(dialog, bg=CORES['white'])
        frame_form.pack(pady=10)
        
        tk.Label(frame_form, text="Nome Completo:", bg=CORES['white'], font=("Arial", 11)).grid(row=0, column=0, pady=8, padx=10, sticky="w")
        entry_nome = tk.Entry(frame_form, width=30, font=("Arial", 11))
        entry_nome.grid(row=0, column=1, pady=8, padx=10)
        
        tk.Label(frame_form, text="Login:", bg=CORES['white'], font=("Arial", 11)).grid(row=1, column=0, pady=8, padx=10, sticky="w")
        entry_login = tk.Entry(frame_form, width=30, font=("Arial", 11))
        entry_login.grid(row=1, column=1, pady=8, padx=10)
        
        tk.Label(frame_form, text="Senha:", bg=CORES['white'], font=("Arial", 11)).grid(row=2, column=0, pady=8, padx=10, sticky="w")
        entry_senha = tk.Entry(frame_form, show="*", width=30, font=("Arial", 11))
        entry_senha.grid(row=2, column=1, pady=8, padx=10)
        
        tk.Label(frame_form, text="Confirmar Senha:", bg=CORES['white'], font=("Arial", 11)).grid(row=3, column=0, pady=8, padx=10, sticky="w")
        entry_confirma = tk.Entry(frame_form, show="*", width=30, font=("Arial", 11))
        entry_confirma.grid(row=3, column=1, pady=8, padx=10)
        
        tk.Label(frame_form, text="Tipo:", bg=CORES['white'], font=("Arial", 11)).grid(row=4, column=0, pady=8, padx=10, sticky="w")
        var_tipo = tk.StringVar(value="operador")
        frame_tipo = tk.Frame(frame_form, bg=CORES['white'])
        frame_tipo.grid(row=4, column=1, pady=8, padx=10, sticky="w")
        
        rb_operador = tk.Radiobutton(frame_tipo, text="Operador", variable=var_tipo, value="operador", bg=CORES['white'])
        rb_operador.pack(side="left", padx=5)
        rb_admin = tk.Radiobutton(frame_tipo, text="Administrador", variable=var_tipo, value="admin", bg=CORES['white'])
        rb_admin.pack(side="left", padx=5)
        
        def salvar():
            nome = entry_nome.get().strip()
            login = entry_login.get().strip()
            senha = entry_senha.get()
            confirma = entry_confirma.get()
            tipo = var_tipo.get()
            
            if not all([nome, login, senha]):
                messagebox.showerror("Erro", "Todos os campos são obrigatórios!")
                return
            
            if senha != confirma:
                messagebox.showerror("Erro", "As senhas não conferem!")
                return
            
            
            check_query = "SELECT id FROM usuarios WHERE login = ?"
            exists = Database.execute_query(check_query, (login,), fetch=True)
            
            if exists:
                messagebox.showerror("Erro", "Login já existe!")
                return
            
            query = "INSERT INTO usuarios (nome, login, senha, tipo) VALUES (?, ?, ?, ?)"
            if Database.execute_query(query, (nome, login, senha, tipo)):
                messagebox.showinfo("Sucesso", "Usuário adicionado com sucesso!")
                dialog.destroy()
                self.carregar_usuarios()
        
        frame_botoes = tk.Frame(dialog, bg=CORES['white'])
        frame_botoes.pack(pady=20)
        
        btn_salvar = tk.Button(frame_botoes, text="Salvar", command=salvar,
                              bg=CORES['success'], fg=CORES['white'], font=("Arial", 11, "bold"),
                              cursor="hand2", width=12)
        btn_salvar.pack(side="left", padx=10)
        
        btn_cancelar = tk.Button(frame_botoes, text="Cancelar", command=dialog.destroy,
                                bg=CORES['danger'], fg=CORES['white'], font=("Arial", 11, "bold"),
                                cursor="hand2", width=12)
        btn_cancelar.pack(side="left", padx=10)
    
    def excluir_usuario(self):
        """Excluir usuário selecionado"""
        selecionado = self.tree_usuarios.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um usuário para excluir!")
            return
        
        item = self.tree_usuarios.item(selecionado[0])
        usuario_id = item['values'][0]
        usuario_nome = item['values'][1]
        
        if usuario_id == self.usuario_id:
            messagebox.showerror("Erro", "Você não pode excluir seu próprio usuário!")
            return
        
        if messagebox.askyesno("Confirmar", f"Tem certeza que deseja excluir o usuário '{usuario_nome}'?"):
            query = "DELETE FROM usuarios WHERE id = ?"
            if Database.execute_query(query, (usuario_id,)):
                messagebox.showinfo("Sucesso", "Usuário excluído com sucesso!")
                self.carregar_usuarios()
    
    def logout(self):
        """Fazer logout"""
        self.usuario_atual = None
        self.usuario_id = None
        self.mostrar_login()
    
    def limpar_tela(self):
        """Limpar todos os widgets da tela"""
        for widget in self.root.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaAlmoxarifado(root)
    root.mainloop()