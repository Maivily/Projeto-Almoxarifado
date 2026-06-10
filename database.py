import sqlite3
import os

class Database:
    DB_PATH = "almoxarifado.db"
    
    @classmethod
    def get_connection(cls):
        """Retorna uma conexão com o banco de dados"""
        return sqlite3.connect(cls.DB_PATH)
    
    @classmethod
    def initialize_database(cls):
        """Inicializa o banco de dados criando as tabelas necessárias"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        
        # Criar tabela de produtos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                quantidade INTEGER NOT NULL DEFAULT 0,
                preco REAL NOT NULL DEFAULT 0,
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Criar tabela de usuários
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                login TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL,
                tipo TEXT NOT NULL DEFAULT 'operador',
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Criar tabela de movimentações
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS movimentacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                produto_id INTEGER NOT NULL,
                produto_nome TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                estoque_resultante INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL,
                usuario_nome TEXT NOT NULL,
                observacao TEXT,
                data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Inserir usuário admin padrão se não existir
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE login = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO usuarios (nome, login, senha, tipo) 
                VALUES ('Administrador', 'admin', 'admin123', 'admin')
            ''')
            print("Usuário admin criado")
        
        # Inserir alguns produtos de exemplo se não houver produtos
        cursor.execute("SELECT COUNT(*) FROM produtos")
        if cursor.fetchone()[0] == 0:
            produtos_exemplo = [
                ('Parafuso 3x10', 1000, 0.05),
                ('Arruela 1/2', 500, 0.03),
                ('Porca 5/16', 300, 0.08),
                ('Martelo', 20, 25.90),
                ('Chave de Fenda', 15, 12.50),
                ('Alicate', 10, 18.90),
                ('Fita Isolante', 50, 3.50),
                ('Lâmpada LED', 30, 15.00),
                ('Conector RJ45', 200, 1.20),
                ('Cabo de Rede', 100, 2.50)
            ]
            cursor.executemany(
                'INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)',
                produtos_exemplo
            )
            print("Produtos de exemplo criados")
        
        conn.commit()
        conn.close()
        print("Banco de dados inicializado com sucesso!")
    
    @classmethod
    def execute_query(cls, query, params=(), fetch=False):
        """Executa uma query no banco de dados"""
        conn = None
        try:
            conn = cls.get_connection()
            cursor = conn.cursor()
            
            print(f"Executando query: {query}")  # Debug
            print(f"Parâmetros: {params}")  # Debug
            
            # Executar query
            cursor.execute(query, params)
            
            if fetch:
                # Para SELECT: retornar resultados
                columns = [description[0] for description in cursor.description] if cursor.description else []
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                conn.commit()
                print(f"Resultados encontrados: {len(results)}")  # Debug
                return results
            else:
                # Para INSERT/UPDATE/DELETE
                conn.commit()
                rows_affected = cursor.rowcount
                print(f"Linhas afetadas: {rows_affected}")  # Debug
                
                if query.strip().upper().startswith('INSERT'):
                    last_id = cursor.lastrowid
                    print(f"ID inserido: {last_id}")  # Debug
                    return last_id
                return True
                
        except Exception as e:
            print(f"Erro no banco de dados: {e}")
            if conn:
                conn.rollback()
            return None if fetch else False
        finally:
            if conn:
                conn.close() 