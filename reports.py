# reports.py
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import Gasto
from typing import Optional
import datetime

def gerar_relatorio_agrupado(db: Session, telefone_usuario: str, dias: int = 30) -> str:
    """
    Gera um relatório de gastos agrupados por categoria para um usuário específico.

    Args:
        db: A sessão do banco de dados SQLAlchemy.
        telefone_usuario: O número de telefone do usuário para filtrar os gastos.
        dias: O número de dias no passado para incluir no relatório (padrão: 30).

    Returns:
        Uma string formatada com o relatório ou uma mensagem de que não há dados.
    """
    # Filtra os gastos pelo usuário e pelo período de tempo
    data_limite = datetime.datetime.utcnow() - datetime.timedelta(days=dias)
    
    query = db.query(
        Gasto.categoria,
        func.sum(Gasto.valor).label("total_gasto")
    ).filter(
        Gasto.telefone_usuario == telefone_usuario,
        Gasto.data_registro >= data_limite
    ).group_by(Gasto.categoria).order_by(func.sum(Gasto.valor).desc())

    # Usa o Pandas para ler o resultado da query diretamente
    df = pd.read_sql(query.statement, query.session.bind)

    if df.empty:
        return f"Você não possui gastos registrados nos últimos {dias} dias."

    # Monta a string de resposta
    total_geral = df['total_gasto'].sum()
    resposta = f"🧾 *Relatório de Gastos (Últimos {dias} dias)* 🧾\n\n"
    
    for index, row in df.iterrows():
        resposta += f"*{row['categoria']}:* R$ {row['total_gasto']:.2f}\n"
    
    resposta += f"\n*Total Geral:* R$ {total_geral:.2f}"
    return resposta