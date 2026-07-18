import os
import tkinter as tk
from tkinter import filedialog, messagebox
import zipfile
from aes_core import *




def encrypt_block(pt, key):
    rk = key_expansion(key)
    s = bytes_to_state(pt)
    add_round_key(s, rk[0])
    for r in range(1, 10):
        sub_bytes(s)
        shift_rows(s)
        mix_columns(s)
        add_round_key(s, rk[r])

    sub_bytes(s)
    shift_rows(s)
    add_round_key(s, rk[10])
    return state_to_bytes(s)


def decrypt_block(ct, key):
    rk = key_expansion(key)
    s = bytes_to_state(ct)
    add_round_key(s, rk[10])
    for r in range(9, 0, -1):
        shift_rows(s, inv=True)
        sub_bytes(s, inv=True)
        add_round_key(s, rk[r])
        mix_columns(s, inv=True)
    shift_rows(s, inv=True)
    sub_bytes(s, inv=True)
    add_round_key(s, rk[0])

    return state_to_bytes(s)


def encrypt(msg, key):
    msg = pad(text_to_bytes(msg))
    key = list(key)

    out = []
    for i in range(0, len(msg), 16):
        out += encrypt_block(msg[i:i + 16], key)
    return out


def decrypt(ct, key):
    key = list(key)
    out = []
    for i in range(0, len(ct), 16):
        out += decrypt_block(ct[i:i + 16], key)
    return bytes_to_text(unpad(out))

def encrypt_file(path_in, path_out, key):
    with open(path_in, "rb") as f:
        data = list(f.read())
    data = pad(data)
    ct = []
    for i in range(0, len(data), 16):
        ct += encrypt_block(data[i:i+16], list(key))
    with open(path_out, "wb") as f:
        f.write(bytes(ct))

def decrypt_file(path_in, path_out, key):
    with open(path_in, "rb") as f:
        ct = list(f.read())
    pt = []
    for i in range(0, len(ct), 16):
        pt += decrypt_block(ct[i:i+16], list(key))
    pt = unpad(pt)
    with open(path_out, "wb") as f:
        f.write(bytes(pt))

def encrypt_folder(folder_in, folder_out, key):
    os.makedirs(folder_out, exist_ok=True)
    for root, _, files in os.walk(folder_in):
        for file in files:
            path_in = os.path.join(root, file)
            path_out = os.path.join(folder_out, file + ".enc")
            encrypt_file(path_in, path_out, key)

def decrypt_folder(folder_in, folder_out, key):
    os.makedirs(folder_out, exist_ok=True)
    for root, _, files in os.walk(folder_in):
        for file in files:
            if file.endswith(".enc"):
                path_in = os.path.join(root, file)
                path_out = os.path.join(folder_out, file.replace(".enc", ""))
                decrypt_file(path_in, path_out, key)

def choisir_fichier_encrypt():
    path_in = filedialog.askopenfilename(title="Choisir un fichier à chiffrer")
    if path_in:
        path_out = filedialog.asksaveasfilename(title="Sauvegarder le fichier chiffré", defaultextension=".enc")
        if path_out:
            encrypt_file(path_in, path_out, key)
            messagebox.showinfo("Succès", f"Fichier chiffré : {path_out}")

def choisir_fichier_decrypt():
    path_in = filedialog.askopenfilename(title="Choisir un fichier à déchiffrer", filetypes=[("Encrypted files", "*.enc")])
    if path_in:
        path_out = filedialog.asksaveasfilename(title="Sauvegarder le fichier déchiffré")
        if path_out:
            decrypt_file(path_in, path_out, key)
            messagebox.showinfo("Succès", f"Fichier déchiffré : {path_out}")

