import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def create_sample_pdf(filename="document.pdf"):
    print(f"Gerando PDF de teste: {filename}...")
    
    # Criar documento PDF
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Carregar estilos padrão
    styles = getSampleStyleSheet()
    
    # Customizar estilos com cores e tipografia premium
    title_style = ParagraphStyle(
        name="PremiumTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#1A365D"),  # Azul escuro elegante
        alignment=0,  # Alinhamento à esquerda
        spaceAfter=20
    )
    
    heading_style = ParagraphStyle(
        name="PremiumHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#2B6CB0"),  # Azul intermediário
        spaceBefore=15,
        spaceAfter=10
    )
    
    body_style = ParagraphStyle(
        name="PremiumBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#2D3748"),  # Cinza escuro premium
        spaceAfter=12
    )
    
    story = []
    
    # 1. Título Principal
    story.append(Paragraph("Relatório Anual Corporativo: SuperTechIABrazil", title_style))
    story.append(Spacer(1, 15))
    
    # 2. Seção de Visão Geral
    story.append(Paragraph("1. Visão Geral da Empresa", heading_style))
    story.append(Paragraph(
        "A SuperTechIABrazil é uma empresa líder em engenharia de software e inteligência artificial de ponta, "
        "com operações consolidadas em todo o território nacional. Fundada em 2022 por pesquisadores e engenheiros sêniores, "
        "a empresa especializou-se no desenvolvimento de soluções corporativas de missão crítica que integram Large Language "
        "Models (LLMs) com bancos de dados relacionais e tecnologias de busca semântica em tempo real.",
        body_style
    ))
    
    # 3. Seção Financeira (Fato principal)
    story.append(Paragraph("2. Desempenho Financeiro e Faturamento", heading_style))
    story.append(Paragraph(
        "No último ano fiscal, consolidando sua forte expansão de mercado e aquisição de novos clientes estratégicos nas áreas "
        "de finanças e tecnologia, o faturamento da Empresa SuperTechIABrazil foi de exatamente 10 milhões de reais.",
        body_style
    ))
    story.append(Paragraph(
        "Esse crescimento representou um aumento de 45% em relação ao período anterior, impulsionado majoritariamente "
        "por contratos de consultoria em inteligência artificial generativa e implementação de pipelines corporativos de RAG "
        "(Retrieval-Augmented Generation).",
        body_style
    ))
    
    # 4. Seção Tecnológica
    story.append(Paragraph("3. Pilha de Tecnologia e Engenharia", heading_style))
    story.append(Paragraph(
        "Para atingir altos padrões de desempenho e confiabilidade, a equipe de engenharia da SuperTechIABrazil adota um "
        "stack tecnológico moderno focado em Python, LangChain, PostgreSQL (com extensão pgVector), Docker, Kubernetes, "
        "e provedores de nuvem líderes de mercado. A arquitetura de nossos sistemas visa resiliência, latência extremamente baixa "
        "e acurácia na recuperação de informações críticas.",
        body_style
    ))
    
    # Construir o documento
    doc.build(story)
    print(f"PDF criado com sucesso no caminho: {os.path.abspath(filename)}")

if __name__ == "__main__":
    create_sample_pdf()
