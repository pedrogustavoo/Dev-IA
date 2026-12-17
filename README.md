# Dev IA — RAG com Python e Ollama

A Dev IA responde a perguntas pelo terminal ou pelo Telegram. Para cada pergunta, ela procura um trecho relevante em um PDF e envia esse contexto ao Llama 3.2 junto com o histórico da conversa.

Desenvolvi o projeto para entender como um sistema de **geração aumentada por recuperação (RAG)** seleciona informações. Implementei o cálculo da similaridade cosseno em Python para acompanhar a comparação entre o vetor da pergunta e os vetores do documento.

> [!IMPORTANT]
> A versão atual tem dois problemas de indentação em `chunks.py`. Ela refaz a indexação a cada pergunta e só inclui o texto da última página do PDF. Para experimentar o fluxo completo, veja [Como corrigir e testar a indexação](#como-corrigir-e-testar-a-indexação).

## Como executar no terminal

Use Python com `pip` e instale o [Ollama](https://ollama.com/download). Abra o terminal na pasta dos arquivos Python. O código procura o PDF e os arquivos JSON no diretório de execução.

### 1. Crie um ambiente virtual (opcional, mas recomendado)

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

### 2. Instale as dependências

```bash
python -m pip install ollama pymupdf langchain-text-splitters
```

Os módulos `json` e `math` já fazem parte da biblioteca padrão do Python.

### 3. Baixe os modelos do Ollama

```bash
ollama pull qwen3-embedding:0.6b
ollama pull llama3.2
```

Mantenha o Ollama em execução. Se necessário, inicie o serviço em outro terminal com `ollama serve`. Após instalar as dependências e baixar os modelos, a aplicação pode funcionar localmente sem uma chave de API externa.

### 4. Adicione o PDF e inicie a conversa

Coloque um PDF próprio ou autorizado, com texto selecionável, na pasta do projeto. Salve-o como `Linguagem C.pdf` ou ajuste o caminho em `criar_chunks()`.

```bash
python modelo.py
```

Experimente perguntar `O que é printf em C?` e digite `sair` para encerrar.

A primeira pergunta inicia a indexação automaticamente quando a base está ausente, vazia ou contém JSON inválido. O comando `python chunks.py` sozinho apenas carrega as definições do módulo. A chamada que inicia o fluxo é `chunks.checar(pergunta)`, em `modelo.py`.

## Como corrigir e testar a indexação

Em `checar()`, mantenha a criação da base e a verificação do retorno dentro de `if not dados`. A busca fica fora desse bloco para atender também à primeira pergunta.

```python
def checar(pergunta):
    try:
        with open("conhecimentos.json", "r", encoding="utf-8") as file:
            dados = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        dados = []

    if not dados:
        print("Criando base de conhecimento...")
        if not criar_chunks():
            return None

    return similiaridade.buscar_semelhanca(pergunta)
```

Em `criar_chunks()`, substitua o trecho que vai da abertura do PDF até `pdf.close()` pelo bloco abaixo, dentro da função. Assim, cada página contribui para o texto acumulado. Mantenha a divisão em chunks e o retorno de `embeddings.criar_embeddings(chunks_final)` depois do bloco.

```python
    text = ""
    with pymupdf.open("Linguagem C.pdf") as pdf:
        for pagina in pdf:
            conteudo = pagina.get_text()
            if conteudo:
                text += conteudo + "\n\n"
```

**Teste com duas perguntas após os ajustes**

1. Renomeie o arquivo `conhecimentos.json` anterior para `conhecimentos.bak.json`. Isso preserva a cópia antiga e força a criação de uma base completa.
2. Execute `python modelo.py` e pergunte sobre um assunto das primeiras páginas. Confira se a mensagem de criação aparece e se o novo JSON inclui texto do começo do PDF.
3. Faça outra pergunta. A mensagem de criação deve aparecer só na primeira consulta e a data de modificação do JSON deve permanecer igual na segunda.

Depois desses ajustes, repita a renomeação da base sempre que trocar o PDF, o modelo de embeddings ou a estratégia de divisão. O programa ainda não detecta essas mudanças sozinho.

## Como usar pelo Telegram

Com a configuração do terminal pronta, instale as dependências adicionais.

```bash
python -m pip install python-telegram-bot python-dotenv
```

Crie um arquivo `.env` ao lado de `bot.py` e substitua os exemplos pelo token do bot e pelo seu ID numérico de usuário.

```dotenv
TELEGRAM_TOKEN=seu_token_aqui
TELEGRAM_USER=123456789
```

Para autorizar mais de um usuário, separe os IDs por vírgulas. A lista vazia impede o envio de perguntas ao modelo. O comando `/start` exibe a saudação mesmo para quem está fora da lista.

```bash
python bot.py
```

Mantenha o processo e o Ollama ativos. Abra a conversa com o bot e envie uma pergunta. O Telegram requer internet e as mensagens passam pelo serviço, mesmo com os modelos rodando localmente.

> [!WARNING]
> O bot compartilha um único histórico entre os usuários autorizados. As mensagens de uma pessoa podem entrar no contexto das respostas de outra. Para uso individual, configure apenas o seu ID.

## Como a busca funciona

O PyMuPDF extrai o texto. O `RecursiveCharacterTextSplitter` usa parágrafos, linhas, espaços e caracteres como separadores, com limite de 1.000 caracteres por trecho e sobreposição configurada em 200. O Qwen3 Embedding gera um vetor para cada trecho. O arquivo `conhecimentos.json` guarda os pares de texto e vetor.

```mermaid
flowchart TD
    A[Pergunta] --> B[Embedding da pergunta]
    B --> C[Similaridade cosseno]
    K[conhecimentos.json] --> C
    C --> D{Maior score pelo menos 0,5?}
    D -->|Sim| E[Texto do melhor trecho]
    D -->|Não| F[Busca retorna None]
    E --> G[Construção do prompt]
    F --> G
    H[Histórico] --> G
    G --> I[Llama 3.2]
    I --> J[Resposta e atualização do histórico]
```

A função `buscar_semelhanca()` lê o JSON a cada chamada. Assim, a busca já consegue consultar a base gravada durante a primeira pergunta. A função `calcular_e_comparar()` calcula a similaridade entre o vetor da pergunta e cada vetor válido da base.

$$
\operatorname{sim}(A,B)=\frac{A\cdot B}{\|A\|\|B\|}
$$

O sistema usa `max()` para selecionar um único trecho. O limiar de **0,5** é experimental e não mede a probabilidade de acerto da resposta.

### Por que o contexto pode não aparecer no terminal?

O `print(contexto)` só executa quando existe um resultado válido que atinge o limiar. Se nenhum trecho passar, a busca retorna `None` e o modelo ainda pode responder. O prompt atual inclui o valor literal `None` nesse caso.

Para ver o melhor score inclusive quando ele fica abaixo do limite, adicione esta linha em `similiaridade.py`, logo depois de calcular `melhor_chunk` e antes do teste de 0,5.

```python
print("Melhor score:", melhor_chunk["score"])
```

Se não houver resultados válidos, a função retorna antes desse ponto. Confira se o JSON contém trechos com vetores e se a norma do vetor da pergunta é diferente de zero.

## Estrutura do projeto

| Arquivo | Responsabilidade |
| --- | --- |
| `modelo.py` | Recebe a pergunta, monta o prompt e chama o Llama 3.2 |
| `bot.py` | Recebe mensagens do Telegram e encaminha perguntas autorizadas |
| `chunks.py` | Verifica a base, extrai o PDF e divide o texto |
| `embeddings.py` | Gera os vetores com Qwen3 e grava a base |
| `similiaridade.py` | Compara os vetores e recupera o trecho mais próximo |
| `historico.py` | Mantém as últimas 20 mensagens do usuário e do assistente, somadas |
| `conhecimentos.json` | Armazena os trechos e seus vetores |
| `historico.json` | Guarda as mensagens entre execuções |

## Documento de referência

Durante o desenvolvimento e os testes da Dev IA, foram utilizados trechos do seguinte livro:

- **Título:** Introdução à programação em C: Os primeiros passos de um desenvolvedor.
- **Autor:** Mauricio Aniche.
- **Editora:** Casa do Código.
- **Publicação:** 2015.
- **Link oficial:** [Casa do Código — Introdução à programação em C](https://www.casadocodigo.com.br/products/livro-introducao-c).

## Privacidade e publicação

O JSON de conhecimento inclui o texto dos trechos, além dos embeddings. Antes de publicar, confira os arquivos rastreados pelo Git e exclua do repositório o token, as conversas e os documentos sem autorização de distribuição. O `.gitignore` sugerido cobre também as cópias da base.

```gitignore
.venv/
__pycache__/
*.pyc
.env
*.pdf
historico.json
conhecimentos*.json
```

## Próximos passos

- [ ] Comparar o chunking semântico com a divisão por caracteres usando as mesmas perguntas.
- [ ] Avaliar a recuperação de vários trechos e calibrar o limiar de similaridade.
- [ ] Ajustar o prompt para sinalizar quando a busca não encontrar contexto.
- [ ] Detectar mudanças no PDF para atualizar a base automaticamente.

## Autor

Desenvolvido por **Pedro Gustavo**, técnico em eletrônica e estudante de Engenharia de Software.

- [GitHub — pedrogustavoo](https://github.com/pedrogustavoo)
- [LinkedIn — Pedro Gustavo](https://www.linkedin.com/in/pedro-gustavo-0465142b1/)
