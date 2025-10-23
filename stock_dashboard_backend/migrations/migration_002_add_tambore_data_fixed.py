"""
Migração 002: Adicionar dados do Workplace Tambore (CORRIGIDA)
Data: 2025-01-09
Descrição: Processa planilha do Tambore e adiciona itens à organização workplace_tambore
"""

import sqlite3
import pandas as pd
import re
from datetime import datetime
import shutil
import os
from werkzeug.security import generate_password_hash

class Migration002Fixed:
    """Migração para adicionar dados do Workplace Tambore (corrigida)"""
    
    def __init__(self, db_path, excel_path):
        self.db_path = db_path
        self.excel_path = excel_path
        self.backup_path = f"{db_path}.backup_tambore_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def create_backup(self):
        """Cria backup do banco antes da migração"""
        print(f"Criando backup: {self.backup_path}")
        shutil.copy2(self.db_path, self.backup_path)
        print("Backup criado com sucesso!")
    
    def generate_unique_code(self, description, existing_codes, index):
        """Gera código único baseado na descrição"""
        # Extrair palavras principais da descrição
        words = re.findall(r'\b[A-Z][A-Z0-9]*\b', description.upper())
        
        if not words:
            # Se não encontrar palavras, usar primeiras letras
            words = [word[0] for word in description.split()[:3] if word and word.isalpha()]
        
        # Criar código base
        if len(words) >= 2:
            code_base = ''.join(words[:2])[:4]
        elif len(words) == 1:
            code_base = words[0][:4]
        else:
            code_base = 'ITEM'
        
        # Garantir que tenha pelo menos 3 caracteres
        if len(code_base) < 3:
            code_base = code_base.ljust(3, 'X')
        
        # Usar índice para garantir unicidade
        code = f"TB{code_base}{index:04d}"
        
        # Se ainda existir, usar timestamp
        counter = 1
        while code in existing_codes:
            code = f"TB{code_base}{index:04d}{counter}"
            counter += 1
            if counter > 9:
                code = f"TB{datetime.now().strftime('%H%M%S')}{index:03d}"
                break
        
        existing_codes.add(code)
        return code
    
    def normalize_unit(self, unit):
        """Normaliza unidades de medida"""
        if pd.isna(unit) or not unit:
            return 'UN'
        
        unit = str(unit).upper().strip()
        
        # Mapeamento de unidades
        unit_mapping = {
            'CAIXA': 'CX',
            'FARDO': 'FD',
            'GALÃO': 'GL',
            'UNIDADE': 'UN',
            'PACOTE': 'PC',
            'ROLO': 'RL',
            'FRASCO': 'FR'
        }
        
        return unit_mapping.get(unit, unit[:10])  # Limitar a 10 caracteres
    
    def process_excel_data(self):
        """Processa dados da planilha Excel"""
        print("Processando planilha do Tambore...")
        
        # Ler planilha
        df = pd.read_excel(self.excel_path)
        
        print(f"Total de linhas na planilha: {len(df)}")
        
        # Renomear colunas para facilitar o processamento
        df.columns = ['descricao', 'unidade', 'valor_unitario', 'disciplina', 'entrada']
        
        # Filtrar linhas válidas (com descrição)
        df = df.dropna(subset=['descricao'])
        df = df[df['descricao'].str.strip() != '']
        
        print(f"Linhas válidas após filtro: {len(df)}")
        
        # Obter códigos existentes para evitar duplicatas
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Buscar todos os códigos existentes (global)
        cursor.execute("SELECT codigo FROM inventory_items")
        existing_codes = set([row[0] for row in cursor.fetchall()])
        
        conn.close()
        
        # Processar cada linha
        processed_items = []
        
        for index, row in df.iterrows():
            try:
                # Gerar código único
                codigo = self.generate_unique_code(row['descricao'], existing_codes, index)
                
                # Processar valores
                descricao = str(row['descricao']).strip()[:500]  # Limitar descrição
                unidade = self.normalize_unit(row['unidade'])
                
                # Valor unitário
                valor_unitario = 0.0
                if pd.notna(row['valor_unitario']):
                    try:
                        valor_unitario = float(row['valor_unitario'])
                    except:
                        valor_unitario = 0.0
                
                # Estoque inicial
                est_inicial = 0
                if pd.notna(row['entrada']):
                    try:
                        est_inicial = int(float(row['entrada']))
                    except:
                        est_inicial = 0
                
                # Disciplina/categoria
                disciplina = str(row['disciplina']).strip() if pd.notna(row['disciplina']) else 'C'
                
                # Mapear disciplina para localização
                disciplina_mapping = {
                    'A': 'Limpeza',
                    'B': 'Material Escritório',
                    'C': 'Consumo',
                    'D': 'Inventário'
                }
                localizacao = disciplina_mapping.get(disciplina, 'Geral')
                
                item = {
                    'codigo': codigo,
                    'descricao': descricao,
                    'unidade': unidade,
                    'est_inicial': est_inicial,
                    'est_atual': est_inicial,
                    'est_minimo': max(1, est_inicial // 10) if est_inicial > 0 else 1,
                    'localizacao': localizacao,
                    'fornecedor': 'A definir',
                    'valor_unitario': valor_unitario,
                    'disciplina': disciplina
                }
                
                processed_items.append(item)
                
            except Exception as e:
                print(f"Erro ao processar linha {index}: {e}")
                continue
        
        print(f"Itens processados com sucesso: {len(processed_items)}")
        return processed_items
    
    def insert_items_to_database(self, items):
        """Insere itens no banco de dados"""
        print("Inserindo itens no banco de dados...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Obter ID da organização Tambore
            cursor.execute("SELECT id FROM organizations WHERE name = 'workplace_tambore'")
            tambore_org_id = cursor.fetchone()[0]
            
            # Inserir itens
            inserted_count = 0
            
            for item in items:
                try:
                    cursor.execute("""
                        INSERT INTO inventory_items (
                            codigo, descricao, unidade, est_inicial, est_minimo, est_atual,
                            localizacao, fornecedor, data_cadastro, ativo, organization_id
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, 1, ?)
                    """, (
                        item['codigo'],
                        item['descricao'],
                        item['unidade'],
                        item['est_inicial'],
                        item['est_minimo'],
                        item['est_atual'],
                        item['localizacao'],
                        item['fornecedor'],
                        tambore_org_id
                    ))
                    
                    inserted_count += 1
                    
                except sqlite3.IntegrityError as e:
                    print(f"Erro ao inserir item {item['codigo']}: {e}")
                    continue
            
            conn.commit()
            print(f"Itens inseridos com sucesso: {inserted_count}")
            
            return inserted_count
            
        except Exception as e:
            conn.rollback()
            raise e
        
        finally:
            conn.close()
    
    def create_default_users_tambore(self):
        """Cria usuários padrão para a organização Tambore"""
        print("Criando usuários padrão para Tambore...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Obter ID da organização Tambore
            cursor.execute("SELECT id FROM organizations WHERE name = 'workplace_tambore'")
            tambore_org_id = cursor.fetchone()[0]
            
            # Usuários padrão com senhas
            default_users = [
                {
                    'username': 'admin_tambore',
                    'email': 'admin@tambore.com',
                    'nome_completo': 'Administrador Tambore',
                    'role': 'org_admin',
                    'password': 'tambore123'
                },
                {
                    'username': 'gestor_tambore',
                    'email': 'gestor@tambore.com',
                    'nome_completo': 'Gestor Tambore',
                    'role': 'manager',
                    'password': 'tambore123'
                },
                {
                    'username': 'usuario_tambore',
                    'email': 'usuario@tambore.com',
                    'nome_completo': 'Usuário Tambore',
                    'role': 'user',
                    'password': 'tambore123'
                }
            ]
            
            created_count = 0
            
            for user_data in default_users:
                # Verificar se usuário já existe
                cursor.execute("SELECT id FROM users WHERE email = ?", (user_data['email'],))
                if cursor.fetchone():
                    print(f"  Usuário {user_data['email']} já existe")
                    continue
                
                # Gerar hash da senha
                password_hash = generate_password_hash(user_data['password'])
                
                cursor.execute("""
                    INSERT INTO users (
                        username, email, password_hash, nome_completo, role, ativo, 
                        data_criacao, organization_id
                    ) VALUES (?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP, ?)
                """, (
                    user_data['username'],
                    user_data['email'],
                    password_hash,
                    user_data['nome_completo'],
                    user_data['role'],
                    tambore_org_id
                ))
                
                created_count += 1
                print(f"  Usuário criado: {user_data['email']} ({user_data['role']}) - Senha: {user_data['password']}")
            
            conn.commit()
            print(f"Usuários criados: {created_count}")
            
        except Exception as e:
            conn.rollback()
            raise e
        
        finally:
            conn.close()
    
    def execute(self):
        """Executa a migração"""
        print("=== INICIANDO MIGRAÇÃO 002: DADOS TAMBORE (CORRIGIDA) ===")
        
        # Verificar se arquivo Excel existe
        if not os.path.exists(self.excel_path):
            raise Exception(f"Arquivo Excel não encontrado: {self.excel_path}")
        
        # Criar backup
        self.create_backup()
        
        try:
            # Processar dados da planilha
            items = self.process_excel_data()
            
            if not items:
                raise Exception("Nenhum item válido encontrado na planilha")
            
            # Inserir itens no banco
            inserted_count = self.insert_items_to_database(items)
            
            # Criar usuários padrão
            self.create_default_users_tambore()
            
            print("=== MIGRAÇÃO 002 CONCLUÍDA COM SUCESSO ===")
            print(f"Itens inseridos: {inserted_count}")
            
        except Exception as e:
            print(f"ERRO na migração: {e}")
            self.restore_backup()
            raise
    
    def restore_backup(self):
        """Restaura backup em caso de erro"""
        if os.path.exists(self.backup_path):
            shutil.copy2(self.backup_path, self.db_path)
            print("Backup restaurado com sucesso!")
    
    def validate_migration(self):
        """Valida se a migração foi executada corretamente"""
        print("=== VALIDANDO MIGRAÇÃO ===")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Verificar itens inseridos para Tambore
            cursor.execute("""
                SELECT COUNT(*) FROM inventory_items 
                WHERE organization_id = (
                    SELECT id FROM organizations WHERE name = 'workplace_tambore'
                )
            """)
            tambore_items = cursor.fetchone()[0]
            
            # Verificar usuários criados para Tambore
            cursor.execute("""
                SELECT COUNT(*) FROM users 
                WHERE organization_id = (
                    SELECT id FROM organizations WHERE name = 'workplace_tambore'
                )
            """)
            tambore_users = cursor.fetchone()[0]
            
            # Verificar total de itens por organização
            cursor.execute("""
                SELECT o.display_name, COUNT(i.id) as total_items
                FROM organizations o
                LEFT JOIN inventory_items i ON o.id = i.organization_id
                GROUP BY o.id, o.display_name
            """)
            org_stats = cursor.fetchall()
            
            print(f"Itens de inventário Tambore: {tambore_items}")
            print(f"Usuários Tambore: {tambore_users}")
            print("\nEstatísticas por organização:")
            for org_name, item_count in org_stats:
                print(f"  {org_name}: {item_count} itens")
            
            if tambore_items == 0:
                raise Exception("Nenhum item foi inserido para a organização Tambore")
            
            print("=== VALIDAÇÃO CONCLUÍDA COM SUCESSO ===")
            
        except Exception as e:
            print(f"ERRO na validação: {e}")
            raise
        
        finally:
            conn.close()

def run_migration(db_path, excel_path):
    """Executa a migração"""
    migration = Migration002Fixed(db_path, excel_path)
    migration.execute()
    migration.validate_migration()
    return migration.backup_path

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 3:
        print("Uso: python migration_002_add_tambore_data_fixed.py <caminho_do_banco> <caminho_da_planilha>")
        sys.exit(1)
    
    db_path = sys.argv[1]
    excel_path = sys.argv[2]
    
    if not os.path.exists(db_path):
        print(f"Arquivo de banco não encontrado: {db_path}")
        sys.exit(1)
    
    if not os.path.exists(excel_path):
        print(f"Arquivo Excel não encontrado: {excel_path}")
        sys.exit(1)
    
    try:
        backup_path = run_migration(db_path, excel_path)
        print(f"\n✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
        print(f"📁 Backup salvo em: {backup_path}")
        print(f"🗄️  Banco atualizado: {db_path}")
        
    except Exception as e:
        print(f"\n❌ ERRO NA MIGRAÇÃO: {e}")
        sys.exit(1)

