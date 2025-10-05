# ==============================================================================
# MÓDULO SIMULADOR - NÚCLEO DEL SISTEMA
# ==============================================================================

import random
import time
from proceso import Proceso, EstadoProceso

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

class SimuladorProcesos:
    def __init__(self, gestor_memoria, recurso):
        self.gestor_memoria = gestor_memoria
        self.recurso = recurso
        self.procesos_nuevos = []
        self.procesos_listos = []
        self.proceso_ejecutando = None
        self.procesos_bloqueados = []
        self.procesos_terminados = []
        self.quantum = 2
        self.ejecutando = False
        self.historial_global = []
    
    def crear_proceso_aleatorio(self):
        """Crea un proceso seleccionando una aplicación real de la lista"""
        
        # 1. Seleccionar una aplicación real al azar
        nombre, min_mem, max_mem, necesita_recurso = random.choice(APLICACIONES_REALES)
        
        # 2. Generar memoria dentro del rango real (MB)
        memoria = random.randint(min_mem, max_mem)
        
        # 3. El tiempo de ejecución puede seguir siendo aleatorio o ajustarse
        tiempo = random.randint(5, 20) # Aumenté el tiempo para procesos grandes
        
        proceso = Proceso(memoria, tiempo, necesita_recurso, nombre=nombre) # Asignar el nombre
        self.procesos_nuevos.append(proceso)
        self._log(f"Creado {proceso}")
        
        # Intenta asignar memoria inmediatamente
        self._intentar_asignar_memoria(proceso)
        
        return proceso
    
    def _intentar_asignar_memoria(self, proceso):
        """Intenta asignar memoria a un proceso NUEVO"""
        if self.gestor_memoria.asignar_memoria(proceso):
            proceso.estado = EstadoProceso.LISTO
            self.procesos_nuevos.remove(proceso)
            self.procesos_listos.append(proceso)
            self._log(f"P{proceso.pid} movido a LISTO")
            return True
        return False
    
    def _revisar_procesos_nuevos(self):
        """Revisa si hay procesos NUEVOS que puedan obtener memoria"""
        for proceso in list(self.procesos_nuevos):
            if self._intentar_asignar_memoria(proceso):
                break  # Asigna de a uno por vez
    
    def ejecutar_ciclo(self):
        """Ejecuta un ciclo de simulación"""
        if not self.ejecutando:
            return
        
        # Si hay un proceso ejecutando, continúa su ejecución
        if self.proceso_ejecutando:
            self._continuar_ejecucion()
        # Si no, toma el siguiente proceso listo
        elif self.procesos_listos:
            self.proceso_ejecutando = self.procesos_listos.pop(0)
            self._log(f"P{self.proceso_ejecutando.pid} comienza ejecución")
        
        # Maneja procesos bloqueados
        self._manejar_bloqueados()
        
        # Revisa si hay procesos nuevos que puedan obtener memoria
        self._revisar_procesos_nuevos()
    
    def _continuar_ejecucion(self):
        """Continúa la ejecución del proceso actual"""
        proceso = self.proceso_ejecutando
        
        # Si necesita recurso y no lo tiene, se bloquea
        if proceso.necesita_recurso and not proceso.tiene_recurso:
            if not self.recurso.solicitar(proceso):
                proceso.bloquear()
                self.procesos_bloqueados.append(proceso)
                self.proceso_ejecutando = None
                self._log(f"P{proceso.pid} bloqueado esperando recurso")
                return
        
        # Actualiza uso para LRU
        self.gestor_memoria.actualizar_uso(proceso)
        
        # Ejecuta el proceso
        terminado = proceso.ejecutar(self.quantum)
        
        if terminado:
            self._terminar_proceso(proceso)
        else:
            # Vuelve a la cola de listos (Round Robin)
            proceso.estado = EstadoProceso.LISTO
            self.procesos_listos.append(proceso)
            self.proceso_ejecutando = None
            self._log(f"P{proceso.pid} vuelve a LISTO (quantum agotado)")
    
    def _terminar_proceso(self, proceso):
        """Termina un proceso y libera sus recursos"""
        proceso.estado = EstadoProceso.TERMINADO
        self.procesos_terminados.append(proceso)
        self.proceso_ejecutando = None
        
        # Marca como terminado en memoria
        self.gestor_memoria.marcar_terminado(proceso.pid)
        
        # Libera el recurso si lo tenía
        if proceso.tiene_recurso:
            self.recurso.liberar(proceso)
        
        # Libera memoria (según el modo, puede hacerse después)
        if self.gestor_memoria.modo != "compactacion":
            self.gestor_memoria.liberar_memoria(proceso.pid)
        
        self._log(f"P{proceso.pid} TERMINADO")
    
    def _manejar_bloqueados(self):
        """Maneja procesos bloqueados esperando recurso"""
        if self.recurso.esta_disponible():
            pid_siguiente = self.recurso.obtener_siguiente_en_cola()
            if pid_siguiente:
                # Busca el proceso bloqueado
                for proceso in self.procesos_bloqueados:
                    if proceso.pid == pid_siguiente:
                        if self.recurso.solicitar(proceso):
                            proceso.desbloquear()
                            self.procesos_bloqueados.remove(proceso)
                            self.procesos_listos.append(proceso)
                            self._log(f"P{proceso.pid} desbloqueado y movido a LISTO")
                        break
    
    def iniciar(self):
        """Inicia la simulación"""
        self.ejecutando = True
        self._log("=== SIMULACIÓN INICIADA ===")
    
    def pausar(self):
        """Pausa la simulación"""
        self.ejecutando = False
        self._log("=== SIMULACIÓN PAUSADA ===")
    
    def reiniciar(self):
        """Reinicia la simulación"""
        self.ejecutando = False
        self.procesos_nuevos.clear()
        self.procesos_listos.clear()
        self.proceso_ejecutando = None
        self.procesos_bloqueados.clear()
        self.procesos_terminados.clear()
        self.gestor_memoria.tabla_paginas.clear()
        self.gestor_memoria.ocupada = 0
        self.recurso.disponible = True
        self.recurso.proceso_usando = None
        self.recurso.cola_espera.clear()
        self.historial_global.clear()
        self.gestor_memoria.limpiar_historial()
        self.recurso.limpiar_historial()
        Proceso.contador_pid = 0
        self._log("=== SIMULACIÓN REINICIADA ===")
    
    def obtener_estadisticas(self):
        """Retorna estadísticas del simulador"""
        return {
            'nuevos': len(self.procesos_nuevos),
            'listos': len(self.procesos_listos),
            'ejecutando': 1 if self.proceso_ejecutando else 0,
            'bloqueados': len(self.procesos_bloqueados),
            'terminados': len(self.procesos_terminados),
            'memoria_usada': self.gestor_memoria.ocupada,
            'memoria_libre': self.gestor_memoria.obtener_memoria_libre(),
            'porcentaje_memoria': self.gestor_memoria.obtener_porcentaje_uso()
        }
    
    def obtener_todos_procesos(self):
        """Retorna todos los procesos organizados por estado"""
        return {
            'nuevos': list(self.procesos_nuevos),
            'listos': list(self.procesos_listos),
            'ejecutando': [self.proceso_ejecutando] if self.proceso_ejecutando else [],
            'bloqueados': list(self.procesos_bloqueados),
            'terminados': list(self.procesos_terminados)
        }
    
    def _log(self, mensaje):
        """Registra un mensaje en el historial global"""
        timestamp = time.strftime("%H:%M:%S")
        self.historial_global.append(f"[{timestamp}] {mensaje}")
    
    def obtener_historial_completo(self):
        """Retorna el historial completo (simulador + memoria + recurso)"""
        historial = []
        historial.extend(self.historial_global)
        historial.extend(self.gestor_memoria.obtener_historial())
        historial.extend(self.recurso.obtener_historial())
        return sorted(historial)  # Ordena por timestamp