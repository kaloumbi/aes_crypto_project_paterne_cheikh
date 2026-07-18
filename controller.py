import os
import sys
import shutil

from workspace import WorkspaceManager

# --- Ajout du chemin contenant le code AES du professeur ---
bib_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "bib"
)

if bib_path not in sys.path:
    sys.path.insert(0, bib_path)


# Import moteur AES du professeur
from aes_cipher import (
    encrypt_file,
    decrypt_file,
    encrypt_folder_as_zip,
    decrypt_folder_from_zip
)


class AESController:

    def __init__(self):
        self.workspace = WorkspaceManager()


    def process(
            self,
            mode,
            obj_type,
            source_path,
            password,
            log_callback,
            progress_callback
    ):

        if not source_path or not os.path.exists(source_path):
            log_callback(
                "Erreur : Le chemin sélectionné est invalide."
            )
            return False


        if not password:
            log_callback(
                "Erreur : La clé de sécurité est obligatoire."
            )
            return False


        try:

            filename = os.path.basename(source_path)

            self.workspace.clean_temp()


            # AES-128 : clé 16 octets
            if len(password) < 16:
                password_fixed = password.ljust(16, "0")
            else:
                password_fixed = password[:16]


            key = password_fixed.encode("utf-8")


            # =====================================================
            #                     CHIFFREMENT
            # =====================================================

            if mode == "encrypt":


                log_callback(
                    f"Initialisation du chiffrement : {filename}"
                )

                progress_callback(20)



                # -------------------------
                # CHIFFREMENT DOSSIER
                # -------------------------

                if obj_type == "folder":


                    log_callback(
                        "Compression du dossier puis chiffrement AES..."
                    )


                    output_name = (
                        f"{filename}.zip.enc"
                    )


                    output_file = os.path.join(
                        self.workspace.get_path("encrypted"),
                        output_name
                    )


                    encrypt_folder_as_zip(
                        source_path,
                        output_file,
                        key
                    )


                    log_callback(
                        f"Dossier sécurisé : workspace/encrypted/{output_name}"
                    )



                # -------------------------
                # CHIFFREMENT FICHIER
                # -------------------------

                else:


                    log_callback(
                        "Chiffrement du fichier avec AES..."
                    )


                    output_name = (
                        f"{filename}.enc"
                    )


                    output_file = os.path.join(
                        self.workspace.get_path("encrypted"),
                        output_name
                    )


                    encrypt_file(
                        source_path,
                        output_file,
                        key
                    )


                    log_callback(
                        f"Fichier sécurisé : workspace/encrypted/{output_name}"
                    )


                progress_callback(100)



            # =====================================================
            #                     DECHIFFREMENT
            # =====================================================


            elif mode == "decrypt":


                log_callback(
                    f"Initialisation du déchiffrement : {filename}"
                )


                progress_callback(20)



                if not filename.endswith(".enc"):

                    log_callback(
                        "Erreur : Le fichier doit être en .enc"
                    )

                    return False



                # Retirer .enc

                original_name = filename[:-4]



                # -------------------------
                # DECHIFFREMENT DOSSIER
                # -------------------------

                if obj_type == "folder" or original_name.endswith(".zip"):


                    log_callback(
                        "Déchiffrement de l'archive ZIP..."
                    )


                    destination = self.workspace.get_path(
                        "decrypted"
                    )


                    decrypt_folder_from_zip(
                        source_path,
                        destination,
                        key
                    )


                    log_callback(
                        "Dossier restauré dans workspace/decrypted/"
                    )



                # -------------------------
                # DECHIFFREMENT FICHIER
                # -------------------------

                else:


                    log_callback(
                        "Déchiffrement du fichier AES..."
                    )


                    output_file = os.path.join(
                        self.workspace.get_path("decrypted"),
                        original_name
                    )


                    decrypt_file(
                        source_path,
                        output_file,
                        key
                    )


                    log_callback(
                        f"Fichier restauré : {original_name}"
                    )



                progress_callback(100)



            else:

                log_callback(
                    "Mode inconnu."
                )

                return False



            self.workspace.clean_temp()

            return True



        except Exception as e:


            import traceback


            log_callback(
                f"Erreur AES : {str(e)}"
            )


            log_callback(
                traceback.format_exc()
            )


            self.workspace.clean_temp()


            return False