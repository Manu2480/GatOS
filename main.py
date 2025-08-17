# Importamos la biblioteca tkinter y la renombramos como tk para facilitar su uso
import tkinter as tk

# Importamos la clase Controlador de nuestro módulo controlador
from controlador.controlador import Controlador

# Importamos el módulo os para operaciones relacionadas con el sistema operativo
import os

"""
Agregamos registros logs para facilitar la depuración y el seguimiento de lo que está ocurriendo en el programa.
Python tiene un módulo incorporado llamado logging el cual usaremos para este propósito.
"""
import logging

# Configuración del logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='sistema_operativo.log',
    filemode='w'
)

# Creamos un logger para este módulo
logger = logging.getLogger(__name__)

# Definimos la función principal de nuestro programa
def main():
    logger.info("Iniciando la aplicación GatOS")
    
    # Cambiamos el directorio de trabajo al directorio del script
    # Esto asegura que podamos encontrar todos nuestros recursos y módulos
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    logger.debug(f"Directorio de trabajo cambiado a: {os.getcwd()}")
    
    # Creamos la ventana principal de nuestra aplicación
    raiz = tk.Tk()
    
    # Establecemos el título de la ventana principal
    raiz.title("GatOS")
    logger.debug("Ventana principal creada")
    
    # Creamos el Controlador y le pasamos la ventana principal
    # No necesitamos guardar la referencia en una variable
    Controlador(raiz)
    logger.info("Controlador inicializado")
    
    # Iniciamos el bucle principal de eventos de tkinter
    # Esto mantiene nuestra ventana abierta y responde a las interacciones del usuario
    logger.info("Iniciando el bucle principal de eventos")
    raiz.mainloop()

# Verificamos si este script se está ejecutando directamente
if __name__ == "__main__":
    # Si es así, llamamos a la función main() para iniciar nuestra aplicación
    main()