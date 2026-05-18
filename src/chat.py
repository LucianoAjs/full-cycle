import os
import sys
from dotenv import load_dotenv
from search import search_documents

# Carregar variáveis de ambiente
load_dotenv()

def get_llm():
    """
    Inicializa o modelo LLM correto com base no PROVIDER ativo.
    """
    provider = os.getenv("PROVIDER", "gemini").lower()
    if provider not in ["gemini", "openai"]:
        print(f"Erro: Provedor inválido '{provider}' em src/chat.py.")
        sys.exit(1)

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Erro: GEMINI_API_KEY não configurada no arquivo .env.")
            sys.exit(1)
        os.environ["GOOGLE_API_KEY"] = api_key
        from langchain_google_genai import ChatGoogleGenerativeAI
        model_name = os.getenv("GEMINI_LLM_MODEL", "gemini-2.5-flash")
        
        # Temperatura baixa (0.0) para garantir que a LLM siga estritamente o contexto fornecido
        return ChatGoogleGenerativeAI(model=model_name, temperature=0.0)
    else:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Erro: OPENAI_API_KEY não configurada no arquivo .env.")
            sys.exit(1)
        os.environ["OPENAI_API_KEY"] = api_key
        from langchain_openai import ChatOpenAI
        model_name = os.getenv("OPENAI_LLM_MODEL", "gpt-4o-mini")
        
        # Temperatura 0.0 para garantir máxima fidelidade
        return ChatOpenAI(model=model_name, temperature=0.0)

def main():
    print("======================================================================")
    print("    BEM-VINDO AO ASSISTENTE DE BUSCA SEMÂNTICA - SUPERTECH IABRAZIL")
    print("    Digite 'sair', 'exit' ou 'quit' para encerrar o chat.")
    print("======================================================================")

    # Testar inicialização do LLM antes de entrar no loop
    try:
        llm = get_llm()
        provider = os.getenv("PROVIDER", "gemini")
        model = os.getenv("GEMINI_LLM_MODEL" if provider == "gemini" else "OPENAI_LLM_MODEL")
        print(f"LLM inicializada com sucesso usando o provedor [{provider}] e modelo [{model}].\n")
    except Exception as e:
        print(f"Erro ao inicializar a LLM. Verifique suas chaves no .env: {e}")
        sys.exit(1)

    # Loop de conversação
    while True:
        try:
            print("Faça sua pergunta:")
            pergunta = input("PERGUNTA: ")
            
            # Condição de saída
            if pergunta.strip().lower() in ["sair", "exit", "quit"]:
                print("Encerrando chat. Obrigado!")
                break

            if not pergunta.strip():
                print("Por favor, digite uma pergunta válida.\n")
                continue

            # 1. Buscar os 10 resultados mais relevantes no banco vetorial
            try:
                search_results = search_documents(pergunta, k=10)
            except Exception as e:
                print(f"Erro ao consultar o banco vetorial: {e}\n")
                continue

            # 2. Concatenar o conteúdo dos resultados
            context_list = []
            for doc, score in search_results:
                context_list.append(doc.page_content)
            
            contexto = "\n\n---\n\n".join(context_list)

            # 3. Montar o Prompt Estrito
            prompt = f"""CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""

            # 4. Chamar a LLM e exibir a resposta
            response = llm.invoke(prompt)
            resposta = response.content.strip()
            
            print(f"RESPOSTA: {resposta}")
            print("-" * 70 + "\n")

        except KeyboardInterrupt:
            print("\nEncerrando chat de forma abrupta. Até logo!")
            break
        except Exception as e:
            print(f"Ocorreu um erro no processamento da resposta: {e}\n")

if __name__ == "__main__":
    main()