def zip_folder(folder_in, zip_out):
    """Crée une archive ZIP contenant le dossier complet (nom inclus)."""
    folder_name = os.path.basename(folder_in.rstrip("/\\"))
    with zipfile.ZipFile(zip_out, 'w', zipfile.ZIP_DEFLATED) as zipf:
        if not os.listdir(folder_in):  # dossier vide
            zipf.writestr(folder_name + "/EMPTY_FOLDER_PLACEHOLDER.txt", "")
        else:
            for root, _, files in os.walk(folder_in):
                for file in files:
                    path = os.path.join(root, file)
                    arcname = os.path.join(folder_name, os.path.relpath(path, folder_in))
                    zipf.write(path, arcname)

def encrypt_folder_as_zip(folder_in, enc_out, key):
    """Archive le dossier (avec son nom) puis chiffre l’archive ZIP."""
    zip_temp = "temp.zip"
    zip_folder(folder_in, zip_temp)
    with open(zip_temp, "rb") as f:
        data = list(f.read())
    data = pad(data)
    ct = []
    for i in range(0, len(data), 16):
        ct += encrypt_block(data[i:i+16], list(key))
    with open(enc_out, "wb") as f:
        f.write(bytes(ct))
    os.remove(zip_temp)

def decrypt_folder_from_zip(enc_in, parent_out, key):
    """Déchiffre le fichier .enc, recrée le ZIP puis l’extrait dans parent_out."""
    with open(enc_in, "rb") as f:
        ct = list(f.read())
    pt = []
    for i in range(0, len(ct), 16):
        pt += decrypt_block(ct[i:i+16], list(key))
    pt = unpad(pt)

    zip_temp = "temp_out.zip"
    with open(zip_temp, "wb") as f:
        f.write(bytes(pt))

    # Extraire le ZIP dans le dossier parent choisi
    os.makedirs(parent_out, exist_ok=True)
    with zipfile.ZipFile(zip_temp, 'r') as zipf:
        zipf.extractall(parent_out)

    os.remove(zip_temp)



if __name__ == "__main__":

    root = tk.Tk()
    root.title("AES File/Folder Encryptor")
    tk.Label(root, text="Clé AES (hex, vide = défaut)").pack(pady=5)
    entry_key = tk.Entry(root, width=40)
    entry_key.pack(pady=5)

    def set_key():
        global key
        key_hex = entry_key.get().strip()
        if key_hex == "":
            key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
        else:
            try:
                key = bytes.fromhex(key_hex)
            except ValueError:
                messagebox.showerror("Erreur", "Clé hexadécimale invalide")
                return
        messagebox.showinfo("Clé", "Clé AES initialisée avec succès")

    tk.Button(root, text="Valider la clé", command=set_key).pack(pady=5)
    tk.Button(root, text="Chiffrer un fichier", command=choisir_fichier_encrypt).pack(pady=5)
    tk.Button(root, text="Déchiffrer un fichier", command=choisir_fichier_decrypt).pack(pady=5)


    def choisir_dossier_encrypt():
        folder_in = filedialog.askdirectory(title="Choisir un dossier à chiffrer")
        if folder_in:
            enc_out = filedialog.asksaveasfilename(title="Sauvegarder le dossier chiffré", defaultextension=".enc")
            if enc_out:
                encrypt_folder_as_zip(folder_in, enc_out, key)
                messagebox.showinfo("Succès", f"Dossier chiffré : {enc_out}")


    def choisir_dossier_decrypt():
        enc_in = filedialog.askopenfilename(title="Choisir un dossier chiffré",
                                            filetypes=[("Encrypted files", "*.enc")])
        if enc_in:
            parent_out = filedialog.askdirectory(title="Choisir le dossier parent de sortie")
            if parent_out:
                decrypt_folder_from_zip(enc_in, parent_out, key)
                messagebox.showinfo("Succès", f"Dossier déchiffré dans : {parent_out}")


    tk.Button(root, text="Chiffrer un dossier", command=choisir_dossier_encrypt).pack(pady=5)
    tk.Button(root, text="Déchiffrer un dossier", command=choisir_dossier_decrypt).pack(pady=5)

    root.mainloop()