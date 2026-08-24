import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

class PrescriptiveRAG:
    def __init__(self, persist_directory: str):
        self.persist_directory = persist_directory
        os.makedirs(self.persist_directory, exist_ok=True)

        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vector_store = Chroma(
            collection_name="fault_manuals",
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )

    def ingest_document(self, file_path: str, fault_type: str):
        clean_fault_type = str(fault_type).strip().lower()
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        chunks = self.text_splitter.split_documents(documents)

        for chunk in chunks:
            chunk.metadata["fault_type"] = clean_fault_type

        self.vector_store.add_documents(chunks)

    def has_document(self, fault_type: str) -> bool:
        clean_fault_type = str(fault_type).strip().lower()
        results = self.vector_store.get(where={"fault_type": clean_fault_type})
        return len(results.get("ids", [])) > 0

    def get_instructions(self, fault_name: str, llm_client) -> str:
        clean_fault_name = str(fault_name).strip().lower()

        if not self.has_document(clean_fault_name):
            return f"Ainda não existe documentação para o defeito '{clean_fault_name}'. Sugere-se ao usuário registrar um novo documento para este defeito."

        resultados = self.vector_store.similarity_search(
            query=f"Como corrigir o defeito {clean_fault_name}",
            k=4,
            filter={"fault_type": clean_fault_name}
        )

        contexto = "\n\n".join([doc.page_content for doc in resultados])
        prompt = (
            f"Você é um especialista em manutenção industrial.\n"
            f"Baseado exclusivamente no manual técnico a seguir, apresente o passo a passo para corrigir o defeito '{clean_fault_name}'.\n\n"
            f"Manual:\n{contexto}"
        )

        resposta_ia = llm_client.invoke(prompt)
        return resposta_ia.content