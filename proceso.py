# MÓDULO DE PROCESOS

import time  # Para registrar timestamps de uso
from enum import Enum  # Para crear enumeraciones de estados

# ==============================================================================
# ENUMERACIÓN DE ESTADOS DE PROCESO
# ==============================================================================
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

# ==============================================================================
# CLASE PROCESO
# ==============================================================================
class Proceso:
    """
    Representa un proceso en el sistema operativo simulado.
    
    Atributos de clase:
        contador_pid: Generador automático de PIDs únicos
    
    Atributos de instancia:
        pid: Identificador único del proceso
        nombre: Nombre de la aplicación (ej: "Chrome", "Photoshop")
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
    
    # Lista de aplicaciones reales con sus rangos de memoria típicos (en MB)
    APLICACIONES_REALES = [
        # Navegadores
        ("Chrome", 1200, 2048, False),
        ("Firefox", 1000, 1800, False),
        ("Edge", 900, 1600, False),
        ("Safari", 800, 1400, False),
        ("Opera", 700, 1300, False),
        
        # IDEs y Editores
        ("Visual Studio Code", 800, 1500, False),
        ("Visual Studio", 1500, 2048, False),
        ("PyCharm", 1200, 1800, False),
        ("IntelliJ IDEA", 1300, 2000, False),
        ("Sublime Text", 256, 512, False),
        ("Atom", 600, 1000, False),
        
        # Diseño y Creatividad
        ("Photoshop", 1500, 2048, True),  # Usa impresora
        ("Illustrator", 1200, 1800, True),
        ("Premiere Pro", 1800, 2048, False),
        ("GIMP", 800, 1400, True),
        ("Blender", 1500, 2048, False),
        ("Figma", 600, 1200, False),
        
        # Comunicación
        ("Slack", 700, 1200, False),
        ("Discord", 500, 900, False),
        ("Microsoft Teams", 600, 1000, False),
        ("Zoom", 600, 1000, False),
        ("Skype", 400, 800, False),
        ("Telegram", 300, 600, False),
        ("WhatsApp Desktop", 256, 500, False),
        
        # Productividad
        ("Microsoft Word", 500, 1000, True),  # Usa impresora
        ("Microsoft Excel", 600, 1200, False),
        ("Microsoft PowerPoint", 700, 1300, True),
        ("LibreOffice Writer", 400, 800, True),
        ("Notion", 500, 900, False),
        ("Evernote", 400, 700, False),
        
        # Desarrollo
        ("Docker Desktop", 1500, 2048, False),
        ("Postman", 400, 800, False),
        ("Android Studio", 1500, 2048, False),
        ("Xcode", 1800, 2048, False),
        ("Unity", 1500, 2048, False),
        
        # Entretenimiento
        ("Spotify", 300, 600, False),
        ("iTunes", 400, 700, False),
        ("VLC Media Player", 256, 500, False),
        ("Steam", 600, 900, False),
        ("Epic Games", 500, 800, False),
        ("OBS Studio", 800, 1500, False),
        
        # Utilidades
        ("Dropbox", 256, 400, False),
        ("OneDrive", 300, 500, False),
        ("Google Drive", 300, 500, False),
        ("BitTorrent", 256, 400, False),
        ("WinRAR", 256, 350, False),
        ("7-Zip", 256, 300, False),
    ]
    
    def __init__(self, memoria_requerida=None, tiempo_ejecucion=None, necesita_recurso=None, nombre=None):
        """
        Constructor del proceso.
        
        Args:
            memoria_requerida (int): Unidades de memoria necesarias (MB)
            tiempo_ejecucion (int): Tiempo total de ejecución
            necesita_recurso (bool): Si necesita acceso al recurso compartido
            nombre (str): Nombre de la aplicación (se genera automáticamente si es None)
        """
        # Incrementa el contador y asigna PID único
        Proceso.contador_pid += 1
        self.pid = Proceso.contador_pid
        
        # Si no se proporciona nombre, selecciona una aplicación real aleatoria
        if nombre is None:
            import random
            app_info = random.choice(self.APLICACIONES_REALES)
            self.nombre = app_info[0]
            
            # Si no se especificó memoria, usa el rango de la aplicación
            if memoria_requerida is None:
                memoria_requerida = random.randint(app_info[1], app_info[2])
            
            # Si no se especificó recurso, usa el de la aplicación
            if necesita_recurso is None:
                necesita_recurso = app_info[3]
        else:
            self.nombre = nombre
        
        # Valores por defecto si no se proporcionaron
        if memoria_requerida is None:
            memoria_requerida = random.randint(256, 2048)
        if tiempo_ejecucion is None:
            tiempo_ejecucion = random.randint(3, 10)
        if necesita_recurso is None:
            necesita_recurso = random.choice([True, False])
        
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
            str: Descripción legible del proceso con memoria en MB/GB
        """
        # Formatea la memoria en MB o GB según el tamaño
        if self.memoria_requerida >= 1024:
            mem_str = f"{self.memoria_requerida/1024:.2f}GB"
        else:
            mem_str = f"{self.memoria_requerida}MB"
        
        return f"P{self.pid}: {self.nombre} [{self.estado.value}] Mem:{mem_str} T:{self.tiempo_restante}/{self.tiempo_ejecucion}"
    
    def __repr__(self):
        """
        Representación del proceso para consola Python.
        
        Returns:
            str: Igual a __str__
        """
        return self.__str__()