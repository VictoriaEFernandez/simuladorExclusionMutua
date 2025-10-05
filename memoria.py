# ==============================================================================
# MÓDULO DE GESTIÓN DE MEMORIA
# ==============================================================================
# FUNCIONAMIENTO DEL ALGORITMO LRU:
# Cuando la memoria se llena, el sistema expulsa automáticamente el proceso
# que hace más tiempo no se usa (menor timestamp de ultimo_uso), liberando
# espacio para nuevos procesos.

import time  # Para timestamps y logging

# ==============================================================================
# CLASE GESTOR DE MEMORIA
# ==============================================================================
class GestorMemoria:
    """
    Gestor de memoria principal del sistema operativo.
    
    Implementa asignación, liberación y gestión de memoria con algoritmo
    LRU para reemplazo de páginas cuando la memoria se llena.
    
    Atributos:
        limite (int): Cantidad máxima de memoria disponible
        modo (str): "paginacion" o "compactacion"
        ocupada (int): Memoria actualmente en uso
        tabla_paginas (dict): Mapa de PID -> datos del proceso en memoria
        historial (list): Registro de todas las operaciones realizadas
    """
    
    def __init__(self, limite, modo="paginacion"):
        """
        Inicializa el gestor de memoria.
        
        Args:
            limite (int): Tamaño total de la memoria (ej: 200 unidades)
            modo (str): "paginacion" o "compactacion"
        """
        self.limite = limite      # Memoria total disponible
        self.modo = modo          # Modo de gestión seleccionado
        self.ocupada = 0          # Memoria actualmente ocupada
        
        # Tabla de páginas: almacena información de cada proceso en memoria
        # Estructura: {pid: {'memoria': int, 'ultimo_uso': float, 'terminado': bool}}
        self.tabla_paginas = {}
        
        # Historial de operaciones para tracking y debugging
        self.historial = []
    
    def asignar_memoria(self, proceso):
        """
        Intenta asignar memoria a un proceso.
        
        FLUJO DE EJECUCIÓN:
        1. Si hay memoria suficiente directa -> Asigna inmediatamente
        2. Si no hay memoria -> Aplica algoritmo LRU para liberar espacio
        3. Si modo es "compactacion" -> Libera procesos terminados primero
        4. Reintenta la asignación
        5. Si aún no hay espacio -> El proceso queda en cola NUEVO
        
        Args:
            proceso (Proceso): El proceso que necesita memoria
            
        Returns:
            bool: True si se asignó memoria, False si debe esperar
        """
        # CASO 1: Hay memoria suficiente disponible
        if self.ocupada + proceso.memoria_requerida <= self.limite:
            self._asignar(proceso)
            self._agregar_log(f"Asignada memoria a P{proceso.pid}: {proceso.memoria_requerida} unidades")
            return True
        
        # CASO 2: No hay memoria suficiente, aplicar LRU
        self._agregar_log(f"Memoria insuficiente para P{proceso.pid}, aplicando LRU...")
        self._liberar_lru(proceso.memoria_requerida)
        
        # Si el modo es compactación, intentar liberar procesos terminados
        if self.modo == "compactacion":
            self._compactar()
        
        # CASO 3: Reintentar después de liberar memoria
        if self.ocupada + proceso.memoria_requerida <= self.limite:
            self._asignar(proceso)
            self._agregar_log(f"Asignada memoria a P{proceso.pid}: {proceso.memoria_requerida} unidades (después de LRU)")
            return True
        
        # CASO 4: Aún no hay memoria suficiente
        # El proceso queda en estado NUEVO esperando
        self._agregar_log(f"P{proceso.pid} sin memoria disponible, permanece en NUEVO")
        return False
    
    def _asignar(self, proceso):
        """
        Asigna memoria al proceso (método interno).
        
        Actualiza la memoria ocupada y agrega el proceso a la tabla de páginas.
        
        Args:
            proceso (Proceso): El proceso a asignar
        """
        # Incrementa la memoria ocupada
        self.ocupada += proceso.memoria_requerida
        
        # Agrega entrada en la tabla de páginas
        self.tabla_paginas[proceso.pid] = {
            'memoria': proceso.memoria_requerida,  # Cuánta memoria usa
            'ultimo_uso': proceso.ultimo_uso,      # Timestamp para LRU
            'terminado': False                      # Si ya terminó ejecución
        }
    
    def _liberar_lru(self, memoria_necesaria):
        """
        ALGORITMO LRU (Least Recently Used).
        
        Libera procesos en memoria comenzando por el que hace más tiempo
        no se usa, hasta liberar suficiente espacio.
        
        FUNCIONAMIENTO:
        1. Busca el proceso con menor timestamp de ultimo_uso
        2. Lo expulsa de memoria
        3. Repite hasta tener espacio suficiente o no haya más procesos
        
        Args:
            memoria_necesaria (int): Cuánta memoria se necesita liberar
        """
        intentos = 0
        max_intentos = len(self.tabla_paginas)  # Evitar loops infinitos
        
        # Mientras no haya memoria suficiente y haya procesos para expulsar
        while self.ocupada + memoria_necesaria > self.limite and self.tabla_paginas and intentos < max_intentos:
            # Encuentra el proceso menos recientemente usado
            # min() busca el PID con menor valor de 'ultimo_uso'
            pid_lru = min(self.tabla_paginas, key=lambda pid: self.tabla_paginas[pid]['ultimo_uso'])
            
            # Log de la operación
            self._agregar_log(f"LRU: Expulsando P{pid_lru} (menos recientemente usado)")
            
            # Libera la memoria de ese proceso
            self.liberar_memoria(pid_lru)
            
            intentos += 1  # Incrementa contador de seguridad
    
    def _compactar(self):
        """
        COMPACTACIÓN DE MEMORIA.
        
        Libera procesos que ya terminaron su ejecución (estado TERMINADO).
        Esto previene fragmentación y libera espacio sin expulsar procesos activos.
        
        Se ejecuta solo en modo "compactacion" antes de aplicar LRU.
        """
        # Encuentra todos los PIDs de procesos terminados
        pids_a_eliminar = [pid for pid, datos in self.tabla_paginas.items() if datos.get('terminado', False)]
        
        if pids_a_eliminar:
            # Si hay procesos terminados, los libera
            self._agregar_log(f"Compactación: Liberando {len(pids_a_eliminar)} procesos terminados")
            for pid in pids_a_eliminar:
                self.liberar_memoria(pid)
        else:
            # No hay procesos terminados para compactar
            self._agregar_log("Compactación: No hay procesos terminados para liberar")
    
    def liberar_memoria(self, pid):
        """
        Libera la memoria ocupada por un proceso.
        
        Remueve el proceso de la tabla de páginas y reduce la memoria ocupada.
        
        Args:
            pid (int): ID del proceso a liberar
        """
        # Verifica que el proceso exista en la tabla
        if pid in self.tabla_paginas:
            # Obtiene cuánta memoria estaba usando
            memoria_liberada = self.tabla_paginas[pid]['memoria']
            
            # Reduce la memoria ocupada total
            self.ocupada -= memoria_liberada
            
            # Elimina el proceso de la tabla de páginas
            del self.tabla_paginas[pid]
            
            # Log de la operación
            self._agregar_log(f"Liberada memoria de P{pid}: {memoria_liberada} unidades")
    
    def marcar_terminado(self, pid):
        """
        Marca un proceso como terminado en la tabla de páginas.
        
        No libera la memoria inmediatamente (depende del modo de gestión).
        En modo compactación, estos procesos se liberan en la próxima compactación.
        
        Args:
            pid (int): ID del proceso terminado
        """
        if pid in self.tabla_paginas:
            self.tabla_paginas[pid]['terminado'] = True
    
    def actualizar_uso(self, proceso):
        """
        Actualiza el timestamp de último uso de un proceso.
        
        IMPORTANTE PARA LRU: Cada vez que un proceso se ejecuta,
        este método actualiza su tiempo de último uso, evitando que
        sea expulsado en el próximo reemplazo de página.
        
        Args:
            proceso (Proceso): Proceso que se acaba de usar
        """
        if proceso.pid in self.tabla_paginas:
            # Actualiza el timestamp con el último uso del proceso
            self.tabla_paginas[proceso.pid]['ultimo_uso'] = proceso.ultimo_uso
    
    def obtener_memoria_libre(self):
        """
        Calcula cuánta memoria está disponible.
        
        Returns:
            int: Unidades de memoria libre
        """
        return self.limite - self.ocupada
    
    def obtener_porcentaje_uso(self):
        """
        Calcula el porcentaje de memoria en uso.
        
        Returns:
            float: Porcentaje de 0 a 100
        """
        return (self.ocupada / self.limite) * 100 if self.limite > 0 else 0
    
    def obtener_tabla_paginas(self):
        """
        Retorna una copia de la tabla de páginas.
        
        Returns:
            dict: Copia de la tabla de páginas actual
        """
        return dict(self.tabla_paginas)
    
    def _agregar_log(self, mensaje):
        """
        Agrega un mensaje al historial con timestamp.
        
        Args:
            mensaje (str): Mensaje a registrar
        """
        timestamp = time.strftime("%H:%M:%S")  
        self.historial.append(f"[{timestamp}] {mensaje}")
    
    def obtener_historial(self):
        """
        Retorna el historial de operaciones.
        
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