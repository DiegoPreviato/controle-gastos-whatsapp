# gemini_processor.py
import google.generativeai as genai
import os
import json
import re

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('models/gemini-1.5-pro')

def extrair_dados_gasto(mensagem_usuario: str):
    """
    Usa o Gemini Pro para extrair valor e categoria de uma mensagem.
    Retorna um dicionário com os dados ou None se não conseguir extrair.
    """
    prompt = f"""
    Analise a seguinte mensagem de um usuário que está registrando um gasto.
    Sua tarefa é extrair o valor numérico do gasto e uma categoria.
    A mensagem do usuário é: "{mensagem_usuario}"

    Responda APENAS com um objeto JSON no seguinte formato:
    {{
        "valor": <numero_decimal>,
        "categoria": "<categoria_sugerida>",
        "descricao": "<breve_descricao_do_gasto>"
    }}

    Exemplos:
    - Mensagem: "543,23; Mercado" -> {{"valor": 543.23, "categoria": "Supermercado", "descricao": "Compra no Mercado"}}
    - Mensagem: "gastei 50 reais no almoço de hoje" -> {{"valor": 50.00, "categoria": "Alimentação", "descricao": "Almoço"}}
    - Mensagem: "Uber 25,50" -> {{"valor": 25.50, "categoria": "Transporte", "descricao": "Corrida de Uber"}}

    Se não for possível identificar um valor ou uma categoria, retorne um JSON com valores nulos.
    """

    try:
        response = model.generate_content(prompt)
        
        # Usa regex para encontrar o JSON na resposta, que pode estar entre ```json ... ```
        match = re.search(r"\{.*\}", response.text, re.DOTALL)
        if not match:
            print(f"Nenhum JSON encontrado na resposta do Gemini: {response.text}")
            return None

        json_str = match.group(0)
        dados = json.loads(json_str)
        
        # Validação simples
        if isinstance(dados.get("valor"), (int, float)) and isinstance(dados.get("categoria"), str):
            return dados
        
        print(f"Dados extraídos do JSON não passaram na validação: {dados}")
        return None
    except Exception as e:
        print(f"Erro ao processar com Gemini: {e}")
        return None
