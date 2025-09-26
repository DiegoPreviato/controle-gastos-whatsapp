# check_db.py
from database import SessionLocal, Gasto
from sqlalchemy import desc

def get_last_gasto():
    db = SessionLocal()
    try:
        last_gasto = db.query(Gasto).order_by(desc(Gasto.id)).first()
        if last_gasto:
            print("Último gasto registrado:")
            print(f"  ID: {last_gasto.id}")
            print(f"  Telefone: {last_gasto.telefone_usuario}")
            print(f"  Valor: {last_gasto.valor}")
            print(f"  Categoria: {last_gasto.categoria}")
            print(f"  Descrição: {last_gasto.descricao}")
            print(f"  Data: {last_gasto.data_registro}")
        else:
            print("Nenhum gasto encontrado no banco de dados.")
    finally:
        db.close()

if __name__ == "__main__":
    get_last_gasto()
