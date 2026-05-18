import os
import sys
from dotenv import load_dotenv
from langchain_postgres import PGVector

# Carregar variáveis de ambiente
load_dotenv()

def get_embeddings():
    """
    Inicializa o modelo de embeddings correto baseado no PROVIDER ativo.
    """
    provider = os.getenv("PROVIDER", "gemini").lower()
    if provider not in ["gemini", "openai"]:
        print(f"Erro: Provedor inválido '{provider}' em src/search.py.")
        sys.exit(1)

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Erro: GEMINI_API_KEY não configurada no arquivo .env.")
            sys.exit(1)
        os.environ["GOOGLE_API_KEY"] = api_key
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        model_name = os.getenv("GEMINI_EMBEDDING_MODEL", "models/embedding-001")
        return GoogleGenerativeAIEmbeddings(model=model_name)
    else:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Erro: OPENAI_API_KEY não configurada no arquivo .env.")
            sys.exit(1)
        os.environ["OPENAI_API_KEY"] = api_key
        from langchain_openai import OpenAIEmbeddings
        model_name = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        return OpenAIEmbeddings(model=model_name)

def get_vector_store():
    """
    Inicializa e retorna o vetor store PGVector.
    """
    connection_string = os.getenv("DATABASE_URL", "postgresql+psycopg://langchain:langchain@localhost:6024/langchain")
    collection_name = "pdf_documents"
    embeddings = get_embeddings()
    
    return PGVector(
        embeddings=embeddings,
        collection_name=collection_name,
        connection=connection_string,
        use_jsonb=True,
    )

def search_documents(query: str, k: int = 10):
    """
    Realiza busca por similaridade retornando até K resultados com scores.
    """
    vector_store = get_vector_store()
    # Executa a busca de similaridade retornando documentos e seus respectivos scores
    results = vector_store.similarity_search_with_score(query, k=k)
    return results

if __name__ == "__main__":
    # Teste rápido se executado diretamente
    if len(sys.argv) > 1:
        query_text = " ".join(sys.argv[1:])
        print(f"Buscando por: '{query_text}'...")
        res = search_documents(query_text, k=10)
        print(f"Encontrados {len(res)} resultados:")
        for i, (doc, score) in enumerate(res, 1):
            print(f"\n[{i}] Score: {score:.4f}")
            print(f"Conteúdo: {doc.page_content[:150]}...")
    else:
        print("Uso: python src/search.py <pergunta de teste>")
