import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

NON_FAULT_STATES = {'normal', 'baseline', 'teste', 'acelerando', 'motor_desligado'}

class FaultDetector:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.df = None
        self.feature_names = []
        self.scaler = StandardScaler()
        self.model = None
        self._load_and_train()

    def _load_and_train(self):
        self.df = pd.read_csv(self.csv_path)

        if 'fault' in self.df.columns:
            self.df['fault'] = self.df['fault'].astype(str).str.strip().str.lower()

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        self.feature_names = [col for col in numeric_cols if col.lower() not in ['id']]

        X = self.df[self.feature_names]
        X_scaled = self.scaler.fit_transform(X)

        self.model = NearestNeighbors(n_neighbors=1, metric='euclidean')
        self.model.fit(X_scaled)

    def predict_fault(self, event_data: dict) -> dict:
        try:
            input_vector = [float(event_data.get(col, 0.0)) for col in self.feature_names]
            df_input = pd.DataFrame([input_vector], columns=self.feature_names)
            input_scaled = self.scaler.transform(df_input)
        except Exception as e:
            raise ValueError(f"Erro ao processar atributos do evento: {e}")

        distances, indices = self.model.kneighbors(input_scaled)
        nearest_index = indices[0][0]
        label = str(self.df.iloc[nearest_index]['fault']).strip().lower()

        return {
            "label": label,
            "is_fault": label not in NON_FAULT_STATES
        }

    def get_statistics(self, fault_type: str) -> dict:
        clean_fault_type = str(fault_type).strip().lower()
        total_records = len(self.df)
        fault_occurrences = len(self.df[self.df['fault'] == clean_fault_type])
        frequency = (fault_occurrences / total_records) * 100 if total_records > 0 else 0.0

        return {
            "quantidade_ocorrencias": fault_occurrences,
            "frequencia_ocorrencias": round(frequency, 2)
        }