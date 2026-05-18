import os
import sys
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_postgres import PGVector
import psycopg

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

# Validar e configurar o provedor
provider = os.getenv("PROVIDER", "gemini").lower()
if provider not in ["gemini", "openai"]:
    print(f"Erro: Provedor inválido '{provider}'. Escolha 'gemini' ou 'openai' no .env.")
    sys.exit(1)

# Configurar embeddings dependendo do provedor
if provider == "gemini":
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Erro: GEMINI_API_KEY não configurada no arquivo .env.")
        sys.exit(1)
    # A biblioteca langchain-google-genai requer a variável GOOGLE_API_KEY
    os.environ["GOOGLE_API_KEY"] = api_key
    from langchain_google_genai import GoogleGenerativeAIEmbeddings
    model_name = os.getenv("GEMINI_EMBEDDING_MODEL", "models/embedding-001")
    embeddings = GoogleGenerativeAIEmbeddings(model=model_name)
    print(f"[Gemini] Utilizando modelo de embeddings: {model_name}")
else:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Erro: OPENAI_API_KEY não configurada no arquivo .env.")
        sys.exit(1)
    os.environ["OPENAI_API_KEY"] = api_key
    from langchain_openai import OpenAIEmbeddings
    model_name = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    embeddings = OpenAIEmbeddings(model=model_name)
    print(f"[OpenAI] Utilizando modelo de embeddings: {model_name}")

# Parâmetros de conexão
connection_string = os.getenv("DATABASE_URL", "postgresql+psycopg://langchain:langchain@localhost:6024/langchain")
collection_name = "pdf_documents"

def clear_existing_data(connection_str):
    """
    Limpa os registros anteriores para tornar o processo de ingestão idempotente
    e evitar chunks duplicados em múltiplas execuções.
    """
    print("Limpando banco de dados antes da ingestão para evitar duplicidade de chunks...")
    try:
        # O psycopg3 aceita strings de conexão no formato postgresql:// (sem o sufixo +psycopg)
        uri = connection_str.replace("postgresql+psycopg://", "postgresql://")
        with psycopg.connect(uri) as conn:
            with conn.cursor() as cur:
                # Verificar se a tabela langchain_pg_embedding existe
                cur.execute("SELECT exists(SELECT * FROM information_schema.tables WHERE table_name='langchain_pg_embedding');")
                exists = cur.fetchone()[0]
                if exists:
                    cur.execute("TRUNCATE TABLE langchain_pg_embedding CASCADE;")
                    conn.commit()
                    print("Tabela 'langchain_pg_embedding' limpa com sucesso.")
                else:
                    print("Tabela 'langchain_pg_embedding' não encontrada. Será criada pelo LangChain.")
    except Exception as e:
        print(f"Aviso ao limpar o banco (pode ser ignorado na primeira execução): {e}")

def main():
    pdf_path = "document.pdf"
    if not os.path.exists(pdf_path):
        print(f"Erro: O arquivo '{pdf_path}' não foi encontrado na raiz do projeto.")
        sys.exit(1)

    print(f"Carregando o PDF: {pdf_path}...")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    print(f"PDF carregado. Páginas encontradas: {len(documents)}")

    print("Dividindo o documento em chunks de 1000 caracteres (com overlap de 150)...")
    # Fatiamento conforme requisitos: chunks de 1000 com overlap de 150
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        length_function=len
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Total de {len(chunks)} chunks gerados.")

    # Limpeza para garantir idempotência
    clear_existing_data(connection_string)

    print("Iniciando vetorização e persistência no PostgreSQL (pgVector)...")
    try:
        vector_store = PGVector(
            embeddings=embeddings,
            collection_name=collection_name,
            connection=connection_string,
            use_jsonb=True,
        )
        vector_store.add_documents(chunks)
        print("Ingestão finalizada! Todos os vetores foram salvos com sucesso no PostgreSQL.")
    except Exception as e:
        print(f"Erro ao persistir os dados no banco de dados vetorial: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
