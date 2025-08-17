import logging

# Esta es la clase Usuario, que representa a un usuario en nuestro sistema
class Usuario:
    # Esta función se llama cuando creamos un nuevo Usuario
    def __init__(self, tipo):
        # Guardamos el tipo de usuario (por ejemplo, "Administrador", "Usuario", o "Invitado")
        self.tipo = tipo

    # Esta función verifica si el usuario es un Administrador
    def es_administrador(self):
        # Devuelve True si el tipo de usuario es "Administrador", False si no
        return self.tipo == "Administrador"

    # Esta función verifica si el usuario es un Usuario normal
    def es_usuario_normal(self):
        # Devuelve True si el tipo de usuario es "Usuario", False si no
        return self.tipo == "Usuario"

    # Esta función verifica si el usuario es un Invitado
    def es_invitado(self):
        # Devuelve True si el tipo de usuario es "Invitado", False si no
        return self.tipo == "Invitado"