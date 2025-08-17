# Mantienen actualizadas las vistas, cada que se crea, elimina o restaura un archivo.

class FileSystemObserver:
    """Clase base para implementar el patrón Observer"""
    def actualizar(self, tipo_cambio: str, archivo: str = None):
        pass

class FileSystemSubject:
    """Clase que mantiene la lista de observadores y notifica los cambios"""
    def __init__(self):
        self._observadores = []
    
    def agregar_observador(self, observador: FileSystemObserver):
        if observador not in self._observadores:
            self._observadores.append(observador)
    
    def eliminar_observador(self, observador: FileSystemObserver):
        if observador in self._observadores:
            self._observadores.remove(observador)
    
    def notificar_observadores(self, tipo_cambio: str, archivo: str = None):
        for observador in self._observadores:
            observador.actualizar(tipo_cambio, archivo)