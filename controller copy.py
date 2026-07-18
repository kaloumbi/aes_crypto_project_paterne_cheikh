import os
import sys
import shutil
from workspace import WorkspaceManager
import zip_utils

# --- ASTUCE SYSTEME POUR LE CODE DU PROF ---
bib_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bib")
if bib_path not in sys.path:
    sys.path.insert(0, bib_path)

# Importation des fonctions d'origine du professeur
from aes_cipher import encrypt_file, decrypt_file

class AESController:
    def __init__(self):
        self.workspace = WorkspaceManager()

    def process(self, mode, obj_type, source_path, password, log_callback, progress_callback):
        """
        Contrôleur centralisé optimisé pour gérer les fichiers et dossiers sans blocage.
        """
        if not source_path or not os.path.exists(source_path):
            log_callback("Erreur : Le chemin source sélectionné est invalide.")
            return False
        if not password:
            log_callback("Erreur : La clé de sécurité (mot de passe) est obligatoire.")
            return False

        try:
            filename = os.path.basename(source_path)
            self.workspace.clean_temp()
            
            # --- AJUSTEMENT DE LA CLÉ AES (16 octets / 128 bits) ---
            if len(password) < 16:
                password_fixed = password.ljust(16, '0')
            else:
                password_fixed = password[:16]
            
            key_param = password_fixed.encode('utf-8')

            if mode == "encrypt":
                log_callback(f"Initialisation du chiffrement pour : {filename}")
                progress_callback(20)

                if obj_type == "folder":
                    log_callback("Compression et centralisation sécurisée du dossier...")
                    temp_zip = os.path.join(self.workspace.get_path("temp"), f"{filename}.zip")
                    zip_utils.compress_folder(source_path, temp_zip)
                    
                    target_name = f"{filename}.zip.enc"
                    output_file = os.path.join(self.workspace.get_path("encrypted"), target_name)
                    
                    log_callback("Application du chiffrement AES via le moteur du prof...")
                    encrypt_file(temp_zip, output_file, key_param)
                else:
                    log_callback("Chiffrement du fichier via le moteur du prof...")
                    target_name = f"{filename}.enc"
                    output_file = os.path.join(self.workspace.get_path("encrypted"), target_name)
                    
                    encrypt_file(source_path, output_file, key_param)

                # Ces lignes s'appliquent désormais correctement aux deux types (Fichier et Dossier)
                progress_callback(80)
                log_callback(f"Succès ! Élément sécurisé dans : workspace/encrypted/{target_name}")
                progress_callback(100)

            elif mode == "decrypt":
                log_callback(f"Initialisation du déchiffrement pour : {filename}")
                progress_callback(20)

                if not filename.endswith(".enc"):
                    log_callback("Erreur : L'élément cible doit obligatoirement avoir l'extension .enc")
                    return False

                decrypted_name = filename[:-4]  # Enlève l'extension '.enc'

                if obj_type == "folder" or decrypted_name.endswith(".zip"):
                    log_callback("Déchiffrement de l'archive via le moteur du prof...")
                    temp_zip_out = os.path.join(self.workspace.get_path("temp"), decrypted_name)
                    decrypt_file(source_path, temp_zip_out, key_param)
                    
                    log_callback("Extraction et restructuration du dossier d'origine...")
                    folder_name = decrypted_name[:-4] if decrypted_name.endswith(".zip") else decrypted_name
                    dest_dir = os.path.join(self.workspace.get_path("decrypted"), folder_name)
                    
                    if os.path.exists(dest_dir):
                        shutil.rmtree(dest_dir)
                        
                    zip_utils.extract_zip(temp_zip_out, dest_dir)
                    log_callback(f"Succès ! Dossier restauré dans : workspace/decrypted/{folder_name}/")
                else:
                    log_callback("Déchiffrement du fichier via le moteur du prof...")
                    output_file = os.path.join(self.workspace.get_path("decrypted"), decrypted_name)
                    
                    decrypt_file(source_path, output_file, key_param)
                    log_callback(f"Succès ! Fichier restauré dans : workspace/decrypted/{decrypted_name}")

                progress_callback(100)

            self.workspace.clean_temp()
            return True

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            log_callback(f"Erreur d'exécution du moteur AES : {str(e)}")
            log_callback(f"Détails du problème :\n{error_details}")
            self.workspace.clean_temp()
            return False