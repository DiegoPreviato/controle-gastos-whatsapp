# main.py
from fastapi import FastAPI, Form, Depends, HTTPException, Response, Request
from fastapi.templating import Jinja2Templates
from twilio.twiml.messaging_response import MessagingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, extract
import os
import datetime
import logging

# Importações dos nossos módulos
from database import SessionLocal, Gasto
from gemini_processor import extrair_dados_gasto

# Configuração do logging
logging.basicConfig(level=logging.INFO)

app = FastAPI()

# Configuração do Jinja2 para templates HTML
templates = Jinja2Templates(directory="templates")

# Função para obter a sessão do banco de dados
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/gastos")
async def listar_gastos(request: Request, db: Session = Depends(get_db), mes: str = None):
    """
    Endpoint para visualizar relatórios de gastos e as últimas transações.
    Permite filtrar por mês.
    """
    # 1. Obter meses disponíveis para o filtro
    meses_disponiveis_tuplas = db.query(
        func.to_char(Gasto.data_registro, "YYYY-MM").label("mes_ano")
    ).distinct().order_by(desc("mes_ano")).all()
    meses_disponiveis = [m[0] for m in meses_disponiveis_tuplas]

    # 2. Definir o filtro de mês
    query_filter = None
    if mes and mes in meses_disponiveis:
        ano, mes_num = map(int, mes.split('-'))
        query_filter = extract('year', Gasto.data_registro) == ano and \
                       extract('month', Gasto.data_registro) == mes_num
    
    # 3. Consultar gastos por categoria (agrupados)
    query_gastos_categoria = db.query(
        Gasto.categoria,
        func.sum(Gasto.valor).label("total_categoria")
    )
    if query_filter is not None:
        query_gastos_categoria = query_gastos_categoria.filter(query_filter)
    
    gastos_por_categoria = query_gastos_categoria.group_by(Gasto.categoria).order_by(desc("total_categoria")).all()

    # 4. Consultar o total geral
    query_total_geral = db.query(func.sum(Gasto.valor))
    if query_filter is not None:
        query_total_geral = query_total_geral.filter(query_filter)
    total_geral = query_total_geral.scalar() or 0.0

    # 5. Consultar as últimas 20 transações (sem filtro de mês)
    ultimos_gastos = db.query(Gasto).order_by(desc(Gasto.id)).limit(20).all()

    return templates.TemplateResponse("index.html", {
        "request": request,
        "gastos_por_categoria": gastos_por_categoria,
        "total_geral": total_geral,
        "ultimos_gastos": ultimos_gastos,
        "meses_disponiveis": meses_disponiveis,
        "mes_selecionado": mes
    })

@app.get("/test")
async def test_endpoint():
    logging.info("Teste recebido no endpoint /test!")
    return "OK"


@app.post("/webhook/whatsapp")
async def webhook_whatsapp(
    From: str = Form(...), # Número do usuário. Ex: "whatsapp:+5511999998888"
    Body: str = Form(...), # Mensagem do usuário
    db: Session = Depends(get_db)
):
    """
    Endpoint que recebe as mensagens do WhatsApp via Twilio.
    """
    logging.info(f"Mensagem recebida de {From}: {Body}")
    
    # 1. Processar a mensagem com Gemini
    dados_gasto = extrair_dados_gasto(Body)
    
    resposta_usuario = MessagingResponse()
    
    if dados_gasto:
        try:
            # 2. Salvar no banco de dados
            novo_gasto = Gasto(
                telefone_usuario=From,
                valor=dados_gasto['valor'],
                categoria=dados_gasto['categoria'],
                descricao=dados_gasto['descricao']
            )
            db.add(novo_gasto)
            db.commit()
            
            # 3. Enviar confirmação para o usuário
            mensagem_confirmacao = (
                f"✅ Gasto registrado com sucesso!\n\n"
                f"Valor: R$ {dados_gasto['valor']:.2f}\n"
                f"Categoria: {dados_gasto['categoria']}\n"
                f"Descrição: {dados_gasto['descricao']}"
            )
            resposta_usuario.message(mensagem_confirmacao)

        except Exception as e:
            db.rollback()
            logging.error(f"Erro ao salvar no banco de dados: {e}")
            resposta_usuario.message("😕 Ocorreu um erro ao tentar salvar seu gasto. Tente novamente.")
            
    else:
        # Gemini não conseguiu entender
        resposta_usuario.message(
            "😕 Desculpe, não consegui entender sua mensagem. "
            "Tente enviar algo como '50,00; Alimentação' ou 'Gastei 30 reais na padaria'."
        )
        
    return Response(content=str(resposta_usuario), media_type="application/xml")

# Comando para rodar a API localmente:
# uvicorn main:app --reload