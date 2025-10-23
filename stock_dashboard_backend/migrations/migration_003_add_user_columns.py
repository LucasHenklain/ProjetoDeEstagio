"""
Migração 003: Adicionar colunas de controle de login na tabela users
Data: 2025-10-20
Descrição: Adiciona colunas ultimo_login (DATETIME), tentativas_login (INTEGER) e bloqueado_ate (DATETIME) à tabela users, se não existirem.
"""

import sqlite3
import shutil
import os
from datetime import datetime

class Migration003:
    def __init__(self, db_path):
        self.db_path = db_path
        self.backup_path = f"{db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    def create_backup(self):
        print(f"Criando backup: {self.backup_path}")
        shutil.copy2(self.db_path, self.backup_path)
        print("Backup criado com sucesso!")

    def execute(self):
        print("=== INICIANDO MIGRAÇÃO 003: ADICIONAR COLUNAS DE USUÁRIO ===")
        if not os.path.exists(self.db_path):
            raise Exception(f"Arquivo de banco não encontrado: {self.db_path}")

        self.create_backup()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("PRAGMA table_info(users)")
            existing_cols = [row[1] for row in cursor.fetchall()]

            to_add = []
            if 'ultimo_login' not in existing_cols:
                to_add.append(("ultimo_login", "DATETIME"))
            if 'tentativas_login' not in existing_cols:
                to_add.append(("tentativas_login", "INTEGER DEFAULT 0"))
            if 'bloqueado_ate' not in existing_cols:
                to_add.append(("bloqueado_ate", "DATETIME"))

            if not to_add:
                print("Nenhuma coluna a ser adicionada. Migração não necessária.")
            else:
                for col_name, col_def in to_add:
                    print(f"Adicionando coluna {col_name} {col_def} à tabela users...")
                    cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")

                # Garantir valores padrão para linhas existentes
                updates = []
                if 'tentativas_login' in [c[0] for c in to_add] or 'tentativas_login' in existing_cols:
                    updates.append("tentativas_login = COALESCE(tentativas_login, 0)")
                if updates:
                    update_sql = f"UPDATE users SET {', '.join(updates)}"
                    cursor.execute(update_sql)

                conn.commit()
                print("Colunas adicionadas com sucesso.")

            print("=== MIGRAÇÃO 003 CONCLUÍDA ===")

        except Exception as e:
            print(f"ERRO na migração: {e}")
            conn.rollback()
            if os.path.exists(self.backup_path):
                shutil.copy2(self.backup_path, self.db_path)
                print("Backup restaurado")
            raise

        finally:
            conn.close()


if __name__ == '__main__':
    import sys
    if len(sys.argv) != 2:
        print("Uso: python migration_003_add_user_columns.py <caminho_do_banco>")
        sys.exit(1)
    db_path = sys.argv[1]
    m = Migration003(db_path)
    m.execute()

