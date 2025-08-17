import os
import json
import shutil
from datetime import datetime
from pathlib import Path

from configuraciones.observer import FileSystemSubject

class FileSystem(FileSystemSubject):
    def __init__(self, username):
        super().__init__()
        self.username = username.lower()
        self.base_path = Path(f"users/{self.username}")
        self.visible_folders = [
            "documentos/textos",
            "imagenes",
            "videos",
            "musica"
        ]
        self.hidden_folders = [
            "documentos/papelera"
        ]
        self.initialize_user_structure()

    def initialize_user_structure(self):
        if not self.base_path.exists():
            self.base_path.mkdir(parents=True)
            
        for folder in self.visible_folders + self.hidden_folders:
            folder_path = self.base_path / folder
            if not folder_path.exists():
                folder_path.mkdir(parents=True)
                
        self._init_json_files()

    def _init_json_files(self):
        json_files = {
            "documentos/textos/index.json": {},
            "documentos/papelera/index.json": {},
            "metadata.json": {
                "created_at": datetime.now().isoformat(),
                "last_modified": datetime.now().isoformat()
            }
        }
        
        for file_path, initial_content in json_files.items():
            full_path = self.base_path / file_path
            if not full_path.parent.exists():
                full_path.parent.mkdir(parents=True)
            
            if not full_path.exists():
                with open(full_path, 'w', encoding='utf-8') as f:
                    json.dump(initial_content, f, indent=2)

    def get_visible_paths(self):
        return [self.base_path / folder for folder in self.visible_folders]

    def is_visible_path(self, path):
        path_str = str(path.relative_to(self.base_path))
        return any(path_str.startswith(folder) for folder in self.visible_folders)

    def save_text_document(self, filename: str, content: str) -> bool:
        """Guarda un documento de texto"""
        try:
            file_path = self.base_path / "documentos/textos" / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            # Actualizar el índice
            index_path = self.base_path / "documentos/textos/index.json"
            with open(index_path, 'r+', encoding='utf-8') as f:
                index = json.load(f)
                index[filename] = {
                    "last_modified": datetime.now().isoformat(),
                    "size": len(content),
                    "type": "text"
                }
                f.seek(0)
                f.truncate()
                json.dump(index, f, indent=2)

            self.notificar_observadores('crear', filename)
            return True
        except Exception as e:
            print(f"Error al guardar el documento: {e}")
            return False

    def move_to_trash(self, filename: str) -> bool:
        """Mueve un archivo a la papelera"""
        try:
            # Rutas de origen y destino
            source_path = self.base_path / "documentos/textos" / filename
            trash_path = self.base_path / "documentos/papelera" / filename

            # Verificar que el archivo existe
            if not source_path.exists():
                return False

            # Leer el contenido antes de mover
            with open(source_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Mover el archivo
            shutil.move(str(source_path), str(trash_path))

            # Actualizar índices
            self._update_indices_for_trash(filename, content)
            
            self.notificar_observadores('papelera', filename)
            return True
        except Exception as e:
            print(f"Error al mover a la papelera: {e}")
            return False

    def restore_from_trash(self, filename: str) -> bool:
        """Restaura un archivo desde la papelera"""
        try:
            # Rutas de origen y destino
            trash_path = self.base_path / "documentos/papelera" / filename
            restore_path = self.base_path / "documentos/textos" / filename

            # Verificar que el archivo existe en la papelera
            if not trash_path.exists():
                return False

            # Leer el contenido antes de restaurar
            with open(trash_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Mover el archivo
            shutil.move(str(trash_path), str(restore_path))

            # Actualizar índices
            self._update_indices_for_restore(filename, content)
            
            self.notificar_observadores('restaurar', filename)
            return True
        except Exception as e:
            print(f"Error al restaurar desde la papelera: {e}")
            return False

    def delete_permanently(self, filename: str) -> bool:
        """Elimina un archivo permanentemente de la papelera"""
        try:
            # Ruta del archivo en la papelera
            trash_path = self.base_path / "documentos/papelera" / filename

            # Verificar que el archivo existe
            if not trash_path.exists():
                return False

            # Eliminar el archivo
            os.remove(str(trash_path))

            # Eliminar del índice de la papelera
            trash_index_path = self.base_path / "documentos/papelera/index.json"
            with open(trash_index_path, 'r+', encoding='utf-8') as f:
                trash_index = json.load(f)
                if filename in trash_index:
                    del trash_index[filename]
                    f.seek(0)
                    f.truncate()
                    json.dump(trash_index, f, indent=2)

            self.notificar_observadores('eliminar', filename)
            return True
        except Exception as e:
            print(f"Error al eliminar permanentemente: {e}")
            return False

    def _update_indices_for_trash(self, filename: str, content: str):
        """Actualiza los índices cuando un archivo se mueve a la papelera"""
        try:
            # Eliminar del índice de documentos
            docs_index_path = self.base_path / "documentos/textos/index.json"
            with open(docs_index_path, 'r+', encoding='utf-8') as f:
                index = json.load(f)
                if filename in index:
                    del index[filename]
                    f.seek(0)
                    f.truncate()
                    json.dump(index, f, indent=2)
            
            # Agregar al índice de la papelera
            trash_index_path = self.base_path / "documentos/papelera/index.json"
            with open(trash_index_path, 'r+', encoding='utf-8') as f:
                trash_index = json.load(f)
                trash_index[filename] = {
                    "deleted_at": datetime.now().isoformat(),
                    "original_location": "documentos/textos",
                    "size": len(content),
                    "type": "text"
                }
                f.seek(0)
                f.truncate()
                json.dump(trash_index, f, indent=2)
        except Exception as e:
            print(f"Error al actualizar índices para la papelera: {e}")

    def _update_indices_for_restore(self, filename: str, content: str):
        """Actualiza los índices cuando se restaura un archivo"""
        try:
            # Eliminar del índice de la papelera
            trash_index_path = self.base_path / "documentos/papelera/index.json"
            with open(trash_index_path, 'r+', encoding='utf-8') as f:
                trash_index = json.load(f)
                if filename in trash_index:
                    del trash_index[filename]
                    f.seek(0)
                    f.truncate()
                    json.dump(trash_index, f, indent=2)
            
            # Agregar al índice de documentos
            docs_index_path = self.base_path / "documentos/textos/index.json"
            with open(docs_index_path, 'r+', encoding='utf-8') as f:
                index = json.load(f)
                index[filename] = {
                    "restored_at": datetime.now().isoformat(),
                    "last_modified": datetime.now().isoformat(),
                    "size": len(content),
                    "type": "text"
                }
                f.seek(0)
                json.dump(index, f, indent=2)
        except Exception as e:
            print(f"Error al actualizar índices para restauración: {e}")

    def list_documents(self) -> dict:
        """Lista todos los documentos disponibles"""
        index_path = self.base_path / "documentos/textos/index.json"
        try:
            with open(index_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def list_trash(self) -> dict:
        """Lista todos los archivos en la papelera"""
        index_path = self.base_path / "documentos/papelera/index.json"
        try:
            with open(index_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}