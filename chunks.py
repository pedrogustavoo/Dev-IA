import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
import embeddings
import similiaridade
import json

def checar(pergunta):
    try:
        with open("conhecimentos.json", "r", encoding="utf-8") as file:
            dados = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        dados = []
        
    if not dados:
        if not criar_chunks():
            return None
    return similiaridade.buscar_semelhanca(pergunta)
    
   

def criar_chunks():    #ABRE TODOS OS ARQUIVOS PDF
    
    pdf = pymupdf.open("Linguagem C.pdf")

    text = ""

    #EXTRAI TODAS AS PÁGINAS DO PDF
    for pagina in pdf:
        conteudo = pagina.get_text()
    
        if conteudo:
            text += conteudo + "\n\n"
    pdf.close()

        #DIVISÃO DE CHUNKS
    divisor = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n"," ", ""]
    )

    #CRIAR CHUNKS
    chunks_final=divisor.split_text(text)
    return embeddings.criar_embeddings(chunks_final)        

    

    