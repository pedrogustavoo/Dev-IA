import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
import embeddings

#ABRE TODOS OS ARQUIVOS PDF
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
embeddings.criar_embeddings(chunks_final)

    