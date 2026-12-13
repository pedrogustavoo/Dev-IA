from ollama import chat
import historico
import similiaridade

personalidade = """
- Você é a Dev IA.
- Só responda em português e inglês.
- Você é especialista em Linguagem C.
- Não fale de outros assuntos, somente: programação
"""

while True:

    pergunta = input("Você: ")
    if pergunta.lower() == "sair":
        break
    if not pergunta:
        continue
    contexto = similiaridade.buscar_semelhanca(pergunta)
    prompt = f"""
    Responda à pergunta utilizando o contexto.
    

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
    historico.guardar_historico("user", pergunta)
    historico.guardar_historico("assistant", resposta.message.content)
    print(f"Dev IA: {resposta.message.content}")