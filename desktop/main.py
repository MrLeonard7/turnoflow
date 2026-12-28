"""TurnoFlow: primer avance de escritorio para recepción."""
import os
import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_URL = os.getenv('TURNOFLOW_API_URL', 'http://127.0.0.1:8000').rstrip('/')

class ClienteAPI:
    def __init__(self):
        self.token = None

    def solicitar(self, metodo, ruta, **kwargs):
        cabeceras = kwargs.pop('headers', {})
        if self.token:
            cabeceras['Authorization'] = 'Bearer ' + self.token
        try:
            respuesta = requests.request(metodo, API_URL + ruta, headers=cabeceras, timeout=15, **kwargs)
            respuesta.raise_for_status()
            return respuesta.json() if respuesta.content else {}
        except requests.exceptions.HTTPError as error:
            try:
                detalle = respuesta.json().get('detail', respuesta.text)
            except ValueError:
                detalle = respuesta.text
            raise RuntimeError(f'HTTP {respuesta.status_code}: {detalle}') from error
        except requests.exceptions.RequestException as error:
            raise RuntimeError(f'No se pudo conectar con la API: {error}') from error
        except ValueError as error:
            raise RuntimeError('La API devolvió una respuesta no válida.') from error

    def iniciar_sesion(self, correo, password):
        resultado = self.solicitar('POST', '/api/v1/auth/login', json={'correo': correo, 'password': password})
        token = resultado.get('access_token') or resultado.get('token')
        if not token:
            raise RuntimeError('La API no devolvió un token de sesión.')
        self.token = token
        try:
            perfil = self.solicitar('GET', '/api/v1/auth/me')
        except RuntimeError:
            self.token = None
            raise
        rol = str(perfil.get('rol') or perfil.get('role') or '').lower()
        if rol not in ('admin', 'operario'):
            self.token = None
            raise RuntimeError('Esta pantalla es exclusiva para administración y recepción.')
        return perfil

    def obtener_turnos(self):
        resultado = self.solicitar('GET', '/api/v1/turnos')
        if isinstance(resultado, list):
            return resultado
        if isinstance(resultado, dict):
            for clave in ('turnos', 'items', 'data', 'results'):
                if isinstance(resultado.get(clave), list):
                    return resultado[clave]
        raise RuntimeError('La respuesta de turnos no tiene un formato de lista reconocido.')

    def obtener_servicios(self):
        resultado = self.solicitar('GET', '/api/v1/servicios')
        if isinstance(resultado, list):
            return resultado
        for clave in ('servicios', 'items', 'data'):
            if isinstance(resultado, dict) and isinstance(resultado.get(clave), list):
                return resultado[clave]
        return []

