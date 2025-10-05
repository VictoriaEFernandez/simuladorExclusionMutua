# ==============================================================================  
# MÓDULO DE PROCESOS  
# ==============================================================================  

import time  # Para registrar timestamps de uso
from enum import Enum  # Para crear enumeraciones de estados
import random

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
        ("Photoshop", 1500, 2048, True),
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
        ("Microsoft Word", 500, 1000, True),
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
        
        # Juegos
        ("Cyberpunk 2077", 6000, 12000, False),
        ("Red Dead Redemption 2", 5000, 10000, False),
        ("Minecraft", 1500, 4000, False),
        ("The Witcher 3", 4000, 8000, False),
        ("Fortnite", 3000, 6000, False),
        ("Call of Duty: Modern Warfare", 5000, 10000, False),
        ("GTA V", 4000, 9000, False),
        ("League of Legends", 2000, 4000, False),
    ]

    def __init__(self, memoria_requerida=None, tiempo_ejecucion=None, necesita_recurso=None, nombre=None):
        """
        Constructor del proceso.
        """
        # Incrementa el contador y asigna PID único
        Proceso.contador_pid += 1
        self.pid = Proceso.contador_pid
        
        # Si no se proporciona nombre, selecciona una aplicación real aleatoria
        if nombre is None:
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

        # SOLO generar memoria aleatoria si no es una app real
        if memoria_requerida is None:
            memoria_requerida = random.randint(256, 2048)
        if tiempo_ejecucion is None:
            tiempo_ejecucion = random.randint(3, 10)
        if necesita_recurso is None:
            necesita_recurso = random.choice([True, False])
        
        # Configura los requisitos del proceso
        self.memoria_requerida = memoria_requerida
        self.tiempo_ejecucion = tiempo_ejecucion
        self.tiempo_restante = tiempo_ejecucion
        self.necesita_recurso = necesita_recurso
        self.tiene_recurso = False
        self.estado = EstadoProceso.NUEVO
        self.ultimo_uso = time.time()
        self.tiempo_creacion = time.time()
    
    def ejecutar(self, quantum=1):
        """Ejecuta el proceso durante un quantum de tiempo"""
        self.estado = EstadoProceso.EJECUTANDO
        self.ultimo_uso = time.time()
        tiempo_a_ejecutar = min(quantum, self.tiempo_restante)
        self.tiempo_restante -= tiempo_a_ejecutar
        if self.tiempo_restante <= 0:
            self.estado = EstadoProceso.TERMINADO
            return True
        self.estado = EstadoProceso.LISTO
        return False
    
    def bloquear(self):
        """Bloquea el proceso"""
        self.estado = EstadoProceso.BLOQUEADO
    
    def desbloquear(self):
        """Desbloquea el proceso"""
        if self.estado == EstadoProceso.BLOQUEADO:
            self.estado = EstadoProceso.LISTO
    
    def __str__(self):
        """Representación en string del proceso (Corregido el formato de memoria)"""
        if self.memoria_requerida >= 1024:
            # Si es mayor a 1024 MB, lo muestra en GB
            mem_str = f"{self.memoria_requerida / 1024:.2f} GB"
        else:
            # Si es menor a 1024 MB, lo muestra en MB (se corrigió 'mblo' a 'MB')
            mem_str = f"{self.memoria_requerida} MB" # <--- ¡CORRECCIÓN AQUÍ!
            
        return f"Proceso {self.pid} ({self.nombre}) - {self.estado.value} - Memoria: {mem_str} - T. Rest: {self.tiempo_restante:.1f} ut"
    
    def __repr__(self):
        return self.__str__()
