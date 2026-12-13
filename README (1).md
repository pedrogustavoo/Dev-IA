# Dev IA — RAG com Python

Projeto de inteligência artificial desenvolvido em Python com **RAG (Retrieval-Augmented Generation)**, modelos locais via Ollama e busca semântica em documentos PDF.

A Dev IA utiliza um livro de linguagem C como base de conhecimento adicional. O objetivo do projeto é compreender na prática os mecanismos de recuperação de informação, embeddings, similaridade cosseno e construção de contexto para modelos de linguagem.

## Base de conhecimento

Durante o desenvolvimento e os testes da Dev IA, foram utilizados trechos do seguinte livro:

- **Título:** Introdução à programação em C: Os primeiros passos de um desenvolvedor.
- **Autor:** Mauricio Aniche.
- **Editora:** Casa do Código.
- **Publicação:** 2015.
- **Link oficial:** [Casa do Código — Introdução à programação em C](https://www.casadocodigo.com.br/products/livro-introducao-c).

Por respeito aos direitos autorais, o PDF original e a base de conhecimento gerada a partir dele não são distribuídos neste repositório.

Para testar o projeto, utilize um PDF próprio ou autorizado, com texto extraível. Coloque-o na pasta do projeto com o nome `Linguagem C.pdf` ou ajuste o caminho em `chunks.py`. Em seguida, execute `python chunks.py` para gerar os chunks e embeddings em `conhecimento.json`.

## Funcionalidades

- Extração de texto de documentos PDF com PyMuPDF.
- Divisão de texto em chunks de 1.000 caracteres, com sobreposição de 200 caracteres.
- Geração de embeddings com Qwen3 Embedding via Ollama.
- Armazenamento local de textos e vetores em JSON.
- Cálculo da similaridade cosseno implementado manualmente em Python.
- Seleção do chunk com maior similaridade e filtro mínimo de 0,5.
- Geração de respostas com Llama 3.2.
- Histórico persistente, limitado às últimas 20 mensagens.
- Exibição do score e do contexto recuperado diretamente no terminal.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
| --- | --- |
| Python | Lógica e integração do sistema |
| Ollama | Execução local dos modelos |
| Qwen3 Embedding 0.6B | Vetorização dos textos e das perguntas |
| Llama 3.2 | Geração das respostas |
| PyMuPDF | Extração de texto do PDF |
| LangChain Text Splitters | Divisão inicial do texto em chunks |
| JSON | Persistência do conhecimento e do histórico |
| math | Cálculo manual da similaridade cosseno |

## Estrutura do projeto

```text
Dev IA/
├── chunks.py           # Extração do PDF e divisão em chunks
├── embeddings.py       # Geração e armazenamento dos embeddings
├── similiaridade.py    # Busca semântica e similaridade cosseno
├── modelo.py           # Conversa com o modelo de linguagem
├── historico.py        # Gerenciamento do histórico
├── conhecimento.json   # Base gerada localmente (não distribuída)
├── historico.json      # Histórico local (não distribuído)
├── Linguagem C.pdf     # PDF fornecido pelo usuário (não distribuído)
└── README.md
```

## Como executar

### 1. Pré-requisitos

- Python 3.12 ou superior (a sintaxe de f-string utilizada no código requer essa versão ou mais recente).
- [Ollama](https://ollama.com/download) instalado.
- Espaço em disco e memória suficientes para executar os modelos localmente.

Baixe ou clone este repositório e abra o terminal na pasta que contém os arquivos Python.

### 2. Crie um ambiente virtual (opcional, mas recomendado)

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Instale as dependências

```bash
python -m pip install ollama pymupdf langchain-text-splitters
```

Os módulos `json` e `math` já fazem parte da biblioteca padrão do Python.

### 4. Baixe os modelos do Ollama

```bash
ollama pull qwen3-embedding:0.6b
ollama pull llama3.2
```

Mantenha o Ollama em execução. Se necessário, inicie o serviço em outro terminal com `ollama serve`. Após instalar as dependências e baixar os modelos, a aplicação pode funcionar localmente sem uma chave de API externa.

### 5. Prepare a base de conhecimento — etapa importante!

Coloque um PDF com texto extraível na pasta do projeto. Na versão atual, o código espera um arquivo chamado `Linguagem C.pdf`. Para utilizar outro documento, altere o nome do arquivo em `chunks.py` ou utilize o nome esperado.

**Antes de iniciar o chatbot pela primeira vez, execute:**

```bash
python chunks.py
```

Esse script executa automaticamente as seguintes etapas:

1. Abre o PDF e extrai o texto de todas as páginas.
2. Divide o texto em chunks de 1.000 caracteres, com sobreposição de 200.
3. Chama a função `criar_embeddings()` do arquivo `embeddings.py`.
4. Gera os vetores com o Qwen3 Embedding.
5. Salva os textos e seus respectivos embeddings em `conhecimento.json`.

> O arquivo `conhecimento.json` é gerado localmente e não é distribuído neste repositório. Execute `chunks.py` antes de iniciar `modelo.py`, para que a Dev IA tenha conhecimento adicional do PDF para recuperar.

Não é necessário executar `embeddings.py` separadamente. Também não é necessário gerar os embeddings a cada conversa: basta repetir `python chunks.py` quando alterar o documento ou a estratégia de indexação. A execução sobrescreve a base anterior. Reinicie o chatbot após gerar uma nova base, pois ela é carregada na inicialização.

### 6. Inicie a Dev IA

```bash
python modelo.py
```

Digite sua pergunta no terminal. Para encerrar, digite `sair`.

Exemplo de pergunta:

```text
Você: O que é printf em C?
```

Quando o melhor chunk atingir o limiar de relevância, o terminal exibirá o score, o contexto recuperado e a resposta da Dev IA.

## Como funciona o RAG?

### Preparação da base de conhecimento

```mermaid
flowchart TD
    A[Documento PDF] --> B[Extração de texto]
    B --> C[Divisão em chunks]
    C --> D[Qwen3 Embedding]
    D --> E[conhecimento.json]
```

### Recuperação e geração da resposta

```mermaid
flowchart TD
    A[Pergunta do usuário] --> B[Embedding da pergunta]
    B --> C[Similaridade cosseno]
    K[conhecimento.json] --> C
    C --> D[Seleção do melhor chunk]
    D --> E{Score >= 0.5?}
    E -->|Sim| F[Contexto do PDF]
    E -->|Não| G[Sem contexto recuperado]
    F --> H[Construção do prompt]
    G --> H
    I[Histórico de mensagens] --> H
    H --> J[Llama 3.2]
    J --> L[Resposta da Dev IA]
    L --> M[Atualização do histórico]
```

A aplicação compara o vetor da pergunta com os vetores da base utilizando a similaridade cosseno:

$$
\operatorname{sim}(A,B)=\frac{A\cdot B}{\|A\|\|B\|}
$$

O cálculo é implementado diretamente em Python, sem uma biblioteca especializada de similaridade. O sistema seleciona o maior score com `max()` e retorna o texto correspondente somente quando o valor é igual ou superior a 0,5.

Esse limite é experimental: o score de similaridade não representa uma porcentagem de precisão nem garante que o trecho responda corretamente à pergunta.

## Memória e limitações atuais

O histórico armazena mensagens do usuário e do assistente em `historico.json`, mantendo as últimas 20 mensagens. A personalidade da Dev IA está configurada para responder sobre programação, com foco em linguagem C.

- A busca atual recupera apenas um chunk por pergunta.
- O chunking atual é baseado em caracteres e separadores, não em similaridade semântica.
- Quando não há um trecho acima do limiar, a função de busca retorna `None`. O prompt atual ainda inclui o campo de contexto nesse caso.
- A qualidade das respostas depende do documento, dos embeddings recuperados e do modelo de linguagem.
- A interface atual funciona exclusivamente pelo terminal.

## Próximas melhorias

- [ ] Implementar chunking semântico com embeddings e similaridade cosseno.
- [ ] Comparar a qualidade do chunking semântico com a divisão atual.
- [ ] Recuperar múltiplos chunks relevantes quando necessário.
- [ ] Aprimorar e calibrar o filtro de relevância com perguntas de teste.
- [ ] Melhorar a construção do prompt quando não houver contexto relevante.
- [ ] Otimizar o processamento e ampliar a base de conhecimento.

## Privacidade e publicação

O histórico e os embeddings são armazenados localmente. Evite publicar conversas pessoais ou documentos sem autorização. Para um repositório público, recomenda-se adicionar um `.gitignore` com:

```gitignore
.venv/
__pycache__/
*.pyc
*.pdf
historico.json
conhecimento.json
.env
```

Caso não tenha autorização para redistribuir o PDF, não o inclua no repositório. Utilize um documento próprio ou com licença que permita seu uso e distribuição; a base de conhecimento pode ser regenerada com `chunks.py`.

## Autor

Desenvolvido por **Pedro Gustavo**, técnico em eletrônica e estudante de Engenharia de Software.

- [GitHub — pedrogustavoo](https://github.com/pedrogustavoo)
- [LinkedIn — Pedro Gustavo](https://www.linkedin.com/in/pedro-gustavo-0465142b1/)

Mais do que utilizar ferramentas de inteligência artificial, o objetivo deste projeto é entender a matemática, a lógica e a arquitetura que existem por trás delas.
