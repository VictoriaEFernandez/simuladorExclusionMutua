# Importaciones de PyQt6 para la interfaz gráfica
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QTextEdit, QGroupBox, 
                             QTableWidget, QTableWidgetItem, QProgressBar,
                             QComboBox, QSpinBox, QSplitter, QScrollArea,
                             QAbstractItemView)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QColor
import time # Necesario para calcular el tiempo transcurrido en el log y el LRU

class InterfazSimulador(QMainWindow):
    def __init__(self, simulador):
        super().__init__()
        self.simulador = simulador
        self.timer = QTimer()
        self.timer.timeout.connect(self.actualizar_interfaz)
        
        # Inicialización de estado para detectar la finalización de procesos
        self.ultimo_estado_procesos = 0
        
        self.init_ui()
    
    def formatear_memoria(self, mb):
        """
        Formatea la memoria de MB a GB o MB según el tamaño.
        
        Args:
            mb (int/float): Memoria en megabytes
            
        Returns:
            str: Memoria formateada (ej: "1.5 GB" o "512 MB")
        """
        if mb >= 1024:
            gb = mb / 1024
            return f"{gb:.2f} GB"
        else:
            return f"{int(mb)} MB"
    
    def init_ui(self):
        self.setWindowTitle("Simulador de Gestión de Procesos y Memoria - UCP")
        self.setGeometry(100, 100, 1400, 900)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Título
        titulo = QLabel("Simulador de Gestión de Procesos y Memoria")
        titulo.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(titulo)
        
        # Panel de control
        main_layout.addWidget(self.crear_panel_control())
        
        # Splitter principal
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Panel izquierdo: Procesos y Memoria
        panel_izq = QWidget()
        layout_izq = QVBoxLayout(panel_izq)
        layout_izq.addWidget(self.crear_panel_estadisticas())
        layout_izq.addWidget(self.crear_panel_procesos())
        layout_izq.addWidget(self.crear_panel_memoria())
        splitter.addWidget(panel_izq)
        
        # Panel derecho: Tabla de páginas y logs
        panel_der = QWidget()
        layout_der = QVBoxLayout(panel_der)
        layout_der.addWidget(self.crear_panel_tabla_paginas())
        layout_der.addWidget(self.crear_panel_logs())
        splitter.addWidget(panel_der)
        
        splitter.setSizes([700, 700])
        main_layout.addWidget(splitter)
        
        # Info profesores
        info = QLabel("Profesores: Lic. Portel Marcos; Ing. Ferrando Pedro | Universidad de la Cuenca del Plata")
        info.setStyleSheet("font-size: 10px; color: gray; padding: 5px;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(info)
    
    def crear_panel_control(self):
        """Crea el panel de control con todas las opciones de configuración"""
        group = QGroupBox("Control de Simulación")
        layout = QHBoxLayout()
        
        # ===== SELECTOR DE TAMAÑO DE MEMORIA (REAL) =====
        layout.addWidget(QLabel("Memoria RAM:"))
        self.combo_memoria = QComboBox()
        # Opciones de memoria realistas en GB/MB
        self.combo_memoria.addItems(["512 MB", "1 GB", "2 GB", "4 GB", "8 GB", "16 GB", "32 GB"])
        self.combo_memoria.setCurrentText("16 GB")  # Valor por defecto
        # Conexión a la nueva función para cambiar el tamaño
        self.combo_memoria.currentTextChanged.connect(self.cambiar_tamanio_memoria)
        self.combo_memoria.setToolTip("Tamaño de la memoria RAM del sistema")
        layout.addWidget(self.combo_memoria) # Agregado al layout
        
        # ===== SELECTOR DE RECURSO COMPARTIDO =====
        layout.addWidget(QLabel("Recurso:"))
        self.combo_recurso = QComboBox()
        # Opciones de recursos compartidos
        self.combo_recurso.addItems(["Impresora", "Scanner", "Puerto USB", "Disco", "Red"])
        self.combo_recurso.setCurrentText("Impresora")  # Valor por defecto
        # Conexión a la nueva función para cambiar el recurso
        self.combo_recurso.currentTextChanged.connect(self.cambiar_nombre_recurso)
        self.combo_recurso.setToolTip("Recurso compartido con exclusión mutua")
        layout.addWidget(self.combo_recurso) # Agregado al layout
        
        # ===== SELECTOR DE MODO DE MEMORIA =====
        layout.addWidget(QLabel("Modo:"))
        self.combo_modo = QComboBox()
        self.combo_modo.addItems(["paginacion", "compactacion"])
        self.combo_modo.setCurrentText(self.simulador.gestor_memoria.modo)
        self.combo_modo.currentTextChanged.connect(self.cambiar_modo_memoria)
        layout.addWidget(self.combo_modo) # Agregado al layout
        
        # Info LRU
        label_lru = QLabel("(LRU siempre activo)")
        label_lru.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(label_lru) # Agregado al layout
        
        # ===== SELECTOR DE QUANTUM =====
        layout.addWidget(QLabel("Quantum:"))
        self.spin_quantum = QSpinBox()
        self.spin_quantum.setRange(1, 10)  # Quantum entre 1 y 10
        self.spin_quantum.setValue(self.simulador.quantum)  # Valor actual (2)
        self.spin_quantum.setSingleStep(1)
        self.spin_quantum.setMinimumWidth(60)
        self.spin_quantum.setSuffix(" ut")  # ut = unidades de tiempo
        self.spin_quantum.valueChanged.connect(self.cambiar_quantum)
        self.spin_quantum.setToolTip("Tiempo de CPU asignado a cada proceso (Round Robin)")
        layout.addWidget(self.spin_quantum) # Agregado al layout
        
        # ===== VELOCIDAD DE SIMULACIÓN =====
        layout.addWidget(QLabel("Velocidad (ms):"))
        self.spin_velocidad = QSpinBox()
        self.spin_velocidad.setRange(100, 5000)
        self.spin_velocidad.setValue(1000)
        self.spin_velocidad.setSingleStep(100)
        self.spin_velocidad.setMinimumWidth(80)  # Ancho mínimo para mostrar 4 dígitos
        layout.addWidget(self.spin_velocidad) # Agregado al layout
        
        # ===== BOTONES DE CONTROL =====
        self.btn_iniciar = QPushButton("▶ Iniciar")
        self.btn_iniciar.clicked.connect(self.iniciar_simulacion)
        layout.addWidget(self.btn_iniciar) # Agregado al layout
        
        self.btn_pausar = QPushButton("⏸ Pausar")
        self.btn_pausar.clicked.connect(self.pausar_simulacion)
        self.btn_pausar.setEnabled(False)
        layout.addWidget(self.btn_pausar) # Agregado al layout
        
        self.btn_reiniciar = QPushButton("⟲ Reiniciar")
        self.btn_reiniciar.clicked.connect(self.reiniciar_simulacion)
        layout.addWidget(self.btn_reiniciar) # Agregado al layout
        
        self.btn_crear_proceso = QPushButton("➕ Crear Proceso")
        self.btn_crear_proceso.clicked.connect(self.crear_proceso)
        layout.addWidget(self.btn_crear_proceso) # Agregado al layout
        
        layout.addStretch()
        
        group.setLayout(layout)
        return group
    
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
    
    def crear_panel_procesos(self):
        """Crea el panel con la tabla de procesos"""
        group = QGroupBox("Estado de Procesos")
        layout = QVBoxLayout()
        
        # Tabla de procesos con scroll automático
        self.tabla_procesos = QTableWidget()
        self.tabla_procesos.setColumnCount(7)  # Agregamos columna para nombre
        self.tabla_procesos.setHorizontalHeaderLabels(
            ["PID", "Aplicación", "Estado", "Memoria", "Tiempo Rest.", "Recurso", "Tiene Recurso"]
        )
        self.tabla_procesos.setAlternatingRowColors(True)
        self.tabla_procesos.setMinimumHeight(150)  # Altura mínima
        
        # Configurar scroll y ajuste de contenido
        self.tabla_procesos.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tabla_procesos.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        
        layout.addWidget(self.tabla_procesos)
        group.setLayout(layout)
        return group
    
    def crear_panel_memoria(self):
        """Crea el panel de visualización de memoria con scroll"""
        group = QGroupBox("Visualización de Memoria")
        layout = QVBoxLayout()
        
        # Crear un QScrollArea para permitir desplazamiento
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)  # Permite redimensionar el contenido
        scroll_area.setMinimumHeight(200)  # Altura mínima
        
        # Label para visualización de memoria con HTML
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
        
        # Agrega el label al scroll area
        scroll_area.setWidget(self.label_memoria)
        
        # Agrega el scroll area al layout
        layout.addWidget(scroll_area)
        
        group.setLayout(layout)
        return group
    
    def crear_panel_tabla_paginas(self):
        """Crea el panel con la tabla de páginas"""
        group = QGroupBox("Tabla de Páginas")
        layout = QVBoxLayout()
        
        # Tabla de páginas con scroll
        self.tabla_paginas = QTableWidget()
        self.tabla_paginas.setColumnCount(4)
        self.tabla_paginas.setHorizontalHeaderLabels(
            ["PID", "Memoria", "Último Uso", "Terminado"]
        )
        self.tabla_paginas.setAlternatingRowColors(True)
        self.tabla_paginas.setMinimumHeight(150)  # Altura mínima
        
        # Configurar scroll suave
        self.tabla_paginas.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tabla_paginas.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        
        layout.addWidget(self.tabla_paginas)
        group.setLayout(layout)
        return group
    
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
    
    def iniciar_simulacion(self):
        """Inicia la simulación"""
        self.simulador.iniciar()
        self.timer.start(self.spin_velocidad.value())
        self.btn_iniciar.setEnabled(False)
        self.btn_pausar.setEnabled(True)
        # Bloquear configuración al iniciar
        self.bloquear_configuracion()
        self.actualizar_logs()
    
    def pausar_simulacion(self):
        """Pausa la simulación"""
        self.simulador.pausar()
        self.timer.stop()
        self.btn_iniciar.setEnabled(True)
        self.btn_pausar.setEnabled(False)
        self.actualizar_logs()
    
    def reiniciar_simulacion(self):
        """Reinicia la simulación"""
        self.timer.stop()
        self.simulador.reiniciar()
        self.btn_iniciar.setEnabled(True)
        self.btn_pausar.setEnabled(False)
        
        # Desbloquea la configuración al reiniciar
        self.desbloquear_configuracion()
        
        # Reinicia el estado de detección de finalización
        self.ultimo_estado_procesos = 0
        
        self.actualizar_interfaz()
        self.text_logs.clear()
        self.actualizar_logs()
    
    def crear_proceso(self):
        """Crea un nuevo proceso aleatorio"""
        self.simulador.crear_proceso_aleatorio()
        
        # Bloquea la configuración al crear el primer proceso
        self.bloquear_configuracion()
        
        self.actualizar_interfaz()
        self.actualizar_logs()
    
    def cambiar_modo_memoria(self, modo):
        """
        Cambia el modo de gestión de memoria.
        Solo se puede cambiar si no hay procesos activos.
        """
        # Verifica si hay procesos en el sistema
        stats = self.simulador.obtener_estadisticas()
        total_procesos = (stats['nuevos'] + stats['listos'] + 
                          stats['ejecutando'] + stats['bloqueados'])
        
        # Si hay procesos activos, no permite el cambio
        if total_procesos > 0:
            self._agregar_log_interfaz(f"⚠️ No se puede cambiar el modo con procesos activos")
            # Revierte el cambio en el combobox
            self.combo_modo.setCurrentText(self.simulador.gestor_memoria.modo)
            return
        
        # Cambia el modo si no hay procesos
        self.simulador.gestor_memoria.modo = modo
        self._agregar_log_interfaz(f"Modo de gestión cambiado a: {modo.upper()}")
        self.actualizar_logs()
    
    def cambiar_tamanio_memoria(self, texto):
        """
        Cambia el tamaño de la memoria RAM del sistema.
        Convierte GB/MB a MB internamente.
        Solo se puede cambiar si no hay procesos.
        """
        # Verifica si hay procesos en el sistema
        stats = self.simulador.obtener_estadisticas()
        total_procesos = (stats['nuevos'] + stats['listos'] + 
                          stats['ejecutando'] + stats['bloqueados'] + 
                          stats['terminados'])
        
        # Si hay procesos, no permite el cambio
        if total_procesos > 0:
            # Comentario: Bloqueamos el cambio de memoria si hay procesos
            self._agregar_log_interfaz(f"⚠️ No se puede cambiar la memoria con procesos existentes")
            # Devolver el combobox a su valor anterior (o forzar una re-lectura)
            # Esto asume que el simulador mantiene el valor anterior si el cambio falla
            return
        
        # Convierte el texto a MB
        if "GB" in texto:
            gb = float(texto.replace(" GB", ""))
            mb = gb * 1024  # Conversión de GB a MB
        else:  # MB
            mb = int(texto.replace(" MB", ""))
        
        # Actualiza el límite de memoria
        self.simulador.gestor_memoria.limite = mb
        self.simulador.gestor_memoria.ocupada = 0
        self.simulador.gestor_memoria.tabla_paginas.clear()
        
        self._agregar_log_interfaz(f"💾 Memoria RAM configurada: {texto} ({mb} MB)")
        self.actualizar_interfaz()
    
    def cambiar_nombre_recurso(self, nombre):
        """
        Cambia el nombre del recurso compartido.
        Solo se puede cambiar si no hay procesos.
        """
        # Verifica si hay procesos en el sistema
        stats = self.simulador.obtener_estadisticas()
        total_procesos = (stats['nuevos'] + stats['listos'] + 
                          stats['ejecutando'] + stats['bloqueados'] + 
                          stats['terminados'])
        
        # Si hay procesos, no permite el cambio
        if total_procesos > 0:
            self._agregar_log_interfaz(f"⚠️ No se puede cambiar el recurso con procesos existentes")
            return
        
        # Cambia el nombre del recurso
        self.simulador.recurso.nombre = nombre
        self._agregar_log_interfaz(f"🔧 Recurso compartido configurado: {nombre}")
        self.actualizar_interfaz()
    
    def bloquear_configuracion(self):
        """
        Bloquea los controles de configuración cuando hay procesos activos.
        """
        # Comentario: Bloqueamos los selectores al crear un proceso o iniciar
        # Deshabilita los selectores de configuración
        self.combo_modo.setEnabled(False)
        self.combo_memoria.setEnabled(False)
        self.combo_recurso.setEnabled(False)
        
        # Cambia el estilo para mostrar que están bloqueados
        estilo_bloqueado = "QComboBox { background-color: #f0f0f0; color: #666; }"
        self.combo_modo.setStyleSheet(estilo_bloqueado)
        self.combo_memoria.setStyleSheet(estilo_bloqueado)
        self.combo_recurso.setStyleSheet(estilo_bloqueado)
    
    def desbloquear_configuracion(self):
        """
        Desbloquea los controles de configuración cuando no hay procesos.
        """
        # Comentario: Desbloqueamos los selectores al reiniciar o al terminar todos los procesos
        # Habilita los selectores de configuración
        self.combo_modo.setEnabled(True)
        self.combo_memoria.setEnabled(True)
        self.combo_recurso.setEnabled(True)
        
        # Restaura el estilo normal
        self.combo_modo.setStyleSheet("")
        self.combo_memoria.setStyleSheet("")
        self.combo_recurso.setStyleSheet("")
    
    def verificar_bloqueo_configuracion(self):
        """
        Verifica si debe bloquear o desbloquear la configuración.
        Se llama cada vez que se actualiza la interfaz.
        """
        stats = self.simulador.obtener_estadisticas()
        
        # Cuenta procesos activos (excluye terminados)
        procesos_activos = (stats['nuevos'] + stats['listos'] + 
                            stats['ejecutando'] + stats['bloqueados'])
        
        # Bloquea si hay procesos activos
        if procesos_activos > 0:
            self.bloquear_configuracion()
        else:
            # Desbloquea solo si TODOS terminaron o si la simulación nunca se inició
            if stats['terminados'] == 0 and not self.simulador.ejecutando:
                 self.desbloquear_configuracion()

    def detectar_finalizacion_procesos(self):
        """
        Detecta cuando TODOS los procesos han terminado.
        Muestra mensaje en rojo y desbloquea configuración.
        """
        stats = self.simulador.obtener_estadisticas()
        
        # Verifica si hay procesos terminados y ninguno activo
        procesos_activos = (stats['nuevos'] + stats['listos'] + 
                            stats['ejecutando'] + stats['bloqueados'])
        
        # Comentario: Detecta el momento exacto en que la simulación finaliza
        # Si antes había procesos activos y ahora no hay ninguno, y hay procesos terminados
        if self.ultimo_estado_procesos > 0 and procesos_activos == 0 and stats['terminados'] > 0:
            # Detener el timer de la simulación
            self.timer.stop()
            self.simulador.pausar()
            self.btn_iniciar.setEnabled(True)
            self.btn_pausar.setEnabled(False)
            
            # Mensaje en rojo en el log
            self._agregar_log_interfaz("🔴 TODOS LOS PROCESOS HAN TERMINADO")
            # Desbloquea la configuración
            self.desbloquear_configuracion()
        
        # Actualiza el estado anterior
        self.ultimo_estado_procesos = procesos_activos
    
    def cambiar_quantum(self, valor):
        """Cambia el quantum del algoritmo Round Robin"""
        self.simulador.quantum = valor
        self._agregar_log_interfaz(f"Quantum cambiado a {valor} unidades de tiempo")
        self.actualizar_logs()
    
    def _agregar_log_interfaz(self, mensaje):
        """Agrega un mensaje al log del simulador"""
        timestamp = time.strftime("%H:%M:%S")
        self.simulador.historial_global.append(f"[{timestamp}] {mensaje}")
    
    def actualizar_interfaz(self):
        """Actualiza toda la interfaz"""
        if self.simulador.ejecutando:
            self.simulador.ejecutar_ciclo()
        
        # Actualiza todos los paneles
        self.actualizar_estadisticas()
        self.actualizar_tabla_procesos()
        self.actualizar_visualizacion_memoria()
        self.actualizar_tabla_paginas_widget()
        self.actualizar_logs()
        
        # Comentario: Nueva función para asegurar el estado correcto del bloqueo de configuración
        self.verificar_bloqueo_configuracion()
        
        # Comentario: Nueva función para detectar la finalización
        self.detectar_finalizacion_procesos()
    
    def actualizar_estadisticas(self):
        """Actualiza el panel de estadísticas"""
        stats = self.simulador.obtener_estadisticas()
        
        texto = f"""
Procesos Nuevos:     {stats['nuevos']}
Procesos Listos:     {stats['listos']}
Procesos Ejecutando: {stats['ejecutando']}
Procesos Bloqueados: {stats['bloqueados']}
Procesos Terminados: {stats['terminados']}

Memoria Total:  {self.formatear_memoria(self.simulador.gestor_memoria.limite)}
Memoria Usada:  {self.formatear_memoria(stats['memoria_usada'])}
Memoria Libre:  {self.formatear_memoria(stats['memoria_libre'])}

Algoritmo de Scheduling: Round Robin (Quantum={self.simulador.quantum})
Algoritmo de Reemplazo: LRU (siempre activo)
Modo de Gestión: {self.simulador.gestor_memoria.modo.upper()}
Recurso: {self.simulador.recurso.nombre} - {'LIBRE' if self.simulador.recurso.esta_disponible() else f'En uso por P{self.simulador.recurso.quien_lo_usa()}'}
        """
        
        self.label_stats.setText(texto)
        self.progress_memoria.setValue(int(stats['porcentaje_memoria']))
        
        # Cambiar color según el uso
        if stats['porcentaje_memoria'] > 80:
            self.progress_memoria.setStyleSheet("QProgressBar::chunk { background-color: #ff4444; }")
        elif stats['porcentaje_memoria'] > 60:
            self.progress_memoria.setStyleSheet("QProgressBar::chunk { background-color: #ffaa00; }")
        else:
            self.progress_memoria.setStyleSheet("QProgressBar::chunk { background-color: #44ff44; }")
    
    def actualizar_tabla_procesos(self):
        """Actualiza la tabla de procesos"""
        procesos = self.simulador.obtener_todos_procesos()
        todos_procesos = []
        
        for estado, lista in procesos.items():
            todos_procesos.extend(lista)
        
        self.tabla_procesos.setRowCount(len(todos_procesos))
        
        for i, proceso in enumerate(todos_procesos):
            # PID
            self.tabla_procesos.setItem(i, 0, QTableWidgetItem(f"P{proceso.pid}"))
            
            # Nombre de la aplicación
            self.tabla_procesos.setItem(i, 1, QTableWidgetItem(proceso.nombre))
            
            # Estado (con color)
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
            self.tabla_procesos.setItem(i, 2, estado_item)
            
            # Memoria
            self.tabla_procesos.setItem(i, 3, QTableWidgetItem(self.formatear_memoria(proceso.memoria_requerida)))
            
            # Tiempo restante
            self.tabla_procesos.setItem(i, 4, QTableWidgetItem(
                f"{proceso.tiempo_restante}/{proceso.tiempo_ejecucion}"
            ))
            
            # Necesita recurso
            self.tabla_procesos.setItem(i, 5, QTableWidgetItem(
                "Sí" if proceso.necesita_recurso else "No"
            ))
            
            # Tiene recurso
            self.tabla_procesos.setItem(i, 6, QTableWidgetItem(
                "Sí" if proceso.tiene_recurso else "No"
            ))
        
        self.tabla_procesos.resizeColumnsToContents()
    
    def actualizar_visualizacion_memoria(self):
        """Actualiza la visualización gráfica de la memoria principal"""
        # Obtiene datos actuales de memoria
        limite = self.simulador.gestor_memoria.limite
        ocupada = self.simulador.gestor_memoria.ocupada
        
        # Calcula cuántos bloques visuales representar
        bloques_totales = 50  # Ancho de la barra en caracteres
        bloques_ocupados = int((ocupada / limite) * bloques_totales) if limite > 0 else 0
        bloques_libres = bloques_totales - bloques_ocupados
        
        # Construye el HTML para visualización simplificada
        visual = "<div style='font-size: 14px; line-height: 1.8; color: black;'>"
        
        # Barra visual con colores
        visual += "<div style='background: #e0e0e0; padding: 10px; border-radius: 5px; font-size: 16px; margin-bottom: 15px;'>"
        visual += "<span style='color: #2196F3; font-weight: bold;'>" + "█" * bloques_ocupados + "</span>"
        visual += "<span style='color: #BDBDBD;'>" + "░" * bloques_libres + "</span>"
        visual += "</div>"
        
        # Obtener procesos de la tabla de páginas y mapear con procesos reales
        tabla_pag = self.simulador.gestor_memoria.obtener_tabla_paginas()
        if tabla_pag:
            visual += "<b style='font-size: 15px;'>PROCESOS EN MEMORIA:</b><br><br>"
            
            # Buscar el nombre de cada proceso
            todos_procesos = self.simulador.obtener_todos_procesos()
            procesos_dict = {}
            for estado, lista in todos_procesos.items():
                for p in lista:
                    procesos_dict[p.pid] = p
            
            # Itera sobre cada proceso en la tabla de páginas
            for pid, datos in sorted(tabla_pag.items()):
                # Formatea la memoria en GB/MB
                memoria_formateada = self.formatear_memoria(datos['memoria'])
                
                # Busca el nombre del proceso
                nombre = f"P{pid}"
                if pid in procesos_dict:
                    nombre = procesos_dict[pid].nombre
                
                if datos['terminado']:
                    # Proceso terminado: color rojo
                    visual += f"<div style='padding: 8px; background: #ffebee; border-left: 4px solid #f44336; margin: 5px 0; border-radius: 3px;'>"
                    visual += f"<span style='color: #666;'><b>P{pid}: {nombre}</b> - {memoria_formateada} <i>[TERMINADO]</i></span>"
                    visual += f"</div>"
                else:
                    # Proceso activo: color azul
                    visual += f"<div style='padding: 8px; background: #e3f2fd; border-left: 4px solid #2196F3; margin: 5px 0; border-radius: 3px;'>"
                    visual += f"<span style='color: #000;'><b>P{pid}: {nombre}</b> - {memoria_formateada} <b>[ACTIVO]</b></span>"
                    visual += f"</div>"
        else:
            # No hay procesos en memoria
            visual += "<i style='color: #999; font-size: 13px;'>No hay procesos en memoria</i>"
        
        visual += "</div>"
        # Actualiza el label con el HTML generado
        self.label_memoria.setText(visual)
    
    def actualizar_tabla_paginas_widget(self):
        """Actualiza la tabla de páginas"""
        tabla_pag = self.simulador.gestor_memoria.obtener_tabla_paginas()
        
        self.tabla_paginas.setRowCount(len(tabla_pag))
        
        for i, (pid, datos) in enumerate(sorted(tabla_pag.items())):
            # PID
            self.tabla_paginas.setItem(i, 0, QTableWidgetItem(f"P{pid}"))
            
            # Memoria (formateada en GB/MB)
            self.tabla_paginas.setItem(i, 1, QTableWidgetItem(self.formatear_memoria(datos['memoria'])))
            
            # Último uso
            tiempo_transcurrido = time.time() - datos['ultimo_uso']
            self.tabla_paginas.setItem(i, 2, QTableWidgetItem(f"{tiempo_transcurrido:.1f}s"))
            
            # Terminado
            terminado_item = QTableWidgetItem("Sí" if datos['terminado'] else "No")
            if datos['terminado']:
                terminado_item.setBackground(QColor("#FFB6C6"))
            self.tabla_paginas.setItem(i, 3, terminado_item)
        
        self.tabla_paginas.resizeColumnsToContents()
    def detectar_finalizacion_procesos(self):
        """
        Detecta cuando TODOS los procesos han terminado.
        Muestra mensaje en rojo y desbloquea configuración.
        """
        stats = self.simulador.obtener_estadisticas()
        
        # Verifica si hay procesos terminados y ninguno activo
        procesos_activos = (stats['nuevos'] + stats['listos'] + 
                            stats['ejecutando'] + stats['bloqueados'])
        
        # Comentario: Detecta el momento exacto en que la simulación finaliza
        # Si antes había procesos activos y ahora no hay ninguno, y hay procesos terminados
        if self.ultimo_estado_procesos > 0 and procesos_activos == 0 and stats['terminados'] > 0:
            # Detener el timer de la simulación
            self.timer.stop()
            self.simulador.pausar()
            self.btn_iniciar.setEnabled(True)
            self.btn_pausar.setEnabled(False)
            
            # Mensaje en rojo en el log (MODIFICADO: Se usa el formato exacto solicitado)
            self._agregar_log_interfaz("🔴 TODOS LOS PROCESOS HAN SIDO TERMINADOS") 
            # Desbloquea la configuración
            self.desbloquear_configuracion()
        
        # Actualiza el estado anterior
        self.ultimo_estado_procesos = procesos_activos
    
    def actualizar_logs(self):
        """Actualiza el panel de logs con formato de colores"""
        historial = self.simulador.obtener_historial_completo()
        
        # Mantener scroll al final si ya estaba ahí
        scrollbar = self.text_logs.verticalScrollBar()
        estaba_al_final = scrollbar.value() == scrollbar.maximum()
        
        # Mostrar solo los últimos 100 mensajes
        ultimos_mensajes = historial[-100:] if len(historial) > 100 else historial
        
        # Construir HTML con colores
        # COMENTARIO: Se cambia el color por defecto del texto a BLANCO (#FFFFFF) para solucionar el problema de visibilidad.
        html_logs = "<div style='font-family: monospace; font-size: 11px; color: #FFFFFF;'>"
        
        for mensaje in ultimos_mensajes:
            # Mensajes en ROJO: finalizaciones y advertencias. Se incluye el nuevo mensaje de finalización.
            if "🔴" in mensaje or "TERMINADOS" in mensaje or "⚠️" in mensaje:
                # El rojo resalta el mensaje de finalización
                html_logs += f"<div style='color: #FF4444; font-weight: bold;'>{mensaje}</div>" 
            # Mensajes en VERDE: éxitos
            elif "✅" in mensaje or "Asignada memoria" in mensaje or "INICIADA" in mensaje:
                html_logs += f"<div style='color: #44FF44;'>{mensaje}</div>"
            # Mensajes en AZUL: cambios de estado
            elif "movido a" in mensaje or "comienza ejecución" in mensaje:
                html_logs += f"<div style='color: #66CCFF;'>{mensaje}</div>"
            # Mensajes en NARANJA: expulsiones y LRU
            elif "Expulsando" in mensaje or "LRU" in mensaje or "Compactación" in mensaje:
                html_logs += f"<div style='color: #FFAA00;'>{mensaje}</div>"
            # Mensajes normales (ahora con el color #FFFFFF definido en el div padre)
            else:
                html_logs += f"<div>{mensaje}</div>"
        
        html_logs += "</div>"
        
        # Actualiza el contenido del QTextEdit con HTML
        self.text_logs.setHtml(html_logs)
        
        # Mantiene el scroll al final
        if estaba_al_final or scrollbar.maximum() == 0:
            scrollbar.setValue(scrollbar.maximum())
    
    def limpiar_logs(self):
        """Limpia el panel de logs y los historiales internos del simulador"""
        self.text_logs.clear()
        self.simulador.historial_global.clear()
        self.simulador.gestor_memoria.limpiar_historial()
        self.simulador.recurso.limpiar_historial()