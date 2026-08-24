# Sistema de Manutenção Prescritiva

Sistema inteligente desenvolvido para diagnóstico e prescrição de reparos em equipamentos industriais. A aplicação recebe dados de sensores de vibração e temperatura, identifica potenciais falhas por similaridade estatística (k-NN) e gera instruções de correção em tempo real utilizando IA Generativa (RAG com Llama 3 e ChromaDB) baseada nos manuais técnicos da planta.

---

## 💻 Tecnologias
- **Python 3.10+**
- **FastAPI** (Backend / API REST)
- **Streamlit** (Frontend / Dashboard Interativo)
- **Scikit-Learn** (Algoritmo k-NN de Similaridade)
- **ChromaDB & LangChain** (Banco Vetorial e Pipeline RAG)
- **Ollama / Llama 3** (LLM Local para Geração Prescritiva)

---

## 🚀 Como Executar

### 1. Pré-requisitos
Certifique-se de ter o **Ollama** instalado e rodando com o modelo Llama 3:
```
ollama pull llama3
ollama serve
```

### 2. Instalação e Configuração
Clone o repositório, crie o ambiente virtual e instale as dependências:
```
git clone [https://github.com/gf-nunes/case_fiesc.git](https://github.com/gf-nunes/case_fiesc.git)
cd case_fiesc

python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Executando o Backend (FastAPI)
Em um terminal, inicie o servidor da API na porta 8080:
```
uvicorn api:app --reload --port 8080
```
Documentação Swagger disponível em: http://127.0.0.1:8080/docs


### 4. Executando o Frontend (Streamlit)
Em outro terminal (com o ambiente virtual ativo), inicie o painel visual:
```
streamlit run app.py
```
Acesse o dashboard no navegador em: http://localhost:8501






