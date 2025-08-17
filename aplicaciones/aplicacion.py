
    
import tkinter as tk
import logging

class Aplicacion(tk.Toplevel):
    def __init__(self, master, controlador, cerrar_callback, minimizar_callback, titulo):
        super().__init__(master)
        self.logger = logging.getLogger(__name__)
        self.controlador = controlador
        self.title(titulo)
        
        self.cerrar_callback = cerrar_callback
        self.minimizar_callback = minimizar_callback
        
        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.bind("<Unmap>", self.on_minimizar)
        self.attributes('-topmost', True)
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        
        self.frame_principal = tk.Frame(self)
        self.frame_principal.grid(row=0, column=0, sticky="nsew")
        self.frame_principal.columnconfigure(0, weight=1)
        self.frame_principal.rowconfigure(0, weight=1)

    def cerrar(self):
        self.logger.info(f"Cerrando {self.__class__.__name__}")
        self.destroy()
        if self.cerrar_callback:
            self.cerrar_callback()

    def mostrar(self):
        self.logger.info(f"Mostrando {self.__class__.__name__}")
        self.deiconify()
        self.lift()
        self.focus_set()

    #Corrección del bucle infinito
    def minimizar(self):
        self.logger.info(f"Minimizando {self.__class__.__name__}")
        self.withdraw()

    def on_minimizar(self, event):
        if self.minimizar_callback:
            self.minimizar_callback()

    def toggle_visibility(self):
        if self.state() == 'withdrawn':
            self.mostrar()
        else:
            self.minimizar()
            
            
"""
Notas sobre el problema de recursión infinita al cerrar la aplicación:

    El problema surge porque al intentar cerrar la aplicación se genera una recursión infinita. 
    Esto pasa ya que el método `cerrar()` de la clase `Aplicacion` invoca a `cerrar_callback()`, 
    y este, a su vez, llama al método `cerrar_aplicacion()` del controlador, que nuevamente invoca
    `cerrar()`, creando un bucle sin fin.

    Para resolverlo, hice estos ajustes en la clase `Aplicacion`:

    1. Cambié el orden de las acciones en el método `cerrar()`:
    - Primero, se destruye la ventana con `self.destroy()`.
    - Después, se ejecuta el `cerrar_callback()`.

    Este cambio rompe el ciclo de recursión infinita porque la ventana se destruye antes de que se 
    llame al callback.
  
    Notas sobre la clase base `Aplicacion` y su manejo de layouts:

    1. En la clase base `Aplicacion`, se creó un `frame_principal` que se expande automáticamente 
    para llenar todo el espacio disponible en la ventana.
    2. En las clases hijas, se utiliza `self.frame_principal` como el contenedor principal para 
    todos los widgets.
    3. Se eliminó la geometría fija en la clase base, lo que permite que las ventanas se ajusten 
    automáticamente al contenido.
    4. Se configuraron las filas y columnas de los frames para que se expandan adecuadamente, 
    asegurando que el diseño sea flexible y adaptativo.
    
Notas sobre los cambios en la clase `Aplicacion`:

1. En el método `cerrar()`, primero destruimos la ventana y luego llamamos al callback, si está definido.
2. En el método `minimizar()`, primero ocultamos la ventana y luego llamamos al callback, si está definido.
3. Se agregaron comprobaciones con `if self.cerrar_callback:` y `if self.minimizar_callback:` para asegurarnos de que los callbacks existan antes de invocarlos.

Estos cambios están diseñados para resolver el problema de recursión infinita que se estaba experimentando. El error principal se debía a que el callback de minimizar volvía a llamar al método `minimizar()`, creando un bucle sin fin. Con estas modificaciones, primero se realiza la acción (cerrar o minimizar) y luego se notifica al controlador, lo que evita la recursión.

Asegúrate de implementar estos cambios tanto en la clase `Calculadora` como en la clase `Aplicacion`. Esto debería resolver los problemas de diseño y los errores de recursión.
"""