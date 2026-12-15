/**
 * TurnoFlow — Cliente Web de ejemplo con Fetch API.
 * Consume los endpoints del Incremento 1 contra FastAPI.
 */

let accessToken = "";

function getBaseUrl() {
  const input = document.getElementById("api-url");
  return (input ? input.value : "http://127.0.0.1:8000").replace(/\/+$/, "");
}

async function apiRequest(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`;
  }

  const response = await fetch(`${getBaseUrl()}${path}`, {
    ...options,
    headers,
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || `Error HTTP ${response.status}`);
  }
  return payload;
}

async function verificarSalud() {
  const out = document.getElementById("health-output");
  try {
    const data = await apiRequest("/health");
    out.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    out.textContent = `Error: ${err.message}`;
  }
}

async function iniciarSesion() {
  const correo = document.getElementById("login-email").value.trim();
  const password = document.getElementById("login-password").value;
  const out = document.getElementById("auth-output");

  try {
    const data = await apiRequest("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({ correo, password }),
    });
    accessToken = data.access_token;
    out.textContent = JSON.stringify(
      {
        usuario: data.usuario.nombre_completo,
        rol: data.usuario.rol,
        expires_in: data.expires_in,
      },
      null,
      2
    );
  } catch (err) {
    out.textContent = `Error: ${err.message}`;
  }
}

async function cargarServicios() {
  const select = document.getElementById("servicio-select");
  const out = document.getElementById("turno-output");
  try {
    const servicios = await apiRequest("/api/v1/servicios?solo_activos=true");
    select.innerHTML = "";
    servicios.forEach((srv) => {
      const opt = document.createElement("option");
      opt.value = srv.id;
      opt.textContent = `${srv.codigo} - ${srv.nombre} (${srv.modulo_atencion || "Sede"})`;
      select.appendChild(opt);
    });
    out.textContent = `Servicios cargados: ${servicios.length}`;
  } catch (err) {
    out.textContent = `Error: ${err.message}`;
  }
}

async function solicitarTurno() {
  const servicioId = Number(document.getElementById("servicio-select").value);
  const prioridad = document.getElementById("prioridad-select").value;
  const out = document.getElementById("turno-output");

  if (!accessToken) {
    out.textContent = "Debe iniciar sesión antes de solicitar un turno.";
    return;
  }
  if (!servicioId) {
    out.textContent = "Cargue y seleccione un servicio primero.";
    return;
  }

  try {
    const turno = await apiRequest("/api/v1/turnos", {
      method: "POST",
      body: JSON.stringify({
        servicio_id: servicioId,
        prioridad,
      }),
    });
    out.textContent = JSON.stringify(turno, null, 2);
    await actualizarCola();
  } catch (err) {
    out.textContent = `Error: ${err.message}`;
  }
}

async function actualizarCola() {
  const lista = document.getElementById("cola-lista");
  try {
    const cola = await apiRequest("/api/v1/turnos/cola");
    lista.innerHTML = "";
    if (cola.length === 0) {
      const li = document.createElement("li");
      li.textContent = "No hay turnos activos en cola.";
      lista.appendChild(li);
      return;
    }
    cola.forEach((item) => {
      const li = document.createElement("li");
      li.textContent = `${item.codigo_turno} | ${item.estado} | ${item.prioridad} | ${item.servicio_nombre || item.servicio_codigo}`;
      lista.appendChild(li);
    });
  } catch (err) {
    lista.innerHTML = `<li>Error: ${err.message}</li>`;
  }
}

document.getElementById("btn-health")?.addEventListener("click", verificarSalud);
document.getElementById("btn-login")?.addEventListener("click", iniciarSesion);
document.getElementById("btn-servicios")?.addEventListener("click", cargarServicios);
document.getElementById("btn-crear-turno")?.addEventListener("click", solicitarTurno);
document.getElementById("btn-cola")?.addEventListener("click", actualizarCola);
