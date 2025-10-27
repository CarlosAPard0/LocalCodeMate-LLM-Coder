import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# --- Configuración de Archivos ---
# Base de datos de problemas resueltos (fuente de contexto a vectorizar)
DB_FILE = "/root/workspace-ieeextreme/data/db_csacademy.json"
# Ruta de guardado del índice vectorial FAISS
FAISS_INDEX_PATH = "/root/workspace-ieeextreme/data/embeddings/faiss_index.bin"
# Ruta de guardado de los metadatos (título, enunciado, solución)
METADATA_PATH = "/root/workspace-ieeextreme/data/embeddings/metadata.json"
# Modelo de embeddings eficiente para enunciados de texto
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2" 

def create_embeddings_and_index():
    """Carga los problemas resueltos, genera embeddings de los enunciados y crea el índice FAISS."""
    
    print(f"Cargando modelo de embeddings: {EMBEDDING_MODEL}")
    # Cargar el modelo de Sentence Transformers (solo CPU, es rápido)
    try:
        # Se asume que faiss-cpu ya está instalado permanentemente en el Dockerfile
        # y que sentence-transformers también lo está.
        model = SentenceTransformer(EMBEDDING_MODEL)
    except Exception as e:
        print(f"ERROR: No se pudo cargar el modelo SentenceTransformer. {e}")
        return

    # 1. Cargar la base de datos JSON
    if not os.path.exists(DB_FILE):
        print(f"ERROR: Base de datos no encontrada en {DB_FILE}.")
        print("Asegúrate de que el archivo cs_academydb.json exista en la carpeta data/")
        return

    with open(DB_FILE, 'r', encoding='utf-8') as f:
        try:
            db_data = json.load(f)
        except json.JSONDecodeError:
            print(f"ERROR: El archivo {DB_FILE} no es un JSON válido o está mal formateado.")
            return

    print(f"Base de datos cargada con {len(db_data)} problemas.")

    # 2. Extraer los enunciados (statements) y preparar la metadata
    statements = []
    metadata = []
    
    for i, item in enumerate(db_data):
        # Usamos solo el 'statement' para generar el vector
        statements.append(item["statement"])
        
        # Guardamos la información que el LLM necesitará recuperar
        metadata.append({
            "id": i, 
            "title": item["title"], 
            "solution": item["solution"], 
            "statement": item["statement"],
            # Puedes agregar otros campos si son relevantes para la recuperación
        })

    # 3. Generar Embeddings
    print("Generando embeddings para los enunciados (statements)...")
    # Generar embeddings de todos los enunciados. convert_to_numpy=True asegura el formato correcto para FAISS.
    embeddings = model.encode(statements, convert_to_numpy=True, show_progress_bar=True)
    embeddings = embeddings.astype('float32') # FAISS generalmente requiere float32
    d = embeddings.shape[1] # Dimensión del vector (e.g., 384 para MiniLM)

    # 4. Crear y guardar el índice FAISS
    print(f"Creando índice FAISS con dimensión {d}...")
    # IndexFlatL2 es simple y eficiente para esta escala.
    index = faiss.IndexFlatL2(d)
    index.add(embeddings) # Añadir los vectores al índice

    # 5. Guardar el índice FAISS y los metadatos
    os.makedirs(os.path.dirname(FAISS_INDEX_PATH), exist_ok=True)
    
    # Guardar el índice vectorial
    faiss.write_index(index, FAISS_INDEX_PATH)
    print(f"Índice FAISS guardado en: {FAISS_INDEX_PATH}")
    
    # Guardar los metadatos (necesarios para buscar el título/solución dado un índice)
    with open(METADATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    print(f"Metadatos guardados en: {METADATA_PATH}")

    print("Proceso de creación de embeddings completado exitosamente.")


if __name__ == "__main__":
    create_embeddings_and_index()


