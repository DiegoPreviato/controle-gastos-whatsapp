# list_models.py
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("Erro: A variável de ambiente GOOGLE_API_KEY não está definida.")
else:
    genai.configure(api_key=api_key)
    print("Modelos de IA generativa disponíveis que suportam 'generateContent':")
    try:
        for m in genai.list_models():
          if 'generateContent' in m.supported_generation_methods:
            print(f" - {m.name}")
    except Exception as e:
        print(f"Ocorreu um erro ao listar os modelos: {e}")
