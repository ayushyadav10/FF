import os
from dotenv import load_dotenv

load_dotenv()

username = os.getenv('user')
password = os.getenv('password')
host = os.getenv('host')
port = os.getenv('port')
database = os.getenv('database')

DB_URI = f"postgresql://{username}:{password}@{host}:{port}/{database}?sslmode=disable"
