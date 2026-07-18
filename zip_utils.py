import zipfile
import os

def compress_folder(folder_path, output_zip_path):
    """Compresse un dossier en fichier .zip."""
    with zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_full_path = os.path.join(root, file)
                # Conserve la structure relative dans le ZIP
                arcname = os.path.relpath(file_full_path, os.path.dirname(folder_path))
                zipf.write(file_full_path, arcname)
    return output_zip_path

def extract_zip(zip_path, extract_to_dir):
    """Extrait un fichier .zip dans le dossier indiqué."""
    with zipfile.ZipFile(zip_path, 'r') as zipf:
        zipf.extractall(extract_to_dir)
    return extract_to_dir