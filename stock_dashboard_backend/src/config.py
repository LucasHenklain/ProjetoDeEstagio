import os

# ...existing code...
# Caminho base do pacote 'src'
BASE_DIR = os.path.dirname(__file__)

# Permite sobrescrever o caminho do banco via variável de ambiente STOCK_DB_PATH
_default_db = os.path.join(BASE_DIR, 'database', 'app_db_com_tambore.db')
DB_PATH = os.path.abspath(os.environ.get('STOCK_DB_PATH', _default_db))

# SQLAlchemy espera a URI em formato unix-like para caminhos absolutos no Windows
SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH.replace('\\', '/') }"


def get_database_uri():
    """Retorna a URI do banco configurada."""
    return SQLALCHEMY_DATABASE_URI

