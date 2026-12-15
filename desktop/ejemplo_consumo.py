"""Ejemplo de consumo de la API TurnoFlow desde un cliente de escritorio en Python."""

import os
import sys
import uuid

import requests

BASE_URL = os.getenv("TURNOFLOW_API_URL", "http://127.0.0.1:8000").rstrip("/")


def main() -> int:
    session = requests.Session()
    timeout = 10

    print(f"Conectando con TurnoFlow API en: {BASE_URL}")
    health_resp = session.get(f"{BASE_URL}/health", timeout=timeout)
    health_resp.raise_for_status()
    print("Estado /health:", health_resp.json())

    # 1. Registrar un usuario temporal de demostración o autenticarlo
    sufijo = uuid.uuid4().hex[:8]
    correo_demo = f"desktop.{sufijo}@turnoflow.co"
    password_demo = "Desktop123!"

    reg_resp = session.post(
        f"{BASE_URL}/api/v1/auth/register",
        json={
            "nombre_completo": f"Usuario Escritorio {sufijo}",
            "documento_identidad": f"DOC{sufijo}",
            "correo": correo_demo,
            "telefono": "+57 3000000000",
            "password": password_demo,
        },
        timeout=timeout,
    )
    reg_resp.raise_for_status()
    token = reg_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"Usuario autenticado: {correo_demo}")

    # 2. Consultar servicios activos
    srv_resp = session.get(
        f"{BASE_URL}/api/v1/servicios",
        params={"solo_activos": "true"},
        timeout=timeout,
    )
    srv_resp.raise_for_status()
    servicios = srv_resp.json()
    print(f"Servicios activos encontrados: {len(servicios)}")

    if not servicios:
        print("No hay servicios cargados todavía. Ejecute database/seed.sql o cree uno como admin.")
        return 0

    # 3. Solicitar un turno para el primer servicio disponible
    primer_servicio = servicios[0]
    turno_resp = session.post(
        f"{BASE_URL}/api/v1/turnos",
        headers=headers,
        json={
            "servicio_id": primer_servicio["id"],
            "prioridad": "normal",
            "observaciones": "Turno solicitado desde cliente desktop.",
        },
        timeout=timeout,
    )
    turno_resp.raise_for_status()
    turno = turno_resp.json()
    print("Turno generado:", turno["codigo_turno"], "| Estado:", turno["estado"])

    # 4. Consultar tablero público de cola
    cola_resp = session.get(f"{BASE_URL}/api/v1/turnos/cola", timeout=timeout)
    cola_resp.raise_for_status()
    print(f"Turnos en cola pública: {len(cola_resp.json())}")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except requests.RequestException as exc:
        print(f"Error de comunicación con la API: {exc}", file=sys.stderr)
        raise SystemExit(1)
