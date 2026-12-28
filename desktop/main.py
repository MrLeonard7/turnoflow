"""TurnoFlow - Panel de Recepción, cliente de escritorio Tkinter."""
import os
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
import requests

API_URL = os.getenv('TURNOFLOW_API_URL', 'https://turnoflow-api-ie33.onrender.com').rstrip('/')

class ClienteAPI:
    def __init__(self):
        self.token = None

    def solicitar(self, metodo, ruta, **kwargs):
        headers = kwargs.pop('headers', {})
        if self.token:
            headers['Authorization'] = 'Bearer ' + self.token
        try:
            r = requests.request(metodo, API_URL + ruta, headers=headers, timeout=60, **kwargs)
            r.raise_for_status()
            return r.json() if r.content else {}
        except requests.exceptions.HTTPError as exc:
            try:
                detalle = r.json().get('detail', r.text)
            except (ValueError, AttributeError):
                detalle = r.text
            raise RuntimeError(f'HTTP {r.status_code}: {detalle}') from exc
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f'Error de conexión con {API_URL}: {exc}') from exc
        except ValueError as exc:
            raise RuntimeError('La API no devolvió JSON válido.') from exc

    def login(self, correo, password):
        respuesta = self.solicitar('POST', '/api/v1/auth/login', json={'correo': correo, 'password': password})
        token = respuesta.get('access_token') or respuesta.get('token')
        if not token:
            raise RuntimeError('La API no devolvió token de acceso.')
        self.token = token
        try:
            perfil = self.solicitar('GET', '/api/v1/auth/me')
            rol = perfil.get('rol') or perfil.get('role') or ''
            if isinstance(rol, dict):
                rol = rol.get('nombre', '')
            if str(rol).lower() not in ('admin', 'operario'):
                raise RuntimeError('El usuario no tiene permisos de recepción.')
            return perfil
        except Exception:
            self.token = None
            raise

    def lista(self, ruta, claves):
        respuesta = self.solicitar('GET', ruta)
        if isinstance(respuesta, list):
            return respuesta
        if isinstance(respuesta, dict):
            for clave in claves:
                if isinstance(respuesta.get(clave), list):
                    return respuesta[clave]
        raise RuntimeError('La respuesta de la API no tiene un listado reconocido.')

    def turnos(self):
        return self.lista('/api/v1/turnos', ('turnos', 'items', 'data', 'results'))

    def servicios(self):
        return self.lista('/api/v1/servicios', ('servicios', 'items', 'data', 'results'))

    def llamar_siguiente(self):
        return self.solicitar('POST', '/api/v1/turnos/llamar-siguiente')

    def cambiar_estado(self, turno_id, estado):
        return self.solicitar('PATCH', f'/api/v1/turnos/{turno_id}/estado', json={'estado': estado})

