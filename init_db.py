
# init_db.py
from database import Base, engine

print("Criando tabela 'gastos' no banco de dados...")
Base.metadata.create_all(bind=engine)
print("Tabela criada com sucesso!")
