import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
# Importa la lógica del AFD y las constantes de color definidas allí
from logica import LogicaAFD, COLOR_PRIMARIO, COLOR_EXITO, COLOR_ACCION

# --------------------------- (paleta y constantes de UI) ---------------------------
# Definiciones de color para el diseño de la interfaz
COLOR_FONDO = '#1A1A2E'           # Fondo principal de la ventana (Oscuro)
COLOR_PANEL = '#2C3E50'           # Fondo para marcos y paneles (Gris/Azulado Oscuro)
COLOR_PANEL_B = '#1F2837'         # Fondo para el panel de resumen (Aún más oscuro)
COLOR_TEXTO_GENERAL = '#E8E8E8'   # Color de texto principal (Casi blanco)
COLOR_TEXTO_PANEL = '#CCCCCC'     # Color de texto secundario en paneles
COLOR_INPUT_FONDO = '#FFFFFF'     # Fondo de campos de entrada (Blanco)
COLOR_INPUT_TEXTO = '#1A1A2E'     # Texto en campos de entrada (Negro)
COLOR_INPUT_BORDE = '#4A6572'     # Borde de campos de entrada
COLOR_ELIMINAR = '#E74C3C'        # Color para el botón de eliminar (Rojo)

class GeneradorAFD_UI(tk.Tk):
    # Constructor de la interfaz gráfica
    def __init__(self):
        super().__init__()
        self.logica = LogicaAFD() # INSTANCIA DE LA LÓGICA: Objeto que maneja el modelo AFD y las validaciones
        
        # Configuración inicial de la ventana
        self.title("AFD GENERATOR")
        self.geometry("1250x700")
        self.config(bg=COLOR_FONDO)

        # Variables de control: Usadas para enlazar datos de la UI con el código Python
        self.num_estados_var = tk.IntVar(value=30) # Número de estados
        self.alfabeto_var = tk.StringVar(value="0,1") # Símbolos del alfabeto
        self.estado_inicial_var = tk.StringVar(value='q0') # Estado inicial
        self.estados_finales_var = tk.StringVar(value='q2') # Estados finales (como string separado por comas)
        self.origen_var = tk.StringVar()    # Origen para transición manual
        self.simbolo_var = tk.StringVar()   # Símbolo para transición manual
        self.destino_var = tk.StringVar()   # Destino para transición manual
        # Variables para mostrar el resumen de la Quíntupla (panel derecho)
        self.info_q = tk.StringVar(value="Q: {}")
        self.info_sigma = tk.StringVar(value="Σ: {}")
        self.info_q0 = tk.StringVar(value="q₀: {}")
        self.info_f = tk.StringVar(value="F: {}")
        # Variable para el mensaje de estado del sistema
        self.status_var = tk.StringVar(value="✨ ¡Bienvenido! Defina los parámetros y las transiciones.")
        
        self.aplicar_estilos() # Configura estilos de widgets TTK
        self.crear_widgets()   # Construye la estructura de la interfaz
        # Llamadas iniciales para sincronizar la lógica con los valores por defecto de la UI
        self.actualizar_estados_usados() 
        self.actualizar_resumen_afd()

    def aplicar_estilos(self):
        """Define los estilos personalizados (Themes) para los widgets ttk."""
        style = ttk.Style(self)
        try:
            # Intenta usar el tema 'clam' como base si está disponible
            style.theme_use('clam')
        except:
            pass
        
        # Configuración de estilos para Frames, Labels, Comboboxes y Buttons
        style.configure('TFrame', background=COLOR_FONDO)
        style.configure('TLabel', background=COLOR_FONDO, foreground=COLOR_TEXTO_GENERAL, font=('Segoe UI', 10))
        style.configure('Panel.TFrame', background=COLOR_PANEL)
        style.configure('PanelB.TFrame', background=COLOR_PANEL_B)
        style.configure('TLabelframe', background=COLOR_PANEL, bordercolor=COLOR_PANEL, relief='flat', borderwidth=0, padding=15)
        style.configure('TLabelframe.Label', font=('Segoe UI', 14, 'bold'), foreground=COLOR_PRIMARIO, background=COLOR_PANEL, padding="5 0 5 0")
        style.configure('PanelLabel.TLabel', background=COLOR_PANEL, foreground=COLOR_TEXTO_GENERAL)
        style.configure('SubHeader.TLabel', font=('Segoe UI', 11, 'bold'), foreground=COLOR_TEXTO_GENERAL, background=COLOR_PANEL)
        style.configure('Quintupla.TLabel', font=('Consolas', 10, 'bold'), foreground=COLOR_TEXTO_GENERAL, background=COLOR_PANEL_B, padding=(5, 2))
        # Estilos para Entradas y Comboboxes
        style.configure('TEntry', fieldbackground=COLOR_INPUT_FONDO, foreground=COLOR_INPUT_TEXTO, bordercolor=COLOR_INPUT_BORDE, relief='flat', borderwidth=1, padding=5)
        style.configure("TCombobox", fieldbackground=COLOR_INPUT_FONDO, background=COLOR_INPUT_FONDO, foreground=COLOR_INPUT_TEXTO, bordercolor=COLOR_INPUT_BORDE, relief='flat', borderwidth=1, padding=3)
        style.map("TCombobox", fieldbackground=[('readonly', COLOR_INPUT_FONDO)])
        style.configure("TSpinbox", fieldbackground=COLOR_INPUT_FONDO, foreground=COLOR_INPUT_TEXTO, bordercolor=COLOR_INPUT_BORDE, relief='flat', borderwidth=1, padding=5)
        # Estilos para Botones de Acción
        style.configure('Transicion.TButton', font=('Segoe UI', 10, 'bold'), foreground=COLOR_FONDO, background=COLOR_ACCION, borderwidth=0, relief='flat', padding=8)
        style.map('Transicion.TButton', foreground=[('active', COLOR_FONDO)], background=[('active', COLOR_PRIMARIO)], relief=[('pressed', 'groove'), ('active', 'flat')])
        style.configure('Primary.TButton', font=('Segoe UI', 13, 'bold'), foreground=COLOR_FONDO, background=COLOR_EXITO)
        style.map('Primary.TButton', background=[('active', '#27AE60')])
        style.configure('Danger.TButton', font=('Segoe UI', 10, 'bold'), foreground=COLOR_FONDO, background=COLOR_ELIMINAR, borderwidth=0, relief='flat', padding=(8, 5))
        style.map('Danger.TButton', background=[('active', '#C0392B')])
        style.configure('Status.TLabel', background=COLOR_PANEL_B, font=('Segoe UI', 9, 'italic'), foreground=COLOR_TEXTO_GENERAL, padding=10)
        style.configure('Batch.TButton', font=('Segoe UI', 10, 'bold'), foreground=COLOR_FONDO, background='#3498DB', borderwidth=0, relief='flat', padding=8)
        style.map('Batch.TButton', foreground=[('active', COLOR_FONDO)], background=[('active', '#2980B9')], relief=[('pressed', 'groove'), ('active', 'flat')])

    def crear_widgets(self):
        """Método principal para construir el layout de la UI usando Grid."""
        main_frame = ttk.Frame(self, padding="25")
        main_frame.pack(fill='both', expand=True)

        # ------------------- COLUMNA IZQUIERDA: CONFIGURACIÓN Y TRANSICIONES -------------------
        # Frame para la Quíntupla (excepto Transiciones)
        config_frame = ttk.LabelFrame(main_frame, text=" Ingreso de Parámetros")
        config_frame.grid(row=0, column=0, padx=15, pady=10, sticky="new")
        main_frame.grid_columnconfigure(0, weight=0, minsize=400) 

        config_content_frame = ttk.Frame(config_frame, style='Panel.TFrame', padding=(0, 5))
        config_content_frame.pack(fill='x')

        # Widgets para Q (Cantidad de Estados)
        ttk.Label(config_content_frame, text="Cantidad de Estados (Q):", style='SubHeader.TLabel').grid(row=0, column=0, sticky='w', pady=(5, 2), padx=(0, 20))
        # Spinbox que llama a actualizar_estados_usados al cambiar
        self.spinbox_estados = ttk.Spinbox(config_content_frame, from_=1, to=self.logica.max_estados, textvariable=self.num_estados_var, width=5, command=self.actualizar_estados_usados, font=('Segoe UI', 10))
        self.spinbox_estados.grid(row=0, column=1, sticky='w', pady=(5, 2))

        # Widgets para Σ (Alfabeto)
        ttk.Label(config_content_frame, text="Alfabeto (Σ):", style='SubHeader.TLabel').grid(row=1, column=0, sticky='w', pady=2)
        ttk.Entry(config_content_frame, textvariable=self.alfabeto_var, width=15, font=('Segoe UI', 10)).grid(row=1, column=1, sticky='w', pady=2)

        # Widgets para q₀ (Estado Inicial)
        ttk.Label(config_content_frame, text="Estado Inicial (q₀):", style='SubHeader.TLabel').grid(row=2, column=0, sticky='w', pady=2)
        # Combobox con los estados disponibles, se actualiza dinámicamente
        self.combo_inicial = ttk.Combobox(config_content_frame, textvariable=self.estado_inicial_var, width=5, state='readonly', font=('Segoe UI', 10))
        self.combo_inicial.grid(row=2, column=1, sticky='w', pady=2)

        # Widgets para F (Estados Finales)
        ttk.Label(config_content_frame, text="Estados Finales (F):", style='SubHeader.TLabel').grid(row=3, column=0, sticky='w', pady=(2, 5))
        ttk.Entry(config_content_frame, textvariable=self.estados_finales_var, width=15, font=('Segoe UI', 10)).grid(row=3, column=1, sticky='w', pady=(2, 5))


        # Marco exterior para Transiciones (ocupa la fila 1)
        trans_frame_outer = ttk.LabelFrame(main_frame, text=" Definición de Transiciones (δ)")
        trans_frame_outer.grid(row=1, column=0, padx=15, pady=10, sticky="nsew") 
        main_frame.grid_rowconfigure(1, weight=1) # Permite que este marco se expanda verticalmente

        # Marco interior para el contenido de transiciones
        trans_content_frame = ttk.Frame(trans_frame_outer, style='Panel.TFrame', padding=(10, 5, 10, 5))
        trans_content_frame.pack(fill='both', expand=False) 

        # --- SECCIÓN 1.1: INGRESO MANUAL ---
        ttk.Label(trans_content_frame, text="Ingreso Manual:", style='SubHeader.TLabel').pack(anchor='w', pady=(0, 1))

        # Etiquetas de encabezado para los campos de transición
        input_title_frame = ttk.Frame(trans_content_frame, style='Panel.TFrame', padding=(0,0,0,1))
        input_title_frame.pack(fill='x')
        ttk.Label(input_title_frame, text="Origen", style='PanelLabel.TLabel', font=('Segoe UI', 9, 'bold'), anchor='center').grid(row=0, column=0, padx=5, sticky='ew')
        ttk.Label(input_title_frame, text="Símbolo", style='PanelLabel.TLabel', font=('Segoe UI', 9, 'bold'), anchor='center').grid(row=0, column=1, padx=5, sticky='ew')
        ttk.Label(input_title_frame, text="Destino", style='PanelLabel.TLabel', font=('Segoe UI', 9, 'bold'), anchor='center').grid(row=0, column=2, padx=5, sticky='ew')
        ttk.Label(input_title_frame, text="Acción", style='PanelLabel.TLabel', font=('Segoe UI', 9, 'bold'), anchor='center').grid(row=0, column=3, padx=5, sticky='ew')
        input_title_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # Controles para añadir la transición
        input_control_frame = ttk.Frame(trans_content_frame, style='Panel.TFrame')
        input_control_frame.pack(fill='x')

        self.combo_origen = ttk.Combobox(input_control_frame, textvariable=self.origen_var, width=8, state='readonly', font=('Segoe UI', 10))
        self.combo_origen.grid(row=0, column=0, padx=5, pady=1, sticky='ew') 
        self.entry_simbolo = ttk.Entry(input_control_frame, textvariable=self.simbolo_var, width=8, font=('Segoe UI', 10))
        self.entry_simbolo.grid(row=0, column=1, padx=5, pady=1, sticky='ew') 
        self.combo_destino = ttk.Combobox(input_control_frame, textvariable=self.destino_var, width=8, state='readonly', font=('Segoe UI', 10))
        self.combo_destino.grid(row=0, column=2, padx=5, pady=1, sticky='ew')
        
        # Obtener ruta absoluta de las imagenes
        directorio_base = os.path.dirname(os.path.abspath(__file__))
        
        # Ruta portable de la imagen
        ruta_imagen = os.path.join(directorio_base, "img", "agregar.png")
        # Cargar Imagen
        self.imagen_agregar = tk.PhotoImage(file=ruta_imagen)
        
        # Botón para llamar a añadir_transicion
        ttk.Button(input_control_frame, text="Añadir", image=self.imagen_agregar, compound="left" ,command=self.añadir_transicion, style='Batch.TButton').grid(row=0, column=3, padx=5, ipadx=0, ipady=0, pady=1, sticky='ew') 
        input_control_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # --- SECCIÓN 1.2: LISTADO Y ELIMINACIÓN ---
        ttk.Label(trans_content_frame, text="Transiciones Añadidas Manualmente:", style='SubHeader.TLabel').pack(anchor='w', pady=(2, 1))

        list_frame = ttk.Frame(trans_content_frame, style='Panel.TFrame')
        list_frame.pack(fill='x', expand=False, pady=1) 

        # Listbox para mostrar las transiciones manuales
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        # Se usa tk.Listbox (no ttk) para mayor control de estilo visual
        self.listbox_transiciones = tk.Listbox(list_frame, height=3, font=('Consolas', 10), selectmode=tk.SINGLE, yscrollcommand=scrollbar.set, bd=1, relief='solid', bg=COLOR_INPUT_FONDO, fg=COLOR_INPUT_TEXTO, highlightbackground=COLOR_INPUT_BORDE, highlightcolor=COLOR_ACCION, selectbackground=COLOR_ACCION, selectforeground=COLOR_FONDO)
        scrollbar.config(command=self.listbox_transiciones.yview)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox_transiciones.pack(side=tk.LEFT, fill='x', expand=True)

        # Cargar Image
        ruta_imagen = os.path.join(directorio_base, "img", "cancelar.png")
        self.imagen_cancelar = tk.PhotoImage(file=ruta_imagen)

        # Botón para eliminar la transición seleccionada
        ttk.Button(trans_content_frame, text="Eliminar Transición",image=self.imagen_cancelar, compound="left" ,command=self.eliminar_transicion, style='Danger.TButton').pack(fill='x', pady=(1, 1)) 


        # --- SECCIÓN 2: CARGA POR LOTE ---
        ttk.Separator(trans_content_frame, orient='horizontal').pack(fill='x', pady=4)

        ttk.Label(trans_content_frame, text="Carga por Lote:", style='SubHeader.TLabel').pack(anchor='w', pady=(1, 1))
        ttk.Label(trans_content_frame, text="Formato: origen,símbolo,destino", style='PanelLabel.TLabel', font=('Segoe UI', 9, 'italic')).pack(anchor='w')

        lote_frame = ttk.Frame(trans_content_frame, style='Panel.TFrame')
        lote_frame.pack(fill='x', pady=1) 
        
        # Textbox para el ingreso de transiciones por lote
        self.lote_text = tk.Text(lote_frame, height=3, font=('Consolas', 9), bd=1, relief='solid', bg=COLOR_INPUT_FONDO, fg=COLOR_INPUT_TEXTO) 
        self.lote_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        lote_scrollbar = ttk.Scrollbar(lote_frame, orient=tk.VERTICAL, command=self.lote_text.yview)
        lote_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.lote_text.config(yscrollcommand=lote_scrollbar.set)
        
        # Cargar imagen
        ruta_imagen = os.path.join(directorio_base, "img", "cohete_mini.png")
        self.imagen_cohete_mini = tk.PhotoImage(file=ruta_imagen)
        
        # Botón para procesar el lote
        ttk.Button(trans_content_frame, text="Cargar Transiciones", image=self.imagen_cohete_mini, compound="left" ,command=self.cargar_transiciones_por_lote, style='Batch.TButton').pack(fill='x', pady=(2, 2)) 
        
        # ------------------- COLUMNA DERECHA: ACCIONES Y SALIDA -------------------
        acciones_frame = ttk.LabelFrame(main_frame, text=" Exportar AFD")
        acciones_frame.grid(row=0, column=1, rowspan=2, padx=15, pady=10, sticky="nsew")
        main_frame.grid_columnconfigure(1, weight=1) # Permite que este marco se expanda horizontalmente

        acciones_content_frame = ttk.Frame(acciones_frame, style='Panel.TFrame', padding=(0, 5))
        acciones_content_frame.pack(fill='both', expand=True)

        # Cargar imagen
        ruta_imagen = os.path.join(directorio_base, "img", "cohete.png")
        self.imagen_cohete = tk.PhotoImage(file=ruta_imagen)

        # Botón principal para generar y exportar el grafo
        ttk.Button(acciones_content_frame, text="GENERAR AFD", image=self.imagen_cohete, compound="left" ,command=self.generar_y_exportar, style='Primary.TButton').pack(fill='x', pady=20, ipady=15)

        # Panel de resumen de la Quíntupla
        info_frame = ttk.Frame(acciones_content_frame, style='PanelB.TFrame', padding=15)
        info_frame.pack(fill='x', pady=10)

        ttk.Label(info_frame, text="Quíntupla del AFD (M = (Q, Σ, δ, q₀, F))", font=('Segoe UI', 11, 'bold'), foreground=COLOR_PRIMARIO, background=COLOR_PANEL_B).pack(anchor='w', pady=(0, 10))

        WRAPLENGTH_AJUSTADO = 750 # Límite de envoltura de texto
        
        # Etiquetas que muestran el resumen dinámico de la quíntupla
        ttk.Label(info_frame, textvariable=self.info_q, style='Quintupla.TLabel', wraplength=WRAPLENGTH_AJUSTADO, justify=tk.LEFT).pack(anchor='w', fill='x')
        ttk.Label(info_frame, textvariable=self.info_sigma, style='Quintupla.TLabel', wraplength=WRAPLENGTH_AJUSTADO).pack(anchor='w', fill='x')
        ttk.Label(info_frame, textvariable=self.info_q0, style='Quintupla.TLabel', wraplength=WRAPLENGTH_AJUSTADO).pack(anchor='w', fill='x')
        ttk.Label(info_frame, textvariable=self.info_f, style='Quintupla.TLabel', wraplength=WRAPLENGTH_AJUSTADO).pack(anchor='w', fill='x')

        ttk.Label(acciones_content_frame, text="Mensajes del Sistema:", style='SubHeader.TLabel', background=COLOR_PANEL).pack(fill='x', pady=(25, 5))
        
        # Etiqueta de estado para mensajes del sistema
        ttk.Label(acciones_content_frame, textvariable=self.status_var, wraplength=WRAPLENGTH_AJUSTADO, justify=tk.LEFT, style='Status.TLabel').pack(fill='x', pady=5)

    # ------------------- LÓGICA DE INTERFAZ (Wrappers y actualizadores) -------------------------------

    def actualizar_listbox_transiciones(self):
        """Actualiza la Listbox SÓLO con transiciones añadidas manualmente."""
        self.listbox_transiciones.delete(0, tk.END)
        # Ordena las transiciones para una visualización consistente
        transiciones_ordenadas = sorted(self.logica.transiciones_manuales.items())

        for (origen, simbolo), destino in transiciones_ordenadas:
            trans_str = f"δ({origen}, '{simbolo}') = {destino}"
            self.listbox_transiciones.insert(tk.END, trans_str)

    def añadir_transicion(self):
        """Recoge los datos del ingreso manual y llama a la validación de la lógica."""
        origen = self.origen_var.get()
        simbolo = self.simbolo_var.get()
        destino = self.destino_var.get()
        alfabeto_str = self.alfabeto_var.get()
        
        # Llama a la lógica para validar y añadir
        exito, mensaje = self.logica.validar_y_añadir_transicion(origen, simbolo, destino, alfabeto_str)

        if exito:
            self.actualizar_listbox_transiciones() # Actualiza la lista visible
            self.status_var.set(f"✅ {mensaje}") # Muestra mensaje de éxito
            self.simbolo_var.set('') # Limpia el campo de símbolo
            self.actualizar_resumen_afd()
        else:
            # Si hay error y no es una cancelación, muestra un messagebox
            if "Sobreescritura cancelada" not in mensaje:
                messagebox.showwarning("Advertencia", mensaje)
            self.status_var.set(f"⚠️ {mensaje}") # Muestra el mensaje de advertencia/error

    def eliminar_transicion(self):
        """Elimina la transición manual seleccionada en la Listbox."""
        try:
            seleccion = self.listbox_transiciones.curselection()
            if seleccion:
                index = seleccion[0]
                trans_str = self.listbox_transiciones.get(index)

                try:
                    # Parseo de la cadena mostrada para obtener la clave (origen, simbolo)
                    partes_str = trans_str.split('(')[1].split(')')[0]
                    partes = [p.strip() for p in partes_str.split(',')]
                    origen = partes[0]
                    simbolo = partes[1].replace("'", "")
                    clave = (origen, simbolo)
                except (IndexError, AttributeError):
                    messagebox.showerror("Error", "No se pudo parsear la transición para eliminar.")
                    return

                # Llama a la lógica para eliminar
                exito, mensaje = self.logica.eliminar_transicion_manual(clave)
                if exito:
                    self.listbox_transiciones.delete(index) # Elimina de la Listbox
                    self.status_var.set(f"❌ {mensaje}: {trans_str}")
                    self.actualizar_resumen_afd()
                else:
                    messagebox.showerror("Error", mensaje)
            else:
                messagebox.showwarning("Advertencia", "Seleccione una transición para eliminar.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar transición: {e}")

    def cargar_transiciones_por_lote(self):
        """Recoge el texto del lote y llama a la lógica para procesar."""
        texto_lote = self.lote_text.get("1.0", tk.END) # Recoge todo el texto
        alfabeto_str = self.alfabeto_var.get()
        
        # Llama a la lógica para el procesamiento por lote
        count, mensaje = self.logica.cargar_lote(texto_lote, alfabeto_str)

        if count > 0:
            self.status_var.set(f"✅ {mensaje} Se añadieron/actualizaron {count} transiciones.")
            self.lote_text.delete("1.0", tk.END) # Limpia el campo de texto si fue exitoso
            self.actualizar_resumen_afd()
        elif "Errores en la carga de lote" in mensaje:
            self.status_var.set(f"❌ {mensaje}") # Muestra el error de validación del lote
        else:
            messagebox.showwarning("Advertencia", mensaje)
            self.status_var.set(f"⚠️ {mensaje}")


    def actualizar_estados_usados(self, *args):
        """Sincroniza el número de estados seleccionados con la lógica y actualiza los Comboboxes."""
        num = self.num_estados_var.get()
        if self.logica.actualizar_estados(num):
            self.actualizar_comboboxes() # Actualiza las listas de opciones de estado
            self.actualizar_resumen_afd()
            
            # --- INICIO DE LA MEJORA PARA MENSAJES DEL SISTEMA (Estados seleccionados) ---
            estados_q = self.logica.config_afd['estados_usados']
            partes_q = []
            # Divide la lista de estados en bloques de 15 para forzar el salto de línea
            for i in range(0, len(estados_q), 15):
                partes_q.append(', '.join(estados_q[i:i + 15]))
            
            # Une los bloques con saltos de línea para el mensaje de estado
            estado_text = "Estados seleccionados: " + (",\n".join(partes_q))
            # --- FIN DE LA MEJORA ---
            
            self.status_var.set(estado_text) # Asigna el texto formateado al mensaje de estado

    def actualizar_comboboxes(self):
        """Rellena los Comboboxes de estado (Inicial, Origen, Destino) con los estados usados (Q)."""
        estados = self.logica.config_afd['estados_usados']
        # Actualiza las opciones disponibles
        self.combo_inicial['values'] = estados
        self.combo_origen['values'] = estados
        self.combo_destino['values'] = estados

        # Asegura que el valor seleccionado sea un estado válido, o establece el primero
        if estados:
            if self.estado_inicial_var.get() not in estados:
                self.estado_inicial_var.set(estados[0])
            if self.origen_var.get() not in estados:
                self.origen_var.set(estados[0])
            if self.destino_var.get() not in estados:
                self.destino_var.set(estados[0])
        else:
            # Limpia los campos si no hay estados
            self.estado_inicial_var.set('')
            self.origen_var.set('')
            self.destino_var.set('')
            self.estado_inicial_var.set('')

    def actualizar_resumen_afd(self):
        """Actualiza las etiquetas del panel derecho que muestran el resumen de la quíntupla."""
        config = self.logica.config_afd
        
        # Recoge el alfabeto y los finales del campo de entrada para el resumen
        alfabeto_str = self.alfabeto_var.get().replace(' ', '')
        alfabeto_definido = set(s for s in alfabeto_str.split(',') if s)
        finales_str = self.estados_finales_var.get().replace(' ', '')
        finales = set(s for s in finales_str.split(',') if s)

        # LÓGICA DE CORTE PARA Q: Inserta un salto de línea cada 15 estados para mejor visualización
        estados_q = config['estados_usados']
        partes_q = []
        # Divide la lista de estados en bloques de 15
        for i in range(0, len(estados_q), 15):
            # Genera la cadena del bloque actual
            partes_q.append(', '.join(estados_q[i:i + 15]))
        
        # Une los bloques con saltos de línea (y sangría para alineación) y agrega la etiqueta Q:
        q_text = "Q: {" + (",\n    ".join(partes_q)) + "}"

        # Actualiza las variables de texto
        self.info_q.set(q_text) # Usa el texto formateado
        self.info_sigma.set(f"Σ: {{{', '.join(sorted(list(alfabeto_definido)))}}}")
        self.info_q0.set(f"q₀: {self.estado_inicial_var.get()}")
        self.info_f.set(f"F: {{{', '.join(sorted(list(finales)))}}}")

    def generar_y_exportar(self):
        """
        Función que se ejecuta al presionar el botón GENERAR. 
        Realiza la validación final del AFD, genera el grafo y lo exporta a un archivo.
        """
        # 1. Recopilar datos de la UI y validar en la lógica
        estado_inicial = self.estado_inicial_var.get()
        estados_finales_str = self.estados_finales_var.get()
        alfabeto_str = self.alfabeto_var.get()

        # Llama a la validación final del AFD (completitud)
        if not self.logica.validar_configuracion_final(estado_inicial, estados_finales_str, alfabeto_str):
            self.status_var.set("❌ Error de validación. Revise los parámetros.")
            return

        self.status_var.set("👍 Configuración validada. Lista para generar.")
        
        # 2. Generar el grafo
        try:
            dot = self.logica.generar_grafo()
            
            # 3. Guardar archivo (diálogo de la UI)
            # Abre el diálogo para seleccionar la ubicación y el nombre del archivo
            filepath = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                title="Guardar el diagrama del AFD como PNG"
            )

            if filepath:
                base_name = os.path.splitext(filepath)[0]
                # Renderiza el grafo usando Graphviz
                dot.render(base_name, view=False, format='png', cleanup=True)
                self.status_var.set(f"✅ ¡Éxito! AFD generado y guardado en:\n{base_name}.png")
                messagebox.showinfo("Generación Exitosa", f"El diagrama del AFD se ha generado y guardado correctamente en: \n{base_name}.png")
            else:
                self.status_var.set("Generación cancelada por el usuario.")

        except Exception as e:
            # Manejo de errores durante la generación o exportación (ej. Graphviz no instalado)
            error_msg = f"❌ Ocurrió un error al generar/exportar el AFD: {e}"
            self.status_var.set(error_msg)
            messagebox.showerror("Error Crítico", error_msg)
