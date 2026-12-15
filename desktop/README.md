# Cliente de Escritorio — TurnoFlow

Punto de partida para la aplicación de escritorio (módulo de operador o tótem de autoservicio en sede Bogotá) consumiendo la API REST de TurnoFlow.

## Requisitos

- Python 3.11+
- Dependencias en `requirements.txt` (`requests`)

## Ejecución del ejemplo de consumo

1. Asegúrese de que el backend esté en ejecución (`http://127.0.0.1:8000`).
2. Instale dependencias y ejecute el script:

```bash
cd desktop
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ejemplo_consumo.py
```

Puede apuntar a un backend desplegado definiendo la variable de entorno `TURNOFLOW_API_URL`:

```bash
TURNOFLOW_API_URL=https://turnoflow-api.onrender.com python ejemplo_consumo.py
```
