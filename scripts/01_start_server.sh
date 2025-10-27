#!/bin/bash

# --- Configuración del Servidor vLLM ---

# Directorio base del modelo descargado.
MODEL_PATH="/root/workspace-ieeextreme/models/deepseek-coder-v2-lite-instruct"

# Directorio de caché de transformers para evitar re-descargas
# Esto asegura que PyTorch y Hugging Face encuentren los archivos internos rápidamente.
export TRANSFORMERS_CACHE=${MODEL_PATH}/cache

# CRUCIAL: Añadir explícitamente las rutas de las librerías de CUDA.
# Esto es necesario para que procesos en segundo plano (nohup) encuentren los drivers de la GPU.
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/cuda/lib64:/usr/local/lib

# Puerto para acceder al servidor (usado por el script de Python)
SERVER_PORT=8000

# Verificar si el directorio del modelo existe
if [ ! -d "$MODEL_PATH" ]; then
    echo "ERROR: Directorio del modelo no encontrado en: $MODEL_PATH"
    echo "Asegúrate de ejecutar primero '01_setup_model.sh' y de estar en el directorio raíz del proyecto."
    exit 1
fi

echo "--- Iniciando Servidor vLLM para DeepSeek-Coder-V2-Lite-Instruct en SEGUNDO PLANO ---"
echo "El servidor estará disponible en http://0.0.0.0:${SERVER_PORT}"

# Comando vLLM para iniciar el servidor API (Compatible con OpenAI)
# Usamos 'nohup' y '&' para que se ejecute en segundo plano y no se detenga
# si cierras la sesión.

# Corregido: Llamamos al binario de Python directamente y añadimos la ruta del sitio-paquete
# al PYTHONPATH para asegurar que vllm sea encontrado.
export PYTHONPATH=$PYTHONPATH:/opt/conda/lib/python3.10/site-packages/

nohup python3 -m vllm.entrypoints.api_server \
    --model ${MODEL_PATH} \
    --dtype float16 \
    --port ${SERVER_PORT} \
    --host 0.0.0.0 \
    --max-model-len 128000 \
    --tensor-parallel-size 1 \
    --trust-remote-code \
    --enforce-eager > server_output.log 2>&1 &

# Capturar el PID del proceso en segundo plano
SERVER_PID=$!

echo "Servidor iniciado en segundo plano. PID: ${SERVER_PID}"
echo "La salida se guarda en: server_output.log"
echo "Puedes usar 'tail -f server_output.log' para ver el estado y el consumo de GPU."
echo "Para detener el servidor, usa: 'kill ${SERVER_PID}'"