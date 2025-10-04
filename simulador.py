# ==============================================================================
# MÓDULO SIMULADOR - NÚCLEO DEL SISTEMA
# ==============================================================================
import random  # Para generar procesos con valores aleatorios
import time    # Para timestamps en los logs
from proceso import Proceso, EstadoProceso  # Importa las clases de procesos

# CLASE SIMULADOR DE PROCESOS
class SimuladorProcesos:
    """
    Núcleo del simulador que coordina todos los componentes del sistema.
    
    Implementa el scheduler (planificador) que decide qué proceso ejecutar
    en cada momento, gestiona las transiciones de estado y coordina la
    asignación de recursos.
    
    Atributos:
        gestor_memoria: Referencia al GestorMemoria
        recurso: Referencia al RecursoCompartido
        procesos_nuevos: Cola de procesos sin memoria (Estado NUEVO)
        procesos_listos: Cola de procesos listos para ejecutar (Estado LISTO)
        proceso_ejecutando: Proceso actualmente en CPU (Estado EJECUTANDO)
        procesos_bloqueados: Lista de procesos esperando recurso (Estado BLOQUEADO)
        procesos_terminados: Lista de procesos finalizados (Estado TERMINADO)
        quantum: Tiempo de CPU asignado a cada proceso (Round Robin)
        ejecutando: Flag para controlar si la simulación está activa
        historial_global: Registro de todos los eventos del simulador
    """
    
    def __init__(self, gestor_memoria, recurso):
        """
        Inicializa el simulador con sus componentes.
        
        Args:
            gestor_memoria (GestorMemoria): Gestor de memoria principal
            recurso (RecursoCompartido): Recurso con exclusión mutua
        """
        # Referencias a componentes externos
        self.gestor_memoria = gestor_memoria  # Para asignar/liberar memoria
        self.recurso = recurso                # Para exclusión mutua
        
        # === COLAS DE PROCESOS POR ESTADO ===
        self.procesos_nuevos = []       # Estado NUEVO: sin memoria
        self.procesos_listos = []       # Estado LISTO: con memoria, esperando CPU
        self.proceso_ejecutando = None  # Estado EJECUTANDO: en CPU (solo 1)
        self.procesos_bloqueados = []   # Estado BLOQUEADO: esperando recurso
        self.procesos_terminados = []   # Estado TERMINADO: finalizados
        
        # Quantum para Round Robin (cada proceso ejecuta 2 unidades de tiempo)
        self.quantum = 2
        
        # Control de la simulación
        self.ejecutando = False  # Si la simulación está corriendo
        
        # Historial de eventos del simulador
        self.historial_global = []
    
    def crear_proceso_aleatorio(self):
        """
        Crea un proceso con parámetros aleatorios.
        
        PARÁMETROS ALEATORIOS:
        - Memoria requerida: 10-50 unidades
        - Tiempo de ejecución: 3-10 unidades
        - Necesita recurso: 50% probabilidad
        
        FLUJO:
        1. Crea el proceso con valores aleatorios
        2. Lo agrega a la cola de NUEVOS
        3. Intenta asignarle memoria inmediatamente
        4. Si consigue memoria → pasa a LISTO
        5. Si no → permanece en NUEVO esperando
        
        Returns:
            Proceso: El proceso creado
        """
        # Genera valores aleatorios para el proceso
        memoria = random.randint(10, 50)  # Entre 10 y 50 unidades
        tiempo = random.randint(3, 10)    # Entre 3 y 10 unidades de tiempo
        necesita_recurso = random.choice([True, False])  # 50% probabilidad
        
        # Crea el proceso con los parámetros generados
        proceso = Proceso(memoria, tiempo, necesita_recurso)
        
        # Lo agrega a la cola de procesos NUEVOS
        self.procesos_nuevos.append(proceso)
        
        # Registra la creación en el log
        self._log(f"Creado {proceso}")
        
        # Intenta asignarle memoria inmediatamente
        # Si hay espacio, pasa directo a LISTO
        self._intentar_asignar_memoria(proceso)
        
        return proceso
    
    def _intentar_asignar_memoria(self, proceso):
        """
        Intenta asignar memoria a un proceso en estado NUEVO.
        
        Si la asignación es exitosa:
        - Cambia estado a LISTO
        - Lo remueve de cola de NUEVOS
        - Lo agrega a cola de LISTOS
        
        Args:
            proceso (Proceso): Proceso que necesita memoria
            
        Returns:
            bool: True si se asignó memoria, False si no
        """
        # Solicita memoria al gestor
        if self.gestor_memoria.asignar_memoria(proceso):
            # Cambio de estado: NUEVO → LISTO
            proceso.estado = EstadoProceso.LISTO
            
            # Remueve de cola de NUEVOS
            self.procesos_nuevos.remove(proceso)
            
            # Agrega a cola de LISTOS
            self.procesos_listos.append(proceso)
            
            # Log del cambio de estado
            self._log(f"P{proceso.pid} movido a LISTO")
            return True
        
        # No hay memoria suficiente, permanece en NUEVO
        return False
    
    def _revisar_procesos_nuevos(self):
        """
        Revisa la cola de NUEVOS para ver si alguno puede obtener memoria.
        
        Se ejecuta periódicamente (cada ciclo) para intentar asignar memoria
        a procesos que están esperando.
        
        ESTRATEGIA: Asigna de a uno por vez para evitar monopolizar la memoria.
        """
        # Itera sobre una copia de la lista (para poder modificarla durante el loop)
        for proceso in list(self.procesos_nuevos):
            # Intenta asignar memoria
            if self._intentar_asignar_memoria(proceso):
                # Si tuvo éxito, sale del loop (uno por vez)
                break
    
    def ejecutar_ciclo(self):
        """
        Ejecuta UN ciclo de simulación (el corazón del scheduler).
        
        FLUJO DEL CICLO:
        1. Si hay un proceso ejecutando → Continúa su ejecución
        2. Si no hay proceso ejecutando y hay procesos listos → Toma el siguiente
        3. Maneja procesos bloqueados (intenta desbloquearlos)
        4. Revisa procesos nuevos (intenta asignarles memoria)
        
        Este método se llama repetidamente por el timer de la interfaz.
        """
        # Si la simulación no está activa, no hace nada
        if not self.ejecutando:
            return
        
        # CASO 1: Hay un proceso ejecutando, continuar con él
        if self.proceso_ejecutando:
            self._continuar_ejecucion()
        
        # CASO 2: No hay proceso ejecutando, tomar el siguiente de la cola de listos
        elif self.procesos_listos:
            # Toma el primer proceso de la cola (FIFO / Round Robin)
            self.proceso_ejecutando = self.procesos_listos.pop(0)
            self._log(f"P{self.proceso_ejecutando.pid} comienza ejecución")
        
        # Maneja procesos que están bloqueados esperando el recurso
        self._manejar_bloqueados()
        
        # Revisa si algún proceso en NUEVO puede obtener memoria
        self._revisar_procesos_nuevos()
    
    def _continuar_ejecucion(self):
        """
        Continúa la ejecución del proceso que está en CPU.
        
        LÓGICA DE EJECUCIÓN:
        1. Si necesita recurso y no lo tiene → Intenta obtenerlo
        2. Si el recurso no está disponible → Se BLOQUEA
        3. Si tiene todo lo necesario → Ejecuta por un quantum
        4. Si termina → Pasa a TERMINADO y libera recursos
        5. Si no termina → Vuelve a LISTO (Round Robin)
        """
        proceso = self.proceso_ejecutando
        
        # === VERIFICACIÓN DE RECURSO ===
        # Si el proceso necesita el recurso compartido y no lo tiene
        if proceso.necesita_recurso and not proceso.tiene_recurso:
            # Intenta solicitar el recurso
            if not self.recurso.solicitar(proceso):
                # El recurso no está disponible
                # Cambio de estado: EJECUTANDO → BLOQUEADO
                proceso.bloquear()
                
                # Mueve a la cola de bloqueados
                self.procesos_bloqueados.append(proceso)
                
                # Libera la CPU (ya no hay proceso ejecutando)
                self.proceso_ejecutando = None
                
                # Log del bloqueo
                self._log(f"P{proceso.pid} bloqueado esperando recurso")
                return  # Sale de la función
        
        # === ACTUALIZACIÓN PARA LRU ===
        # Actualiza el timestamp de último uso (importante para algoritmo LRU)
        self.gestor_memoria.actualizar_uso(proceso)
        
        # === EJECUCIÓN DEL PROCESO ===
        # Ejecuta el proceso por un quantum de tiempo
        terminado = proceso.ejecutar(self.quantum)
        
        # === VERIFICACIÓN DE TERMINACIÓN ===
        if terminado:
            # El proceso completó su ejecución
            self._terminar_proceso(proceso)
        else:
            # El proceso no terminó, vuelve a la cola de listos (Round Robin)
            proceso.estado = EstadoProceso.LISTO
            self.procesos_listos.append(proceso)
            self.proceso_ejecutando = None
            self._log(f"P{proceso.pid} vuelve a LISTO (quantum agotado)")
    
    def _terminar_proceso(self, proceso):
        """
        Finaliza un proceso y libera todos sus recursos.
        
        ACCIONES AL TERMINAR:
        1. Cambia estado a TERMINADO
        2. Agrega a lista de terminados
        3. Libera la CPU
        4. Marca como terminado en tabla de páginas
        5. Si tiene el recurso, lo libera
        6. Libera su memoria (según el modo)
        
        Args:
            proceso (Proceso): El proceso que terminó
        """
        # Cambia el estado del proceso
        proceso.estado = EstadoProceso.TERMINADO
        
        # Agrega a la lista de terminados
        self.procesos_terminados.append(proceso)
        
        # Libera la CPU
        self.proceso_ejecutando = None
        
        # Marca como terminado en la tabla de páginas del gestor de memoria
        self.gestor_memoria.marcar_terminado(proceso.pid)
        
        # Si el proceso tenía el recurso compartido, lo libera
        if proceso.tiene_recurso:
            self.recurso.liberar(proceso)
        
        # Libera la memoria del proceso
        # (En modo compactación, esto se hace después; en paginación, inmediatamente)
        if self.gestor_memoria.modo != "compactacion":
            self.gestor_memoria.liberar_memoria(proceso.pid)
        
        # Log de terminación
        self._log(f"P{proceso.pid} TERMINADO")
    
    def _manejar_bloqueados(self):
        """
        Maneja procesos que están bloqueados esperando el recurso.
        
        FLUJO:
        1. Verifica si el recurso está disponible
        2. Si está libre, obtiene el siguiente en la cola de espera
        3. Busca ese proceso en la lista de bloqueados
        4. Le asigna el recurso
        5. Lo desbloquea y mueve a LISTO
        
        Se ejecuta en cada ciclo para evitar inanición (starvation).
        """
        # Verifica si el recurso está disponible
        if self.recurso.esta_disponible():
            # Obtiene el PID del siguiente proceso en la cola del recurso
            pid_siguiente = self.recurso.obtener_siguiente_en_cola()
            
            if pid_siguiente:
                # Busca el proceso bloqueado correspondiente
                for proceso in self.procesos_bloqueados:
                    if proceso.pid == pid_siguiente:
                        # Intenta asignarle el recurso
                        if self.recurso.solicitar(proceso):
                            # Desbloquea el proceso: BLOQUEADO → LISTO
                            proceso.desbloquear()
                            
                            # Lo remueve de la lista de bloqueados
                            self.procesos_bloqueados.remove(proceso)
                            
                            # Lo agrega a la cola de listos
                            self.procesos_listos.append(proceso)
                            
                            # Log del desbloqueo
                            self._log(f"P{proceso.pid} desbloqueado y movido a LISTO")
                        break  # Solo desbloquea uno por ciclo
    
    def iniciar(self):
        """
        Inicia la simulación.
        
        Activa el flag 'ejecutando' que permite que ejecutar_ciclo() funcione.
        """
        self.ejecutando = True
        self._log("=== SIMULACIÓN INICIADA ===")
    
    def pausar(self):
        """
        Pausa la simulación.
        
        Desactiva el flag 'ejecutando' para detener los ciclos.
        """
        self.ejecutando = False
        self._log("=== SIMULACIÓN PAUSADA ===")
    
    def reiniciar(self):
        """
        Reinicia completamente la simulación.
        
        Limpia todas las colas, resetea la memoria, libera el recurso
        y reinicia el contador de PIDs.
        """
        # Detiene la simulación
        self.ejecutando = False
        
        # Limpia todas las colas de procesos
        self.procesos_nuevos.clear()
        self.procesos_listos.clear()
        self.proceso_ejecutando = None
        self.procesos_bloqueados.clear()
        self.procesos_terminados.clear()
        
        # Resetea el gestor de memoria
        self.gestor_memoria.tabla_paginas.clear()
        self.gestor_memoria.ocupada = 0
        
        # Resetea el recurso compartido
        self.recurso.disponible = True
        self.recurso.proceso_usando = None
        self.recurso.cola_espera.clear()
        
        # Limpia historiales
        self.historial_global.clear()
        self.gestor_memoria.limpiar_historial()
        self.recurso.limpiar_historial()
        
        # Resetea el contador de PIDs
        Proceso.contador_pid = 0
        
        self._log("=== SIMULACIÓN REINICIADA ===")
    
    def obtener_estadisticas(self):
        """
        Obtiene estadísticas del sistema en tiempo real.
        
        Returns:
            dict: Diccionario con contadores y métricas del sistema
        """
        return {
            'nuevos': len(self.procesos_nuevos),           # Procesos sin memoria
            'listos': len(self.procesos_listos),           # Procesos esperando CPU
            'ejecutando': 1 if self.proceso_ejecutando else 0,  # En CPU
            'bloqueados': len(self.procesos_bloqueados),   # Esperando recurso
            'terminados': len(self.procesos_terminados),   # Finalizados
            'memoria_usada': self.gestor_memoria.ocupada,  # Memoria ocupada
            'memoria_libre': self.gestor_memoria.obtener_memoria_libre(),  # Memoria libre
            'porcentaje_memoria': self.gestor_memoria.obtener_porcentaje_uso()  # % usado
        }
    
    def obtener_todos_procesos(self):
        """
        Obtiene todos los procesos organizados por estado.
        
        Returns:
            dict: Diccionario con listas de procesos por estado
        """
        return {
            'nuevos': list(self.procesos_nuevos),
            'listos': list(self.procesos_listos),
            'ejecutando': [self.proceso_ejecutando] if self.proceso_ejecutando else [],
            'bloqueados': list(self.procesos_bloqueados),
            'terminados': list(self.procesos_terminados)
        }
    
    def _log(self, mensaje):
        """
        Registra un mensaje en el historial global con timestamp.
        
        Args:
            mensaje (str): Mensaje a registrar
        """
        timestamp = time.strftime("%H:%M:%S")  # Formato HH:MM:SS
        self.historial_global.append(f"[{timestamp}] {mensaje}")
    
    def obtener_historial_completo(self):
        """
        Obtiene el historial completo de TODOS los componentes.
        
        Combina los logs de:
        - Simulador (este objeto)
        - Gestor de Memoria
        - Recurso Compartido
        
        Returns:
            list: Lista ordenada cronológicamente de todos los eventos
        """
        historial = []
        
        # Agrega eventos del simulador
        historial.extend(self.historial_global)
        
        # Agrega eventos del gestor de memoria
        historial.extend(self.gestor_memoria.obtener_historial())
        
        # Agrega eventos del recurso compartido
        historial.extend(self.recurso.obtener_historial())
        
        # Ordena cronológicamente (por timestamp)
        return sorted(historial)