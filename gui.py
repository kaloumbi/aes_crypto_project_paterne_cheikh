import tkinter as tk
from tkinter import filedialog, ttk
import threading
import os
from controller import AESController

class AESApplication:
    def __init__(self):
        self.controller = AESController()
        
        self.root = tk.Tk()
        self.root.title("AES Secure Workspace — Panel d'Administration")
        
        # --- SOLUTION LINUX 1 : Fenêtre beaucoup plus grande par défaut ---
        self.root.geometry("750x800")  # Élargie et rehaussée pour Linux
        self.root.minsize(700, 750) 
        self.root.configure(bg="#f8f9fa")

        # Variables de contrôle
        self.mode_var = tk.StringVar(value="encrypt")
        self.type_var = tk.StringVar(value="file")
        self.path_var = tk.StringVar()
        self.pass_var = tk.StringVar()

        self._configure_styles()
        self._create_widgets()

    def _configure_styles(self):
        # --- SOLUTION LINUX 2 : Forcer le thème moderne "clam" et corriger les couleurs ---
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Couleur de fond générale (Gris clair moderne)
        self.style.configure(".", background="#f8f9fa", font=("DejaVu Sans", 10))
        
        # Style des cadres (LabelFrames) professionnels
        self.style.configure(
            "TLabelframe", 
            background="#ffffff", 
            borderwidth=1, 
            relief="solid"
        )
        self.style.configure(
            "TLabelframe.Label", 
            font=("DejaVu Sans", 10, "bold"), 
            foreground="#212529", 
            background="#f8f9fa" # Fond invisible pour le titre
        )
        
        # Style des boutons radio natifs (Adieu les rectangles gris/blancs !)
        self.style.configure(
            "TRadiobutton", 
            background="#ffffff", 
            font=("DejaVu Sans", 10),
            padding=5
        )
        
        # Style de la barre de progression
        self.style.configure(
            "TProgressbar",
            thickness=18,
            troughcolor="#e9ecef",
            background="#0d6efd"
        )

    def _create_widgets(self):
        # --- En-tête bleu professionnel ---
        header_frame = tk.Frame(self.root, bg="#0a192f", height=70)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)

        title_lbl = tk.Label(
            header_frame, 
            text="CONSOLE DE SÉCURITÉ CRYPTOGRAPHIQUE AES", 
            font=("DejaVu Sans", 12, "bold"), 
            fg="white", 
            bg="#0a192f"
        )
        title_lbl.pack(pady=22)

        # Conteneur principal avec marges de respiration
        main_container = tk.Frame(self.root, bg="#f8f9fa")
        main_container.pack(fill="both", expand=True, padx=30, pady=15)

        # --- Section 1 : Action (Chiffrer / Déchiffrer) ---
        mode_frame = ttk.LabelFrame(main_container, text=" 1. Action à réaliser ")
        mode_frame.pack(fill="x", pady=8, ipady=5)

        # On utilise un conteneur blanc interne pour que le fond des boutons radio soit impeccable
        mode_bg = tk.Frame(mode_frame, bg="white")
        mode_bg.pack(fill="both", expand=True, padx=5, pady=5)

        ttk.Radiobutton(
            mode_bg, text="Chiffrer (Sécuriser et archiver vos données)", 
            variable=self.mode_var, value="encrypt"
        ).pack(fill="x", padx=15, pady=5)
        
        ttk.Radiobutton(
            mode_bg, text="Déchiffrer (Restaurer vos fichiers originaux)", 
            variable=self.mode_var, value="decrypt"
        ).pack(fill="x", padx=15, pady=5)

        # --- Section 2 : Type d'élément ---
        type_frame = ttk.LabelFrame(main_container, text=" 2. Type de cible ")
        type_frame.pack(fill="x", pady=8, ipady=5)

        type_bg = tk.Frame(type_frame, bg="white")
        type_bg.pack(fill="both", expand=True, padx=5, pady=5)

        ttk.Radiobutton(
            type_bg, text="Fichier unique (Chiffre le fichier sélectionné directement)", 
            variable=self.type_var, value="file", command=self._clear_path
        ).pack(fill="x", padx=15, pady=5)
        
        ttk.Radiobutton(
            type_bg, text="Dossier complet (Sera automatiquement zippé et centralisé)", 
            variable=self.type_var, value="folder", command=self._clear_path
        ).pack(fill="x", padx=15, pady=5)

        # --- Section 3 : Sélection de la Source ---
        source_frame = ttk.LabelFrame(main_container, text=" 3. Joindre l'élément source ")
        source_frame.pack(fill="x", pady=8, ipady=5)

        path_row = tk.Frame(source_frame, bg="white")
        path_row.pack(fill="x", padx=15, pady=10)

        # Zone d'affichage du chemin
        self.entry_path = tk.Entry(
            path_row, textvariable=self.path_var, font=("DejaVu Sans", 9), 
            bg="#f1f3f5", fg="#495057", bd=1, relief="solid", state="readonly"
        )
        self.entry_path.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=6)

        # Liaison du clic pour que toute la zone ouvre l'explorateur
        self.entry_path.bind("<Button-1>", lambda event: self._browse_path())

        # Bouton Parcourir
        self.btn_browse = tk.Button(
            path_row, text="Parcourir...", font=("DejaVu Sans", 9, "bold"), 
            bg="#0a192f", fg="#0d6efd", activebackground="#0a192f", activeforeground="#ffffff",
            bd=1, relief="solid", cursor="hand2", padx=15, command=self._browse_path
        )
        self.btn_browse.pack(side="right", ipady=3)

        # --- Section 4 : Clé / Mot de passe ---
        pass_frame = ttk.LabelFrame(main_container, text=" 4. Clé de sécurité (Mot de passe) ")
        pass_frame.pack(fill="x", pady=8, ipady=5)

        self.entry_pass = tk.Entry(
            pass_frame, textvariable=self.pass_var, show="*", 
            font=("DejaVu Sans", 11), bg="#ffffff", fg="#212529", bd=1, relief="solid"
        )
        self.entry_pass.pack(fill="x", padx=15, pady=10, ipady=6)

        # --- Bouton d'Exécution Principal ---
        self.btn_execute = tk.Button(
            main_container, text="LANCER LE PROCESSUS", font=("DejaVu Sans", 11, "bold"), 
            bg="#0a192f", fg="white", activebackground="#0a192f", activeforeground="white",
            bd=0, cursor="hand2", height=2, command=self._start_process_thread
        )
        self.btn_execute.pack(fill="x", pady=(15, 10))

        # --- Barre de progression ---
        self.progress_bar = ttk.Progressbar(main_container, orient="horizontal", mode="determinate", style="TProgressbar")
        self.progress_bar.pack(fill="x", pady=(0, 15))

        # --- Console de logs style Terminal ---
        log_frame = tk.Frame(main_container, bg="#f8f9fa")
        log_frame.pack(fill="both", expand=True)

        log_title = tk.Label(log_frame, text="Console d'activité", font=("DejaVu Sans", 9, "bold"), bg="#f8f9fa", fg="#6c757d")
        log_title.pack(anchor="w", pady=(0, 5))

        self.log_text = tk.Text(
            log_frame, height=6, font=("Liberation Mono", 9), 
            bg="#212529", fg="#f8f9fa", insertbackground="white", bd=0, padx=10, pady=8
        )
        self.log_text.pack(fill="both", expand=True)

        self.log("Console d'activité initialisée. Système prêt.")

    def _clear_path(self):
        self.path_var.set("")
        self.log("Type de cible modifié. Veuillez sélectionner une nouvelle source.")

    def _browse_path(self):
        self.log("Ouverture de l'explorateur système...")
        if self.type_var.get() == "folder":
            selected = filedialog.askdirectory(title="Choisir un dossier complet")
        else:
            selected = filedialog.askopenfilename(title="Choisir un fichier unique")
        
        if selected:
            self.path_var.set(selected)
            self.log(f"Élément joint : {os.path.basename(selected)}")
        else:
            self.log("Sélection annulée.")

    def log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, f"[SYSTEM] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def update_progress(self, val):
        self.progress_bar["value"] = val
        self.root.update_idletasks()

    def _start_process_thread(self):
        self.btn_execute.config(state="disabled", bg="#adb5bd")
        self.update_progress(0)
        
        thread = threading.Thread(target=self._run_process)
        thread.daemon = True
        thread.start()

    def _run_process(self):
        mode = self.mode_var.get()
        obj_type = self.type_var.get()
        path = self.path_var.get()
        password = self.pass_var.get()

        success = self.controller.process(
            mode=mode,
            obj_type=obj_type,
            source_path=path,
            password=password,
            log_callback=self.log,
            progress_callback=self.update_progress
        )

        if success:
            self.log("Succès de l'opération !")
        else:
            self.log("Erreur durant l'exécution. Détails ci-dessus.")

        self.btn_execute.config(state="normal", bg="#0d6efd")

    def run(self):
        self.root.mainloop()