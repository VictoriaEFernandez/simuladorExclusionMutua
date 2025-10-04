# MÓDULO DE PROCESOS
import time  # Para registrar timestamps de uso
from enum import Enum  # Para crear enumeraciones de estados

# ENUMERACIÓN DE ESTADOS DE PROCESO
class EstadoProceso(Enum):
    """
    Define los 5 estados posibles de un proceso según el modelo de 5 estados:
    
    NUEVO: Proceso creado, esperando asignación de memoria
    LISTO: Tiene memoria asignada, esperando CPU
    EJECUTANDO: Actualmente en la CPU
    BLOQUEADO: Esperando un recurso (exclusión mutua)
    TERMINADO: Ha completado su ejecución
    """
    NUEVO = "Nuevo"              # Esperando memoria
    LISTO = "Listo"              # Con memoria, esperando CPU
    EJECUTANDO = "Ejecutando"    # En ejecución
    BLOQUEADO = "Bloqueado"      # Esperando recurso
    TERMINADO = "Terminado"      # Finalizado

# CLASE PROCESO

class Proceso:
    """
    Representa un proceso en el sistema operativo simulado.
    
    Atributos de clase:
        contador_pid: Generador automático de PIDs únicos
    
    Atributos de instancia:
        pid: Identificador único del proceso
        memoria_requerida: Cantidad de memoria que necesita
        tiempo_ejecucion: Tiempo total de ejecución requerido
        tiempo_restante: Tiempo que falta para terminar
        necesita_recurso: Si requiere el recurso compartido
        tiene_recurso: Si actualmente posee el recurso
        estado: Estado actual del proceso (EstadoProceso)
        ultimo_uso: Timestamp del último uso (para algoritmo LRU)
        tiempo_creacion: Timestamp de creación del proceso
    """
    
    # Variable de clase compartida por todas las instancias
    # Se incrementa cada vez que se crea un proceso nuevo
    contador_pid = 0
    
    def __init__(self, memoria_requerida, tiempo_ejecucion, necesita_recurso=False):
        """
        Constructor del proceso.
        
        Args:
            memoria_requerida (int): Unidades de memoria necesarias
            tiempo_ejecucion (int): Tiempo total de ejecución
            necesita_recurso (bool): Si necesita acceso al recurso compartido
        """
        # Incrementa el contador y asigna PID único
        Proceso.contador_pid += 1
        self.pid = Proceso.contador_pid
        
        # Configura los requisitos del proceso
        self.memoria_requerida = memoria_requerida
        self.tiempo_ejecucion = tiempo_ejecucion
        self.tiempo_restante = tiempo_ejecucion  # Inicialmente igual al total
        
        # Configuración de recursos
        self.necesita_recurso = necesita_recurso  # ¿Necesita el recurso?
        self.tiene_recurso = False                # ¿Lo tiene actualmente?
        
        # Estado inicial: NUEVO (esperando memoria)
        self.estado = EstadoProceso.NUEVO
        
        # Timestamps para control
        self.ultimo_uso = time.time()      # Para algoritmo LRU
        self.tiempo_creacion = time.time()  # Para estadísticas
        
    def ejecutar(self, quantum=1):
        """
        Ejecuta el proceso durante un quantum de tiempo.
        
        Simula la ejecución del proceso en la CPU. Reduce el tiempo restante
        y actualiza el estado según si terminó o no.
        
        Args:
            quantum (int): Tiempo de ejecución asignado (por defecto 1)
            
        Returns:
            bool: True si el proceso terminó, False si aún tiene tiempo restante
        """
        # Cambia a estado EJECUTANDO
        self.estado = EstadoProceso.EJECUTANDO
        
        # Actualiza timestamp de último uso (importante para LRU)
        self.ultimo_uso = time.time()
        
        # Calcula cuánto tiempo va a ejecutar (mínimo entre quantum y tiempo restante)
        tiempo_a_ejecutar = min(quantum, self.tiempo_restante)
        
        # Reduce el tiempo restante
        self.tiempo_restante -= tiempo_a_ejecutar
        
        # Verifica si el proceso terminó
        if self.tiempo_restante <= 0:
            self.estado = EstadoProceso.TERMINADO
            return True  # Proceso terminado
        
        # Si no terminó, vuelve a estado LISTO (Round Robin)
        self.estado = EstadoProceso.LISTO
        return False  # Proceso aún en ejecución
    
    def bloquear(self):
        """
        Bloquea el proceso (lo pone en espera de recurso).
        
        Se usa cuando el proceso necesita un recurso que no está disponible.
        """
        self.estado = EstadoProceso.BLOQUEADO
    
    def desbloquear(self):
        """
        Desbloquea el proceso (lo devuelve a LISTO).
        
        Se usa cuando el recurso que esperaba se vuelve disponible.
        Solo desbloquea si actualmente está en estado BLOQUEADO.
        """
        if self.estado == EstadoProceso.BLOQUEADO:
            self.estado = EstadoProceso.LISTO
    
    def __str__(self):
        """
        Representación en string del proceso para debugging.
        
        Returns:
            str: Descripción legible del proceso
        """
        return f"P{self.pid}[{self.estado.value}] Mem:{self.memoria_requerida} T:{self.tiempo_restante}/{self.tiempo_ejecucion}"
    
    def __repr__(self):
        """
        Representación del proceso para consola Python.
        
        Returns:
            str: Igual a __str__
        """
        return self.__str__()