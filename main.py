#==============================================================================
# ARCHIVO PRINCIPAL DEL SIMULADOR DE GESTIÓN DE PROCESOS Y MEMORIA
# ==============================================================================

# Importa el módulo sys para manejo de argumentos y salida del sistema
import sys

# Importa la clase principal de PyQt6 para crear aplicaciones GUI
from PyQt6.QtWidgets import QApplication

# Importa los módulos personalizados del simulador
from memoria import GestorMemoria          # Gestión de memoria principal
from recurso import RecursoCompartido      # Exclusión mutua de recursos
from simulador import SimuladorProcesos    # Núcleo del simulador
from interfaz import InterfazSimulador     # Interfaz gráfica

# Punto de entrada principal del programa
if __name__ == "__main__":
    # Crea la aplicación Qt con argumentos de línea de comandos
    app = QApplication(sys.argv)
    
    # ===== CONFIGURACIÓN DE COMPONENTES =====
    
    # Crea el gestor de memoria con:
    # - Límite de 200 unidades de memoria
    # - Modo "paginacion": gestión por páginas
    # - LRU siempre activo como algoritmo de reemplazo
    gestor_memoria = GestorMemoria(200, modo="paginacion")
    
    # Crea un recurso compartido llamado "Impresora"
    # Solo un proceso puede usarlo a la vez (exclusión mutua)
    recurso = RecursoCompartido("Impresora")
    
    # Crea el simulador principal pasándole el gestor de memoria y el recurso
    simulador = SimuladorProcesos(gestor_memoria, recurso)
    
    # Crea la interfaz gráfica conectada al simulador
    interfaz = InterfazSimulador(simulador)
    
    # Muestra la ventana principal en pantalla
    interfaz.show()
    
    # Ejecuta el loop de eventos de Qt y sale con el código de retorno
    # Este loop mantiene la aplicación corriendo hasta que se cierre
    sys.exit(app.exec())