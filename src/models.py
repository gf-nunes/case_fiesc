from pydantic import BaseModel, ConfigDict

class SensorEvent(BaseModel):
    model_config = ConfigDict(extra="allow")

class PrescriptiveResponse(BaseModel):
    tipo_de_defeito: str
    quantidade_ocorrencias: int
    frequencia_ocorrencias: float
    instrucoes_solucao: str