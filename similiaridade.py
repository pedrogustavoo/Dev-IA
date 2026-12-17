import json
import ollama 
import math



def buscar_semelhanca(pergunta):
    try:
        with open("conhecimentos.json", "r", encoding="utf-8") as file:
            banco = json.load(file)
            vetores = []
            for chunk in banco:
                vetores.append(chunk["embeddings"])
    except (FileNotFoundError, json.decoder.JSONDecodeError):
        banco = []
        vetores = []
    modelo= ollama.embed(
        model = 'qwen3-embedding:0.6b',
        input=pergunta         
    )
    emb_pergunta=modelo.embeddings[0]
    return calcular_e_comparar(banco,emb_pergunta,vetores)
    
    
def calcular_e_comparar(banco, emb_pergunta,vetores):
    resultados = []
    A = emb_pergunta
    norma_a = math.sqrt(sum(a**2 for a in A))
    if norma_a == 0:
        return None
    for indice, B in enumerate(vetores):
        produto = sum(A*B for A,B in zip(A,B))
        norma_b = math.sqrt(sum(b**2 for b in B))
        if norma_b == 0:
            continue
        comparation = produto / (norma_a * norma_b)
        resultados.append({ "indice": indice, "score": comparation})
    if not resultados:
        return None
    melhor_chunk = max(resultados, key =lambda score: score["score"])
    if melhor_chunk["score"] < 0.5:
       return None
    indice = melhor_chunk["indice"]
    contexto = banco[indice]["texto"]
    print(contexto)
    return contexto
        
            
                        