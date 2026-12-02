import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    ENABLE_DEV_PROFESSOR_PREVIEW = os.getenv("ENABLE_DEV_PROFESSOR_PREVIEW", "0") == "1"
    DB_PASSWORD = os.getenv("DB_PASSWORD", "labinfo") 
    DB_USERNAME = os.getenv("DB_USERNAME", "root")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "entrelinhas")
    SQLALCHEMY_DATABASE_URI = "sqlite:///sqlite3.db"
    SUAP_URL = os.getenv('SUAP_URL', 'https://suap.ifrn.edu.br')
    SUAP_CLIENT_ID = os.getenv('SUAP_CLIENT_ID')
    SUAP_CLIENT_SECRET = os.getenv('SUAP_CLIENT_SECRET')
    #SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{DB_USERNAME}:{quote_plus(DB_PASSWORD)}@localhost:3306/{DB_NAME}"