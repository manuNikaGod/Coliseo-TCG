import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
from datetime import datetime, timedelta
import json
from models import Recurso, Evento
from constraints import GestorReglasColiseo
from utils import (
    verificar_disponibilidad_recursos,
    serializar_recurso,
    serializar_evento,
    deserializar_recurso,
    deserializar_evento,
    hay_solapamiento,
)

# Theme constants
PRIMARY_BG = "#2C3E50"
PANEL_BG = "#34495E"
CARD_BG = "#ECF0F1"
ACCENT = "#3498DB"
SUCCESS = "#27AE60"
DANGER = "#E74C3C"
INFO_TEXT_BG = "#1C2833"
INFO_TEXT_FG = "#EAECEE"
TEXT_ON_DARK = "white"

class ColiseoTCGApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Coliseo TCG - Planificador de Eventos")
        self.root.geometry("1000x700")
        self.root.configure(bg=PRIMARY_BG)

        # Cargar datos
        self.recursos, self.eventos = self.cargar_datos()
        self.recursos_seleccionados = {}

        # Crear interfaz
        self.crear_interfaz()

    def crear_interfaz(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg=PRIMARY_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Título principal
        title_frame = tk.Frame(main_frame, bg=PRIMARY_BG)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = tk.Label(
            title_frame,
            text="🎮 COLISEO TCG - PLANIFICADOR DE EVENTOS",
            font=("Arial", 20, "bold"),
            fg=TEXT_ON_DARK,
            bg=PRIMARY_BG,
        )
        title_label.pack(pady=5)

        # Contenido
        content_frame = tk.Frame(main_frame, bg=PRIMARY_BG)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Panel izquierdo
        left_panel = tk.Frame(content_frame, bg=PANEL_BG, width=400, relief="sunken", bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        info_title = tk.Label(
            left_panel,
            text="📊 INFORMACIÓN DEL SISTEMA",
            font=("Arial", 14, "bold"),
            fg=TEXT_ON_DARK,
            bg=PANEL_BG,
        )
        info_title.pack(fill=tk.X, pady=10, padx=10)

        self.info_text = scrolledtext.ScrolledText(
            left_panel,
            width=45,
            height=30,
            font=("Arial", 10),
            bg=INFO_TEXT_BG,
            fg=INFO_TEXT_FG,
            relief="flat",
            bd=1,
            state='normal'
        )
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Panel derecho (menu)
        right_panel = tk.Frame(content_frame, bg=PANEL_BG, width=200, relief="sunken", bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_panel.pack_propagate(False)

        menu_title = tk.Label(
            right_panel,
            text="📋 MENÚ PRINCIPAL",
            font=("Arial", 12, "bold"),
            fg=TEXT_ON_DARK,
            bg=PANEL_BG,
        )
        menu_title.pack(fill=tk.X, pady=15, padx=10)

        menu_buttons = [
            ("📦 Listar Recursos", self.mostrar_recursos),
            ("📊 Estado Recursos", self.mostrar_estado_recursos),
            ("📅 Listar Eventos", self.listar_eventos),
            ("➕ Planificar Evento", self.planificar_evento),
            ("🔍 Buscar Hueco", self.buscar_hueco),
            ("🗑️ Eliminar Evento", self.eliminar_evento),
            ("💾 Guardar Datos", self.guardar_datos),
            ("🚪 Salir", self.salir),
        ]

        for text, command in menu_buttons:
            btn = tk.Button(
                right_panel,
                text=text,
                command=command,
                font=("Arial", 11),
                bg=ACCENT,
                fg=TEXT_ON_DARK,
                width=18,
                height=2,
                relief="flat",
                anchor="w",
                padx=10,
            )
            btn.pack(pady=3, padx=10)

        # Mostrar estado inicial
        self.mostrar_estado_inicial()

    def mostrar_estado_inicial(self):
        """Muestra el estado inicial del sistema"""
        self.limpiar_info_text()
        self.info_text.insert(tk.END, "=== EVENTOS PROGRAMADOS ===\n\n")

        if not self.eventos:
            self.info_text.insert(tk.END, "No hay eventos programados\n")
        else:
            for evento in self.eventos:
                self.info_text.insert(tk.END, f"• {evento}\n\n")

        self.info_text.insert(tk.END, "\n" + "─" * 50 + "\n")
        self.info_text.insert(tk.END, "Sistema listo. Selecciona una opción del menú.\n")

    def mostrar_recursos(self):
        """Muestra todos los recursos disponibles CORREGIDO"""
        self.limpiar_info_text()
        self.info_text.insert(tk.END, "=== RECURSOS DEL COLISEO TCG ===\n\n")
        
        # CORREGIDO: Mostrar recursos agrupados correctamente
        for recurso in self.recursos:
            self.info_text.insert(tk.END, f"• {recurso}\n")
        
        self.info_text.insert(tk.END, f"\nTotal: {len(self.recursos)} tipos de recursos disponibles\n")

    def mostrar_estado_recursos(self):
        """Muestra el estado actual REAL de todos los recursos con cantidades CORREGIDO"""
        self.limpiar_info_text()
        self.info_text.insert(tk.END, "=== ESTADO REAL DE RECURSOS ===\n\n")

        ahora = datetime.now()
        for recurso in self.recursos:
            # Calcular unidades realmente ocupadas en eventos futuros o en curso
            unidades_ocupadas = 0
            for evento in recurso.eventos_asignados:
                if evento.fin > ahora:  # Solo eventos futuros o en curso
                    unidades_ocupadas += 1

            disponibles = max(0, recurso.cantidad - unidades_ocupadas)
            estado = "✅ DISPONIBLE" if disponibles > 0 else "❌ AGOTADO"

            self.info_text.insert(tk.END, f"• {recurso.nombre}\n")
            self.info_text.insert(tk.END, f"  Unidades: {disponibles}/{recurso.cantidad} libres\n")
            if unidades_ocupadas > 0:
                self.info_text.insert(tk.END, f"  Ocupadas: {unidades_ocupadas}/{recurso.cantidad}\n")
            self.info_text.insert(tk.END, f"  Estado: {estado}\n\n")

    def listar_eventos(self):
        """Muestra todos los eventos programados"""
        self.limpiar_info_text()
        self.info_text.insert(tk.END, "=== EVENTOS PROGRAMADOS ===\n\n")
        if not self.eventos:
            self.info_text.insert(tk.END, "No hay eventos programados\n")
            return

        for i, evento in enumerate(self.eventos, 1):
            self.info_text.insert(tk.END, f"{i}. {evento}\n\n")
        self.info_text.insert(tk.END, f"Total: {len(self.eventos)} eventos\n")

    def obtener_eventos_conflicto(self, recursos_solicitados, inicio, fin):
        eventos_conflicto = []
    
        for recurso in recursos_solicitados:
            for evento in recurso.eventos_asignados:
                if hay_solapamiento(evento.inicio, evento.fin, inicio, fin):
                    info_conflicto = f"• {evento.nombre} ({evento.inicio.strftime('%H:%M')}-{evento.fin.strftime('%H:%M')}) - Recurso: {recurso.nombre}"
                    if info_conflicto not in eventos_conflicto:
                        eventos_conflicto.append(info_conflicto)
    
        return eventos_conflicto
    
    
    def planificar_evento(self):
        """Ventana para planificar nuevo evento CORREGIDA"""
        self.ventana_evento = tk.Toplevel(self.root)
        self.ventana_evento.title("➕ Planificar Nuevo Evento")
        self.ventana_evento.geometry("600x700")
        self.ventana_evento.configure(bg=CARD_BG)
        self.ventana_evento.resizable(False, False)
        self.ventana_evento.grab_set()

        main_frame = tk.Frame(self.ventana_evento, bg=CARD_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        title_label = tk.Label(
            main_frame,
            text="➕ PLANIFICAR EVENTO",
            font=("Arial", 16, "bold"),
            fg=PRIMARY_BG,
            bg=CARD_BG,
        )
        title_label.pack(pady=(0, 20))

        # Variables
        self.nombre_var = tk.StringVar()
        self.tipo_var = tk.StringVar(value="torneo")
        self.fecha_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.hora_var = tk.StringVar(value="14:00")
        self.duracion_var = tk.StringVar(value="2")

        # Sección 1: Datos básicos
        section1_frame = tk.LabelFrame(
            main_frame,
            text="1. Datos del Evento",
            font=("Arial", 10, "bold"),
            fg=PRIMARY_BG,
            bg=CARD_BG,
            bd=1,
            relief="solid",
        )
        section1_frame.pack(fill=tk.X, pady=(0, 15), padx=5)

        # Nombre
        nombre_frame = tk.Frame(section1_frame, bg=CARD_BG)
        nombre_frame.pack(fill=tk.X, pady=8, padx=10)
        tk.Label(nombre_frame, text="Nombre:", font=("Arial", 9), bg=CARD_BG).pack(side=tk.LEFT)
        tk.Entry(nombre_frame, textvariable=self.nombre_var, font=("Arial", 9), width=25).pack(side=tk.RIGHT)

        # Tipo
        tipo_frame = tk.Frame(section1_frame, bg=CARD_BG)
        tipo_frame.pack(fill=tk.X, pady=8, padx=10)
        tk.Label(tipo_frame, text="Tipo:", font=("Arial", 9), bg=CARD_BG).pack(side=tk.LEFT)
        tipo_subframe = tk.Frame(tipo_frame, bg=CARD_BG)
        tipo_subframe.pack(side=tk.RIGHT)
        tk.Radiobutton(tipo_subframe, text="Torneo", variable=self.tipo_var, value="torneo", bg=CARD_BG).pack(side=tk.LEFT)
        tk.Radiobutton(tipo_subframe, text="Sala Libre", variable=self.tipo_var, value="sala_libre", bg=CARD_BG).pack(side=tk.LEFT, padx=(10, 0))

        # Fecha y Hora
        fecha_frame = tk.Frame(section1_frame, bg=CARD_BG)
        fecha_frame.pack(fill=tk.X, pady=8, padx=10)
        tk.Label(fecha_frame, text="Fecha (YYYY-MM-DD):", font=("Arial", 9), bg=CARD_BG).pack(side=tk.LEFT)
        tk.Entry(fecha_frame, textvariable=self.fecha_var, font=("Arial", 9), width=12).pack(side=tk.RIGHT)

        hora_frame = tk.Frame(section1_frame, bg=CARD_BG)
        hora_frame.pack(fill=tk.X, pady=8, padx=10)
        tk.Label(hora_frame, text="Hora (HH:MM):", font=("Arial", 9), bg=CARD_BG).pack(side=tk.LEFT)
        tk.Entry(hora_frame, textvariable=self.hora_var, font=("Arial", 9), width=8).pack(side=tk.RIGHT)

        duracion_frame = tk.Frame(section1_frame, bg=CARD_BG)
        duracion_frame.pack(fill=tk.X, pady=8, padx=10)
        tk.Label(duracion_frame, text="Duración (horas):", font=("Arial", 9), bg=CARD_BG).pack(side=tk.LEFT)
        tk.Entry(duracion_frame, textvariable=self.duracion_var, font=("Arial", 9), width=8).pack(side=tk.RIGHT)

        # Botón para calcular disponibilidad
        calcular_btn = tk.Button(
            section1_frame,
            text="🔍 Calcular Disponibilidad",
            command=self.calcular_disponibilidad,
            font=("Arial", 9),
            bg=ACCENT,
            fg=TEXT_ON_DARK,
        )
        calcular_btn.pack(pady=10)

        # Sección 2: Recursos
        section2_frame = tk.LabelFrame(
            main_frame,
            text="2. Seleccionar Recursos y Cantidades",
            font=("Arial", 10, "bold"),
            fg=PRIMARY_BG,
            bg=CARD_BG,
            bd=1,
            relief="solid",
        )
        section2_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15), padx=5)

        # Frame para recursos con scroll
        recursos_container = tk.Frame(section2_frame, bg=CARD_BG)
        recursos_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        canvas = tk.Canvas(recursos_container, bg=CARD_BG, height=200)
        scrollbar = ttk.Scrollbar(recursos_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg=CARD_BG)

        self.scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Diccionario para almacenar las variables de cantidad
        self.cantidad_vars = {}
        self.checkbox_vars = {}
        self.spinboxes = {}
        self.labels_recursos = {}

        # Inicializar la lista de recursos
        self.actualizar_lista_recursos()

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Botones
        btn_frame = tk.Frame(main_frame, bg=CARD_BG)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        tk.Button(
            btn_frame,
            text="✅ Crear Evento",
            command=self.crear_evento_gui,
            font=("Arial", 10, "bold"),
            bg=SUCCESS,
            fg=TEXT_ON_DARK,
            width=15,
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            btn_frame,
            text="❌ Cancelar",
            command=self.ventana_evento.destroy,
            font=("Arial", 10),
            bg=DANGER,
            fg=TEXT_ON_DARK,
            width=15,
        ).pack(side=tk.LEFT)

    def actualizar_lista_recursos(self):
        """Actualiza la lista de recursos en la interfaz CORREGIDA"""
        # Limpiar frame existente
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.cantidad_vars = {}
        self.checkbox_vars = {}
        self.spinboxes = {}
        self.labels_recursos = {}

        for recurso in self.recursos:
            # Frame para cada recurso
            recurso_frame = tk.Frame(self.scrollable_frame, bg=CARD_BG)
            recurso_frame.pack(fill=tk.X, pady=2)

            # Checkbox para seleccionar recurso
            var_check = tk.BooleanVar()
            self.checkbox_vars[recurso] = var_check
            
            checkbox = tk.Checkbutton(
                recurso_frame,
                variable=var_check,
                font=("Arial", 9),
                bg=CARD_BG,
                command=lambda r=recurso: self.toggle_recurso(r),
            )
            checkbox.pack(side=tk.LEFT, padx=(0, 10))

            # Label con nombre y disponibilidad inicial
            disponibilidad_text = f"{recurso.nombre} (Máx: {recurso.cantidad})"
            label = tk.Label(
                recurso_frame,
                text=disponibilidad_text,
                font=("Arial", 9),
                bg=CARD_BG,
                width=30,
                anchor="w"
            )
            label.pack(side=tk.LEFT)
            self.labels_recursos[recurso] = label

            # Spinbox para cantidad
            var_cantidad = tk.IntVar(value=0)
            self.cantidad_vars[recurso] = var_cantidad
            
            spinbox = tk.Spinbox(
                recurso_frame,
                from_=0,
                to=recurso.cantidad,
                textvariable=var_cantidad,
                width=5,
                font=("Arial", 9),
                state="disabled"
            )
            spinbox.pack(side=tk.RIGHT, padx=(10, 0))
            self.spinboxes[recurso] = spinbox
    
    
    def calcular_disponibilidad_recurso(self, recurso, inicio, fin):
        """Calcula cuántas unidades están disponibles para un recurso en un horario CORREGIDO"""
        unidades_ocupadas = 0
    
        for evento in recurso.eventos_asignados:
            # Verificar si el evento se solapa con el horario solicitado
            if hay_solapamiento(evento.inicio, evento.fin, inicio, fin):
                unidades_ocupadas += 1
    
        disponibles = max(0, recurso.cantidad - unidades_ocupadas)
        return disponibles

    def calcular_disponibilidad(self):
        """Calcula la disponibilidad de recursos según la fecha y hora ingresadas CORREGIDA"""
        try:
            # Validar fecha y hora
            fecha_hora_str = f"{self.fecha_var.get()} {self.hora_var.get()}"
            inicio = datetime.strptime(fecha_hora_str, "%Y-%m-%d %H:%M")
        
            duracion = int(self.duracion_var.get())
            if duracion <= 0:
                messagebox.showerror("Error", "❌ La duración debe ser mayor a 0 horas")
                return
            fin = inicio + timedelta(hours=duracion)

            # Validaciones adicionales
            if inicio < datetime.now():
                messagebox.showerror("Error", "❌ No puedes planificar eventos en el pasado")
                return

            if inicio.hour < 9 or fin.hour > 17:
                messagebox.showerror("Error", "❌ El Coliseo solo funciona de 9:00 a 17:00")
                return

            # Actualizar labels con disponibilidad real
            for recurso in self.recursos:
                disponibles = self.calcular_disponibilidad_recurso(recurso, inicio, fin)
            
                # Actualizar texto del label
                label = self.labels_recursos[recurso]
                estado = "✅" if disponibles > 0 else "❌"
                nuevo_texto = f"{recurso.nombre} ({estado} {disponibles}/{recurso.cantidad} libres)"
                label.configure(text=nuevo_texto)
            
                # Actualizar spinbox máximo
                spinbox = self.spinboxes[recurso]
                spinbox.configure(to=min(recurso.cantidad, disponibles) if disponibles > 0 else 0)

            messagebox.showinfo("Éxito", "✅ Disponibilidad calculada correctamente")

        except ValueError as e:
            messagebox.showerror("Error", f"❌ Error en los datos: {str(e)}\n\nFormato correcto:\n- Fecha: YYYY-MM-DD\n- Hora: HH:MM\n- Duración: número entero")
            
    def toggle_recurso(self, recurso):
        """Habilita/deshabilita el spinbox según el checkbox CORREGIDA"""
        var_check = self.checkbox_vars[recurso]
        spinbox = self.spinboxes[recurso]
        
        if var_check.get():
            spinbox.configure(state="normal")
            # Establecer valor por defecto a 1 si está disponible
            try:
                fecha_hora_str = f"{self.fecha_var.get()} {self.hora_var.get()}"
                inicio = datetime.strptime(fecha_hora_str, "%Y-%m-%d %H:%M")
                duracion = int(self.duracion_var.get())
                fin = inicio + timedelta(hours=duracion)
                disponibles = self.calcular_disponibilidad_recurso(recurso, inicio, fin)
                if disponibles > 0:
                    self.cantidad_vars[recurso].set(1)
            except:
                self.cantidad_vars[recurso].set(1)
        else:
            spinbox.configure(state="disabled")
            self.cantidad_vars[recurso].set(0)
    
    
    def crear_evento_gui(self):
        """Crea un nuevo evento con validaciones CORREGIDA - VERSIÓN MEJORADA"""
        try:
            # Validaciones básicas
            if not self.nombre_var.get():
                messagebox.showerror("Error", "❌ El nombre del evento es obligatorio")
                return

            # Validar fecha y hora
            try:
                fecha_hora_str = f"{self.fecha_var.get()} {self.hora_var.get()}"
                inicio = datetime.strptime(fecha_hora_str, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("Error", "❌ Formato de fecha u hora incorrecto. Use: YYYY-MM-DD HH:MM")
                return

            # Validar duración
            try:
                duracion = int(self.duracion_var.get())
                if duracion <= 0:
                    messagebox.showerror("Error", "❌ La duración debe ser mayor a 0 horas")
                    return
                fin = inicio + timedelta(hours=duracion)
            except ValueError:
                messagebox.showerror("Error", "❌ La duración debe ser un número entero")
                return

            # Validaciones de negocio
            if inicio < datetime.now():
                messagebox.showerror("Error", "❌ No puedes planificar eventos en el pasado")
                return

            if inicio.hour < 9 or fin.hour > 17:
                messagebox.showerror("Error", "❌ El Coliseo solo funciona de 9:00 a 17:00")
                return

            # ✅✅✅ VERIFICACIÓN CRÍTICA - EVITAR SOLAPAMIENTO GENERAL ✅✅✅
            from utils import verificar_disponibilidad_general
            disponible_general, mensaje_general = verificar_disponibilidad_general(
                self.eventos, inicio, fin
        )
        
            if not disponible_general:
                messagebox.showerror("Conflicto de Horario", mensaje_general)
                return
            # ✅✅✅ FIN DE VERIFICACIÓN CRÍTICA ✅✅✅

            # Obtener recursos seleccionados con sus cantidades
            recursos_con_cantidad = []
            for recurso in self.recursos:
                if self.checkbox_vars[recurso].get():
                    cantidad = self.cantidad_vars[recurso].get()
                    if cantidad > 0:
                        # VERIFICAR DISPONIBILIDAD INDIVIDUAL
                        disponibles = self.calcular_disponibilidad_recurso(recurso, inicio, fin)
                        if cantidad > disponibles:
                            messagebox.showerror("Error", 
                                f"❌ No hay suficientes {recurso.nombre}\nSolicitados: {cantidad}, Disponibles: {disponibles}")
                            return
                    
                        # Agregar el recurso la cantidad de veces solicitada
                        for _ in range(cantidad):
                            recursos_con_cantidad.append(recurso)

            if not recursos_con_cantidad:
                messagebox.showerror("Error", "❌ Debes seleccionar al menos un recurso con cantidad mayor a 0")
                return

            # Validar reglas del coliseo
            evento_id = f"evento_{len(self.eventos) + 1:03d}"
            nuevo_evento_temporal = Evento(evento_id, self.nombre_var.get(), self.tipo_var.get(), inicio, fin)
            nuevo_evento_temporal.recursos = recursos_con_cantidad

            gestor_reglas = GestorReglasColiseo()
            valido, mensaje_reglas = gestor_reglas.validar_todas(nuevo_evento_temporal, recursos_con_cantidad)
            if not valido:
                messagebox.showerror("Error", f"❌ {mensaje_reglas}")
                return

            # Crear evento definitivo
            nuevo_evento = Evento(evento_id, self.nombre_var.get(), self.tipo_var.get(), inicio, fin)
            nuevo_evento.recursos = recursos_con_cantidad

            # Asignar evento a recursos
            for recurso in recursos_con_cantidad:
                recurso.agregar_evento(nuevo_evento)

            self.eventos.append(nuevo_evento)
        
            messagebox.showinfo("Éxito", f"🎉 Evento '{self.nombre_var.get()}' creado exitosamente!")
            self.ventana_evento.destroy()
            self.listar_eventos()

        except Exception as e:
            messagebox.showerror("Error", f"❌ Error inesperado: {str(e)}")
   
    
    
    
    def buscar_hueco(self):
        """Implementación COMPLETA de búsqueda de hueco en GUI CORREGIDA"""
        if not self.recursos:
            messagebox.showinfo("Info", "No hay recursos disponibles para buscar")
            return

        # Crear ventana de búsqueda
        ventana_busqueda = tk.Toplevel(self.root)
        ventana_busqueda.title("🔍 Buscar Hueco Disponible")
        ventana_busqueda.geometry("500x500")
        ventana_busqueda.configure(bg=CARD_BG)
        ventana_busqueda.grab_set()

        main_frame = tk.Frame(ventana_busqueda, bg=CARD_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        title_label = tk.Label(
            main_frame,
            text="🔍 BUSCAR HUECO DISPONIBLE",
            font=("Arial", 14, "bold"),
            fg=PRIMARY_BG,
            bg=CARD_BG,
        )
        title_label.pack(pady=(0, 20))

        # Duración
        duracion_frame = tk.Frame(main_frame, bg=CARD_BG)
        duracion_frame.pack(fill=tk.X, pady=10)
        tk.Label(duracion_frame, text="Duración (horas):", font=("Arial", 10), bg=CARD_BG).pack(side=tk.LEFT)
        duracion_var = tk.StringVar(value="2")
        tk.Entry(duracion_frame, textvariable=duracion_var, font=("Arial", 10), width=5).pack(side=tk.RIGHT)

        # Recursos a buscar
        recursos_frame = tk.LabelFrame(
            main_frame,
            text="Seleccionar Recursos a Buscar",
            font=("Arial", 10, "bold"),
            fg=PRIMARY_BG,
            bg=CARD_BG,
            bd=1,
        )
        recursos_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # Canvas con scroll para recursos
        recursos_canvas = tk.Canvas(recursos_frame, bg=CARD_BG, height=200)
        recursos_scrollbar = ttk.Scrollbar(recursos_frame, orient="vertical", command=recursos_canvas.yview)
        recursos_scrollable_frame = tk.Frame(recursos_canvas, bg=CARD_BG)

        recursos_scrollable_frame.bind("<Configure>", lambda e: recursos_canvas.configure(scrollregion=recursos_canvas.bbox("all")))

        recursos_canvas.create_window((0, 0), window=recursos_scrollable_frame, anchor="nw")
        recursos_canvas.configure(yscrollcommand=recursos_scrollbar.set)

        # Lista de recursos con checkboxes y spinboxes para cantidad
        self.buscar_vars = {}
        self.buscar_cantidad_vars = {}
        self.buscar_spinboxes = {}

        for recurso in self.recursos:
            recurso_frame = tk.Frame(recursos_scrollable_frame, bg=CARD_BG)
            recurso_frame.pack(fill=tk.X, pady=2)

            # Checkbox
            var_check = tk.BooleanVar()
            self.buscar_vars[recurso] = var_check
            
            checkbox = tk.Checkbutton(
                recurso_frame,
                variable=var_check,
                font=("Arial", 9),
                bg=CARD_BG,
                command=lambda r=recurso: self.toggle_buscar_recurso(r),
            )
            checkbox.pack(side=tk.LEFT, padx=(0, 10))

            # Label
            tk.Label(
                recurso_frame,
                text=f"{recurso.nombre} (Máx: {recurso.cantidad})",
                font=("Arial", 9),
                bg=CARD_BG,
                width=25,
                anchor="w"
            ).pack(side=tk.LEFT)

            # Spinbox para cantidad
            var_cantidad = tk.IntVar(value=1)
            self.buscar_cantidad_vars[recurso] = var_cantidad
            
            spinbox = tk.Spinbox(
                recurso_frame,
                from_=1,
                to=recurso.cantidad,
                textvariable=var_cantidad,
                width=5,
                font=("Arial", 9),
                state="disabled"
            )
            spinbox.pack(side=tk.RIGHT, padx=(10, 0))
            self.buscar_spinboxes[recurso] = spinbox

        recursos_canvas.pack(side="left", fill="both", expand=True)
        recursos_scrollbar.pack(side="right", fill="y")

        # Botones
        btn_frame = tk.Frame(main_frame, bg=CARD_BG)
        btn_frame.pack(fill=tk.X, pady=10)

        def ejecutar_busqueda():
            try:
                duracion = int(duracion_var.get())
                if duracion <= 0:
                    messagebox.showerror("Error", "❌ La duración debe ser mayor a 0")
                    return

                # Obtener recursos seleccionados con cantidades
                recursos_a_buscar = []
                for recurso, var in self.buscar_vars.items():
                    if var.get():
                        cantidad = self.buscar_cantidad_vars[recurso].get()
                        for _ in range(cantidad):
                            recursos_a_buscar.append(recurso)

                if not recursos_a_buscar:
                    messagebox.showerror("Error", "❌ Debes seleccionar al menos un recurso")
                    return

                # Mostrar mensaje de búsqueda
                messagebox.showinfo("Búsqueda", "🔍 Buscando hueco disponible...\n\nEsto puede tomar unos segundos.")

                # Buscar hueco
                resultado = self.buscar_hueco_avanzado(recursos_a_buscar, duracion)
                
                if resultado:
                    inicio, fin = resultado
                    mensaje = f"🎉 ¡HUECO ENCONTRADO!\n\n"
                    mensaje += f"📅 Fecha: {inicio.strftime('%A %d de %B %Y')}\n"
                    mensaje += f"⏰ Horario: {inicio.strftime('%H:%M')} a {fin.strftime('%H:%M')}\n"
                    mensaje += f"🕒 Duración: {duracion} hora(s)\n"
                    
                    # Agrupar recursos
                    recursos_agrupados = {}
                    for recurso in recursos_a_buscar:
                        if recurso.nombre not in recursos_agrupados:
                            recursos_agrupados[recurso.nombre] = 0
                        recursos_agrupados[recurso.nombre] += 1
                    
                    mensaje += f"📋 Recursos:\n"
                    for nombre, cantidad in recursos_agrupados.items():
                        mensaje += f"   • {nombre}: {cantidad} unidad(es)\n"
                    
                    mensaje += "\n¿Quieres planificar un evento en este horario?"
                    
                    if messagebox.askyesno("Hueco Encontrado", mensaje):
                        self.planificar_en_hueco_encontrado(recursos_a_buscar, inicio, duracion)
                        ventana_busqueda.destroy()
                else:
                    messagebox.showinfo("No se encontró hueco", 
                        "❌ No se encontró hueco disponible en los próximos 7 días.\n\n"
                        "💡 Sugerencias:\n"
                        "• Intenta con menos recursos\n"
                        "• Reduce la duración\n"
                        "• Prueba diferentes horarios")

            except ValueError:
                messagebox.showerror("Error", "❌ La duración debe ser un número entero")

        def toggle_buscar_recurso(recurso):
            var_check = self.buscar_vars[recurso]
            spinbox = self.buscar_spinboxes[recurso]
            
            if var_check.get():
                spinbox.configure(state="normal")
            else:
                spinbox.configure(state="disabled")
                self.buscar_cantidad_vars[recurso].set(1)

        self.toggle_buscar_recurso = toggle_buscar_recurso

        tk.Button(
            btn_frame,
            text="🔍 Buscar Hueco",
            command=ejecutar_busqueda,
            font=("Arial", 10, "bold"),
            bg=ACCENT,
            fg=TEXT_ON_DARK,
            width=15,
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            btn_frame,
            text="❌ Cancelar",
            command=ventana_busqueda.destroy,
            font=("Arial", 10),
            bg=DANGER,
            fg=TEXT_ON_DARK,
            width=15,
        ).pack(side=tk.LEFT)

    def buscar_hueco_avanzado(self, recursos_a_buscar, duracion):
        """Busca el próximo hueco disponible de forma inteligente CORREGIDA"""
        # Empezar desde mañana a las 10:00 AM
        hoy = datetime.now()
        hora_inicio_busqueda = hoy.replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        
        # Buscar en los próximos 7 días
        for dia in range(7):
            fecha_actual = hora_inicio_busqueda + timedelta(days=dia)
            
            # Buscar en horario de 10:00 a 17:00
            for hora in range(10, 18):
                if hora + duracion > 17:  # No permitir eventos que terminen después de las 17:00
                    continue
                    
                inicio_prueba = fecha_actual.replace(hour=hora, minute=0, second=0, microsecond=0)
                fin_prueba = inicio_prueba + timedelta(hours=duracion)
                
                # Verificar disponibilidad de TODOS los recursos
                disponible, mensaje = verificar_disponibilidad_recursos(recursos_a_buscar, inicio_prueba, fin_prueba)
                
                if disponible:
                    return inicio_prueba, fin_prueba
        
        return None

    def planificar_en_hueco_encontrado(self, recursos_seleccionados, inicio, duracion):
        """Planifica automáticamente en el hueco encontrado CORREGIDA"""
        # Crear ventana rápida para completar datos del evento
        ventana_rapida = tk.Toplevel(self.root)
        ventana_rapida.title("➕ Completar Evento")
        ventana_rapida.geometry("400x300")
        ventana_rapida.configure(bg=CARD_BG)
        ventana_rapida.grab_set()

        main_frame = tk.Frame(ventana_rapida, bg=CARD_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        tk.Label(main_frame, text="📝 COMPLETAR DATOS DEL EVENTO", 
                 font=("Arial", 12, "bold"), bg=CARD_BG).pack(pady=10)

        # Nombre
        nombre_frame = tk.Frame(main_frame, bg=CARD_BG)
        nombre_frame.pack(fill=tk.X, pady=10)
        tk.Label(nombre_frame, text="Nombre:", font=("Arial", 10), bg=CARD_BG).pack(side=tk.LEFT)
        nombre_var = tk.StringVar()
        tk.Entry(nombre_frame, textvariable=nombre_var, font=("Arial", 10)).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        # Tipo
        tipo_frame = tk.Frame(main_frame, bg=CARD_BG)
        tipo_frame.pack(fill=tk.X, pady=10)
        tk.Label(tipo_frame, text="Tipo:", font=("Arial", 10), bg=CARD_BG).pack(side=tk.LEFT)
        tipo_var = tk.StringVar(value="torneo")
        tipo_subframe = tk.Frame(tipo_frame, bg=CARD_BG)
        tipo_subframe.pack(side=tk.RIGHT)
        tk.Radiobutton(tipo_subframe, text="Torneo", variable=tipo_var, value="torneo", bg=CARD_BG).pack(side=tk.LEFT)
        tk.Radiobutton(tipo_subframe, text="Sala Libre", variable=tipo_var, value="sala_libre", bg=CARD_BG).pack(side=tk.LEFT, padx=(10,0))

        def crear_evento_rapido():
            if not nombre_var.get():
                messagebox.showerror("Error", "❌ El nombre del evento es obligatorio")
                return

            # Validar reglas del coliseo
            evento_id = f"evento_{len(self.eventos) + 1:03d}"
            nuevo_evento_temporal = Evento(evento_id, nombre_var.get(), tipo_var.get(), inicio, inicio + timedelta(hours=duracion))
            nuevo_evento_temporal.recursos = recursos_seleccionados

            gestor_reglas = GestorReglasColiseo()
            valido, mensaje_reglas = gestor_reglas.validar_todas(nuevo_evento_temporal, recursos_seleccionados)
            if not valido:
                messagebox.showerror("Error", f"❌ {mensaje_reglas}")
                return

            # Crear evento definitivo
            nuevo_evento = Evento(evento_id, nombre_var.get(), tipo_var.get(), inicio, inicio + timedelta(hours=duracion))
            nuevo_evento.recursos = recursos_seleccionados

            # Asignar evento a recursos
            for recurso in recursos_seleccionados:
                recurso.agregar_evento(nuevo_evento)

            self.eventos.append(nuevo_evento)
            
            messagebox.showinfo("Éxito", f"🎉 Evento '{nombre_var.get()}' creado exitosamente!\n\n"
                                  f"📅 {inicio.strftime('%Y-%m-%d %H:%M')}\n"
                                  f"⏰ Duración: {duracion} horas")
            
            ventana_rapida.destroy()
            self.listar_eventos()

        tk.Button(main_frame, text="✅ Crear Evento", command=crear_evento_rapido,
                  font=("Arial", 10, "bold"), bg=SUCCESS, fg=TEXT_ON_DARK).pack(pady=20)

    def eliminar_evento(self):
        """Elimina un evento existente CORREGIDA"""
        if not self.eventos:
            messagebox.showinfo("Info", "No hay eventos para eliminar")
            return

        # Crear ventana de selección
        ventana_eliminar = tk.Toplevel(self.root)
        ventana_eliminar.title("🗑️ Eliminar Evento")
        ventana_eliminar.geometry("500x400")
        ventana_eliminar.configure(bg=CARD_BG)
        ventana_eliminar.grab_set()

        main_frame = tk.Frame(ventana_eliminar, bg=CARD_BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        tk.Label(main_frame, text="🗑️ SELECCIONAR EVENTO A ELIMINAR", 
                 font=("Arial", 14, "bold"), bg=CARD_BG).pack(pady=10)

        # Lista de eventos
        eventos_frame = tk.Frame(main_frame, bg=CARD_BG)
        eventos_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        lista_eventos = tk.Listbox(eventos_frame, font=("Arial", 10), height=10)
        lista_eventos.pack(fill=tk.BOTH, expand=True)

        for i, evento in enumerate(self.eventos, 1):
            lista_eventos.insert(tk.END, f"{i}. {evento.nombre} - {evento.inicio.strftime('%Y-%m-%d %H:%M')}")

        def eliminar_seleccionado():
            seleccion = lista_eventos.curselection()
            if not seleccion:
                messagebox.showerror("Error", "❌ Debes seleccionar un evento")
                return

            indice = seleccion[0]
            evento = self.eventos[indice]

            if messagebox.askyesno("Confirmar", f"¿Eliminar el evento '{evento.nombre}'?"):
                # Liberar recursos
                for recurso in evento.recursos:
                    recurso.remover_evento(evento)
                
                # Eliminar evento
                self.eventos.pop(indice)
                
                messagebox.showinfo("Éxito", "✅ Evento eliminado correctamente")
                ventana_eliminar.destroy()
                self.listar_eventos()

        tk.Button(main_frame, text="🗑️ Eliminar Seleccionado", command=eliminar_seleccionado,
                  font=("Arial", 10, "bold"), bg=DANGER, fg=TEXT_ON_DARK).pack(pady=10)

   
    def guardar_datos(self):
       
       
        try:
            datos = {
                "recursos": [serializar_recurso(recurso) for recurso in self.recursos],
                "eventos": [serializar_evento(evento) for evento in self.eventos],
        }
        
            with open("datos_coliseo.json", "w", encoding="utf-8") as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
        
            # Verificación de guardado
            with open("datos_coliseo.json", "r", encoding="utf-8") as f:
                datos_verificados = json.load(f)
        
            eventos_guardados = len(datos_verificados.get("eventos", []))
            recursos_guardados = len(datos_verificados.get("recursos", []))
        
            messagebox.showinfo("Éxito", 
                f"💾 Datos guardados correctamente\n"
                f"• {eventos_guardados} eventos\n"
                f"• {recursos_guardados} recursos")
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ Error al guardar: {str(e)}")
   
    def salir(self):
        """Sale de la aplicación CORREGIDA"""
        if messagebox.askyesno("Salir", "¿Estás seguro de que quieres salir?\nLos datos se guardarán automáticamente."):
            self.guardar_datos()
            self.root.quit()

    def limpiar_info_text(self):
        """Limpia el área de texto de información"""
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)

    def cargar_datos(self):
        try:
            with open("datos_coliseo.json", "r", encoding="utf-8") as f:
                datos = json.load(f)
        
            # Reconstruir recursos primero
            recursos = [deserializar_recurso(dato) for dato in datos.get("recursos", [])]
        
            # Reconstruir eventos después
            eventos = []
            for dato_evento in datos.get("eventos", []):
                evento = deserializar_evento(dato_evento, recursos)
                eventos.append(evento)
            
                # ✅ CORRECCIÓN CRÍTICA: Reasignar eventos a recursos después de crear todos los eventos
                for recurso_id in dato_evento['recursos_ids']:
                    for recurso in recursos:
                        if recurso.id == recurso_id:
                            # Verificar que el evento no esté ya asignado
                            if evento not in recurso.eventos_asignados:
                                recurso.agregar_evento(evento)
                            break
        
            print(f"✅ Datos cargados: {len(recursos)} recursos, {len(eventos)} eventos")
            return recursos, eventos
        
        except FileNotFoundError:
            print("ℹ️ No se encontró archivo de datos, inicializando con datos por defecto")
            return self.inicializar_recursos(), []
        except Exception as e:
            print(f"❌ Error al cargar datos: {e}")
            # En caso de error, retornar datos por defecto
            return self.inicializar_recursos(), []
    
    
    def inicializar_recursos(self):
        """Inicializa los recursos CORREGIDA - MESA PRINCIPAL ÚNICA"""
        recursos = []
        # CORREGIDO: Una sola Mesa Principal con 4 unidades
        recursos.append(Recurso("mesa_principal", "Mesa Principal", "mesa", 4))
        recursos.append(Recurso("yugioh", "Decks YuGiOh", "baraja", 10))
        recursos.append(Recurso("magic", "Decks Magic", "baraja", 8))
        recursos.append(Recurso("one_piece", "Decks One Piece", "baraja", 6))
        recursos.append(Recurso("pokemon", "Decks Pokemon", "baraja", 12))
        recursos.append(Recurso("tapetes", "Tapetes de juego", "tapete", 8))
        recursos.append(Recurso("jueces", "Jueces disponibles", "juez", 3))
        return recursos

def main_gui():
    """Función principal de la GUI"""
    root = tk.Tk()
    app = ColiseoTCGApp(root)
    root.mainloop()

if __name__ == "__main__":
    main_gui()