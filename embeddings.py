import ollama
import json
import similiaridade

def criar_embeddings(chunks_final):
    modelo = ollama.embed(
        model='qwen3-embedding:0.6b',
        input=chunks_final,
    )
    escrito = modelo.embeddings
    banco = []
    for texto, vetor in zip(chunks_final, escrito):
        banco.append({
            "texto": texto,
            "embeddings": vetor
        })
    with open("conhecimentos.json", "w", encoding="utf-8") as file:
        json.dump(banco,file,indent=4, ensure_ascii=False) 

    return True
       



