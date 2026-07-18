import os
import shutil

class WorkspaceManager:
    def __init__(self, base_dir="workspace"):
        self.base_dir = base_dir
        self.dirs = {
            "input": os.path.join(base_dir, "input"),
            "encrypted": os.path.join(base_dir, "encrypted"),
            "decrypted": os.path.join(base_dir, "decrypted"),
            "temp": os.path.join(base_dir, "temp"),
            "logs": os.path.join(base_dir, "logs")
        }
        self.setup_directories()

    def setup_directories(self):
        """Crée les dossiers s'ils n'existent pas."""
        for path in self.dirs.values():
            os.makedirs(path, exist_ok=True)

    def get_path(self, folder_key):
        return self.dirs.get(folder_key)

    def clean_temp(self):
        """Vide le dossier temporaire."""
        temp_dir = self.dirs["temp"]
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            os.makedirs(temp_dir, exist_ok=True)