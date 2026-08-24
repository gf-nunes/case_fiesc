import os
import shutil
import tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from langchain_ollama import ChatOllama
from src.models import SensorEvent, PrescriptiveResponse
from src.similarity import FaultDetector
from src.vector_store import PrescriptiveRAG

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "raw", "banner.csv")
STORAGE_PATH = os.path.join(BASE_DIR, "data", "processed", "chroma")

app = FastAPI(title="Prescriptive Maintenance API")

detector = FaultDetector(csv_path=CSV_PATH)
rag = PrescriptiveRAG(persist_directory=STORAGE_PATH)

llm_client = ChatOllama(
    model="llama3",
    temperature=0
)

@app.post("/analyze", response_model=PrescriptiveResponse)
async def analyze_sensor_data(event: SensorEvent):
    try:
        event_dict = event.model_dump()
        prediction = detector.predict_fault(event_dict)
        fault_type = prediction["label"]
        stats = detector.get_statistics(fault_type)

        if not prediction["is_fault"]:
            return PrescriptiveResponse(
                tipo_de_defeito=fault_type,
                quantidade_ocorrencias=stats["quantidade_ocorrencias"],
                frequencia_ocorrencias=stats["frequencia_ocorrencias"],
                instrucoes_solucao="Estado do sistema identificado como normal, nenhuma ação de manutenção necessária."
            )

        solution_instructions = rag.get_instructions(
            fault_name=fault_type,
            llm_client=llm_client
        )

        return PrescriptiveResponse(
            tipo_de_defeito=fault_type,
            quantidade_ocorrencias=stats["quantidade_ocorrencias"],
            frequencia_ocorrencias=stats["frequencia_ocorrencias"],
            instrucoes_solucao=solution_instructions
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro interno no processamento: {str(e)}")

@app.post("/upload")
async def upload_manual(file: UploadFile = File(...), fault_type: str = Form(...)):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name

        rag.ingest_document(file_path=tmp_path, fault_type=fault_type)
        os.remove(tmp_path)

        return {"message": f"Manual para o defeito '{fault_type}' processado com sucesso!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar PDF: {str(e)}")