class Ventana(tk.Tk):
    def __init__(self):
        super().__init__()
        self.api = ClienteAPI()
        self.title('TurnoFlow | Recepción')
        self.geometry('1020x620')
        self.minsize(720, 480)
        self.estilo = ttk.Style(self)
        self.estilo.theme_use('clam')
        self.estilo.configure('Treeview', rowheight=28)
        self.mostrar_login()

    def limpiar(self):
        for hijo in self.winfo_children():
            hijo.destroy()

    def mostrar_login(self):
        self.limpiar()
        marco = ttk.Frame(self, padding=30)
        marco.place(relx=.5, rely=.5, anchor='center')
        ttk.Label(marco, text='TurnoFlow | Recepción', font=('Segoe UI', 21, 'bold')).pack(pady=(0, 20))
        ttk.Label(marco, text='Correo').pack(anchor='w')
        correo = ttk.Entry(marco, width=40)
        correo.pack(pady=(0, 12))
        ttk.Label(marco, text='Contraseña').pack(anchor='w')
        password = ttk.Entry(marco, width=40, show='*')
        password.pack(pady=(0, 15))
        def entrar():
            if not correo.get().strip() or not password.get():
                messagebox.showwarning('Datos incompletos', 'Escribe correo y contraseña.')
                return
            try:
                perfil = self.api.iniciar_sesion(correo.get().strip(), password.get())
                self.mostrar_panel(perfil)
            except RuntimeError as error:
                messagebox.showerror('Inicio de sesión', str(error))
        ttk.Button(marco, text='Iniciar sesión', command=entrar).pack(fill='x')
        password.bind('<Return>', lambda evento: entrar())
        ttk.Label(marco, text=f'API: {API_URL}', foreground='#555').pack(pady=(20, 0))

    def mostrar_panel(self, perfil):
        self.limpiar()
        barra = ttk.Frame(self, padding=12)
        barra.pack(fill='x')
        ttk.Label(barra, text='Panel de Recepción', font=('Segoe UI', 19, 'bold')).pack(side='left')
        ttk.Button(barra, text='Cerrar sesión', command=self.salir).pack(side='right')
        nombre = perfil.get('nombre_completo') or perfil.get('correo') or 'Operador'
        ttk.Label(self, text=f'Sesión: {nombre}', padding=(14, 0)).pack(anchor='w')
        pestañas = ttk.Notebook(self)
        pestañas.pack(fill='both', expand=True, padx=14, pady=10)
        tab_turnos = ttk.Frame(pestañas, padding=8)
        tab_servicios = ttk.Frame(pestañas, padding=8)
        pestañas.add(tab_turnos, text='Turnos')
        pestañas.add(tab_servicios, text='Servicios')
        self.tabla_turnos = self.crear_tabla(tab_turnos, ('ID', 'Número', 'Servicio', 'Prioridad', 'Estado'))
        ttk.Button(tab_turnos, text='Actualizar turnos', command=self.cargar_turnos).pack(anchor='w', pady=8)
        self.tabla_servicios = self.crear_tabla(tab_servicios, ('ID', 'Nombre', 'Descripción', 'Activo'))
        ttk.Button(tab_servicios, text='Actualizar servicios', command=self.cargar_servicios).pack(anchor='w', pady=8)
        self.estado = tk.StringVar(value='Sesión iniciada')
        ttk.Label(self, textvariable=self.estado, padding=(14, 5)).pack(anchor='w')
        self.cargar_servicios()
        self.cargar_turnos()

    def crear_tabla(self, padre, columnas):
        contenedor = ttk.Frame(padre)
        contenedor.pack(fill='both', expand=True)
        tabla = ttk.Treeview(contenedor, columns=columnas, show='headings')
        for columna in columnas:
            tabla.heading(columna, text=columna)
            tabla.column(columna, width=150, stretch=True)
        barra = ttk.Scrollbar(contenedor, orient='vertical', command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side='left', fill='both', expand=True)
        barra.pack(side='right', fill='y')
        return tabla

    def cargar_servicios(self):
        try:
            servicios = self.api.obtener_servicios()
            self.servicios = {str(s.get('id')): s.get('nombre', '') for s in servicios if isinstance(s, dict)}
            self.tabla_servicios.delete(*self.tabla_servicios.get_children())
            for s in servicios:
                if isinstance(s, dict):
                    self.tabla_servicios.insert('', 'end', values=(s.get('id', ''), s.get('nombre', ''), s.get('descripcion', ''), s.get('activo', '')))
            self.estado.set(f'Servicios cargados: {len(servicios)}')
        except RuntimeError as error:
            self.servicios = {}
            self.estado.set(f'Error en servicios: {error}')

    def cargar_turnos(self):
        try:
            turnos = self.api.obtener_turnos()
            self.tabla_turnos.delete(*self.tabla_turnos.get_children())
            for t in turnos:
                if not isinstance(t, dict):
                    continue
                servicio_id = t.get('servicio_id') or t.get('servicioId')
                servicio = self.servicios.get(str(servicio_id), str(servicio_id or ''))
                numero = t.get('codigo') or t.get('numero_turno') or t.get('numero') or t.get('id', '')
                self.tabla_turnos.insert('', 'end', values=(t.get('id', ''), numero, servicio, t.get('prioridad', ''), t.get('estado', '')))
            self.estado.set(f'Turnos consultados: {len(turnos)}')
        except RuntimeError as error:
            self.estado.set(f'Error al consultar turnos: {error}')
            messagebox.showerror('Consulta de turnos', str(error))

    def salir(self):
        self.api.token = None
        self.mostrar_login()

if __name__ == '__main__':
    Ventana().mainloop()
