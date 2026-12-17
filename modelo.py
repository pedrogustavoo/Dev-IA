from ollama import chat
import historico
import chunks

personalidade = """
- Você é a Dev IA.
- Só responda em português e inglês.
"""
def responder(pergunta):
    contexto = chunks.checar(pergunta)
    prompt = f"""

    Contexto:
    {contexto}

    Pergunta:
    {pergunta}
    """
    
    resposta = chat (
        model = "llama3.2",
        messages=[
            {
                "role": "system",
                "content": personalidade
            },
                *historico.historico,
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    texto = resposta.message.content
    historico.guardar_historico("user", pergunta)
    historico.guardar_historico("assistant", texto)
    return texto
    

if __name__ == "__main__":
    while True:
        pergunta = input("Você: ")
        if pergunta.lower() == "sair":
            break
        if not pergunta:
            continue
        print(responder(pergunta))