import os
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# --- Configuración ---
MODEL_NAME = "deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct"
OUTPUT_DIR = "models/deepseek-coder-v2-lite-instruct"

def download_and_save_model():
    """Descarga y guarda el tokenizer y el modelo en disco."""
    
    print(f"Iniciando descarga de: {MODEL_NAME}")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. Descargar y guardar el Tokenizer
    print("Guardando Tokenizer...")
    try:
        # Usamos el tokenizer de la versión Instruct (la que usarás para chatear)
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
        tokenizer.save_pretrained(OUTPUT_DIR)
        print(f"Tokenizer guardado en: {OUTPUT_DIR}")
    except Exception as e:
        print(f"ERROR: No se pudo guardar el Tokenizer. {e}")
        return

    # 2. Descargar y guardar el Modelo
    # Nota: No necesitamos cargar en la GPU ni usar bfloat16 para *solo* guardar.
    # Usamos dtype auto para minimizar el consumo de RAM durante la descarga.
    print("Guardando Pesos del Modelo (esto puede tardar)...")
    try:
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME, 
            trust_remote_code=True,
            torch_dtype=torch.bfloat16 # Especificamos bfloat16 para la calidad de inferencia
        )
        model.save_pretrained(OUTPUT_DIR)
        print(f"Modelo ({MODEL_NAME}) guardado exitosamente en: {OUTPUT_DIR}")
    except Exception as e:
        print(f"ERROR: No se pudo guardar el Modelo. Verifica tu conexión y permisos. {e}")

if __name__ == "__main__":
    # Aseguramos que la carpeta models/ exista
    os.makedirs("models", exist_ok=True)
    download_and_save_model()