"""
Migração 001: Adicionar suporte a organizações (multi-tenant)
Data: 2025-01-09
Descrição: Adiciona tabela de organizações e campos organization_id nas tabelas existentes
"""

import sqlite3
import json
from datetime import datetime
import shutil
import os

class Migration001:
    """Migração para adicionar suporte multi-tenant"""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.backup_path = f"{db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def create_backup(self):
        """Cria backup do banco antes da migração"""
        print(f"Criando backup: {self.backup_path}")
        shutil.copy2(self.db_path, self.backup_path)
        print("Backup criado com sucesso!")
    
    def execute(self):
        """Executa a migração"""
        print("=== INICIANDO MIGRAÇÃO 001: ORGANIZAÇÕES ===")
        
        # Criar backup
        self.create_backup()
        
        # Conectar ao banco
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # 1. Criar tabela de organizações
            print("1. Criando tabela organizations...")
            self.create_organizations_table(cursor)
            
            # 2. Inserir organizações padrão
            print("2. Inserindo organizações padrão...")
            self.insert_default_organizations(cursor)
            
            # 3. Adicionar organization_id às tabelas existentes
            print("3. Adicionando campos organization_id...")
            self.add_organization_id_columns(cursor)
            
            # 4. Atualizar dados existentes
            print("4. Atualizando dados existentes...")
            self.update_existing_data(cursor)
            
            # 5. Criar índices
            print("5. Criando índices...")
            self.create_indexes(cursor)
            
            # Commit das mudanças
            conn.commit()
            print("=== MIGRAÇÃO 001 CONCLUÍDA COM SUCESSO ===")
            
        except Exception as e:
            print(f"ERRO na migração: {e}")
            conn.rollback()
            print("Rollback executado. Restaurando backup...")
            self.restore_backup()
            raise
        
        finally:
            conn.close()
    
    def create_organizations_table(self, cursor):
        """Cria tabela de organizações"""
        sql = """
        CREATE TABLE IF NOT EXISTS organizations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) UNIQUE NOT NULL,
            display_name VARCHAR(200) NOT NULL,
            description TEXT,
            active BOOLEAN NOT NULL DEFAULT 1,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            settings JSON,
            domain VARCHAR(100)
        );
        """
        cursor.execute(sql)
    
    def insert_default_organizations(self, cursor):
        """Insere organizações padrão"""
        organizations = [
            {
                'name': 'facilities',
                'display_name': 'Facilities Team',
                'description': 'Equipe de Facilities - Dados originais do sistema',
                'domain': 'facilities.com',
                'settings': json.dumps({
                    'alert_email': 'admin@facilities.com',
                    'backup_enabled': True,
                    'auto_approve_limit': 100
                })
            },
            {
                'name': 'workplace_tambore',
                'display_name': 'Workplace Tambore',
                'description': 'Equipe Workplace Tambore',
                'domain': 'tambore.com',
                'settings': json.dumps({
                    'alert_email': 'admin@tambore.com',
                    'backup_enabled': True,
                    'auto_approve_limit': 50
                })
            }
        ]
        
        for org in organizations:
            cursor.execute("""
                INSERT OR IGNORE INTO organizations 
                (name, display_name, description, domain, settings, active, created_at)
                VALUES (?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
            """, (
                org['name'],
                org['display_name'],
                org['description'],
                org['domain'],
                org['settings']
            ))
    
    def add_organization_id_columns(self, cursor):
        """Adiciona campos organization_id às tabelas existentes"""
        tables_to_update = [
            'users',
            'inventory_items',
            'stock_movements',
            'consumption_requests',
            'purchase_requests',
            'stock_alerts',
            'notifications'
        ]
        
        for table in tables_to_update:
            try:
                # Verificar se a coluna já existe
                cursor.execute(f"PRAGMA table_info({table})")
                columns = [column[1] for column in cursor.fetchall()]
                
                if 'organization_id' not in columns:
                    print(f"  Adicionando organization_id à tabela {table}")
                    cursor.execute(f"""
                        ALTER TABLE {table} 
                        ADD COLUMN organization_id INTEGER DEFAULT 1
                    """)
                else:
                    print(f"  Coluna organization_id já existe na tabela {table}")
            
            except sqlite3.OperationalError as e:
                if "no such table" in str(e):
                    print(f"  Tabela {table} não existe, pulando...")
                else:
                    raise
    
    def update_existing_data(self, cursor):
        """Atualiza dados existentes para organização facilities (id=1)"""
        
        # Obter ID da organização facilities
        cursor.execute("SELECT id FROM organizations WHERE name = 'facilities'")
        facilities_id = cursor.fetchone()[0]
        
        tables_to_update = [
            'users',
            'inventory_items',
            'stock_movements',
            'consumption_requests',
            'purchase_requests',
            'stock_alerts',
            'notifications'
        ]
        
        for table in tables_to_update:
            try:
                # Verificar se tabela existe
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                if cursor.fetchone():
                    print(f"  Atualizando {table} para organização facilities...")
                    cursor.execute(f"""
                        UPDATE {table} 
                        SET organization_id = ? 
                        WHERE organization_id IS NULL OR organization_id = 1
                    """, (facilities_id,))
                    
                    affected_rows = cursor.rowcount
                    print(f"    {affected_rows} registros atualizados")
                
            except sqlite3.OperationalError as e:
                print(f"  Erro ao atualizar {table}: {e}")
    
    def create_indexes(self, cursor):
        """Cria índices para otimização"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_organizations_name ON organizations(name)",
            "CREATE INDEX IF NOT EXISTS idx_organizations_domain ON organizations(domain)",
            "CREATE INDEX IF NOT EXISTS idx_users_organization_id ON users(organization_id)",
            "CREATE INDEX IF NOT EXISTS idx_inventory_items_organization_id ON inventory_items(organization_id)",
            "CREATE INDEX IF NOT EXISTS idx_stock_movements_organization_id ON stock_movements(organization_id)",
            "CREATE INDEX IF NOT EXISTS idx_consumption_requests_organization_id ON consumption_requests(organization_id)",
            "CREATE INDEX IF NOT EXISTS idx_purchase_requests_organization_id ON purchase_requests(organization_id)",
            "CREATE INDEX IF NOT EXISTS idx_stock_alerts_organization_id ON stock_alerts(organization_id)",
            "CREATE INDEX IF NOT EXISTS idx_notifications_organization_id ON notifications(organization_id)"
        ]
        
        for index_sql in indexes:
            try:
                cursor.execute(index_sql)
            except sqlite3.OperationalError as e:
                if "no such table" not in str(e):
                    print(f"Aviso ao criar índice: {e}")
    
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
            # Verificar se tabela organizations existe
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='organizations'")
            if not cursor.fetchone():
                raise Exception("Tabela organizations não foi criada")
            
            # Verificar organizações padrão
            cursor.execute("SELECT COUNT(*) FROM organizations")
            org_count = cursor.fetchone()[0]
            if org_count < 2:
                raise Exception("Organizações padrão não foram criadas")
            
            # Verificar se campos organization_id foram adicionados
            tables_to_check = ['users', 'inventory_items']
            for table in tables_to_check:
                try:
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = [column[1] for column in cursor.fetchall()]
                    if 'organization_id' not in columns:
                        raise Exception(f"Campo organization_id não foi adicionado à tabela {table}")
                except sqlite3.OperationalError:
                    pass  # Tabela pode não existir
            
            # Verificar se dados foram atualizados
            cursor.execute("SELECT COUNT(*) FROM inventory_items WHERE organization_id = 1")
            items_count = cursor.fetchone()[0]
            print(f"Itens de inventário associados à organização facilities: {items_count}")
            
            print("=== VALIDAÇÃO CONCLUÍDA COM SUCESSO ===")
            
        except Exception as e:
            print(f"ERRO na validação: {e}")
            raise
        
        finally:
            conn.close()

def run_migration(db_path):
    """Executa a migração"""
    migration = Migration001(db_path)
    migration.execute()
    migration.validate_migration()
    return migration.backup_path

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Uso: python migration_001_add_organizations.py <caminho_do_banco>")
        sys.exit(1)
    
    db_path = sys.argv[1]
    
    if not os.path.exists(db_path):
        print(f"Arquivo de banco não encontrado: {db_path}")
        sys.exit(1)
    
    try:
        backup_path = run_migration(db_path)
        print(f"\n✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
        print(f"📁 Backup salvo em: {backup_path}")
        print(f"🗄️  Banco atualizado: {db_path}")
        
    except Exception as e:
        print(f"\n❌ ERRO NA MIGRAÇÃO: {e}")
        sys.exit(1)