class Ventana(tk.Tk):
    def __init__(self):
        super().__init__()
        self.api = ClienteAPI()
        self.servicios_por_id = {}
        self.title('TurnoFlow | Recepción')
        self.geometry('1050x680')
        self.minsize(780, 530)
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('Treeview', rowheight=29)
        self.login_pantalla()

    def limpiar(self):
        for widget in self.winfo_children():
            widget.destroy()

    def login_pantalla(self):
        self.limpiar()
        cuadro = ttk.Frame(self, padding=30)
        cuadro.place(relx=.5, rely=.5, anchor='center')
        ttk.Label(cuadro, text='TurnoFlow | Recepción', font=('Segoe UI', 20, 'bold')).pack(pady=(0, 20))
        ttk.Label(cuadro, text='Correo').pack(anchor='w')
        correo = ttk.Entry(cuadro, width=42)
        correo.pack(pady=(2, 12))
        ttk.Label(cuadro, text='Contraseña').pack(anchor='w')
        password = ttk.Entry(cuadro, show='*', width=42)
        password.pack(pady=(2, 15))
        def entrar():
            if not correo.get().strip() or not password.get():
                messagebox.showwarning('Faltan datos', 'Escribe correo y contraseña.')
                return
            try:
                perfil = self.api.login(correo.get().strip(), password.get())
                self.panel(perfil)
            except RuntimeError as exc:
                messagebox.showerror('Inicio de sesión', str(exc))
        ttk.Button(cuadro, text='Iniciar sesión', command=entrar).pack(fill='x')
        password.bind('<Return>', lambda _e: entrar())
        ttk.Label(cuadro, text=f'API: {API_URL}', foreground='#526273').pack(pady=(18, 0))

    def tabla(self, padre, columnas):
        cont = ttk.Frame(padre)
        cont.pack(fill='both', expand=True)
        tabla = ttk.Treeview(cont, columns=columnas, show='headings', selectmode='browse')
        for columna in columnas:
            tabla.heading(columna, text=columna)
            tabla.column(columna, width=145, stretch=True)
        scroll = ttk.Scrollbar(cont, orient='vertical', command=tabla.yview)
        tabla.configure(yscrollcommand=scroll.set)
        tabla.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        return tabla

    def panel(self, perfil):
        self.limpiar()
        encabezado = ttk.Frame(self, padding=14)
        encabezado.pack(fill='x')
        ttk.Label(encabezado, text='Panel de Recepción', font=('Segoe UI', 20, 'bold')).pack(side='left')
        ttk.Button(encabezado, text='Cerrar sesión', command=self.salir).pack(side='right')
        nombre = perfil.get('nombre_completo') or perfil.get('correo') or 'Recepción'
        ttk.Label(self, text=f'Sesión: {nombre}', padding=(14, 0)).pack(anchor='w')
        tabs = ttk.Notebook(self)
        tabs.pack(fill='both', expand=True, padx=14, pady=10)
        t_turnos, t_servicios = ttk.Frame(tabs, padding=8), ttk.Frame(tabs, padding=8)
        tabs.add(t_turnos, text='Turnos')
        tabs.add(t_servicios, text='Servicios')
        self.tabla_turnos = self.tabla(t_turnos, ('ID', 'Número', 'Servicio', 'Prioridad', 'Estado'))
        botones = ttk.Frame(t_turnos)
        botones.pack(fill='x', pady=10)
        ttk.Button(botones, text='Actualizar turnos', command=self.cargar_turnos).pack(side='left', padx=(0, 8))
        ttk.Button(botones, text='Llamar siguiente', command=self.llamar).pack(side='left', padx=(0, 8))
        ttk.Button(botones, text='Iniciar atención', command=lambda: self.estado_turno('en_atencion')).pack(side='left', padx=(0, 8))
        ttk.Button(botones, text='Finalizar atención', command=lambda: self.estado_turno('atendido')).pack(side='left')
        self.tabla_servicios = self.tabla(t_servicios, ('ID', 'Nombre', 'Descripción', 'Activo'))
        ttk.Button(t_servicios, text='Actualizar servicios', command=self.cargar_servicios).pack(anchor='w', pady=10)
        self.estado = tk.StringVar(value='Sesión iniciada')
        ttk.Label(self, textvariable=self.estado, padding=(14, 6)).pack(anchor='w')
        self.cargar_servicios()
        self.cargar_turnos()

    def marca_hora(self):
        return datetime.now().strftime('%H:%M:%S')

    def cargar_servicios(self):
        try:
            items = self.api.servicios()
            self.servicios_por_id = {str(s.get('id')): s.get('nombre', '') for s in items if isinstance(s, dict)}
            self.tabla_servicios.delete(*self.tabla_servicios.get_children())
            for s in items:
                if isinstance(s, dict):
                    self.tabla_servicios.insert('', 'end', values=(s.get('id', ''), s.get('nombre', ''), s.get('descripcion', ''), s.get('activo', '')))
            self.estado.set(f'Servicios actualizados: {len(items)} | {self.marca_hora()}')
        except RuntimeError as exc:
            self.estado.set(f'Error al consultar servicios: {exc}')
            messagebox.showerror('Servicios', str(exc))

    def cargar_turnos(self):
        try:
            items = self.api.turnos()
            self.tabla_turnos.delete(*self.tabla_turnos.get_children())
            for t in items:
                if not isinstance(t, dict):
                    continue
                sid = t.get('servicio_id') or t.get('servicioId')
                servicio = t.get('servicio_nombre') or self.servicios_por_id.get(str(sid), str(sid or ''))
                numero = t.get('codigo_turno') or t.get('codigo') or t.get('numero_turno') or t.get('numero') or t.get('id', '')
                self.tabla_turnos.insert('', 'end', values=(t.get('id', ''), numero, servicio, t.get('prioridad', ''), t.get('estado', '')))
            self.estado.set(f'Turnos consultados: {len(items)} | Actualizado: {self.marca_hora()}')
        except RuntimeError as exc:
            self.estado.set(f'Error al consultar turnos: {exc}')
            messagebox.showerror('Turnos', str(exc))

    def llamar(self):
        if not messagebox.askyesno('Confirmar llamada', '¿Llamar al siguiente turno de la cola? La API seleccionará el turno.'):
            return
        try:
            resultado = self.api.llamar_siguiente()
            self.cargar_turnos()
            codigo = resultado.get('codigo_turno', 'No informado') if isinstance(resultado, dict) else 'No informado'
            estado = resultado.get('estado', 'No informado') if isinstance(resultado, dict) else 'No informado'
            messagebox.showinfo('Turno llamado', f'Turno: {codigo}\nEstado: {estado}')
        except RuntimeError as exc:
            messagebox.showerror('No se pudo llamar', str(exc))

    def estado_turno(self, nuevo_estado):
        seleccionado = self.tabla_turnos.selection()
        if not seleccionado:
            messagebox.showwarning('Seleccionar turno', 'Selecciona primero una fila de la tabla.')
            return
        valores = self.tabla_turnos.item(seleccionado[0], 'values')
        turno_id, estado_actual = valores[0], valores[4]
        if not turno_id:
            messagebox.showerror('Turno inválido', 'El turno seleccionado no tiene identificador.')
            return
        if not messagebox.askyesno('Confirmar cambio', f'¿Cambiar turno {turno_id} de {estado_actual} a {nuevo_estado}?\nEl servidor validará la transición.'):
            return
        try:
            self.api.cambiar_estado(turno_id, nuevo_estado)
            self.cargar_turnos()
            messagebox.showinfo('Turno actualizado', f'Turno {turno_id}: operación aceptada.')
        except RuntimeError as exc:
            messagebox.showerror('Cambio rechazado', str(exc))

    def salir(self):
        self.api.token = None
        self.login_pantalla()

if __name__ == '__main__':
    Ventana().mainloop()
