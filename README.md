# Ingestão e Busca Semântica com LangChain e Postgres (pgVector)

Este repositório contém a solução do desafio técnico para o **MBA em Engenharia de Software com IA**. O objetivo do projeto é construir um pipeline inteligente capaz de:

1. **Ingestão:** Ler um documento PDF (`document.pdf`), fatiá-lo em blocos (chunks), vetorizar cada fragmento e salvá-los em um banco de dados PostgreSQL com suporte à extensão **pgVector**.
2. **Busca e Chat CLI:** Permitir que o usuário faça perguntas através de uma interface interativa de terminal (CLI), realizando buscas semânticas de alta relevância (com os 10 resultados mais próximos) e respondendo-as estritamente com base no contexto do documento, sem alucinações ou conhecimento externo.

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3.12
- **Framework de IA:** LangChain
- **Banco de Dados:** PostgreSQL com a extensão `pgvector` (através da imagem `pgvector/pgvector:pg16`)
- **Provedores de Modelos suportados:**
  - **Google Gemini** (Embeddings: `models/embedding-001` | LLM: `gemini-2.5-flash`)
  - **OpenAI** (Embeddings: `text-embedding-3-small` | LLM: `gpt-4o-mini`)
- **Orquestração de Container:** Docker & Docker Compose
- **Geração de PDF:** ReportLab (utilitário para gerar o PDF oficial de testes)

---

## 📂 Estrutura do Projeto

```text
├── docker-compose.yml     # Configuração do PostgreSQL + pgvector
├── requirements.txt       # Dependências do projeto fixadas
├── .env.example           # Template de variáveis de ambiente
├── .env                   # Arquivo local com chaves de API
├── generate_pdf.py        # Utilitário para gerar o document.pdf oficial de testes
├── document.pdf           # PDF contendo dados da Empresa SuperTechIABrazil (gerado automaticamente)
├── src/
│   ├── ingest.py          # Script de processamento e inserção dos vetores no banco
│   ├── search.py          # Módulo de busca semântica no banco de dados (k=10)
│   └── chat.py            # CLI interativa para perguntas e respostas de contexto estrito
└── README.md              # Instruções completas de execução (este arquivo)
```

---

## 🚀 Como Executar o Projeto

Siga os passos abaixo na ordem recomendada para configurar e rodar o projeto localmente:

### 1. Criar e Ativar o Ambiente Virtual (`venv`)

No seu terminal, execute:

```bash
# Criar o venv
python3 -m venv venv

# Ativar o venv
source venv/bin/activate
```

*(Nota: Se o sistema não possuir o pip instalado internamente para venv, o projeto inicializará a instalação local automaticamente).*

### 2. Instalar as Dependências

```bash
pip install -r requirements.txt
```

### 3. Subir o Banco de Dados com Docker

Suba o container do banco de dados no modo em segundo plano (*detached*):

```bash
docker compose up -d
```

> [!NOTE]  
> **Ajuste de Porta:** Para evitar conflitos de porta caso você já tenha um serviço de PostgreSQL rodando na porta padrão do seu host (`5432`), este projeto está mapeado para expor a porta **`6024`** no host. A string de conexão no `.env` já aponta para essa porta ajustada.

### 4. Configurar as Variáveis de Ambiente

Crie o arquivo `.env` a partir do template:

```bash
cp .env.example .env
```

Abra o arquivo `.env` no seu editor e preencha as variáveis:
- Configure a chave de API de acordo com o provedor que deseja utilizar (`gemini` ou `openai`).
- Defina `PROVIDER=gemini` ou `PROVIDER=openai` para selecionar o provedor ativo.

Exemplo de configuração para o Gemini (recomendado):
```env
PROVIDER=gemini
GEMINI_API_KEY=AIzaSy...SuaChaveDoGeminiAqui
```

### 5. Gerar o PDF de Testes

Criamos um utilitário exclusivo (`generate_pdf.py`) para gerar automaticamente o arquivo `document.pdf` com informações precisas e faturamentos sobre a **Empresa SuperTechIABrazil** (faturamento de exactly 10 milhões de reais). Para criá-lo, execute:

```bash
python generate_pdf.py
```

### 6. Executar a Ingestão do PDF

O script lerá o `document.pdf`, fatiará em blocos de 1000 caracteres com overlap de 150, gerará os vetores de embeddings correspondentes e salvará no banco de dados:

```bash
python src/ingest.py
```

### 7. Iniciar o Chat CLI

Inicie a CLI interativa no terminal para fazer perguntas ao assistente:

```bash
python src/chat.py
```

---

## 🎯 Exemplos de Execução no Terminal

### Pergunta Dentro do Contexto (Respondida com Sucesso)
```text
Faça sua pergunta:
PERGUNTA: Qual o faturamento da Empresa SuperTechIABrazil?
RESPOSTA: O faturamento foi de 10 milhões de reais.
----------------------------------------------------------------------
```

### Pergunta Fora do Contexto (Estritamente Bloqueada pelas Regras)
```text
Faça sua pergunta:
PERGUNTA: Quantos clientes temos em 2024?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.
----------------------------------------------------------------------
```

```text
Faça sua pergunta:
PERGUNTA: Qual é a capital da França?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.
----------------------------------------------------------------------
```

---

## 🔒 Regras de Prompt e Filtro de Contexto

O prompt configurado no arquivo `src/chat.py` garante que a LLM se atenha estritamente aos fatos explícitos no banco de dados. Caso a informação não seja recuperada pelo `similarity_search_with_score(k=10)`, o modelo é instruído de forma definitiva com temperatura `0.0` a retornar apenas a frase padrão:  
`"Não tenho informações necessárias para responder sua pergunta."`
