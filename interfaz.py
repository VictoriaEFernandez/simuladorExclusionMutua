# Importaciones de PyQt6 para la interfaz gráfica
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QTextEdit, QGroupBox, 
                             QTableWidget, QTableWidgetItem, QProgressBar,
                             QComboBox, QSpinBox, QSplitter, QScrollArea,
                             QAbstractItemView)
from PyQt6.QtCore import QTimer, Qt  # Importa temporizador y constantes de Qt
from PyQt6.QtGui import QColor  # Importa colores para celdas y elementos

# Clase principal de la interfaz del simulador
class InterfazSimulador(QMainWindow):
    def __init__(self, simulador):
        super().__init__()  # Inicializa la ventana principal
        self.simulador = simulador  # Referencia al objeto simulador
        self.timer = QTimer()  # Crea un temporizador para la actualización automática
        self.timer.timeout.connect(self.actualizar_interfaz)  # Cada tick llama a actualizar_interfaz
        self.init_ui()  # Inicializa la interfaz gráfica
    
    # Inicialización de la interfaz
    def init_ui(self):
        self.setWindowTitle("Simulador de Gestión de Procesos y Memoria - UCP")  # Título de la ventana
        self.setGeometry(100, 100, 1400, 900)  # Posición y tamaño de la ventana
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)  # Asigna el widget central a la ventana
        main_layout = QVBoxLayout(central_widget)  # Layout principal vertical
        
        # Título
        titulo = QLabel("Simulador de Gestión de Procesos y Memoria")
        titulo.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")  # Estilo del título
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Centrar el título
        main_layout.addWidget(titulo)  # Añade al layout
        
        # Panel de control
        main_layout.addWidget(self.crear_panel_control())
        
        # Splitter principal horizontal
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Panel izquierdo: Procesos y Memoria
        panel_izq = QWidget()
        layout_izq = QVBoxLayout(panel_izq)
        layout_izq.addWidget(self.crear_panel_estadisticas())  # Panel de estadísticas
        layout_izq.addWidget(self.crear_panel_procesos())  # Panel de procesos
        layout_izq.addWidget(self.crear_panel_memoria())  # Panel de memoria
        splitter.addWidget(panel_izq)  # Añade panel izquierdo al splitter
        
        # Panel derecho: Tabla de páginas y logs
        panel_der = QWidget()
        layout_der = QVBoxLayout(panel_der)
        layout_der.addWidget(self.crear_panel_tabla_paginas())  # Panel tabla de páginas
        layout_der.addWidget(self.crear_panel_logs())  # Panel de logs
        splitter.addWidget(panel_der)  # Añade panel derecho al splitter
        
        splitter.setSizes([700, 700])  # Tamaño inicial de los paneles
        main_layout.addWidget(splitter)  # Añade splitter al layout principal
        
        # Información de profesores
        info = QLabel("Profesores: Lic. Portel Marcos; Ing. Ferrando Pedro | Universidad de la Cuenca del Plata")
        info.setStyleSheet("font-size: 10px; color: gray; padding: 5px;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(info)
    
    # Panel de control con botones y configuraciones
    def crear_panel_control(self):
        group = QGroupBox("Control de Simulación")  # Agrupador
        layout = QHBoxLayout()  # Layout horizontal

        # Selector de modo de memoria
        layout.addWidget(QLabel("Modo:"))
        self.combo_modo = QComboBox()
        self.combo_modo.addItems(["paginacion", "compactacion"])  # Opciones de memoria
        self.combo_modo.setCurrentText(self.simulador.gestor_memoria.modo)  # Valor inicial
        self.combo_modo.currentTextChanged.connect(self.cambiar_modo_memoria)  # Evento cambio
        layout.addWidget(self.combo_modo)

        # Información LRU
        label_lru = QLabel("(LRU siempre activo)")
        label_lru.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(label_lru)

        # Configuración de Quantum
        layout.addWidget(QLabel("Quantum:"))
        self.spin_quantum = QSpinBox()
        self.spin_quantum.setRange(1, 10)  # Rango de quantum
        self.spin_quantum.setValue(self.simulador.quantum)  # Valor inicial
        self.spin_quantum.setSingleStep(1)
        self.spin_quantum.setMinimumWidth(60)
        self.spin_quantum.setSuffix(" ut")  # Unidades de tiempo
        self.spin_quantum.valueChanged.connect(self.cambiar_quantum)
        layout.addWidget(self.spin_quantum)

        # Velocidad de simulación
        layout.addWidget(QLabel("Velocidad (ms):"))
        self.spin_velocidad = QSpinBox()
        self.spin_velocidad.setRange(100, 5000)  # Rango de velocidad
        self.spin_velocidad.setValue(1000)  # Valor inicial
        self.spin_velocidad.setSingleStep(100)
        self.spin_velocidad.setMinimumWidth(80)
        layout.addWidget(self.spin_velocidad)

        # Espaciador flexible
        layout.addStretch()

        # Botón iniciar
        self.btn_iniciar = QPushButton("▶ Iniciar")
        self.btn_iniciar.clicked.connect(self.iniciar_simulacion)
        layout.addWidget(self.btn_iniciar)

        # Botón pausar
        self.btn_pausar = QPushButton("⏸ Pausar")
        self.btn_pausar.clicked.connect(self.pausar_simulacion)
        self.btn_pausar.setEnabled(False)  # Inicialmente deshabilitado
        layout.addWidget(self.btn_pausar)

        # Botón reiniciar
        self.btn_reiniciar = QPushButton("⟲ Reiniciar")
        self.btn_reiniciar.clicked.connect(self.reiniciar_simulacion)
        layout.addWidget(self.btn_reiniciar)

        # Botón crear proceso
        self.btn_crear_proceso = QPushButton("➕ Crear Proceso")
        self.btn_crear_proceso.clicked.connect(self.crear_proceso)
        layout.addWidget(self.btn_crear_proceso)

        group.setLayout(layout)  # Asigna layout al group
        return group

    # Panel de estadísticas del sistema
    def crear_panel_estadisticas(self):
        group = QGroupBox("Estadísticas del Sistema")
        layout = QVBoxLayout()
        
        self.label_stats = QLabel()
        self.label_stats.setStyleSheet("font-family: monospace; padding: 10px;")
        
        # Barra de memoria
        self.progress_memoria = QProgressBar()
        self.progress_memoria.setRange(0, 100)
        self.progress_memoria.setTextVisible(True)
        self.progress_memoria.setFormat("Memoria: %p%")
        
        layout.addWidget(self.label_stats)
        layout.addWidget(self.progress_memoria)
        
        group.setLayout(layout)
        return group
    
    # Panel con tabla de procesos
    def crear_panel_procesos(self):
        """Crea el panel con la tabla de procesos"""
        group = QGroupBox("Estado de Procesos")
        layout = QVBoxLayout()
        
        self.tabla_procesos = QTableWidget()
        self.tabla_procesos.setColumnCount(6)  # Columnas PID, Estado, Memoria, Tiempo, Recurso, Tiene recurso
        self.tabla_procesos.setHorizontalHeaderLabels(
            ["PID", "Estado", "Memoria", "Tiempo Rest.", "Recurso", "Tiene Recurso"]
        )
        self.tabla_procesos.setAlternatingRowColors(True)
        self.tabla_procesos.setMinimumHeight(150)
        
        # Configura scroll
        self.tabla_procesos.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tabla_procesos.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        
        layout.addWidget(self.tabla_procesos)
        group.setLayout(layout)
        return group
    
    # Panel de visualización de memoria
    def crear_panel_memoria(self):
        """Crea el panel de visualización de memoria con scroll"""
        group = QGroupBox("Visualización de Memoria")
        layout = QVBoxLayout()
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMinimumHeight(200)
        
        self.label_memoria = QLabel()
        self.label_memoria.setStyleSheet("""
            QLabel {
                font-family: monospace; 
                background: white; 
                color: black;
                padding: 15px; 
                border: 2px solid #2196F3;
                border-radius: 5px;
            }
        """)
        self.label_memoria.setWordWrap(True)
        self.label_memoria.setTextFormat(Qt.TextFormat.RichText)
        self.label_memoria.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        scroll_area.setWidget(self.label_memoria)
        layout.addWidget(scroll_area)
        group.setLayout(layout)
        return group
    
    # Panel tabla de páginas
    def crear_panel_tabla_paginas(self):
        """Crea el panel con la tabla de páginas"""
        group = QGroupBox("Tabla de Páginas")
        layout = QVBoxLayout()
        
        self.tabla_paginas = QTableWidget()
        self.tabla_paginas.setColumnCount(4)  # PID, Memoria, Último Uso, Terminado
        self.tabla_paginas.setHorizontalHeaderLabels(
            ["PID", "Memoria", "Último Uso", "Terminado"]
        )
        self.tabla_paginas.setAlternatingRowColors(True)
        self.tabla_paginas.setMinimumHeight(150)
        self.tabla_paginas.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tabla_paginas.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        
        layout.addWidget(self.tabla_paginas)
        group.setLayout(layout)
        return group
    
    # Panel de logs
    def crear_panel_logs(self):
        group = QGroupBox("Registro de Eventos")
        layout = QVBoxLayout()
        
        self.text_logs = QTextEdit()
        self.text_logs.setReadOnly(True)
        self.text_logs.setStyleSheet("font-family: monospace; font-size: 11px;")
        
        btn_limpiar_logs = QPushButton("Limpiar Logs")
        btn_limpiar_logs.clicked.connect(self.limpiar_logs)
        
        layout.addWidget(self.text_logs)
        layout.addWidget(btn_limpiar_logs)
        group.setLayout(layout)
        return group
    
    # Función iniciar simulación
    def iniciar_simulacion(self):
        """Inicia la simulación"""
        self.simulador.iniciar()
        self.timer.start(self.spin_velocidad.value())  # Activa timer con velocidad
        self.btn_iniciar.setEnabled(False)
        self.btn_pausar.setEnabled(True)
        self.actualizar_logs()
    
    # Función pausar simulación
    def pausar_simulacion(self):
        """Pausa la simulación"""
        self.simulador.pausar()
        self.timer.stop()
        self.btn_iniciar.setEnabled(True)
        self.btn_pausar.setEnabled(False)
        self.actualizar_logs()
    
    # Función reiniciar simulación
    def reiniciar_simulacion(self):
        """Reinicia la simulación"""
        self.timer.stop()
        self.simulador.reiniciar()
        self.btn_iniciar.setEnabled(True)
        self.btn_pausar.setEnabled(False)
        self.actualizar_interfaz()
        self.text_logs.clear()
        self.actualizar_logs()
    
    # Función crear proceso aleatorio
    def crear_proceso(self):
        """Crea un nuevo proceso aleatorio"""
        self.simulador.crear_proceso_aleatorio()
        self.actualizar_interfaz()
        self.actualizar_logs()
    
    # Cambiar modo de memoria
    def cambiar_modo_memoria(self, modo):
        """Cambia el modo de gestión de memoria"""
        self.simulador.gestor_memoria.modo = modo
        self.actualizar_logs()
    
    # Cambiar quantum
    def cambiar_quantum(self, valor):
        """Cambia el quantum del algoritmo Round Robin"""
        self.simulador.quantum = valor
        self._agregar_log_interfaz(f"Quantum cambiado a {valor} unidades de tiempo")
        self.actualizar_logs()
    
    # Función interna para agregar logs
    def _agregar_log_interfaz(self, mensaje):
        """Agrega un mensaje al log del simulador"""
        import time
        timestamp = time.strftime("%H:%M:%S")  # Hora actual
        self.simulador.historial_global.append(f"[{timestamp}] {mensaje}")
    
    # Actualiza toda la interfaz
    def actualizar_interfaz(self):
        """Actualiza toda la interfaz"""
        if self.simulador.ejecutando:
            self.simulador.ejecutar_ciclo()
        
        self.actualizar_estadisticas()
        self.actualizar_tabla_procesos()
        self.actualizar_visualizacion_memoria()
        self.actualizar_tabla_paginas_widget()
        self.actualizar_logs()
    
    # Actualizar panel de estadísticas
    def actualizar_estadisticas(self):
        """Actualiza el panel de estadísticas"""
        stats = self.simulador.obtener_estadisticas()
        
        texto = f"""
Procesos Nuevos:      {stats['nuevos']}
Procesos Listos:      {stats['listos']}
Procesos Ejecutando:  {stats['ejecutando']}
Procesos Bloqueados:  {stats['bloqueados']}
Procesos Terminados:  {stats['terminados']}

Memoria Total:  {self.simulador.gestor_memoria.limite} unidades
Memoria Usada:  {stats['memoria_usada']} unidades
Memoria Libre:  {stats['memoria_libre']} unidades

Algoritmo de Scheduling: Round Robin (Quantum={self.simulador.quantum})
Algoritmo de Reemplazo: LRU (siempre activo)
Modo de Gestión: {self.simulador.gestor_memoria.modo.upper()}
Recurso: {self.simulador.recurso.nombre} - {'LIBRE' if self.simulador.recurso.esta_disponible() else f'En uso por P{self.simulador.recurso.quien_lo_usa()}'}
        """
        
        self.label_stats.setText(texto)
        self.progress_memoria.setValue(int(stats['porcentaje_memoria']))
        
        # Cambiar color de barra según porcentaje
        if stats['porcentaje_memoria'] > 80:
            self.progress_memoria.setStyleSheet("QProgressBar::chunk { background-color: #ff4444; }")
        elif stats['porcentaje_memoria'] > 60:
            self.progress_memoria.setStyleSheet("QProgressBar::chunk { background-color: #ffaa00; }")
        else:
            self.progress_memoria.setStyleSheet("QProgressBar::chunk { background-color: #44ff44; }")
    
    # Actualizar tabla de procesos
    def actualizar_tabla_procesos(self):
        """Actualiza la tabla de procesos"""
        procesos = self.simulador.obtener_todos_procesos()
        todos_procesos = []
        
        for estado, lista in procesos.items():
            todos_procesos.extend(lista)  # Combina todos los procesos en una lista
        
        self.tabla_procesos.setRowCount(len(todos_procesos))  # Cantidad de filas
        
        for i, proceso in enumerate(todos_procesos):
            # PID
            self.tabla_procesos.setItem(i, 0, QTableWidgetItem(f"P{proceso.pid}"))
            
            # Estado con color
            estado_item = QTableWidgetItem(proceso.estado.value)
            if proceso.estado.value == "Ejecutando":
                estado_item.setBackground(QColor("#90EE90"))
            elif proceso.estado.value == "Bloqueado":
                estado_item.setBackground(QColor("#FFB6C6"))
            elif proceso.estado.value == "Listo":
                estado_item.setBackground(QColor("#ADD8E6"))
            elif proceso.estado.value == "Nuevo":
                estado_item.setBackground(QColor("#FFFFE0"))
            elif proceso.estado.value == "Terminado":
                estado_item.setBackground(QColor("#D3D3D3"))
            self.tabla_procesos.setItem(i, 1, estado_item)
            
            # Memoria requerida
            self.tabla_procesos.setItem(i, 2, QTableWidgetItem(str(proceso.memoria_requerida)))
            
            # Tiempo restante
            self.tabla_procesos.setItem(i, 3, QTableWidgetItem(
                f"{proceso.tiempo_restante}/{proceso.tiempo_ejecucion}"
            ))
            
            # Necesita recurso
            self.tabla_procesos.setItem(i, 4, QTableWidgetItem(
                "Sí" if proceso.necesita_recurso else "No"
            ))
            
            # Tiene recurso
            self.tabla_procesos.setItem(i, 5, QTableWidgetItem(
                "Sí" if proceso.tiene_recurso else "No"
            ))
        
        self.tabla_procesos.resizeColumnsToContents()
    
    # Actualizar visualización de memoria
    def actualizar_visualizacion_memoria(self):
        """Actualiza la visualización gráfica de la memoria principal"""
        limite = self.simulador.gestor_memoria.limite
        ocupada = self.simulador.gestor_memoria.ocupada
        
        bloques_totales = 50
        bloques_ocupados = int((ocupada / limite) * bloques_totales) if limite > 0 else 0
        bloques_libres = bloques_totales - bloques_ocupados
        
        visual = "<div style='font-size: 14px; line-height: 1.8; color: black;'>"
        
        visual += "<div style='background: #e0e0e0; padding: 10px; border-radius: 5px; font-size: 16px; margin-bottom: 15px;'>"
        visual += "<span style='color: #2196F3; font-weight: bold;'>" + "█" * bloques_ocupados + "</span>"
        visual += "<span style='color: #BDBDBD;'>" + "░" * bloques_libres + "</span>"
        visual += "</div>"
        
        tabla_pag = self.simulador.gestor_memoria.obtener_tabla_paginas()
        if tabla_pag:
            visual += "<b style='font-size: 15px;'>PROCESOS EN MEMORIA:</b><br><br>"
            for pid, datos in sorted(tabla_pag.items()):
                if datos['terminado']:
                    visual += f"<div style='padding: 8px; background: #ffebee; border-left: 4px solid #f44336; margin: 5px 0; border-radius: 3px;'>"
                    visual += f"<span style='color: #666;'><b>P{pid}</b>: {datos['memoria']} unidades <i>[TERMINADO]</i></span>"
                    visual += f"</div>"
                else:
                    visual += f"<div style='padding: 8px; background: #e3f2fd; border-left: 4px solid #2196F3; margin: 5px 0; border-radius: 3px;'>"
                    visual += f"<span style='color: #000;'><b>P{pid}</b>: {datos['memoria']} unidades <b>[ACTIVO]</b></span>"
                    visual += f"</div>"
        else:
            visual += "<i style='color: #999; font-size: 13px;'>No hay procesos en memoria</i>"
        
        visual += "</div>"
        self.label_memoria.setText(visual)
    
    # Actualizar tabla de páginas
    def actualizar_tabla_paginas_widget(self):
        """Actualiza la tabla de páginas"""
        tabla_pag = self.simulador.gestor_memoria.obtener_tabla_paginas()
        
        self.tabla_paginas.setRowCount(len(tabla_pag))
        
        for i, (pid, datos) in enumerate(sorted(tabla_pag.items())):
            self.tabla_paginas.setItem(i, 0, QTableWidgetItem(f"P{pid}"))  # PID
            self.tabla_paginas.setItem(i, 1, QTableWidgetItem(str(datos['memoria'])))  # Memoria
            
            import time
            tiempo_transcurrido = time.time() - datos['ultimo_uso']  # Último uso
            self.tabla_paginas.setItem(i, 2, QTableWidgetItem(f"{tiempo_transcurrido:.1f}s"))
            
            terminado_item = QTableWidgetItem("Sí" if datos['terminado'] else "No")
            if datos['terminado']:
                terminado_item.setBackground(QColor("#FFB6C6"))  # Resaltar terminado
            self.tabla_paginas.setItem(i, 3, terminado_item)
        
        self.tabla_paginas.resizeColumnsToContents()
    
    # Actualizar logs
    def actualizar_logs(self):
        """Actualiza el panel de logs"""
        historial = self.simulador.obtener_historial_completo()
        
        scrollbar = self.text_logs.verticalScrollBar()
        estaba_al_final = scrollbar.value() == scrollbar.maximum()  # Detecta si scroll estaba al final
        
        ultimos_mensajes = historial[-100:] if len(historial) > 100 else historial  # Limita a 100
        
        self.text_logs.setPlainText("\n".join(ultimos_mensajes))
        
        if estaba_al_final or scrollbar.maximum() == 0:
            scrollbar.setValue(scrollbar.maximum())
    
    # Limpiar logs
    def limpiar_logs(self):
        """Limpia el panel de logs"""
        self.text_logs.clear()
        self.simulador.historial_global.clear()
        self.simulador.gestor_memoria.limpiar_historial()
        self.simulador.recurso.limpiar_historial()
