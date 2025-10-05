# ==============================================================================
# MÓDULO DE RECURSO COMPARTIDO - EXCLUSIÓN MUTUA
# ==============================================================================

import time  # Para timestamps en el historial

# ==============================================================================
# CLASE RECURSO COMPARTIDO
# ==============================================================================
class RecursoCompartido:
    """
    Representa un recurso que debe ser accedido con exclusión mutua.
    
    Ejemplos de recursos: impresora, scanner, archivo crítico, base de datos.
    
    Atributos:
        nombre (str): Identificador del recurso (ej: "Impresora")
        disponible (bool): True si nadie lo está usando
        proceso_usando (int): PID del proceso que actualmente lo posee
        cola_espera (list): Lista de PIDs esperando el recurso (FIFO)
        historial (list): Registro de operaciones sobre el recurso
    """
    
    def __init__(self, nombre):
        """
        Inicializa el recurso compartido.
        
        Args:
            nombre (str): Nombre descriptivo del recurso
        """
        self.nombre = nombre              # Nombre del recurso (ej: "Impresora")
        self.disponible = True            # Inicialmente está libre
        self.proceso_usando = None        # Ningún proceso lo está usando
        self.cola_espera = []             # Cola vacía de procesos esperando
        self.historial = []               # Historial de operaciones
    
    def solicitar(self, proceso):
        """
        Un proceso solicita acceso al recurso (ENTRADA A SECCIÓN CRÍTICA).
        
        FUNCIONAMIENTO:
        1. Si el recurso está disponible:
           - Se marca como ocupado (disponible = False)
           - Se registra quién lo está usando
           - El proceso obtiene el recurso (tiene_recurso = True)
           - Retorna True (solicitud exitosa)
        
        2. Si el recurso está ocupado:
           - El proceso se agrega a la cola de espera
           - El proceso queda BLOQUEADO
           - Retorna False (debe esperar)
        
        Args:
            proceso (Proceso): El proceso que solicita el recurso
            
        Returns:
            bool: True si obtuvo el recurso, False si debe esperar
        """
        # CASO 1: El recurso está disponible
        if self.disponible:
            # Marca el recurso como ocupado
            self.disponible = False
            
            # Registra qué proceso lo está usando
            self.proceso_usando = proceso.pid
            
            # Marca que el proceso tiene el recurso
            proceso.tiene_recurso = True
            
            # Log de la operación
            self._agregar_log(f"P{proceso.pid} adquirió el recurso '{self.nombre}'")
            
            return True  # Solicitud exitosa
        
        # CASO 2: El recurso está ocupado
        else:
            # Verifica que el proceso no esté ya en la cola (evita duplicados)
            if proceso.pid not in self.cola_espera:
                # Agrega el proceso al final de la cola (FIFO)
                self.cola_espera.append(proceso.pid)
                
                # Log del bloqueo
                self._agregar_log(f"P{proceso.pid} bloqueado esperando '{self.nombre}'")
            
            return False  # El proceso debe esperar
    
    def liberar(self, proceso):
        """
        Un proceso libera el recurso (SALIDA DE SECCIÓN CRÍTICA).
        
        Solo el proceso que actualmente posee el recurso puede liberarlo.
        Al liberarse, queda disponible para el siguiente en la cola.
        
        Args:
            proceso (Proceso): El proceso que libera el recurso
            
        Returns:
            bool: True si se liberó correctamente, False si no lo poseía
        """
        # Verifica que el proceso sea el que realmente tiene el recurso
        if self.proceso_usando == proceso.pid:
            # Marca el recurso como disponible nuevamente
            self.disponible = True
            
            # Limpia quién lo estaba usando
            self.proceso_usando = None
            
            # Marca que el proceso ya no tiene el recurso
            proceso.tiene_recurso = False
            
            # Log de la liberación
            self._agregar_log(f"P{proceso.pid} liberó el recurso '{self.nombre}'")
            
            return True  # Liberación exitosa
        
        # El proceso no tenía el recurso (error)
        return False
    
    def obtener_siguiente_en_cola(self):
        """
        Obtiene el siguiente proceso en la cola de espera (FIFO).
        
        Se usa cuando el recurso se libera para asignarlo al siguiente
        proceso que estaba esperando.
        
        Returns:
            int or None: PID del siguiente proceso, o None si la cola está vacía
        """
        # Si hay procesos esperando
        if self.cola_espera:
            # Remueve y retorna el primer proceso de la cola (FIFO)
            return self.cola_espera.pop(0)
        
        # La cola está vacía
        return None
    
    def esta_disponible(self):
        """
        Verifica si el recurso está disponible.
        
        Returns:
            bool: True si está libre, False si está en uso
        """
        return self.disponible
    
    def quien_lo_usa(self):
        """
        Retorna el PID del proceso que está usando el recurso.
        
        Returns:
            int or None: PID del proceso en uso, o None si está libre
        """
        return self.proceso_usando
    
    def obtener_cola_espera(self):
        """
        Retorna una copia de la cola de espera.
        
        Returns:
            list: Lista de PIDs esperando el recurso
        """
        return list(self.cola_espera)
    
    def remover_de_cola(self, pid):
        """
        Remueve un proceso de la cola de espera.
        
        Se usa cuando un proceso termina antes de obtener el recurso.
        
        Args:
            pid (int): ID del proceso a remover
        """
        if pid in self.cola_espera:
            self.cola_espera.remove(pid)
    
    def _agregar_log(self, mensaje):
        """
        Agrega un mensaje al historial con timestamp.
        
        Args:
            mensaje (str): Mensaje a registrar
        """
        timestamp = time.strftime("%H:%M:%S")  # Formato: 14:30:45
        self.historial.append(f"[{timestamp}] {mensaje}")
    
    def obtener_historial(self):
        """
        Retorna el historial de operaciones sobre el recurso.
        
        Returns:
            list: Lista de mensajes con timestamps
        """
        return list(self.historial)
    
    def limpiar_historial(self):
        """
        Limpia el historial de operaciones.
        
        Se usa al reiniciar la simulación.
        """
        self.historial.clear()