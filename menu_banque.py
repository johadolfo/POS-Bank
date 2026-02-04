import customtkinter as ctk
import tkinter.messagebox as messagebox
from database import DatabaseManager
import hashlib
import datetime
from tkinter import messagebox, ttk
import tkinter as tk
from tkcalendar import Calendar
from datetime import date, datetime, timedelta
from tkcalendar import DateEntry
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

class BanqueApp:
    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("🏦 Banque Pro - Gestion Professionnelle v2.0")
        self.root.geometry("1400x900")
        self.root.minsize(1000, 700)
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.db = DatabaseManager()
        self.current_user = None  # ← Tuple (id, username, prenom, nom, type)
        self.user_droits = {}
        self.current_user_id = None
        
        self.content_frame = None
        self.header_label = None
        
        self.show_login_screen()

    def safe_float(self, value, default=0.0):
        try:
            if value is None or value == '': return default
            return float(str(value).replace(',', '.').replace('NULL', '0'))
        except: return default

    def safe_int(self, value, default=0):
        try:
            if value is None or value == '': return default
            return int(str(value))
        except: return default

    def has_droit(self, module, action):
        try:
            user_type = self.current_user[4]
            if user_type in ("ADMIN", "SYSTEM"):
                return True
        except Exception:
            pass

        if not hasattr(self, "user_droits") or self.user_droits is None:
            return False

        module_droits = self.user_droits.get(module, {})
        return bool(module_droits.get(action, False))

    def save_user_droits(self):
        """✅ Sauvegarde dynamique des droits pour l'utilisateur sélectionné."""
        try:
            user_text = self.droits_user_combo.get()
            if not user_text or "Aucun" in user_text:
                messagebox.showwarning("⚠️", "Sélectionnez un utilisateur")
                return

            username = user_text.split(" (")[0]
            user_data = self.db.execute_query(
                "SELECT id FROM utilisateurs WHERE username=%s", (username,)
            )
            if not user_data:
                raise ValueError("Utilisateur introuvable")
            user_id = user_data[0][0]

            # Supprimer anciens droits
            self.db.execute_update(
                "DELETE FROM droits_utilisateurs WHERE utilisateur_id=%s", (user_id,)
            )

            # Insérer nouveaux droits pour tous les modules dynamiques
            for module, actions in self.droits_checkboxes.items():
                lire = 1 if actions["lire"][0].get() else 0
                creer = 1 if actions["creer"][0].get() else 0
                modifier = 1 if actions["modifier"][0].get() else 0
                supprimer = 1 if actions["supprimer"][0].get() else 0

                self.db.execute_update(
                    """
                    INSERT INTO droits_utilisateurs (utilisateur_id, module, lire, creer, modifier, supprimer)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (user_id, module, lire, creer, modifier, supprimer),
                )

            messagebox.showinfo("✅", f"Droits sauvegardés pour {username}")
        except Exception as e:
            messagebox.showerror("❌", f"Erreur sauvegarde: {str(e)}")

    def clear_all(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def safe_clear_all(self):
        # Désactiver temporairement la vérification de scaling
        try:
            ctk.ScalingTracker.set_window_scaling(self.root, 1.0)
        except Exception:
            pass
        self.clear_all()

    def clear_content(self):
        """🧹 Vide UNIQUEMENT content_frame"""
        if self.content_frame:
            for widget in self.content_frame.winfo_children():
                widget.destroy()

    def update_header(self, title):
        """📝 Change titre header"""
        if self.header_label:
            self.header_label.configure(text=title)


    ## 🔐 LOGIN
    def show_login_screen11111(self):
        self.clear_all()
        
        bg_frame = ctk.CTkFrame(self.root, fg_color=("gray90", "#e2e8f0"))
        bg_frame.pack(fill="both", expand=True)
        
        login_card = ctk.CTkFrame(bg_frame, width=480, height=520, 
                                fg_color="white", border_width=2, 
                                border_color="#3b82f6", corner_radius=20)
        login_card.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(login_card, text="🏦", font=ctk.CTkFont(size=64)).pack(pady=(40, 20))
        ctk.CTkLabel(login_card, text="CONNEXION SÉCURISÉE", 
                    font=ctk.CTkFont(size=26, weight="bold"), 
                    text_color="#1e40af").pack(pady=(0, 10))
        
        ctk.CTkLabel(login_card, text="👤 Nom d'utilisateur", 
                    font=ctk.CTkFont(size=14), text_color="#6b7280").pack(pady=(30, 5))
        
        self.login_username = ctk.CTkEntry(login_card, height=48, 
                                        placeholder_text="admin / system",
                                        font=ctk.CTkFont(size=16),
                                        border_width=2, fg_color="white")
        self.login_username.pack(pady=5, padx=40, fill="x")
        
        ctk.CTkLabel(login_card, text="🔑 Mot de passe", 
                    font=ctk.CTkFont(size=14), text_color="#6b7280").pack(pady=(20, 5))
        
        self.login_password = ctk.CTkEntry(login_card, height=48, show="*",
                                        placeholder_text="admin123 / system123",
                                        font=ctk.CTkFont(size=16),
                                        border_width=2, fg_color="white")
        self.login_password.pack(pady=5, padx=40, fill="x")
        
        def do_login():
            username = self.login_username.get().strip()
            password = self.login_password.get()
            
            if not username or not password:
                messagebox.showerror("❌", "Veuillez saisir vos identifiants")
                return
            
            try:
                user = self.db.authenticate_user(username, password)
                print(f"👤 User: {user}")
                
                if user:  # user est un TUPLE
                    self.current_user = user  # ← TUPLE (id, username, prenom, nom, type)
                    self.current_user_id = user[0]  # ← INDEX 0 (ID)
                    self.user_droits = self.db.get_user_droits(user[0])  # ← INDEX 0
                    print(f"✅ Connecté: {user[1]} - Droits OK")  # ← INDEX 1 (username)
                    self.create_main_interface()
                else:
                    messagebox.showerror("❌", "Identifiants incorrects")
            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {str(e)}")
        
        login_btn = ctk.CTkButton(login_card, text="🚀 ACCÉDER À L'APPLICATION", 
                                command=do_login, height=56, fg_color="#3b82f6",
                                hover_color="#1d4ed8", font=ctk.CTkFont(size=18, weight="bold"))
        login_btn.pack(pady=40, padx=40, fill="x")
        
        ctk.CTkLabel(login_card, text="👤 admin | admin123   👤 system | system123", 
                    text_color="#9ca3af", font=ctk.CTkFont(size=12)).pack(pady=(0, 30))

    def init_institution(self):
        """🏦 CHARGEMENT INSTITUTION SÉCURISÉ"""
        try:
            inst_data = self.db.execute_query("SELECT * FROM institution WHERE id=1")
            if inst_data and len(inst_data) > 0 and inst_data[0]:
                self.institution = inst_data[0]
                print(f"✅ Institution: {self.institution[1] if len(self.institution) > 1 else 'N/A'}")
            else:
                # ✅ CRÉE institution par défaut si absente
                self.db.execute_update("""
                    INSERT INTO institution (nom, sigle) VALUES ('Institution par défaut', 'INST')
                """)
                self.institution = ('INST', 'Institution par défaut', None, None, None, None, 'INST')
                print("✅ Institution par défaut créée")
        except Exception as e:
            print(f"❌ init_institution: {e}")
            self.institution = ('DEFAULT', 'Banque Pro', None, None, None, None, 'BP')

    def safe_get_attr(self, obj, index, default="N/A"):
        """🔒 ACCÈS SÉCURISÉ aux attributs"""
        try:
            if obj and isinstance(obj, (list, tuple)) and len(obj) > index:
                return obj[index] or default
            return default
        except:
            return default


    ## 🏗️ INTERFACE PRINCIPALE
    def create_main_interface11111(self):
        self.clear_all()
        self.init_institution()

        # 1. FRAME PRINCIPAL
        main_frame = ctk.CTkFrame(self.root, fg_color="white")
        main_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # 2. TOPBAR avec LOGOUT
        topbar = ctk.CTkFrame(main_frame, fg_color="#ffffff")
        topbar.pack(fill="x", pady=(0, 3))
        topbar.pack_propagate(True)

        # Logo à gauche
        logo_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        logo_frame.pack(side="left", padx=15, pady=3)

        nom_inst = self.safe_get_attr(self.institution, 1, "Banque Pro")
        sigle_inst = self.safe_get_attr(self.institution, 6, "BP")

        ctk.CTkLabel(
            logo_frame,
            text=f"🏦 {nom_inst}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#1e40af"
        ).pack(side="left")

        ctk.CTkLabel(
            logo_frame,
            text=f"{sigle_inst}",
            font=ctk.CTkFont(size=12),
            text_color="#1e40af"
        ).pack(side="left", padx=8)

        # User + logout à droite
        user_label = ctk.CTkLabel(
            topbar,
            text=f"👤 {self.current_user[1]}",
            font=ctk.CTkFont(size=13)
        )
        user_label.pack(side="right", padx=(0, 8), pady=3)

        logout_btn = ctk.CTkButton(
            topbar,
            text="🚪 Déconnexion",
            command=self.logout,
            width=100,
            height=30,
            fg_color="#ef4444",
            hover_color="#dc2626",
            font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=10
        )
        logout_btn.pack(side="right", padx=15, pady=3)

        # 3. CONTENEUR HORIZONTAL
        content_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        content_container.pack(fill="both", expand=True)

        # 4. SIDEBAR
        self.sidebar = ctk.CTkFrame(content_container, width=240, fg_color="#f8fafc")
        self.sidebar.pack(side="left", fill="y", padx=(0, 10))
        self.sidebar.pack_propagate(False)
        self.create_sidebar_menu()

        # 5. ZONE DE CONTENU
        self.content_area = ctk.CTkFrame(content_container, fg_color="#f8fafc")
        self.content_area.pack(side="right", fill="both", expand=True, padx=(0, 20))

        # Header
        header_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 3))
        header_frame.pack_propagate(True)

        self.header_label = ctk.CTkLabel(
            header_frame,
            text="📊 Tableau de Bord",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#1e293b"
        )
        self.header_label.pack(anchor="w", padx=10, pady=1)

        # Frame scrollable pour le contenu principal (1 seule colonne grid)
        self.content_frame = ctk.CTkScrollableFrame(
            self.content_area,
            fg_color="transparent"
        )
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.content_frame.grid_columnconfigure(0, weight=1)  # IMPORTANT

        self.show_dashboard()
        print("✅ Interface principale chargée (espacements + layout grid OK)")

    def create_main_interface(self):
        """🏦 Interface principale avec menu latéral + droits utilisateurs."""
        # Nettoyer l'écran de login
        self.safe_clear_all()

        # ===== Charger info institution (nom + logo) =====
        inst_name = "Institution"
        logo_path = None
        try:
            rows = self.db.execute_query(
                "SELECT nom, logo_path FROM institution WHERE id=1"
            )
            if rows:
                inst_name = rows[0][0] or "Institution"
                logo_path = rows[0][1]
        except Exception as e:
            print("❌ Erreur chargement institution header:", e)

        self.root.update_idletasks()
        self.root.state("zoomed")  # ou le bloc avec geometry et winfo_screenwidth
        self.root.minsize(1100, 650)

        self.inst_name = inst_name
        self.inst_logo_path = logo_path
        self.inst_logo_image = None  # garder une ref pour l'image PIL

        # Fenêtre principale (root déjà créé dans __init__)
        self.root.geometry("1200x700")
        self.root.minsize(1100, 650)

        # ===== FRAME GLOBAL =====
        main_frame = ctk.CTkFrame(self.root, fg_color="#0f172a")
        main_frame.pack(fill="both", expand=True)

        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=0)  # sidebar
        main_frame.grid_columnconfigure(1, weight=1)  # contenu

        # ===== SIDEBAR (MENU GAUCHE) =====
        sidebar = ctk.CTkFrame(main_frame, fg_color="#020617", width=220)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)

        # Entête utilisateur
        user_frame = ctk.CTkFrame(sidebar, fg_color="#020617")
        user_frame.pack(fill="x", pady=(10, 20), padx=10)

        username = self.current_user[1] if self.current_user else "Inconnu"
        full_name = (
            f"{self.current_user[2] or ''} {self.current_user[3] or ''}".strip()
            if self.current_user else ""
        )
        user_type = self.current_user[4] if self.current_user else ""

        ctk.CTkLabel(
            user_frame,
            text=f"👤 {username}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#e5e7eb"
        ).pack(anchor="w")
        if full_name:
            ctk.CTkLabel(
                user_frame,
                text=full_name,
                font=ctk.CTkFont(size=13),
                text_color="#9ca3af"
            ).pack(anchor="w")
        if user_type:
            ctk.CTkLabel(
                user_frame,
                text=f"Rôle: {user_type}",
                font=ctk.CTkFont(size=12),
                text_color="#60a5fa"
            ).pack(anchor="w", pady=(2, 0))

        ctk.CTkFrame(sidebar, fg_color="#1f2937", height=1).pack(fill="x", pady=(5, 10))

        # Fonction utilitaire pour créer un bouton de menu
        def add_menu_button(text, module_key, action, command):
            if self.has_droit(module_key, action):
                btn = ctk.CTkButton(
                    sidebar,
                    text=text,
                    command=command,
                    fg_color="transparent",
                    hover_color="#111827",
                    text_color="#e5e7eb",
                    anchor="w",
                    height=40,
                    corner_radius=8
                )
                btn.pack(fill="x", padx=10, pady=2)

        # Bloc: Navigation principale
        ctk.CTkLabel(
            sidebar,
            text="NAVIGATION",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#6b7280"
        ).pack(anchor="w", padx=14, pady=(5, 2))

        add_menu_button("📊 Tableau de bord", "dashboard", "lire", self.show_dashboard)
        add_menu_button("👥 Clients", "clients", "lire", self.show_clients)
        add_menu_button("🏦 Comptes", "comptes", "lire", self.show_comptes)
        add_menu_button("💰 Crédits", "credits", "lire", self.show_credits)
        add_menu_button("💰 Immobilisation", "credits", "lire", self.show_immobilisations)
        add_menu_button("💸 Remboursements", "remboursements", "lire", self.show_remboursements)
        add_menu_button("💰 Investissements", "investissements", "lire", self.show_investissements)
        add_menu_button("📈 Activités", "activites", "lire", self.show_activites)
        add_menu_button("📊 Rapports", "rapports", "lire", self.show_reports)

        # Bloc: Administration
        ctk.CTkLabel(
            sidebar,
            text="ADMINISTRATION",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#6b7280"
        ).pack(anchor="w", padx=14, pady=(14, 2))

        add_menu_button("⚙️ Paramètres", "parametres", "lire", self.show_institution)
        add_menu_button("👤 Utilisateurs", "utilisateurs", "lire", self.show_utilisateurs)

        # Bouton déconnexion
        ctk.CTkButton(
            sidebar,
            text="🚪 Déconnexion",
            command=self.show_login_screen,
            fg_color="#ef4444",
            hover_color="#dc2626",
            text_color="white",
            corner_radius=8,
            height=40
        ).pack(fill="x", padx=10, pady=(30, 10))

        # ===== ZONE CONTENU (DROITE) =====
        right_frame = ctk.CTkFrame(main_frame, fg_color="#0f172a")
        right_frame.grid(row=0, column=1, sticky="nsew")

        right_frame.grid_rowconfigure(0, weight=0)  # header
        right_frame.grid_rowconfigure(1, weight=1)  # contenu
        right_frame.grid_columnconfigure(0, weight=1)

        # ===== Header de page avec logo + nom institution =====
        header_frame = ctk.CTkFrame(right_frame, fg_color="#020617", corner_radius=0, height=60)
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_columnconfigure(0, weight=0)  # logo
        header_frame.grid_columnconfigure(1, weight=0)  # nom institution
        header_frame.grid_columnconfigure(2, weight=1)  # titre page
        header_frame.grid_columnconfigure(3, weight=0)  # user

        # Logo institution
        logo_label = ctk.CTkLabel(header_frame, text="")
        logo_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)

        if self.inst_logo_path:
            try:
                from PIL import Image, ImageTk
                img = Image.open(self.inst_logo_path)
                img.thumbnail((40, 40))
                self.inst_logo_image = ImageTk.PhotoImage(img)
                logo_label.configure(image=self.inst_logo_image, text="")
            except Exception as e:
                print("❌ Erreur chargement logo header:", e)
                logo_label.configure(text="🏦")
        else:
            logo_label.configure(text="🏦")

        # Nom institution
        inst_label = ctk.CTkLabel(
            header_frame,
            text=self.inst_name,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#e5e7eb"
        )
        inst_label.grid(row=0, column=1, sticky="w", padx=5, pady=10)

        # Titre de page
        self.header_label = ctk.CTkLabel(
            header_frame,
            text="📊 Tableau de bord",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#e5e7eb"
        )
        self.header_label.grid(row=0, column=2, sticky="w", padx=20, pady=10)

        # Label utilisateur à droite
        ctk.CTkLabel(
            header_frame,
            text=f"{username} ({user_type})",
            font=ctk.CTkFont(size=12),
            text_color="#9ca3af"
        ).grid(row=0, column=3, sticky="e", padx=20, pady=10)

        # Frame de contenu
        self.content_frame = ctk.CTkFrame(right_frame, fg_color="#020617")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

        # Méthode utilitaire pour mettre à jour le header depuis les autres écrans
        def update_header(title: str):
            if hasattr(self, "header_label"):
                self.header_label.configure(text=title)

        self.update_header = update_header

        # Afficher par défaut le dashboard si droit, sinon premier module accessible
        if self.has_droit("dashboard", "lire"):
            self.show_dashboard()
        elif self.has_droit("clients", "lire"):
            self.show_clients()
        elif self.has_droit("comptes", "lire"):
            self.show_comptes()
        elif self.has_droit("credits", "lire"):
            self.show_credits()
        elif self.has_droit("remboursements", "lire"):
            self.show_remboursements()
        elif self.has_droit("investissements", "lire"):
            self.show_investissements()
        elif self.has_droit("activites", "lire"):
            self.show_activites()
        elif self.has_droit("rapports", "lire"):
            self.show_reports()
        elif self.has_droit("parametres", "lire"):
            self.show_institution()
        elif self.has_droit("utilisateurs", "lire"):
            self.show_utilisateurs()
        else:
            self.clear_content()
            ctk.CTkLabel(
                self.content_frame,
                text="🚫 Aucun accès configuré pour cet utilisateur.\nContactez un administrateur.",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="#f97316",
                justify="center"
            ).pack(expand=True, pady=40)

    def show_login_screen(self):
        self.safe_clear_all()

        # ✅ Fenêtre de login adaptative, centrée et flexible
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Taille en pourcentage de l'écran → flexible
        w = int(screen_width * 0.9)
        h = int(screen_height * 0.9)
        x = int((screen_width - w) / 2)
        y = int((screen_height - h) / 2)

        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.minsize(int(screen_width * 0.6), int(screen_height * 0.6))

        bg_frame = ctk.CTkFrame(self.root, fg_color=("gray90", "#e2e8f0"))
        bg_frame.pack(fill="both", expand=True)

        # Carte de login centrée, taille fixe (peut rester 480x520)
        login_card = ctk.CTkFrame(
            bg_frame, width=480, height=520,
            fg_color="white", border_width=2,
            border_color="#3b82f6", corner_radius=20
        )
        login_card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(login_card, text="🏦", font=ctk.CTkFont(size=64)).pack(pady=(40, 20))
        ctk.CTkLabel(
            login_card, text="CONNEXION SÉCURISÉE",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#1e40af"
        ).pack(pady=(0, 10))

        ctk.CTkLabel(
            login_card, text="👤 Nom d'utilisateur",
            font=ctk.CTkFont(size=14), text_color="#6b7280"
        ).pack(pady=(30, 5))

        self.login_username = ctk.CTkEntry(
            login_card, height=48,
            placeholder_text="admin / system",
            font=ctk.CTkFont(size=16),
            border_width=2, fg_color="white"
        )
        self.login_username.pack(pady=5, padx=40, fill="x")

        ctk.CTkLabel(
            login_card, text="🔑 Mot de passe",
            font=ctk.CTkFont(size=14), text_color="#6b7280"
        ).pack(pady=(20, 5))

        self.login_password = ctk.CTkEntry(
            login_card, height=48, show="*",
            placeholder_text="admin123 / system123",
            font=ctk.CTkFont(size=16),
            border_width=2, fg_color="white"
        )
        self.login_password.pack(pady=5, padx=40, fill="x")

        def do_login():
            username = self.login_username.get().strip()
            password = self.login_password.get()

            if not username or not password:
                messagebox.showerror("❌", "Veuillez saisir vos identifiants")
                return

            try:
                user = self.db.authenticate_user(username, password)
                print(f"👤 User: {user}")

                if user:
                    self.current_user = user
                    self.current_user_id = user[0]
                    self.user_droits = self.db.get_user_droits(user[0])
                    print(f"✅ Connecté: {user[1]} - Droits OK")
                    self.create_main_interface()
                else:
                    messagebox.showerror("❌", "Identifiants incorrects")
            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {str(e)}")

        login_btn = ctk.CTkButton(
            login_card, text="🚀 ACCÉDER À L'APPLICATION",
            command=do_login, height=56, fg_color="#3b82f6",
            hover_color="#1d4ed8", font=ctk.CTkFont(size=18, weight="bold")
        )
        login_btn.pack(pady=40, padx=40, fill="x")

        ctk.CTkLabel(
            login_card,
            text="👤 admin | admin123   👤 system | system123",
            text_color="#9ca3af", font=ctk.CTkFont(size=12)
        ).pack(pady=(0, 30))

    def on_close(self):
        try:
            ctk.ScalingTracker.remove_window(self.root)
        except Exception:
            pass
        self.root.destroy()

    def create_topbar(self, parent):
        """Topbar compatible avec grid (sans pack dans le même parent)"""
        topbar = ctk.CTkFrame(
            parent,
            fg_color="#ffffff",
            border_width=1,
            border_color="#e5e7eb"
        )
        # IMPORTANT : parent doit être géré entièrement par grid
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.grid_columnconfigure(0, weight=0)
        topbar.grid_columnconfigure(1, weight=1)
        topbar.grid_columnconfigure(2, weight=0)

        # Logo à gauche
        logo_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="w", padx=20, pady=8)

        ctk.CTkLabel(
            logo_frame,
            text="🏦 Banque Pro",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#1e40af"
        ).pack(side="left")

        # Actions à droite
        actions_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        actions_frame.grid(row=0, column=2, sticky="e", padx=20, pady=8)

        ctk.CTkLabel(
            actions_frame,
            text=f"👤 {self.current_user[1] if self.current_user else 'User'}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#374151"
        ).pack(side="left", padx=(0, 15))

        ctk.CTkButton(
            actions_frame,
            text="🔄",
            width=40,
            height=40,
            fg_color="#f3f4f6",
            hover_color="#e5e7eb",
            command=self.refresh_all_data
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions_frame,
            text="🚪",
            width=40,
            height=40,
            fg_color="#f3f4f6",
            hover_color="#fee2e2",
            command=self.logout
        ).pack(side="left")
    
    def create_sidebar_menu(self):
        """Menu sidebar AVEC SÉLECTION ACTIVE"""
        ctk.CTkLabel(
            self.sidebar,
            text="📋 MENU PRINCIPAL",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#1e293b"
        ).pack(pady=(15, 8))

        self.menu_buttons = {}
        buttons = [
            ("📊 Dashboard", self.show_dashboard, "dashboard"),
            ("👥 Clients", self.show_clients, "clients"),
            ("🏦 Comptes", self.show_comptes, "comptes"),
            ("💳 Crédits", self.show_credits, "credits"),
            ("💸 Rembours.", self.show_remboursements, "remboursements"),
            ("📈 Activités", self.show_activites, "activites"),
            ("📊 Rapports", self.show_reports, "rapports"),
            ("⚙️ Paramètres", self.show_institution, "parametres"),
        ]

        for text, cmd, key in buttons:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                command=lambda c=cmd, k=key: self.switch_menu(k, c),
                height=38,
                fg_color="white",
                hover_color="#e0f2fe",
                text_color="#1e293b",
                font=ctk.CTkFont(size=12, weight="bold"),
                corner_radius=10,
                border_width=1,
                border_color="#e5e7eb"
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.menu_buttons[key] = btn

    def switch_menu(self, active_key, command):
        command()

        for key, btn in self.menu_buttons.items():
            btn.configure(
                fg_color="white",
                text_color="#1e293b",
                hover_color="#e0f2fe"
            )

        active_btn = self.menu_buttons[active_key]
        active_btn.configure(
            fg_color="#3b82f6",
            text_color="white",
            hover_color="#1d4ed8"
        )
    
    def update_header(self, title):
        if hasattr(self, "header_label") and self.header_label:
            self.header_label.configure(text=title)
    
    def show_dashboard11111(self):
        self.clear_content()
        self.update_header("📊 Tableau de Bord")

        # 1) CARDS STATS GLOBALES
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(0, 15))
        stats_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        stats_frame.grid_rowconfigure(0, weight=1)

        try:
            # Clients
            clients_result = self.db.execute_query("SELECT COUNT(*) FROM tbclient")
            clients = self.safe_int(clients_result[0][0]) if clients_result else 0

            # Comptes
            comptes_result = self.db.execute_query("SELECT COUNT(*) FROM tbcomptes")
            comptes = self.safe_int(comptes_result[0][0]) if comptes_result else 0

            # Crédits
            credits_result = self.db.execute_query("SELECT COUNT(*) FROM tbcredits")
            credits = self.safe_int(credits_result[0][0]) if credits_result else 0

            # Remboursements : nombre seulement
            remb_result = self.db.execute_query("SELECT COUNT(*) FROM tbremboursements")
            nb_remb = self.safe_int(remb_result[0][0]) if remb_result else 0

            # Investissements : nombre seulement
            inv_result = self.db.execute_query("SELECT COUNT(*) FROM tbinvestissements")
            nb_inv = self.safe_int(inv_result[0][0]) if inv_result else 0

        except Exception as e:
            print("❌ Erreur stats globales dashboard:", e)
            clients = comptes = credits = nb_remb = nb_inv = 0

        # 5 cartes : design plus épuré, tailles cohérentes
        stats_data = [
            ("Clients actifs",        f"{clients:,}",   "👥", "#3b82f6"),
            ("Comptes ouverts",       f"{comptes:,}",   "🏦", "#10b981"),
            ("Crédits en base",       f"{credits:,}",   "💳", "#f59e0b"),
            ("Remboursements saisis", f"{nb_remb:,}",   "💸", "#0ea5e9"),
            ("Investissements",       f"{nb_inv:,}",    "💰", "#6366f1"),
        ]

        for i, (label, value, icon, color) in enumerate(stats_data):
            card = ctk.CTkFrame(
                stats_frame,
                fg_color=color,
                corner_radius=18,
                height=130
            )
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=14, pady=10)

            inner.grid_columnconfigure(0, weight=0)
            inner.grid_columnconfigure(1, weight=1)

            # Icône à gauche
            ctk.CTkLabel(
                inner,
                text=icon,
                font=ctk.CTkFont(size=30),
                text_color="white"
            ).grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 10), pady=(0, 0))

            # Valeur
            ctk.CTkLabel(
                inner,
                text=value,
                font=ctk.CTkFont(size=24, weight="bold"),
                text_color="white"
            ).grid(row=0, column=1, sticky="w")

            # Libellé
            ctk.CTkLabel(
                inner,
                text=label,
                font=ctk.CTkFont(size=12),
                text_color="#e5e7eb"
            ).grid(row=1, column=1, sticky="w", pady=(2, 0))

        # 2) CARDS CRÉDITS PAR CLIENT (inchangé)
        try:
            credits_clients = self.db.execute_query("""
                SELECT 
                    c.id,
                    cl.nom_complet,
                    c.montant                AS montant,
                    c.valeur_duree           AS duree,
                    COALESCE(c.solde_restant, 0)  AS solde_restant,
                    COALESCE(SUM(r.montant), 0)   AS total_verse,
                    c.date_debut,
                    c.date_fin,
                    CASE
                        WHEN COALESCE(c.solde_restant, 0) > 0 AND c.date_fin < CURDATE()
                            THEN 'TERMINE_NON_ACQUITTE'
                        ELSE 'EN_COURS'
                    END AS statut
                FROM tbcredits c
                JOIN tbclient cl ON c.client_id = cl.id
                LEFT JOIN tbremboursements r ON r.credit_id = c.id
                WHERE COALESCE(c.solde_restant, 0) > 0
                GROUP BY c.id, cl.nom_complet, c.montant, c.valeur_duree,
                        c.solde_restant, c.date_debut, c.date_fin
                ORDER BY cl.nom_complet
            """)
        except Exception as e:
            print("❌ Erreur chargement crédits clients:", e)
            credits_clients = []

        if not credits_clients:
            return

        section_label = ctk.CTkLabel(
            self.content_frame,
            text="📂 Crédits en cours / non acquittés",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#0f172a"
        )
        section_label.grid(row=1, column=0, sticky="w", padx=10, pady=(10, 5))

        cards_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent"
        )
        cards_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=(0, 10))
        cards_frame.grid_columnconfigure(0, weight=1)

        for idx, (cred_id, nom, montant, duree, solde_restant,
                total_verse, date_debut, date_fin, statut) in enumerate(credits_clients):

            montant = float(montant or 0)
            solde_restant = float(solde_restant or 0)
            total_verse = float(total_verse or 0)
            duree = int(duree or 0)
            date_debut_str = date_debut.strftime("%d/%m/%Y") if date_debut else "N/A"
            date_fin_str = date_fin.strftime("%d/%m/%Y") if date_fin else "N/A"

            if statut == "TERMINE_NON_ACQUITTE":
                border_color = "#b91c1c"
                badge_text = "CRÉDIT TERMINÉ • NON ACQUITTÉ"
                badge_fg = "#fee2e2"
                badge_txt = "#b91c1c"
            else:
                border_color = "#0ea5e9"
                badge_text = "CRÉDIT EN COURS"
                badge_fg = "#e0f2fe"
                badge_txt = "#0369a1"

            card = ctk.CTkFrame(
                cards_frame,
                fg_color="#ffffff",
                corner_radius=16,
                border_width=1,
                border_color=border_color
            )
            card.grid(row=idx, column=0, sticky="ew", padx=12, pady=6)
            card.grid_columnconfigure(0, weight=1)
            card.grid_columnconfigure(1, weight=1)

            header_frame = ctk.CTkFrame(card, fg_color="transparent")
            header_frame.grid(row=0, column=0, columnspan=2, sticky="ew",
                            padx=14, pady=(10, 4))
            header_frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                header_frame,
                text=f"👤 {nom}",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="#0f172a"
            ).grid(row=0, column=0, sticky="w")

            badge = ctk.CTkLabel(
                header_frame,
                text=badge_text,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=badge_fg,
                text_color=badge_txt,
                corner_radius=50,
                padx=10,
                pady=4
            )
            badge.grid(row=0, column=1, sticky="e")

            ctk.CTkLabel(
                card,
                text=f"💰 Crédit: {montant:,.0f} FCFA",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#111827"
            ).grid(row=1, column=0, sticky="w", padx=14, pady=2)

            ctk.CTkLabel(
                card,
                text=f"⏱️ Durée: {duree} mois",
                font=ctk.CTkFont(size=13),
                text_color="#4b5563"
            ).grid(row=1, column=1, sticky="e", padx=14, pady=2)

            ctk.CTkLabel(
                card,
                text=f"📆 Du {date_debut_str} au {date_fin_str}",
                font=ctk.CTkFont(size=12),
                text_color="#6b7280"
            ).grid(row=2, column=0, columnspan=2, sticky="w", padx=14, pady=(0, 4))

            ctk.CTkLabel(
                card,
                text=f"✅ Déjà versé: {total_verse:,.0f} FCFA",
                font=ctk.CTkFont(size=13),
                text_color="#047857"
            ).grid(row=3, column=0, sticky="w", padx=14, pady=(2, 10))

            ctk.CTkLabel(
                card,
                text=f"💼 Restant: {solde_restant:,.0f} FCFA",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#b91c1c"
            ).grid(row=3, column=1, sticky="e", padx=14, pady=(2, 10))

    def show_dashboard(self):
        self.clear_content()
        self.update_header("📊 Tableau de Bord")

        # 1) CARDS STATS GLOBALES (6 cartes maintenant)
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(0, 15))
        stats_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)  # 🔥 6 colonnes
        stats_frame.grid_rowconfigure(0, weight=1)

        try:
            # Clients
            clients_result = self.db.execute_query("SELECT COUNT(*) FROM tbclient")
            clients = self.safe_int(clients_result[0][0]) if clients_result else 0

            # Comptes
            comptes_result = self.db.execute_query("SELECT COUNT(*) FROM tbcomptes")
            comptes = self.safe_int(comptes_result[0][0]) if comptes_result else 0

            # Crédits
            credits_result = self.db.execute_query("SELECT COUNT(*) FROM tbcredits")
            credits = self.safe_int(credits_result[0][0]) if credits_result else 0

            # Remboursements
            remb_result = self.db.execute_query("SELECT COUNT(*) FROM tbremboursements")
            nb_remb = self.safe_int(remb_result[0][0]) if remb_result else 0

            # Investissements
            inv_result = self.db.execute_query("SELECT COUNT(*) FROM tbinvestissements")
            nb_inv = self.safe_int(inv_result[0][0]) if inv_result else 0

            # 🔥 IMMOBILISATIONS NOUVELLE
            immob_result = self.db.execute_query("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN (date_fin_vie < CURDATE() OR statut_vie = 'PERDU') THEN 1 ELSE 0 END) as perdues
                FROM tbimmobilisations
            """)
            nb_immob, immob_perdues = self.safe_int(immob_result[0][0]), self.safe_int(immob_result[0][1])

        except Exception as e:
            print("❌ Erreur stats globales dashboard:", e)
            clients = comptes = credits = nb_remb = nb_inv = nb_immob = immob_perdues = 0

        # 🔥 6 cartes : Clients, Comptes, Crédits, Remb., Invest., Immobilisations
        stats_data = [
            ("Clients actifs",      f"{clients:,}",     "👥", "#3b82f6"),
            ("Comptes ouverts",     f"{comptes:,}",     "🏦", "#10b981"),
            ("Crédits en base",     f"{credits:,}",     "💳", "#f59e0b"),
            ("Remboursements",      f"{nb_remb:,}",     "💸", "#0ea5e9"),
            ("Investissements",     f"{nb_inv:,}",      "💰", "#6366f1"),
            ("Immobilisations",     f"{nb_immob:,}",    "🏢", "#8b5cf6"),  # 🔥 NOUVEAU
            # Bonus si besoin : ("Perdues", f"{immob_perdues:,}", "💥", "#ef4444")
        ]

        for i, (label, value, icon, color) in enumerate(stats_data):
            card = ctk.CTkFrame(
                stats_frame,
                fg_color=color,
                corner_radius=18,
                height=130
            )
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=14, pady=10)

            inner.grid_columnconfigure(0, weight=0)
            inner.grid_columnconfigure(1, weight=1)

            # Icône à gauche
            ctk.CTkLabel(
                inner,
                text=icon,
                font=ctk.CTkFont(size=30),
                text_color="white"
            ).grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 10), pady=(0, 0))

            # Valeur
            ctk.CTkLabel(
                inner,
                text=value,
                font=ctk.CTkFont(size=24, weight="bold"),
                text_color="white"
            ).grid(row=0, column=1, sticky="w")

            # Libellé
            ctk.CTkLabel(
                inner,
                text=label,
                font=ctk.CTkFont(size=12),
                text_color="#e5e7eb"
            ).grid(row=1, column=1, sticky="w", pady=(2, 0))

        # 2) CARDS CRÉDITS PAR CLIENT (inchangé - reste identique)
        try:
            credits_clients = self.db.execute_query("""
                SELECT 
                    c.id,
                    cl.nom_complet,
                    c.montant                AS montant,
                    c.valeur_duree           AS duree,
                    COALESCE(c.solde_restant, 0)  AS solde_restant,
                    COALESCE(SUM(r.montant), 0)   AS total_verse,
                    c.date_debut,
                    c.date_fin,
                    CASE
                        WHEN COALESCE(c.solde_restant, 0) > 0 AND c.date_fin < CURDATE()
                            THEN 'TERMINE_NON_ACQUITTE'
                        ELSE 'EN_COURS'
                    END AS statut
                FROM tbcredits c
                JOIN tbclient cl ON c.client_id = cl.id
                LEFT JOIN tbremboursements r ON r.credit_id = c.id
                WHERE COALESCE(c.solde_restant, 0) > 0
                GROUP BY c.id, cl.nom_complet, c.montant, c.valeur_duree,
                        c.solde_restant, c.date_debut, c.date_fin
                ORDER BY cl.nom_complet
            """)
        except Exception as e:
            print("❌ Erreur chargement crédits clients:", e)
            credits_clients = []

        if not credits_clients:
            return

        # Section crédits (inchangé)
        section_label = ctk.CTkLabel(
            self.content_frame,
            text="📂 Crédits en cours / non acquittés",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#0f172a"
        )
        section_label.grid(row=1, column=0, sticky="w", padx=10, pady=(10, 5))

        cards_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent"
        )
        cards_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=(0, 10))
        cards_frame.grid_columnconfigure(0, weight=1)

        for idx, (cred_id, nom, montant, duree, solde_restant,
                total_verse, date_debut, date_fin, statut) in enumerate(credits_clients):

            montant = float(montant or 0)
            solde_restant = float(solde_restant or 0)
            total_verse = float(total_verse or 0)
            duree = int(duree or 0)
            date_debut_str = date_debut.strftime("%d/%m/%Y") if date_debut else "N/A"
            date_fin_str = date_fin.strftime("%d/%m/%Y") if date_fin else "N/A"

            if statut == "TERMINE_NON_ACQUITTE":
                border_color = "#b91c1c"
                badge_text = "CRÉDIT TERMINÉ • NON ACQUITTÉ"
                badge_fg = "#fee2e2"
                badge_txt = "#b91c1c"
            else:
                border_color = "#0ea5e9"
                badge_text = "CRÉDIT EN COURS"
                badge_fg = "#e0f2fe"
                badge_txt = "#0369a1"

            card = ctk.CTkFrame(
                cards_frame,
                fg_color="#ffffff",
                corner_radius=16,
                border_width=1,
                border_color=border_color
            )
            card.grid(row=idx, column=0, sticky="ew", padx=12, pady=6)
            card.grid_columnconfigure(0, weight=1)
            card.grid_columnconfigure(1, weight=1)

            header_frame = ctk.CTkFrame(card, fg_color="transparent")
            header_frame.grid(row=0, column=0, columnspan=2, sticky="ew",
                            padx=14, pady=(10, 4))
            header_frame.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                header_frame,
                text=f"👤 {nom}",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="#0f172a"
            ).grid(row=0, column=0, sticky="w")

            badge = ctk.CTkLabel(
                header_frame,
                text=badge_text,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=badge_fg,
                text_color=badge_txt,
                corner_radius=50,
                padx=10,
                pady=4
            )
            badge.grid(row=0, column=1, sticky="e")

            ctk.CTkLabel(
                card,
                text=f"💰 Crédit: {montant:,.0f} FCFA",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#111827"
            ).grid(row=1, column=0, sticky="w", padx=14, pady=2)

            ctk.CTkLabel(
                card,
                text=f"⏱️ Durée: {duree} mois",
                font=ctk.CTkFont(size=13),
                text_color="#4b5563"
            ).grid(row=1, column=1, sticky="e", padx=14, pady=2)

            ctk.CTkLabel(
                card,
                text=f"📆 Du {date_debut_str} au {date_fin_str}",
                font=ctk.CTkFont(size=12),
                text_color="#6b7280"
            ).grid(row=2, column=0, columnspan=2, sticky="w", padx=14, pady=(0, 4))

            ctk.CTkLabel(
                card,
                text=f"✅ Déjà versé: {total_verse:,.0f} FCFA",
                font=ctk.CTkFont(size=13),
                text_color="#047857"
            ).grid(row=3, column=0, sticky="w", padx=14, pady=(2, 10))

            ctk.CTkLabel(
                card,
                text=f"💼 Restant: {solde_restant:,.0f} FCFA",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#b91c1c"
            ).grid(row=3, column=1, sticky="e", padx=14, pady=(2, 10))


    # Navigation (inchangée)
    #======================================================
    # GESTION CLIENTS
    # ===================================================== 
    def show_clients(self):
        """👥 Gestion Clients - Dashboard moderne"""
        self.clear_content()
        self.update_header("👥 Gestion Clients")

        # ---- 1. TOP: TITRE + BOUTONS ----
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)
        header_frame.grid_columnconfigure(2, weight=0)

        ctk.CTkLabel(
            header_frame,
            text="👥 GESTION CLIENTS HAÏTIENS",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#0f766e"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="➕ Ajouter Client",
            command=self.add_client,
            height=40,
            fg_color="#10b981",
            hover_color="#059669",
            corner_radius=10
        ).grid(row=0, column=1, padx=(10, 5), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="🔍 Rechercher avancée",
            command=self.search_client,
            height=40,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            corner_radius=10
        ).grid(row=0, column=2, padx=(5, 10), pady=(10, 5))

        # ---- 2. BARRE DE RECHERCHE RAPIDE ----
        search_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 8), padx=20)
        search_frame.grid_columnconfigure(0, weight=1)

        self.client_search_var = ctk.StringVar()
        ctk.CTkLabel(
            search_frame,
            text="🔎 Recherche (nom, téléphone, NIF/CIN, état civil) :",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.client_search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.client_search_var,
            placeholder_text="Ex: Jean, 509..., NIF, Marié(e)...",
            height=32,
            font=ctk.CTkFont(size=13)
        )
        self.client_search_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.client_search_entry.bind("<KeyRelease>", lambda e: self.load_clients())

        clear_btn = ctk.CTkButton(
            search_frame,
            text="❌",
            width=40,
            height=32,
            fg_color="transparent",
            hover_color="#ef4444",
            border_width=2,
            corner_radius=8,
            command=self.clear_client_search
        )
        clear_btn.grid(row=0, column=2, padx=5, pady=5)

        # ---- 3. CARDS KPI CLIENTS ----
        cards_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 10), padx=10)
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Card 1 : Total clients
        total_card = ctk.CTkFrame(cards_frame, fg_color="#eff6ff",
                                corner_radius=16, border_width=1, border_color="#3b82f6")
        total_card.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            total_card,
            text="👥 Total clients",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#1d4ed8"
        ).pack(pady=(10, 2))
        self.card_clients_total = ctk.CTkLabel(
            total_card,
            text="0 clients",
            font=ctk.CTkFont(size=14)
        )
        self.card_clients_total.pack(pady=(0, 12))

        # Card 2 : Clients avec conjoint (famille)
        family_card = ctk.CTkFrame(cards_frame, fg_color="#ecfdf5",
                                corner_radius=16, border_width=1, border_color="#22c55e")
        family_card.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            family_card,
            text="👨‍👩‍👧 Clients en couple",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#166534"
        ).pack(pady=(10, 2))
        self.card_clients_couple = ctk.CTkLabel(
            family_card,
            text="0 clients",
            font=ctk.CTkFont(size=14)
        )
        self.card_clients_couple.pack(pady=(0, 12))

        # Card 3 : Clients avec compte/produits FODEC (approche multi‑produits)[web:274][web:281]
        prod_card = ctk.CTkFrame(cards_frame, fg_color="#fef3c7",
                                corner_radius=16, border_width=1, border_color="#f59e0b")
        prod_card.grid(row=0, column=2, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            prod_card,
            text="🏦 Clients bancarisés FODEC",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b45309"
        ).pack(pady=(10, 2))
        self.card_clients_fodec = ctk.CTkLabel(
            prod_card,
            text="0 clients",
            font=ctk.CTkFont(size=14)
        )
        self.card_clients_fodec.pack(pady=(0, 12))

        # Card 4 : Revenu moyen (salaire) pour profilage de clientèle[web:275][web:278]
        revenu_card = ctk.CTkFrame(cards_frame, fg_color="#fef2f2",
                                corner_radius=16, border_width=1, border_color="#ef4444")
        revenu_card.grid(row=0, column=3, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            revenu_card,
            text="💰 Salaire moyen déclaré",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b91c1c"
        ).pack(pady=(10, 2))
        self.card_clients_revenu = ctk.CTkLabel(
            revenu_card,
            text="0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_clients_revenu.pack(pady=(0, 12))

        # ---- 4. TABLEAU CLIENTS ----
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=10, padx=20)

        columns = ("ID", "Nom complet", "Téléphone 1", "Conjoint", "État civil", "Salaire mensuel")
        style = ttk.Style()
        style.configure("Clients.Treeview", font=("Segoe UI", 11), rowheight=26)
        style.configure("Clients.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.client_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=20,
            style="Clients.Treeview"
        )
        for col in columns:
            self.client_tree.heading(col, text=col)
            width = 140 if col == "ID" else 160
            self.client_tree.column(col, width=width, anchor="center")

        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.client_tree.yview)
        self.client_tree.configure(yscrollcommand=v_scroll.set)

        self.client_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")

        self.client_tree.bind("<<TreeviewSelect>>", self.show_client_details)

        # buffer pour stats/filtre
        self.all_clients_data = []

        self.load_clients()
        self.update_client_cards()

    def load_clients(self):
        """Charge les clients dans le Treeview + buffer pour stats/recherche."""
        if not hasattr(self, "client_tree") or not self.client_tree:
            return
        try:
            self.client_tree.winfo_exists()
        except Exception:
            return

        for item in self.client_tree.get_children():
            self.client_tree.delete(item)

        self.all_clients_data = []

        # Filtre rapide
        search = ""
        if hasattr(self, "client_search_var"):
            search = (self.client_search_var.get() or "").strip()
        params = []
        where = ""

        if search:
            like = f"%{search}%"
            where = """
                WHERE nom_complet LIKE %s
                OR telephone_1 LIKE %s
                OR telephone_2 LIKE %s
                OR nif_cin LIKE %s
                OR etat_civil LIKE %s
            """
            params = [like, like, like, like, like]

        try:
            rows = self.db.execute_query(f"""
                SELECT id, nom_complet, telephone_1,
                    COALESCE(nom_conjoint, ''), etat_civil,
                    COALESCE(salaire_mensuel, 0) as salaire,
                    COALESCE(fodec_compte, 'Non') as fodec_compte
                FROM tbclient
                {where}
                ORDER BY nom_complet
            """, tuple(params))

            for row in rows:
                client_id, nom, tel1, nom_conjoint, etat_civil, salaire, fodec_compte = row
                salaire_float = float(salaire or 0)
                salaire_fmt = f"{salaire_float:,.0f} FCFA"

                formatted = (
                    client_id,
                    str(nom)[:40],
                    str(tel1)[:20],
                    str(nom_conjoint)[:25],
                    str(etat_civil),
                    salaire_fmt
                )

                # buffer pour stats et filtres segmentations[web:274][web:278]
                self.all_clients_data.append({
                    "formatted": formatted,
                    "id": client_id,
                    "nom": (nom or "").lower(),
                    "tel1": (tel1 or "").lower(),
                    "etat_civil": (etat_civil or "").lower(),
                    "conjoint": (nom_conjoint or "").lower(),
                    "salaire": salaire_float,
                    "fodec_compte": str(fodec_compte or "Non").lower()
                })

                self.client_tree.insert("", "end", values=formatted)

            print(f"✅ {len(rows)} clients chargés")
        except Exception as e:
            print(f"❌ load_clients: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les clients")

        self.update_client_cards()

    def update_client_cards(self):
        """Met à jour les cartes de synthèse clients."""
        if not hasattr(self, "all_clients_data"):
            return

        total = len(self.all_clients_data)
        # clients en couple (marié/divorcé/veuf) pour profil familial[web:274]
        en_couple = [
            c for c in self.all_clients_data
            if c["etat_civil"] in ("marié(e)", "divorcé(e)", "veuf/veuve")
        ]
        n_couple = len(en_couple)

        # clients ayant fodec_compte = Oui (produit interne)[web:274][web:281]
        clients_fodec = [c for c in self.all_clients_data if c["fodec_compte"] == "oui"]
        n_fodec = len(clients_fodec)

        # salaire moyen pour profilage / scoring simple[web:275][web:278]
        salaires = [c["salaire"] for c in self.all_clients_data if c["salaire"] > 0]
        salaire_moy = sum(salaires) / len(salaires) if salaires else 0

        if hasattr(self, "card_clients_total"):
            self.card_clients_total.configure(text=f"{total} clients")
        if hasattr(self, "card_clients_couple"):
            self.card_clients_couple.configure(text=f"{n_couple} clients")
        if hasattr(self, "card_clients_fodec"):
            self.card_clients_fodec.configure(text=f"{n_fodec} clients")
        if hasattr(self, "card_clients_revenu"):
            self.card_clients_revenu.configure(text=f"{salaire_moy:,.0f} FCFA")

    def clear_client_search(self):
        """❌ Efface la recherche rapide clients."""
        if hasattr(self, "client_search_var"):
            self.client_search_var.set("")
        if hasattr(self, "client_search_entry"):
            self.client_search_entry.configure(border_color="#525252")
        self.load_clients()

    def client_form(self, title, client_id=None):
        """Formulaire RESPONSIF ULTRA-COMPLET - Scroll TOUS onglets + minsize(650,450)"""
        window = ctk.CTkToplevel(self.root)
        window.title(title)
        window.attributes("-topmost", True)
        
        # ✅ RESPONSIF ULTRA - taille tablette/mobile OK
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        win_width = min(1200, int(screen_width * 0.95))
        win_height = min(950, int(screen_height * 0.90))
        
        window.geometry(f"{win_width}x{win_height}")
        window.minsize(650, 450)  # ✅ MODIFIÉ POUR PETITS ÉCRANS

        # Centrer
        x = (screen_width - win_width) // 2
        y = (screen_height - win_height) // 2
        window.geometry(f"{win_width}x{win_height}+{x}+{y}")

        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        header_frame = ctk.CTkFrame(main_frame, fg_color="#1e293b", height=70)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        ctk.CTkLabel(header_frame, text=title, font=ctk.CTkFont(size=24, weight="bold"), 
                    text_color="white").pack(pady=20)

        entries = {}
  
        from tkcalendar import DateEntry

        # TABVIEW RESPONSIF
        tabview = ctk.CTkTabview(main_frame, corner_radius=12,
                    segmented_button_selected_color="#10b981")
        tabview.pack(fill="both", expand=True, pady=(0, 15))

        # ✅ TOUS LES ONGLETS AVEC SCROLLABLE FRAME
        tab_identite = tabview.add("📝 Identité")
        tab_contact = tabview.add("📱 Contacts")
        tab_pro = tabview.add("💼 Profession")
        tab_famille = tabview.add("👨‍👩‍👧 Famille")
        tab_adresse = tabview.add("🏠 Adresses")
        tab_inst = tabview.add("🏛 Institutions")
        tab_banque = tabview.add("🏦 Banque")
        tab_emploi = tabview.add("👷 Salarié")
        tab_entreprise = tabview.add("🏪 Entrepreneur")
        tab_finances = tabview.add("💰 Finances")

        # ✅ SCROLLABLE FRAMES POUR CHAQUE ONGLET
        scroll_identite = ctk.CTkScrollableFrame(tab_identite, fg_color="transparent")
        scroll_identite.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_contact = ctk.CTkScrollableFrame(tab_contact, fg_color="transparent")
        scroll_contact.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_pro = ctk.CTkScrollableFrame(tab_pro, fg_color="transparent")
        scroll_pro.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_famille = ctk.CTkScrollableFrame(tab_famille, fg_color="transparent")
        scroll_famille.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_adresse = ctk.CTkScrollableFrame(tab_adresse, fg_color="transparent")
        scroll_adresse.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_inst = ctk.CTkScrollableFrame(tab_inst, fg_color="transparent")
        scroll_inst.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_banque = ctk.CTkScrollableFrame(tab_banque, fg_color="transparent")
        scroll_banque.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_emploi = ctk.CTkScrollableFrame(tab_emploi, fg_color="transparent")
        scroll_emploi.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_entreprise = ctk.CTkScrollableFrame(tab_entreprise, fg_color="transparent")
        scroll_entreprise.pack(fill="both", expand=True, padx=10, pady=10)
        
        scroll_finances = ctk.CTkScrollableFrame(tab_finances, fg_color="transparent")
        scroll_finances.pack(fill="both", expand=True, padx=10, pady=10)

        # ✅ CONFIG GRILLES DANS SCROLL FRAMES (2 colonnes standard)
        for scroll in [scroll_identite, scroll_contact, scroll_pro, scroll_famille, scroll_banque, 
                    scroll_emploi, scroll_entreprise, scroll_finances]:
            scroll.grid_columnconfigure(0, weight=0, minsize=180)
            scroll.grid_columnconfigure(1, weight=1)
        
        # 4 colonnes spéciales
        scroll_adresse.grid_columnconfigure(0, weight=0, minsize=120)
        scroll_adresse.grid_columnconfigure(1, weight=1)
        scroll_adresse.grid_columnconfigure(2, weight=0, minsize=50)
        scroll_adresse.grid_columnconfigure(3, weight=0, minsize=180)
        
        scroll_inst.grid_columnconfigure(0, weight=0, minsize=120)
        scroll_inst.grid_columnconfigure(1, weight=1)
        scroll_inst.grid_columnconfigure(2, weight=0, minsize=100)
        scroll_inst.grid_columnconfigure(3, weight=1)

        field_width = 350  # Réduit pour petits écrans

        # ========== 1. IDENTITÉ ==========
        fields_id = [("Nom complet *", "nom_complet"), ("Nom jeune fille", "nom_jeune_fille"),
                    ("Nom jeu", "nom_jeu"), ("Sexe *", "sexe", ["M", "F", "Autre"]),
                    ("Lieu naissance", "lieu_naissance"), ("Date naissance *", "date_naissance"),
                    ("NIF/CIN", "nif_cin")]

        row = 0
        for label_text, field, *options in fields_id:
            ctk.CTkLabel(scroll_identite, text=label_text, font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=row, column=0, sticky="w", pady=8, padx=(15, 10))

            if field == "date_naissance":
                entries[field] = DateEntry(scroll_identite, width=12, background="darkblue",
                                        foreground="white", borderwidth=2, date_pattern="yyyy-mm-dd")
            elif options:
                entries[field] = ctk.CTkComboBox(scroll_identite, values=options[0], width=150, state="readonly")
                entries[field].set(options[0][0])
            else:
                entries[field] = ctk.CTkEntry(scroll_identite, width=field_width, height=35)

            entries[field].grid(row=row, column=1, sticky="ew", pady=8, padx=(0, 15))
            row += 1

        # ========== 2. CONTACTS ==========
        fields_contact = [("Téléphone 1 *", "telephone_1"), ("Téléphone 2", "telephone_2"),
                        ("Téléphone domicile", "telephone_domicile"), ("Email", "email")]

        row = 0
        for label_text, field in fields_contact:
            ctk.CTkLabel(scroll_contact, text=label_text, font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=row//2, column=(row%2)*2, sticky="w", padx=(15, 10), pady=10)
            entries[field] = ctk.CTkEntry(scroll_contact, width=field_width, height=35)
            entries[field].grid(row=row//2, column=(row%2)*2+1, sticky="ew", pady=10, padx=15)
            row += 1

        # ========== 3. PROFESSION ==========
        ctk.CTkLabel(scroll_pro, text="Niveau d'étude", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=0, column=0, sticky="w", pady=10, padx=(15, 10))
        entries["niveau_etude"] = ctk.CTkEntry(scroll_pro, width=field_width, height=35)
        entries["niveau_etude"].grid(row=0, column=1, sticky="ew", pady=10, padx=15)

        ctk.CTkLabel(scroll_pro, text="Profession", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=1, column=0, sticky="w", pady=10, padx=(15, 10))
        entries["profession"] = ctk.CTkEntry(scroll_pro, width=field_width, height=35)
        entries["profession"].grid(row=1, column=1, sticky="ew", pady=10, padx=15)

        # ========== 4. FAMILLE ==========
        ctk.CTkLabel(scroll_famille, text="État civil *", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=0, column=0, sticky="w", padx=(15, 10), pady=10)

        entries["etat_civil"] = ctk.CTkComboBox(scroll_famille, values=["Célibataire", "Marié(e)", "Divorcé(e)", "Veuf/Veuve"],
                                        width=200, state="readonly")
        entries["etat_civil"].set("Célibataire")
        entries["etat_civil"].grid(row=0, column=1, sticky="w", pady=10, padx=15)

        conjoint_frame = ctk.CTkFrame(scroll_famille, fg_color="transparent")
        conjoint_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5, padx=15)
        conjoint_frame.grid_columnconfigure(1, weight=1)

        fields_conjoint = [("Nom conjoint", "nom_conjoint"), ("Téléphone conjoint", "telephone_conjoint"),
                        ("Lieu travail conjoint", "lieu_travail_conjoint")]
        
        row_cj = 0
        for label_text, field in fields_conjoint:
            ctk.CTkLabel(conjoint_frame, text=label_text, font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=row_cj//2, column=(row_cj%2)*2, sticky="w", padx=(0, 10), pady=8)
            entries[field] = ctk.CTkEntry(conjoint_frame, width=200, height=32)
            entries[field].grid(row=row_cj//2, column=(row_cj%2)*2+1, sticky="ew", pady=8, padx=10)
            row_cj += 1

        ctk.CTkLabel(conjoint_frame, text="Salaire conjoint (€)", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=2, column=0, sticky="w", padx=(0, 10), pady=8)
        entries["salaire_conjoint"] = ctk.CTkEntry(conjoint_frame, width=150, placeholder_text="0.00")
        entries["salaire_conjoint"].grid(row=2, column=1, sticky="w", pady=8)

        # Toggle fonction
        def toggle_conjoint(choice):
            if choice in ("Marié(e)", "Divorcé(e)", "Veuf/Veuve"):
                conjoint_frame.grid()
            else:
                conjoint_frame.grid_remove()

        # ========== 5. ADRESSES ==========
        row = 0
        ctk.CTkLabel(scroll_adresse, text="🏠 ADRESSES & RÉFÉRENCES", 
                    font=ctk.CTkFont(size=16, weight="bold"), text_color="#1e40af"
                    ).grid(row=row, column=0, columnspan=4, pady=(0,15), sticky="w")
        row += 1

        # ADRESSE ACTUELLE
        ctk.CTkLabel(scroll_adresse, text="Adresse actuelle *", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=row, column=0, sticky="w", pady=8, padx=(15,10))
        entries["adresse_actuelle"] = ctk.CTkEntry(scroll_adresse, height=35)
        entries["adresse_actuelle"].grid(row=row, column=1, columnspan=3, sticky="ew", pady=8, padx=10)
        row += 1

        ctk.CTkLabel(scroll_adresse, text="Durée:", font=ctk.CTkFont(size=13)
                    ).grid(row=row, column=0, sticky="e", pady=5, padx=(15,5))
        entries["duree_adresse"] = ctk.CTkEntry(scroll_adresse, width=200, placeholder_text="ex: 2 ans", height=35)
        entries["duree_adresse"].grid(row=row, column=1, sticky="w", pady=5, padx=10)
        row += 1

        # RÉFÉRENCES ACTUELLE
        ctk.CTkLabel(scroll_adresse, text="👥 2 RÉFÉRENCES ADRESSE ACTUELLE:", 
                    font=ctk.CTkFont(size=14, weight="bold"), text_color="#059669"
                    ).grid(row=row, column=0, columnspan=4, pady=(15,10), sticky="w")
        row += 1

        # REF 1
        ctk.CTkLabel(scroll_adresse, text="1) Nom:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=0, sticky="w", padx=(20,10), pady=5)
        entries["ref_actuelle_nom_1"] = ctk.CTkEntry(scroll_adresse, width=220, height=32)
        entries["ref_actuelle_nom_1"].grid(row=row, column=1, sticky="w", padx=5, pady=5)

        ctk.CTkLabel(scroll_adresse, text="Tél:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=2, sticky="w", padx=(15,5), pady=5)
        entries["ref_actuelle_tel_1"] = ctk.CTkEntry(scroll_adresse, width=140, height=32)
        entries["ref_actuelle_tel_1"].grid(row=row, column=3, sticky="w", padx=5, pady=5)
        row += 1

        entries["ref_actuelle_travay_1"] = ctk.CTkEntry(scroll_adresse, placeholder_text="Activité/Profession", height=32)
        entries["ref_actuelle_travay_1"].grid(row=row, column=0, columnspan=4, sticky="ew", pady=5, padx=20)
        row += 1

        # REF 2
        ctk.CTkLabel(scroll_adresse, text="2) Nom:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=0, sticky="w", padx=(20,10), pady=8)
        entries["ref_actuelle_nom_2"] = ctk.CTkEntry(scroll_adresse, width=220, height=32)
        entries["ref_actuelle_nom_2"].grid(row=row, column=1, sticky="w", padx=5, pady=8)

        ctk.CTkLabel(scroll_adresse, text="Tél:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=2, sticky="w", padx=(15,5), pady=8)
        entries["ref_actuelle_tel_2"] = ctk.CTkEntry(scroll_adresse, width=140, height=32)
        entries["ref_actuelle_tel_2"].grid(row=row, column=3, sticky="w", padx=5, pady=8)
        row += 1

        entries["ref_actuelle_travay_2"] = ctk.CTkEntry(scroll_adresse, placeholder_text="Activité/Profession", height=32)
        entries["ref_actuelle_travay_2"].grid(row=row, column=0, columnspan=4, sticky="ew", pady=8, padx=20)
        row += 1

        # ANCIENNE ADRESSE
        ctk.CTkLabel(scroll_adresse, text="Ancienne adresse:", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=row, column=0, sticky="w", pady=(15,5), padx=15)
        entries["ancienne_adresse"] = ctk.CTkEntry(scroll_adresse, height=35)
        entries["ancienne_adresse"].grid(row=row, column=1, columnspan=3, sticky="ew", pady=5, padx=10)
        row += 1

        ctk.CTkLabel(scroll_adresse, text="Durée:", font=ctk.CTkFont(size=13)
                    ).grid(row=row, column=0, sticky="e", pady=5, padx=(15,5))
        entries["duree_ancienne_adresse"] = ctk.CTkEntry(scroll_adresse, width=200, placeholder_text="ex: 3 ans", height=35)
        entries["duree_ancienne_adresse"].grid(row=row, column=1, sticky="w", pady=5, padx=10)
        row += 1

        # RÉFÉRENCE ANCIENNE
        ctk.CTkLabel(scroll_adresse, text="👤 1 RÉFÉRENCE ANCIENNE ADRESSE:", 
                    font=ctk.CTkFont(size=14, weight="bold"), text_color="#dc2626"
                    ).grid(row=row, column=0, columnspan=4, pady=(15,10), sticky="w")
        row += 1

        ctk.CTkLabel(scroll_adresse, text="Nom:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=0, sticky="w", padx=(20,10), pady=5)
        entries["ref_ancienne_nom_1"] = ctk.CTkEntry(scroll_adresse, width=220, height=32)
        entries["ref_ancienne_nom_1"].grid(row=row, column=1, sticky="w", padx=5, pady=5)

        ctk.CTkLabel(scroll_adresse, text="Tél:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=2, sticky="w", padx=(15,5), pady=5)
        entries["ref_ancienne_tel_1"] = ctk.CTkEntry(scroll_adresse, width=140, height=32)
        entries["ref_ancienne_tel_1"].grid(row=row, column=3, sticky="w", padx=5, pady=5)
        row += 1

        entries["ref_ancienne_travay_1"] = ctk.CTkEntry(scroll_adresse, placeholder_text="Activité/Profession", height=32)
        entries["ref_ancienne_travay_1"].grid(row=row, column=0, columnspan=4, sticky="ew", pady=10, padx=20)

        # ========== 6. INSTITUTIONS ==========
        for i in range(1, 4):
            ctk.CTkLabel(scroll_inst, text=f"{i}) Nom institution", font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=(i-1)*3, column=0, sticky="w", padx=(15, 10), pady=6)
            entries[f"inst_nom_{i}"] = ctk.CTkEntry(scroll_inst, width=200, height=32)
            entries[f"inst_nom_{i}"].grid(row=(i-1)*3, column=1, pady=6, sticky="ew", padx=10)

            ctk.CTkLabel(scroll_inst, text="Téléphone", font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=(i-1)*3+1, column=2, sticky="w", padx=(15, 10), pady=6)
            entries[f"inst_tel_{i}"] = ctk.CTkEntry(scroll_inst, width=140, height=32)
            entries[f"inst_tel_{i}"].grid(row=(i-1)*3+1, column=3, pady=6, sticky="w", padx=10)

            ctk.CTkLabel(scroll_inst, text="Adresse", font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=(i-1)*3+2, column=0, sticky="w", padx=(15, 10), pady=6)
            entries[f"inst_adr_{i}"] = ctk.CTkEntry(scroll_inst, width=field_width, height=32)
            entries[f"inst_adr_{i}"].grid(row=(i-1)*3+2, column=1, columnspan=3, sticky="ew", pady=6, padx=10)

        # ========== 7. BANQUE ==========
        ctk.CTkLabel(scroll_banque, text="Avez-vous un compte ePay chez FODEC ?", 
                    font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, sticky="w", pady=8, padx=15)
        entries["fodec_compte"] = ctk.CTkComboBox(scroll_banque, values=["Oui", "Non"], width=100, state="readonly")
        entries["fodec_compte"].set("Non")
        entries["fodec_compte"].grid(row=0, column=1, sticky="w", padx=15, pady=8)

        ctk.CTkLabel(scroll_banque, text="Intention d'en ouvrir un ?", font=ctk.CTkFont(size=13)
                    ).grid(row=1, column=0, sticky="w", pady=8, padx=15)
        entries["fodec_intention"] = ctk.CTkComboBox(scroll_banque, values=["Oui", "Non", "Ne sait pas"], 
                                            width=120, state="readonly")
        entries["fodec_intention"].set("Non")
        entries["fodec_intention"].grid(row=1, column=1, sticky="w", padx=15, pady=8)

        ctk.CTkLabel(scroll_banque, text="Avez-vous un compte en banque ?", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=2, column=0, sticky="w", pady=8, padx=15)
        entries["compte_banque"] = ctk.CTkComboBox(scroll_banque, values=["Oui", "Non"], width=100, state="readonly")
        entries["compte_banque"].set("Non")
        entries["compte_banque"].grid(row=2, column=1, sticky="w", padx=15, pady=8)

        ctk.CTkLabel(scroll_banque, text="Nom de la banque", font=ctk.CTkFont(size=13)
                    ).grid(row=3, column=0, sticky="w", pady=8, padx=15)
        entries["nom_banque"] = ctk.CTkEntry(scroll_banque, width=280, placeholder_text="Nom de la banque")
        entries["nom_banque"].grid(row=3, column=1, sticky="w", padx=15, pady=8)

        # ========== 8. EMPLOI ==========
        fields_emploi = [("Nom entreprise", "nom_entreprise"), ("Secteur activité", "secteur_activite"),
                        ("Adresse entreprise", "adresse_entreprise"), ("Tel entreprise", "tel_entreprise"),
                        ("Email entreprise", "email_entreprise"), ("Poste occupé", "poste_occupe"),
                        ("Ancienneté poste", "anciennete_poste"), ("Salaire mensuel (€)", "salaire_mensuel"),
                        ("Autres activités", "autres_activites"), ("Ancien employeur", "ancien_employeur"),
                        ("Durée ancien employeur", "duree_ancien_employeur")]

        row_e = 0
        for label, field in fields_emploi:
            ctk.CTkLabel(scroll_emploi, text=label, font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=row_e//2, column=(row_e%2)*2, sticky="w", padx=15, pady=6)
            entries[field] = ctk.CTkEntry(scroll_emploi, width=field_width, height=32)
            entries[field].grid(row=row_e//2, column=(row_e%2)*2+1, sticky="ew", padx=15, pady=6)
            row_e += 1

        # ========== 9. ENTREPRENEUR ==========
        fields_entreprise = [
            ("Nom entreprise", "nom_entreprise_biz"), ("Adresse entreprise", "adresse_entreprise_biz"),
            ("Tel entreprise", "tel_entreprise_biz"), ("N° patente", "numero_patente"),
            ("Description activité", "description_activite"), ("Biens entreprise", "biens_entreprise"),
            ("Stock produits (€)", "stock_produits"), ("Cash caisse (€)", "cash_caisse"),
            ("Ventes journalières (€)", "ventes_journalieres"), ("Dépenses journalières (€)", "depenses_journalieres"),
            ("Loyer mensuel (€)", "loyer_mensuel"), ("Dettes totales (€)", "dettes_totales"),
            ("Dettes urgentes (€)", "dettes_urgence"), ("Dettes différées (€)", "dettes_differes")
        ]

        row_en = 0
        for label, field in fields_entreprise:
            ctk.CTkLabel(scroll_entreprise, text=label, font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=row_en//2, column=(row_en%2)*2, sticky="w", padx=15, pady=6)
            entries[field] = ctk.CTkEntry(scroll_entreprise, width=field_width, height=32)
            entries[field].grid(row=row_en//2, column=(row_en%2)*2+1, sticky="ew", padx=15, pady=6)
            row_en += 1

        # ========== 10. FINANCES ==========
        fields_finances = [
            ("Personne à charge", "nom_personne_charge"), ("École/Université", "ecole_personne"),
            ("Frais scolaires (€)", "frais_scolaires"), ("Loyer mensuel (€)", "loyer_mensuel_perso"),
            ("Factures mensuelles (€)", "factures_mensuelles"), ("Prêt institution", "pret_autre_institution"),
            ("Institution prêt", "nom_institution_pret"), ("Montant dû (€)", "montant_du_pret"),
            ("Salaires employés (€)", "salaires_employes"), ("Reste rembourser (€)", "reste_rembourser"),
            ("Mensualité payée (€)", "mensualite_payee")
        ]

        row_f = 0
        for label, field in fields_finances:
            ctk.CTkLabel(scroll_finances, text=label, font=ctk.CTkFont(size=13, weight="bold")
                        ).grid(row=row_f//2, column=(row_f%2)*2, sticky="w", padx=15, pady=6)
            entries[field] = ctk.CTkEntry(scroll_finances, width=field_width, height=32)
            entries[field].grid(row=row_f//2, column=(row_f%2)*2+1, sticky="ew", padx=15, pady=6)
            row_f += 1

        # Dépenses mensuelles
        ctk.CTkLabel(scroll_finances, text="📊 Dépenses mensuelles estimées :", 
                    font=ctk.CTkFont(size=13, weight="bold")).grid(row=6, column=0, sticky="w", pady=10, padx=15)
        
        depenses_fields = [("Nourriture", "depenses_nourriture"), ("Eau", "depenses_eau"),
                        ("Transport", "depenses_transport"), ("Téléphone", "depenses_telephone")]
        
        for i, (label, field) in enumerate(depenses_fields):
            ctk.CTkLabel(scroll_finances, text=f"{label} (€):").grid(row=7+i//2, column=(i%2)*2, sticky="w", padx=15, pady=5)
            entries[field] = ctk.CTkEntry(scroll_finances, width=140)
            entries[field].grid(row=7+i//2, column=(i%2)*2+1, sticky="w", padx=10, pady=5)

        # Prêt souhaité
        ctk.CTkLabel(scroll_finances, text="💰 Prêt souhaité FODEC :", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=9, column=0, sticky="w", pady=12, padx=15)
        entries["montant_pret"] = ctk.CTkEntry(scroll_finances, width=180, placeholder_text="Montant €")
        entries["montant_pret"].grid(row=9, column=1, sticky="w", padx=8)
        entries["duree_pret"] = ctk.CTkEntry(scroll_finances, width=90, placeholder_text="Mois")
        entries["duree_pret"].grid(row=9, column=2, sticky="w", padx=8)
        entries["objectif_pret"] = ctk.CTkEntry(scroll_finances, width=field_width)
        entries["objectif_pret"].grid(row=10, column=0, columnspan=3, sticky="ew", padx=15, pady=8)

        # BOUTONS FIXES
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)

        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", height=50, width=160, font=ctk.CTkFont(size=15, weight="bold")
                    ).pack(side="right", padx=12)

        ctk.CTkButton(btn_frame, text="💾 ENREGISTRER CLIENT", 
                    command=lambda: self.save_client_full(entries, client_id, window),
                    fg_color="#10b981", height=50, width=260, font=ctk.CTkFont(size=16, weight="bold")
                    ).pack(side="right")

        # INITIALISATION FINALE
        tabview.set("📝 Identité")
        entries["etat_civil"].configure(command=toggle_conjoint)
        window.after(100, lambda: toggle_conjoint("Célibataire"))

        if client_id:
            self.load_client_full(client_id, entries, conjoint_frame)

        return entries

    def search_client(self):
        """Recherche client par nom / téléphone"""
        dialog = ctk.CTkInputDialog(
            text="Rechercher (nom, téléphone):",
            title="🔍 Recherche"
        )
        search_term = dialog.get_input()
        if not search_term:
            return

        try:
            rows = self.db.execute_query("""
                SELECT id, nom_complet, telephone_1,
                    COALESCE(nom_conjoint, ''), etat_civil,
                    COALESCE(salaire_mensuel, 0) as solde
                FROM tbclient 
                WHERE nom_complet LIKE %s
                OR telephone_1 LIKE %s
                OR telephone_2 LIKE %s
                OR nif_cin LIKE %s
                ORDER BY nom_complet
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))

            for item in self.client_tree.get_children():
                self.client_tree.delete(item)

            for row in rows:
                client_id, nom, tel1, nom_conjoint, etat_civil, solde = row
                solde_formate = f"{float(solde):,.0f} FCFA"
                self.client_tree.insert(
                    "", "end",
                    values=(
                        client_id,
                        str(nom)[:30],
                        str(tel1)[:15],
                        str(nom_conjoint)[:20],
                        str(etat_civil),
                        solde_formate
                    )
                )

            messagebox.showinfo("✅", f"{len(rows)} client(s) trouvé(s)")
        except Exception as e:
            messagebox.showerror("Erreur", f"Recherche échouée: {e}")

    def load_client_full(self, client_id, entries, conjoint_frame):
        """Charge TOUT depuis tbclient - 89 CHAMPS COMPLETS"""
        data = self.db.execute_query("SELECT * FROM tbclient WHERE id=%s", (client_id,))
        if not data:
            return
        row = data[0]

        # ✅ MAPPING COMPLET 89 CHAMPS → INDEX (id=0 ignoré)
        field_mapping = {
            # Identité & Contacts (1-11)
            "nom_complet": 1, "nom_jeune_fille": 2, "nom_jeu": 3, "sexe": 4,
            "lieu_naissance": 5, "date_naissance": 6, "nif_cin": 7,
            "telephone_1": 8, "telephone_2": 9, "telephone_domicile": 10, "email": 11,
            
            # Profession & Famille (12-18)
            "niveau_etude": 12, "profession": 13, "etat_civil": 14,
            "nom_conjoint": 15, "telephone_conjoint": 16, "lieu_travail_conjoint": 17,
            "salaire_conjoint": 18,
            
            # Adresses (19-31)
            "adresse_actuelle": 19, "duree_adresse": 20,
            "ref_actuelle_nom_1": 21, "ref_actuelle_tel_1": 22, "ref_actuelle_travay_1": 23,
            "ref_actuelle_nom_2": 24, "ref_actuelle_tel_2": 25, "ref_actuelle_travay_2": 26,
            "ancienne_adresse": 27, "duree_ancienne_adresse": 28,
            "ref_ancienne_nom_1": 29, "ref_ancienne_tel_1": 30, "ref_ancienne_travay_1": 31,
            
            # Institutions (32-40)
            "inst_nom_1": 32, "inst_tel_1": 33, "inst_adr_1": 34,
            "inst_nom_2": 35, "inst_tel_2": 36, "inst_adr_2": 37,
            "inst_nom_3": 38, "inst_tel_3": 39, "inst_adr_3": 40,
            
            # Banque (41-44)
            "fodec_compte": 41, "fodec_intention": 42, "compte_banque": 43, "nom_banque": 44,
            
            # Emploi (45-55)
            "nom_entreprise": 45, "secteur_activite": 46, "adresse_entreprise": 47,
            "tel_entreprise": 48, "email_entreprise": 49, "poste_occupe": 50,
            "anciennete_poste": 51, "salaire_mensuel": 52, "autres_activites": 53,
            "ancien_employeur": 54, "duree_ancien_employeur": 55,
            
            # Entrepreneur (56-69)
            "nom_entreprise_biz": 56, "adresse_entreprise_biz": 57, "tel_entreprise_biz": 58,
            "numero_patente": 59, "description_activite": 60, "biens_entreprise": 61,
            "stock_produits": 62, "cash_caisse": 63, "ventes_journalieres": 64,
            "depenses_journalieres": 65, "loyer_mensuel": 66, "dettes_totales": 67,
            "dettes_urgence": 68, "dettes_differes": 69,
            
            # Finances (70-80)
            "nom_personne_charge": 70, "ecole_personne": 71, "frais_scolaires": 72,
            "loyer_mensuel_perso": 73, "factures_mensuelles": 74,
            "pret_autre_institution": 75, "nom_institution_pret": 76, "montant_du_pret": 77,
            "salaires_employes": 78, "reste_rembourser": 79, "mensualite_payee": 80,
            
            # Dépenses (81-84)
            "depenses_nourriture": 81, "depenses_eau": 82, "depenses_transport": 83,
            "depenses_telephone": 84,
            
            # Prêt souhaité (85-87)
            "montant_pret": 85, "duree_pret": 86, "objectif_pret": 87
        }

        # ✅ REMPLIT TOUS LES CHAMPS
        for field, col_idx in field_mapping.items():
            if field in entries and col_idx < len(row):
                value = row[col_idx]
                if value is None:
                    continue
                
                widget = entries[field]
                
                # Gestion spéciale
                if field == "date_naissance":
                    try:
                        widget.set_date(str(value))
                    except:
                        widget.delete(0, "end")
                        widget.insert(0, str(value))
                elif field in ("sexe", "etat_civil", "fodec_compte", "fodec_intention", "compte_banque", "pret_autre_institution"):
                    try:
                        widget.set(str(value))
                    except:
                        widget.delete(0, "end")
                        widget.insert(0, str(value))
                else:
                    # Float → format monétaire
                    if field in ["salaire_mensuel", "salaire_conjoint", "stock_produits", "cash_caisse",
                            "ventes_journalieres", "depenses_journalieres", "loyer_mensuel",
                            "dettes_totales", "dettes_urgence", "dettes_differes", "frais_scolaires",
                            "loyer_mensuel_perso", "factures_mensuelles", "montant_du_pret",
                            "salaires_employes", "reste_rembourser", "mensualite_payee",
                            "depenses_nourriture", "depenses_eau", "depenses_transport",
                            "depenses_telephone", "montant_pret"]:
                        try:
                            widget.delete(0, "end")
                            widget.insert(0, f"{float(value):,.0f}".replace(",", " "))
                        except:
                            widget.delete(0, "end")
                            widget.insert(0, str(value))
                    else:
                        widget.delete(0, "end")
                        widget.insert(0, str(value))

        # Toggle conjoint AVEC BONNE VALEUR DB
        etat_civil_val = row[14] if len(row) > 14 else ""  # Index 14 = etat_civil
        etat_civil_str = str(etat_civil_val) if etat_civil_val else ""
        if etat_civil_str in ("Marié(e)", "Divorcé(e)", "Veuf/Veuve"):
            conjoint_frame.grid()
        else:
            conjoint_frame.grid_remove()

        print(f"✅ Client {client_id} chargé - {len(field_mapping)} champs remplis")

    def save_client_full(self, entries, client_id, window):
        """💾 tbclient - ZÉRO problème format string"""
        try:
            # Validation obligatoire
            required_fields = {
                "nom_complet": "Nom complet obligatoire",
                "telephone_1": "Téléphone 1 obligatoire"
            }
            for field_name, error_msg in required_fields.items():
                if field_name not in entries or not entries[field_name].get().strip():
                    raise ValueError(error_msg)

            def safe_float(val): 
                try: return float(str(val).replace(",", ".") or 0)
                except: return 0.0

            def safe_int(val): 
                try: return int(str(val) or 0)
                except: return 0

            from datetime import datetime
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # ✅ CONNEXION DIRECTE PyMySQL (évite self.db buggé)
            import pymysql
            conn = pymysql.connect(
                host='localhost', user='root', password='samcyn198822', 
                database='banque_pro', charset='utf8mb4'
            )
            cursor = conn.cursor()

            # 89 valeurs (même ordre)
            values = [
                entries["nom_complet"].get().strip(),
                entries.get("nom_jeune_fille", tk.StringVar()).get().strip() or "",
                entries.get("nom_jeu", tk.StringVar()).get().strip() or "",
                entries.get("sexe", tk.StringVar()).get() or "M",
                entries.get("lieu_naissance", tk.StringVar()).get().strip() or "",
                entries.get("date_naissance", tk.StringVar()).get() or None,
                entries.get("nif_cin", tk.StringVar()).get().strip() or "",
                entries["telephone_1"].get().strip(),
                entries.get("telephone_2", tk.StringVar()).get().strip() or "",
                entries.get("telephone_domicile", tk.StringVar()).get().strip() or "",
                entries.get("email", tk.StringVar()).get().strip() or "",
                entries.get("niveau_etude", tk.StringVar()).get().strip() or "",
                entries.get("profession", tk.StringVar()).get().strip() or "",
                entries.get("etat_civil", tk.StringVar()).get() or "Célibataire",
                entries.get("nom_conjoint", tk.StringVar()).get().strip() or "",
                entries.get("telephone_conjoint", tk.StringVar()).get().strip() or "",
                entries.get("lieu_travail_conjoint", tk.StringVar()).get().strip() or "",
                safe_float(entries.get("salaire_conjoint", tk.StringVar()).get()),
                entries.get("adresse_actuelle", tk.StringVar()).get().strip() or "",
                entries.get("duree_adresse", tk.StringVar()).get().strip() or "",
                entries.get("ref_actuelle_nom_1", tk.StringVar()).get().strip() or "",
                entries.get("ref_actuelle_tel_1", tk.StringVar()).get().strip() or "",
                entries.get("ref_actuelle_travay_1", tk.StringVar()).get().strip() or "",
                entries.get("ref_actuelle_nom_2", tk.StringVar()).get().strip() or "",
                entries.get("ref_actuelle_tel_2", tk.StringVar()).get().strip() or "",
                entries.get("ref_actuelle_travay_2", tk.StringVar()).get().strip() or "",
                entries.get("ancienne_adresse", tk.StringVar()).get().strip() or "",
                entries.get("duree_ancienne_adresse", tk.StringVar()).get().strip() or "",
                entries.get("ref_ancienne_nom_1", tk.StringVar()).get().strip() or "",
                entries.get("ref_ancienne_tel_1", tk.StringVar()).get().strip() or "",
                entries.get("ref_ancienne_travay_1", tk.StringVar()).get().strip() or "",
                entries.get("inst_nom_1", tk.StringVar()).get().strip() or "",
                entries.get("inst_tel_1", tk.StringVar()).get().strip() or "",
                entries.get("inst_adr_1", tk.StringVar()).get().strip() or "",
                entries.get("inst_nom_2", tk.StringVar()).get().strip() or "",
                entries.get("inst_tel_2", tk.StringVar()).get().strip() or "",
                entries.get("inst_adr_2", tk.StringVar()).get().strip() or "",
                entries.get("inst_nom_3", tk.StringVar()).get().strip() or "",
                entries.get("inst_tel_3", tk.StringVar()).get().strip() or "",
                entries.get("inst_adr_3", tk.StringVar()).get().strip() or "",
                entries.get("fodec_compte", tk.StringVar()).get() or "Non",
                entries.get("fodec_intention", tk.StringVar()).get() or "Non",
                entries.get("compte_banque", tk.StringVar()).get() or "Non",
                entries.get("nom_banque", tk.StringVar()).get().strip() or "",
                entries.get("nom_entreprise", tk.StringVar()).get().strip() or "",
                entries.get("secteur_activite", tk.StringVar()).get().strip() or "",
                entries.get("adresse_entreprise", tk.StringVar()).get().strip() or "",
                entries.get("tel_entreprise", tk.StringVar()).get().strip() or "",
                entries.get("email_entreprise", tk.StringVar()).get().strip() or "",
                entries.get("poste_occupe", tk.StringVar()).get().strip() or "",
                entries.get("anciennete_poste", tk.StringVar()).get().strip() or "",
                safe_float(entries.get("salaire_mensuel", tk.StringVar()).get()),
                entries.get("autres_activites", tk.StringVar()).get().strip() or "",
                entries.get("ancien_employeur", tk.StringVar()).get().strip() or "",
                entries.get("duree_ancien_employeur", tk.StringVar()).get().strip() or "",
                entries.get("nom_entreprise_biz", tk.StringVar()).get().strip() or "",
                entries.get("adresse_entreprise_biz", tk.StringVar()).get().strip() or "",
                entries.get("tel_entreprise_biz", tk.StringVar()).get().strip() or "",
                entries.get("numero_patente", tk.StringVar()).get().strip() or "",
                entries.get("description_activite", tk.StringVar()).get().strip() or "",
                entries.get("biens_entreprise", tk.StringVar()).get().strip() or "",
                safe_float(entries.get("stock_produits", tk.StringVar()).get()),
                safe_float(entries.get("cash_caisse", tk.StringVar()).get()),
                safe_float(entries.get("ventes_journalieres", tk.StringVar()).get()),
                safe_float(entries.get("depenses_journalieres", tk.StringVar()).get()),
                safe_float(entries.get("loyer_mensuel", tk.StringVar()).get()),
                safe_float(entries.get("dettes_totales", tk.StringVar()).get()),
                safe_float(entries.get("dettes_urgence", tk.StringVar()).get()),
                safe_float(entries.get("dettes_differes", tk.StringVar()).get()),
                entries.get("nom_personne_charge", tk.StringVar()).get().strip() or "",
                entries.get("ecole_personne", tk.StringVar()).get().strip() or "",
                safe_float(entries.get("frais_scolaires", tk.StringVar()).get()),
                safe_float(entries.get("loyer_mensuel_perso", tk.StringVar()).get()),
                safe_float(entries.get("factures_mensuelles", tk.StringVar()).get()),
                entries.get("pret_autre_institution", tk.StringVar()).get() or "Non",
                entries.get("nom_institution_pret", tk.StringVar()).get().strip() or "",
                safe_float(entries.get("montant_du_pret", tk.StringVar()).get()),
                safe_float(entries.get("salaires_employes", tk.StringVar()).get()),
                safe_float(entries.get("reste_rembourser", tk.StringVar()).get()),
                safe_float(entries.get("mensualite_payee", tk.StringVar()).get()),
                safe_float(entries.get("depenses_nourriture", tk.StringVar()).get()),
                safe_float(entries.get("depenses_eau", tk.StringVar()).get()),
                safe_float(entries.get("depenses_transport", tk.StringVar()).get()),
                safe_float(entries.get("depenses_telephone", tk.StringVar()).get()),
                safe_float(entries.get("montant_pret", tk.StringVar()).get()),
                safe_int(entries.get("duree_pret", tk.StringVar()).get()),
                entries.get("objectif_pret", tk.StringVar()).get().strip() or "",
                now, now
            ]

            # ✅ SQL SANS f-STRING (évite virgule bug)
            columns_list = [
                "nom_complet","nom_jeune_fille","nom_jeu","sexe","lieu_naissance","date_naissance","nif_cin",
                "telephone_1","telephone_2","telephone_domicile","email","niveau_etude","profession",
                "etat_civil","nom_conjoint","telephone_conjoint","lieu_travail_conjoint","salaire_conjoint",
                "adresse_actuelle","duree_adresse","ref_actuelle_nom_1","ref_actuelle_tel_1","ref_actuelle_travay_1",
                "ref_actuelle_nom_2","ref_actuelle_tel_2","ref_actuelle_travay_2","ancienne_adresse",
                "duree_ancienne_adresse","ref_ancienne_nom_1","ref_ancienne_tel_1","ref_ancienne_travay_1",
                "inst_nom_1","inst_tel_1","inst_adr_1","inst_nom_2","inst_tel_2","inst_adr_2",
                "inst_nom_3","inst_tel_3","inst_adr_3","fodec_compte","fodec_intention","compte_banque",
                "nom_banque","nom_entreprise","secteur_activite","adresse_entreprise","tel_entreprise",
                "email_entreprise","poste_occupe","anciennete_poste","salaire_mensuel","autres_activites",
                "ancien_employeur","duree_ancien_employeur","nom_entreprise_biz","adresse_entreprise_biz",
                "tel_entreprise_biz","numero_patente","description_activite","biens_entreprise",
                "stock_produits","cash_caisse","ventes_journalieres","depenses_journalieres","loyer_mensuel",
                "dettes_totales","dettes_urgence","dettes_differes","nom_personne_charge","ecole_personne",
                "frais_scolaires","loyer_mensuel_perso","factures_mensuelles","pret_autre_institution",
                "nom_institution_pret","montant_du_pret","salaires_employes","reste_rembourser",
                "mensualite_payee","depenses_nourriture","depenses_eau","depenses_transport",
                "depenses_telephone","montant_pret","duree_pret","objectif_pret","created_at","updated_at"
            ]

            if client_id:
                # UPDATE - SANS f-STRING
                set_clause = ','.join([f'{col}=%s' for col in columns_list])
                sql = f"UPDATE tbclient SET {set_clause} WHERE id=%s"
                cursor.execute(sql, (*values, client_id))
            else:
                # INSERT - SANS f-STRING
                cols = ','.join(columns_list)
                placeholders = ','.join(['%s'] * len(columns_list))
                sql = f"INSERT INTO tbclient ({cols}) VALUES ({placeholders})"
                cursor.execute(sql, values)

            conn.commit()
            print(f"✅ Client {'MODIFIÉ' if client_id else 'CRÉÉ'} - {len(values)} champs OK")

            # Recharge liste
            self.load_clients()
            window.destroy()
            messagebox.showinfo("✅", "Client sauvegardé !")

        except ValueError as ve:
            messagebox.showerror("❌", str(ve))
        except Exception as e:
            print(f"❌ save_client_full: {e}")
            messagebox.showerror("❌", f"Erreur: {e}")
        finally:
            try:
                conn.close()
            except:
                pass
            
    def add_client(self):
        if not self.has_droit("clients", "creer"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de creer un client.")
            return
        """Nouveau client"""
        self.client_form("➕ Nouveau client")

    def show_client_details(self, event):
        """Modifier client sélectionné"""
        selection = self.client_tree.selection()
        if not selection:
            return
        item = self.client_tree.item(selection[0])
        client_id = item["values"][0]
        self.client_form("✏️ Modifier client", client_id)
    
    #===============================================================
    # GESTION Comptes
    # ===================================================== 
    def show_comptes(self):
        """🏦 Gestion Comptes COMPLÈTE avec Dépôt/Retrait + RECHERCHE + CARDS"""
        self.clear_content()
        self.update_header("🏦 Gestion Comptes")

        # ---- 1. TOP: TITRE + BOUTONS ----
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)
        header_frame.grid_columnconfigure(2, weight=0)
        header_frame.grid_columnconfigure(3, weight=0)

        ctk.CTkLabel(
            header_frame,
            text="🏦 GESTION COMPTES BANCAIRES",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#10b981"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="➕ Nouveau Compte",
            command=self.add_compte,
            height=40,
            fg_color="#10b981",
            hover_color="#059669",
            corner_radius=10
        ).grid(row=0, column=1, padx=(10, 5), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="💰 Dépôt",
            command=self.depot_compte,
            height=40,
            fg_color="#059669",
            hover_color="#047857",
            corner_radius=10
        ).grid(row=0, column=2, padx=5, pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="💸 Retrait",
            command=self.retrait_compte,
            height=40,
            fg_color="#ef4444",
            hover_color="#dc2626",
            corner_radius=10
        ).grid(row=0, column=3, padx=(5, 10), pady=(10, 5))

        # ---- 2. BARRE DE RECHERCHE ----
        search_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 10), padx=20)
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_var = ctk.StringVar()
        ctk.CTkLabel(
            search_frame,
            text="🔍 Recherche (n° compte / client / type):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#111827"
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Ex: BP20251216-0001, Dupont, Courant...",
            height=36,
            font=ctk.CTkFont(size=14)
        )
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.search_entry.bind("<KeyRelease>", self.filter_comptes)

        self.clear_search_btn = ctk.CTkButton(
            search_frame,
            text="❌",
            width=40,
            height=36,
            fg_color="transparent",
            hover_color="#ef4444",
            border_width=2,
            corner_radius=8,
            command=self.clear_search
        )
        self.clear_search_btn.grid(row=0, column=2, padx=5, pady=5)

        # ---- 3. CARDS PORTFEUILLE COMPTES ----
        cards_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 10), padx=10)
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Card 1 : Nombre total + encours
        total_card = ctk.CTkFrame(cards_frame, fg_color="#eff6ff",
                                corner_radius=16, border_width=1, border_color="#3b82f6")
        total_card.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            total_card,
            text="🏦 Comptes actifs",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#1d4ed8"
        ).pack(pady=(10, 2))
        self.card_comptes_total = ctk.CTkLabel(
            total_card,
            text="0 comptes • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_comptes_total.pack(pady=(0, 12))

        # Card 2 : Soldes créditeurs (>= 0)
        positif_card = ctk.CTkFrame(cards_frame, fg_color="#ecfdf5",
                                    corner_radius=16, border_width=1, border_color="#22c55e")
        positif_card.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            positif_card,
            text="✅ Soldes créditeurs",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#166534"
        ).pack(pady=(10, 2))
        self.card_comptes_positifs = ctk.CTkLabel(
            positif_card,
            text="0 comptes • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_comptes_positifs.pack(pady=(0, 12))

        # Card 3 : Soldes débiteurs (< 0) si tu autorises les découverts
        negatif_card = ctk.CTkFrame(cards_frame, fg_color="#fef2f2",
                                    corner_radius=16, border_width=1, border_color="#ef4444")
        negatif_card.grid(row=0, column=2, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            negatif_card,
            text="⚠️ Soldes débiteurs",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b91c1c"
        ).pack(pady=(10, 2))
        self.card_comptes_negatifs = ctk.CTkLabel(
            negatif_card,
            text="0 comptes • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_comptes_negatifs.pack(pady=(0, 12))

        # Card 4 : Comptes bloqués
        bloque_card = ctk.CTkFrame(cards_frame, fg_color="#fef3c7",
                                corner_radius=16, border_width=1, border_color="#f59e0b")
        bloque_card.grid(row=0, column=3, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            bloque_card,
            text="🔒 Comptes bloqués",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b45309"
        ).pack(pady=(10, 2))
        self.card_comptes_bloques = ctk.CTkLabel(
            bloque_card,
            text="0 comptes • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_comptes_bloques.pack(pady=(0, 12))

        # ---- 4. TABLEAU COMPTES ----
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=10, padx=20)

        columns = ("ID", "N° Compte", "Client", "Type", "Solde", "Ouverture", "État")
        style = ttk.Style()
        style.configure("Comptes.Treeview", font=("Segoe UI", 11), rowheight=26)
        style.configure("Comptes.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.compte_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=18,
            style="Comptes.Treeview"
        )
        for col in columns:
            self.compte_tree.heading(col, text=col)
            width = 130
            if col == "Client":
                width = 170
            self.compte_tree.column(col, width=width, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.compte_tree.yview)
        self.compte_tree.configure(yscrollcommand=scrollbar.set)

        self.compte_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.compte_tree.bind("<Double-1>", self.edit_compte)

        # Données en mémoire pour filtre
        self.all_comptes_data = []

        # Charger données + cartes
        self.load_comptes()
        self.update_compte_cards()
    
    def load_comptes(self):
        """✅ Charge comptes avec solde + état + données brutes pour stats/filtre."""
        self.all_comptes_data = []
        if not hasattr(self, "compte_tree") or not self.compte_tree:
            return
        try:
            self.compte_tree.winfo_exists()
        except Exception:
            return

        for item in self.compte_tree.get_children():
            self.compte_tree.delete(item)

        try:
            rows = self.db.execute_query("""
                SELECT c.id,
                    c.numero_compte,
                    cl.nom_complet,
                    c.type_compte,
                    c.solde,
                    c.date_ouverture,
                    COALESCE(c.est_bloque, 0) AS est_bloque
                FROM tbcomptes c
                JOIN tbclient cl ON c.client_id = cl.id
                ORDER BY c.id DESC
            """)
            for row in rows:
                compte_id, num, client, type_cpt, solde, date_ouv, est_bloque = row

                solde_brut = float(solde or 0.0)
                solde_formate = f"{solde_brut:,.2f} FCFA"
                date_fmt = date_ouv.strftime("%d/%m/%Y") if date_ouv else "N/A"

                etat = "🔓 Actif"
                tag = "etat_actif"
                if est_bloque == 1:
                    etat = "🔒 Bloqué"
                    tag = "etat_bloque"
                if solde_brut < 0:
                    # compte avec solde négatif (découvert)
                    tag = "etat_negatif"

                formatted_row = (
                    compte_id,
                    num,
                    client or "N/A",
                    type_cpt or "Courant",
                    solde_formate,
                    date_fmt,
                    etat
                )

                # stocker aussi les colonnes brutes pour filtrage (num, client, type, solde, état, bloqué)
                self.all_comptes_data.append({
                    "formatted": formatted_row,
                    "id": compte_id,
                    "numero": num.lower() if num else "",
                    "client": (client or "").lower(),
                    "type": (type_cpt or "").lower(),
                    "solde": solde_brut,
                    "bloque": int(est_bloque or 0),
                    "etat": etat.lower(),
                })

                self.compte_tree.insert("", "end", values=formatted_row, tags=(tag,))

            # styles visuels
            self.compte_tree.tag_configure("etat_actif", background="#f9fafb")
            self.compte_tree.tag_configure("etat_bloque", background="#fee2e2")
            self.compte_tree.tag_configure("etat_negatif", background="#fef3c7")

            print(f"✅ {len(rows)} comptes chargés - Soldes + état OK")
        except Exception as e:
            print(f"❌ Erreur load_comptes: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les comptes")

        # MAJ des cartes après chargement
        self.update_compte_cards()

    def update_compte_cards(self):
        """Met à jour les cartes de synthèse des comptes."""
        # Si les données ne sont pas encore chargées
        if not hasattr(self, "all_comptes_data"):
            return

        total = len(self.all_comptes_data)
        total_solde = sum(c["solde"] for c in self.all_comptes_data)

        comptes_positifs = [c for c in self.all_comptes_data if c["solde"] >= 0]
        n_positifs = len(comptes_positifs)
        solde_positif = sum(c["solde"] for c in comptes_positifs)

        comptes_negatifs = [c for c in self.all_comptes_data if c["solde"] < 0]
        n_negatifs = len(comptes_negatifs)
        solde_negatif = sum(c["solde"] for c in comptes_negatifs)

        comptes_bloques = [c for c in self.all_comptes_data if c["bloque"] == 1]
        n_bloques = len(comptes_bloques)
        solde_bloque = sum(c["solde"] for c in comptes_bloques)

        if hasattr(self, "card_comptes_total"):
            self.card_comptes_total.configure(
                text=f"{total} comptes • {total_solde:,.0f} FCFA"
            )
        if hasattr(self, "card_comptes_positifs"):
            self.card_comptes_positifs.configure(
                text=f"{n_positifs} comptes • {solde_positif:,.0f} FCFA"
            )
        if hasattr(self, "card_comptes_negatifs"):
            self.card_comptes_negatifs.configure(
                text=f"{n_negatifs} comptes • {solde_negatif:,.0f} FCFA"
            )
        if hasattr(self, "card_comptes_bloques"):
            self.card_comptes_bloques.configure(
                text=f"{n_bloques} comptes • {solde_bloque:,.0f} FCFA"
            )
    
    def filter_comptes(self, event=None):
        """🔍 Filtre EN TEMPS RÉEL sur numéro / client / type / état."""
        search_term = self.search_var.get().strip().lower()

        if not hasattr(self, "compte_tree"):
            return
        for item in self.compte_tree.get_children():
            self.compte_tree.delete(item)

        if not hasattr(self, "all_comptes_data"):
            return

        for c in self.all_comptes_data:
            if not search_term:
                self.compte_tree.insert("", "end", values=c["formatted"])
                continue

            if (search_term in c["numero"]
                or search_term in c["client"]
                or search_term in c["type"]
                or search_term in c["etat"]):
                self.compte_tree.insert("", "end", values=c["formatted"])

        self.search_entry.configure(
            border_color="#3b82f6" if search_term else "#525252"
        )

    def clear_search(self):
        """❌ Clear recherche"""
        self.search_var.set("")
        self.search_entry.configure(border_color="#525252")
        self.filter_comptes()

    def depot_compte(self):
        if not self.has_droit("depots", "creer"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de modifier les crédits.")
            return
        """💰 Formulaire dépôt ergonomique"""
        selection = self.compte_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un compte dans le tableau")
            return
        
        item = self.compte_tree.item(selection[0])
        compte_id = item['values'][0]
        numero_compte = item['values'][1]
        
        window = ctk.CTkToplevel(self.root)
        window.title(f"💰 Dépôt - {numero_compte}")
        window.geometry("450x400")
        window.attributes('-topmost', True)
        
        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text=f"🏦 Compte: {numero_compte}", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        ctk.CTkLabel(main_frame, text="💵 Montant dépôt (Gdes) *").pack(pady=15)
        # 🔒 Validation: chiffres + point uniquement
        vcmd = (self.root.register(self._validate_float), "%P")

        montant_entry = ctk.CTkEntry(
            main_frame,
            width=350,
            height=40,
            placeholder_text="ex: 1500.00",
            font=ctk.CTkFont(size=16),
            validate="key",
            validatecommand=vcmd,
        )
        montant_entry.pack(pady=10)
        #montant_entry = ctk.CTkEntry(main_frame, width=350, height=40, placeholder_text="ex: 1500.00", font=ctk.CTkFont(size=16))
        #montant_entry.pack(pady=10)
        
        def do_depot():
            try:
                from datetime import date
                montant = float(montant_entry.get().replace(',', '.'))
                if montant <= 0:
                    raise ValueError("Montant > 0 requis")
                
                # ✅ UPDATE via execute_update()
                self.db.execute_update("""
                    UPDATE tbcomptes SET solde = solde + %s WHERE id = %s
                """, (montant, compte_id))
                
                self.db.execute_update("""
                    INSERT INTO tbactivites (compte_id, type_operation, montant, date_operation, description)
                    VALUES (%s, 'DÉPÔT', %s, %s, 'Dépôt en agence')
                """, (compte_id, montant, date.today().strftime("%Y-%m-%d")))
                
                self.load_comptes()
                window.destroy()
                #messagebox.showinfo("✅ Dépôt effectué", f"+{montant:,.2f}€ sur {numero_compte}")
                
            except ValueError as ve:
                messagebox.showerror("❌ Erreur", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur", str(e))
        
        ctk.CTkButton(main_frame, text="💾 EFFECTUER DÉPÔT", command=do_depot,
                    fg_color="#059669", width=250, height=50).pack(pady=30)

    def retrait_compte(self):
        """💸 Retrait COMPLET - SOLDE FIXÉ"""
        if not self.has_droit("retraits", "creer"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de crediter ce comptes.")
            return
        selection = self.compte_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un compte")
            return

        item = self.compte_tree.item(selection[0])
        compte_id = item["values"][0]
        numero_compte = item["values"][1]

        # ✅ RÉCUPÈRE SOLDE BRUT depuis all_comptes_data (dictionnaires)
        solde_actuel = 0.0
        if hasattr(self, "all_comptes_data"):
            for c in self.all_comptes_data:
                # c est un dict : {"id": ..., "solde": ...}
                if c.get("id") == compte_id:
                    solde_actuel = float(c.get("solde") or 0.0)
                    break

        print(f"DEBUG - Compte {numero_compte}: solde={solde_actuel}")

        window = ctk.CTkToplevel(self.root)
        window.title(f"💸 Retrait - {numero_compte}")
        window.geometry("450x450")
        window.attributes("-topmost", True)

        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(
            main_frame,
            text=f"🏦 Compte: {numero_compte}",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(pady=10)

        ctk.CTkLabel(
            main_frame,
            text=f"💰 Solde actuel: {solde_actuel:,.2f}€",
            font=ctk.CTkFont(size=16),
            text_color="#10b981",
        ).pack(pady=5)

        ctk.CTkLabel(main_frame, text="💵 Montant retrait (€) *").pack(pady=20)
        vcmd = (self.root.register(self._validate_float), "%P")
        montant_entry = ctk.CTkEntry(
            main_frame,
            width=350,
            height=40,
            placeholder_text="ex: 500.00",
            validate="key",
            validatecommand=vcmd,
        )
        montant_entry.pack(pady=10)

        def do_retrait():
            try:
                from datetime import date

                montant_str = montant_entry.get().replace(",", ".").strip()
                if not montant_str:
                    raise ValueError("Entrez un montant")
                montant = float(montant_str)

                if montant <= 0:
                    raise ValueError("Montant > 0 requis")
                if montant > solde_actuel:
                    raise ValueError(f"Solde insuffisant !\nDisponible: {solde_actuel:,.2f}€")

                self.db.execute_update(
                    "UPDATE tbcomptes SET solde = solde - %s WHERE id = %s",
                    (montant, compte_id),
                )
                self.db.execute_update(
                    """
                    INSERT INTO tbactivites (compte_id, type_operation, montant, date_operation, description)
                    VALUES (%s, 'RETRAIT', %s, %s, 'Retrait en agence')
                    """,
                    (compte_id, montant, date.today().strftime("%Y-%m-%d")),
                )

                self.load_comptes()
                window.destroy()

            except ValueError as ve:
                messagebox.showerror("❌ Erreur", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur DB", str(e))

        ctk.CTkButton(
            main_frame,
            text="💸 EFFECTUER RETRAIT",
            command=do_retrait,
            fg_color="#ef4444",
            hover_color="#dc2626",
            width=250,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=30)

    def compte_details(self, event):
        """Double-clic compte → détails"""
        selection = self.compte_tree.selection()
        if selection:
            item = self.compte_tree.item(selection[0])
            compte_id = item['values'][0]
            messagebox.showinfo("ℹ️ Détails", f"Compte ID: {compte_id}\nCliquez Dépôt/Retrait pour opérations")

    def add_compte(self):
        if not self.has_droit("comptes", "creer"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de creer  un compte.")
            return
        """🏦 Formulaire création compte - NUMÉRO AUTO MAIS MODIFIABLE"""
        window = ctk.CTkToplevel(self.root)
        window.title("➕ Nouveau Compte Bancaire")
        window.geometry("650x700")
        window.attributes('-topmost', True)
        window.resizable(False, False)

        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        title_label = ctk.CTkLabel(
            main_frame,
            text="🏦 CRÉATION COMPTE",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#10b981"
        )
        title_label.pack(pady=(40, 30))

        form_grid = ctk.CTkFrame(main_frame, fg_color="transparent")
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)

        row = 0

        # CLIENTS
        ctk.CTkLabel(
            form_grid,
            text="👤 CLIENT *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        try:
            clients_data = self.db.execute_query("""
                SELECT id, nom_complet
                FROM tbclient
                WHERE nom_complet IS NOT NULL
                AND nom_complet != ''
                ORDER BY nom_complet
            """)
            clients_dict = {}
            client_names = []
            for client_id, nom_complet in clients_data:
                if nom_complet and nom_complet.strip():
                    nom_clean = nom_complet.strip()
                    clients_dict[nom_clean] = client_id
                    client_names.append(nom_clean)
        except Exception as e:
            client_names = []
            clients_dict = {}
            print(f"Erreur clients: {e}")

        if not client_names:
            ctk.CTkLabel(
                form_grid,
                text="❌ Aucun client trouvé",
                text_color="red",
                font=ctk.CTkFont(size=14)
            ).grid(row=row, column=1, sticky="w", pady=15)
        else:
            client_combo = ctk.CTkComboBox(
                form_grid,
                values=client_names,
                width=420,
                height=40,
                state="readonly",
                font=ctk.CTkFont(size=14)
            )
            client_combo.set(client_names[0])
            client_combo.grid(row=row, column=1, sticky="ew", pady=15, padx=0)

        row += 1

        # N° COMPTE AUTO + MODIFIABLE
        ctk.CTkLabel(
            form_grid,
            text="🏦 N° Compte",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        try:
            total_result = self.db.execute_query("SELECT COUNT(*) FROM tbcomptes")
            total_comptes = total_result[0][0] if total_result else 0
            from datetime import date
            numero_auto = f"BP{date.today().strftime('%Y%m%d')}-{total_comptes + 1:04d}"
        except Exception:
            from datetime import date
            numero_auto = f"BP{date.today().strftime('%Y%m%d')}-0001"

        # 👉 Entry au lieu de Label, pré-rempli mais modifiable
        numero_entry = ctk.CTkEntry(
            form_grid,
            width=420,
            height=40,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        numero_entry.insert(0, numero_auto)
        numero_entry.grid(row=row, column=1, sticky="ew", pady=15, padx=0)
        row += 1

        # TYPE COMPTE
        ctk.CTkLabel(
            form_grid,
            text="💳 Type *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        type_combo = ctk.CTkComboBox(
            form_grid,
            values=["Courant", "Épargne", "Professionnel", "Bloqué"],
            width=420,
            height=40,
            state="readonly"
        )
        type_combo.set("Courant")
        type_combo.grid(row=row, column=1, sticky="ew", pady=15, padx=0)
        row += 1

        note_label = ctk.CTkLabel(
            form_grid,
            text="(*) Champs obligatoires",
            text_color="orange",
            font=ctk.CTkFont(size=14)
        )
        note_label.grid(row=row, column=0, columnspan=2, pady=(20, 40))

        btn_frame = ctk.CTkFrame(main_frame, height=70)
        btn_frame.pack(fill="x", pady=30)
        btn_frame.pack_propagate(False)

        def save_compte():
            try:
                client_name = client_combo.get()
                if not client_name or client_name not in clients_dict:
                    raise ValueError("Sélectionnez un client valide")
                client_id = clients_dict[client_name]

                type_compte = type_combo.get()
                if not type_compte:
                    raise ValueError("Sélectionnez un type de compte")

                numero_compte = numero_entry.get().strip()
                if not numero_compte:
                    raise ValueError("Le numéro de compte ne peut pas être vide")

                # Optionnel : vérifier l’unicité
                existe = self.db.execute_query(
                    "SELECT id FROM tbcomptes WHERE numero_compte = %s",
                    (numero_compte,)
                )
                if existe:
                    raise ValueError("Ce numéro de compte existe déjà, choisissez un autre code")

                from datetime import date
                self.db.execute_update("""
                    INSERT INTO tbcomptes (client_id, numero_compte, type_compte, date_ouverture)
                    VALUES (%s, %s, %s, %s)
                """, (client_id, numero_compte, type_compte, date.today().strftime("%Y-%m-%d")))

                self.load_comptes()
                window.destroy()

            except ValueError as ve:
                messagebox.showerror("❌ Validation", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur DB: {str(e)}")

        save_btn = ctk.CTkButton(
            btn_frame,
            text="💾 CRÉER COMPTE",
            command=save_compte,
            fg_color="#10b981",
            hover_color="#059669",
            width=220,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        save_btn.pack(side="right", padx=20)

        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="❌ ANNULER",
            command=window.destroy,
            fg_color="#6b7280",
            hover_color="#4b5563",
            width=220,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        cancel_btn.pack(side="right")

    def edit_compte(self, event):
        """✏️ MODIFIER COMPTE - Double-clic Treeview"""
        selection = self.compte_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un compte")
            return
        
        item = self.compte_tree.item(selection[0])
        compte_id = item['values'][0]  # ID du compte
        
        # Charger données compte
        try:
            compte_data = self.db.execute_query("""
                SELECT c.id, c.numero_compte, c.client_id, c.type_compte, 
                    c.solde, c.date_ouverture, COALESCE(c.est_bloque, 0) as est_bloque
                FROM tbcomptes c WHERE c.id = %s
            """, (compte_id,))
            
            if not compte_data:
                messagebox.showerror("❌", "Compte introuvable")
                return
                
            compte = compte_data[0]
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur chargement: {e}")
            return
        
        # Fenêtre édition
        window = ctk.CTkToplevel(self.root)
        window.title(f"✏️ Modifier Compte {compte[1]}")
        window.geometry("700x750")
        window.attributes('-topmost', True)
        window.resizable(False, False)
        
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text=f"✏️ MODIFIER COMPTE ID {compte_id}", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#ef4444").pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # CLIENT
        ctk.CTkLabel(form_grid, text="👤 Client *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        try:
            clients_data = self.db.execute_query("""
                SELECT id, nom_complet FROM tbclient 
                WHERE nom_complet IS NOT NULL AND nom_complet != '' ORDER BY nom_complet
            """)
            client_names = [row[1].strip() for row in clients_data if row[1]]
            clients_dict = {row[1].strip(): row[0] for row in clients_data if row[1]}
            
            client_combo = ctk.CTkComboBox(form_grid, values=client_names, width=450, height=45, state="readonly")
            client_combo.set(next((name for name, cid in clients_dict.items() if cid == compte[2]), client_names[0]))
            client_combo.grid(row=row, column=1, sticky="ew", pady=15)
        except:
            ctk.CTkLabel(form_grid, text="❌ Erreur clients", text_color="red").grid(row=row, column=1, sticky="w")
        row += 1
        
        # N° COMPTE (MODIFIABLE)
        ctk.CTkLabel(form_grid, text="🏦 N° Compte *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        numero_entry = ctk.CTkEntry(form_grid, width=450, height=45, font=ctk.CTkFont(size=16))
        numero_entry.insert(0, compte[1] or "")  # numero_compte actuel
        numero_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # TYPE COMPTE
        ctk.CTkLabel(form_grid, text="💳 Type *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        type_combo = ctk.CTkComboBox(form_grid, values=["Courant", "Épargne", "Professionnel", "Bloqué"], 
                                    width=450, height=45, state="readonly")
        type_combo.set(compte[3] or "Courant")  # type_compte actuel
        type_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # SOLDE (readonly)
        ctk.CTkLabel(form_grid, text="💰 Solde", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        ctk.CTkLabel(form_grid, text=f"{float(compte[4] or 0):,.2f} €", 
                    font=ctk.CTkFont(size=16), text_color="#10b981")\
        .grid(row=row, column=1, sticky="w", pady=15)
        row += 1
        
        # DATE OUVERTURE (readonly)
        ctk.CTkLabel(form_grid, text="📅 Ouverture", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        date_str = compte[5].strftime("%d/%m/%Y") if compte[5] else "N/A"
        ctk.CTkLabel(form_grid, text=date_str, font=ctk.CTkFont(size=16), text_color="#6b7280")\
        .grid(row=row, column=1, sticky="w", pady=15)
        row += 1
        
        # 🔥 ÉTAT BLOQUÉ/ACTIF
        ctk.CTkLabel(form_grid, text="🔒 État *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        etat_frame = ctk.CTkFrame(form_grid)
        etat_frame.grid(row=row, column=1, sticky="ew", pady=15)
        etat_frame.grid_columnconfigure(1, weight=1)
        
        etat_combo = ctk.CTkComboBox(etat_frame, values=["🔓 Actif", "🔒 Bloqué"], 
                                    width=200, height=45, state="readonly")
        etat_combo.set("🔓 Actif" if compte[6] == 0 else "🔒 Bloqué")  # est_bloque actuel
        etat_combo.grid(row=0, column=0, padx=(0,10), pady=5)
        row += 1
        
        def save_changes():
            try:
                client_name = client_combo.get()
                if not client_name or client_name not in clients_dict:
                    raise ValueError("Sélectionnez un client valide")
                
                numero_compte = numero_entry.get().strip()
                if not numero_compte:
                    raise ValueError("Numéro de compte requis")
                
                type_compte = type_combo.get()
                if not type_compte:
                    raise ValueError("Type de compte requis")
                
                etat = etat_combo.get()
                est_bloque = 1 if etat == "🔒 Bloqué" else 0
                
                # Vérifier unicité numéro (sauf si identique à l'actuel)
                if numero_compte != compte[1]:
                    existe = self.db.execute_query("SELECT id FROM tbcomptes WHERE numero_compte = %s AND id != %s", 
                                                (numero_compte, compte_id))
                    if existe:
                        raise ValueError("Ce numéro existe déjà")
                
                # UPDATE
                self.db.execute_update("""
                    UPDATE tbcomptes SET 
                    client_id=%s, numero_compte=%s, type_compte=%s, est_bloque=%s
                    WHERE id=%s
                """, (clients_dict[client_name], numero_compte, type_compte, est_bloque, compte_id))
                
                self.load_comptes()
                window.destroy()
                messagebox.showinfo("✅", f"Compte {numero_compte} modifié!")
                
            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur DB: {e}")
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        
        ctk.CTkButton(btn_frame, text="💾 SAUVEGARDER", command=save_changes,
                    fg_color="#10b981", width=250, height=55, font=ctk.CTkFont(size=16, weight="bold"))\
        .pack(side="right", padx=15)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", width=180, height=55).pack(side="right")
    
    #===============================================================
    # GESTION Credits
    # ===================================================== 
    def show_credits(self):
        """💳 Gestion complète des crédits - Dashboard moderne"""
        self.clear_content()
        self.update_header("💳 Gestion Crédits")

        # ---- 1. TOP: TITRE + BOUTONS ----
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)
        header_frame.grid_columnconfigure(2, weight=0)

        ctk.CTkLabel(
            header_frame,
            text="💳 GESTION CRÉDITS",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#ef4444"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="➕ Nouveau Crédit",
            command=self.add_credit,
            height=40,
            fg_color="#ef4444",
            hover_color="#b91c1c",
            corner_radius=10
        ).grid(row=0, column=1, padx=(10, 5), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="📊 Stats globales",
            command=self.credit_stats,
            height=40,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            corner_radius=10
        ).grid(row=0, column=2, padx=(5, 10), pady=(10, 5))

        # ---- 2. BARRE DE RECHERCHE ----
        search_bar = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        search_bar.pack(fill="x", pady=(0, 5))
        search_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            search_bar,
            text="🔍 Recherche (client / type / état / date fin):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#111827"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)

        self.credit_search_entry = ctk.CTkEntry(
            search_bar,
            height=32,
            placeholder_text="Ex: Dupont, Immobilier, EN COURS, 2025-12-31..."
        )
        self.credit_search_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        self.credit_search_entry.bind("<KeyRelease>", lambda e: self.load_credits())

        # ---- 3. CARDS PORTFEUILLE CRÉDITS ----
        cards_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 10))
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Card 1 : Nombre de crédits total + encours global
        total_card = ctk.CTkFrame(cards_frame, fg_color="#eff6ff",
                                corner_radius=16, border_width=1, border_color="#3b82f6")
        total_card.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            total_card,
            text="💳 Portefeuille total",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#1d4ed8"
        ).pack(pady=(10, 2))
        self.card_credits_total = ctk.CTkLabel(
            total_card,
            text="0 crédits • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_credits_total.pack(pady=(0, 12))

        # Card 2 : Crédits en cours
        open_card = ctk.CTkFrame(cards_frame, fg_color="#fef2f2",
                                corner_radius=16, border_width=1, border_color="#ef4444")
        open_card.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            open_card,
            text="⚠️ Crédits en cours",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b91c1c"
        ).pack(pady=(10, 2))
        self.card_credits_ouverts = ctk.CTkLabel(
            open_card,
            text="0 crédits • 0 FCFA restant",
            font=ctk.CTkFont(size=14)
        )
        self.card_credits_ouverts.pack(pady=(0, 12))

        # Card 3 : Crédits terminés
        closed_card = ctk.CTkFrame(cards_frame, fg_color="#ecfdf5",
                                corner_radius=16, border_width=1, border_color="#22c55e")
        closed_card.grid(row=0, column=2, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            closed_card,
            text="✅ Crédits terminés",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#166534"
        ).pack(pady=(10, 2))
        self.card_credits_termines = ctk.CTkLabel(
            closed_card,
            text="0 crédits • 0 FCFA remboursés",
            font=ctk.CTkFont(size=14)
        )
        self.card_credits_termines.pack(pady=(0, 12))

        # Card 4 : Crédits en retard (normes de crédit: échéance dépassée + solde > 0)
        late_card = ctk.CTkFrame(cards_frame, fg_color="#fef3c7",
                                corner_radius=16, border_width=1, border_color="#f59e0b")
        late_card.grid(row=0, column=3, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            late_card,
            text="⏰ Crédits en retard",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b45309"
        ).pack(pady=(10, 2))
        self.card_credits_retard = ctk.CTkLabel(
            late_card,
            text="0 crédits • 0 FCFA en retard",
            font=ctk.CTkFont(size=14)
        )
        self.card_credits_retard.pack(pady=(0, 12))

        # ---- 4. TABLEAU DES CRÉDITS ----
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("ID", "Client", "Type", "Montant", "Taux %", "Durée", "Solde", "Échéance", "État")

        style = ttk.Style()
        style.configure("Credits.Treeview", font=("Segoe UI", 11), rowheight=26)
        style.configure("Credits.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.credit_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=16,
            style="Credits.Treeview"
        )
        for col in columns:
            self.credit_tree.heading(col, text=col)
            width = 110
            if col in ["Client", "État"]:
                width = 160
            self.credit_tree.column(col, width=width, anchor="center")
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.credit_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.credit_tree.xview)
        self.credit_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.credit_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        self.credit_tree.bind("<Double-1>", self.edit_credit)

        # Charger cartes + tableau
        self.update_credit_cards()
        self.load_credits()

    def update_credit_cards(self):
        """Met à jour les cards de synthèse du portefeuille de crédits."""
        try:
            rows = self.db.execute_query("""
                SELECT 
                    COUNT(*)                                           AS total,
                    SUM(CASE WHEN COALESCE(solde_restant,0)=0 THEN 1 ELSE 0 END) AS clotures,
                    SUM(CASE WHEN COALESCE(solde_restant,0)>0 THEN 1 ELSE 0 END) AS ouverts,
                    COALESCE(SUM(montant), 0)                           AS montant_total,
                    COALESCE(SUM(solde_restant), 0)                     AS solde_total
                FROM tbcredits
            """)
            if rows:
                total, clotures, ouverts, montant_total, solde_total = rows[0]
            else:
                total = clotures = ouverts = montant_total = solde_total = 0
        except Exception as e:
            print("❌ Erreur stats cartes crédits:", e)
            total = clotures = ouverts = montant_total = solde_total = 0

        # Crédits en retard (solde > 0 ET date_fin < aujourd'hui)
        try:
            rows_late = self.db.execute_query("""
                SELECT 
                    COUNT(*)                          AS n_retard,
                    COALESCE(SUM(solde_restant), 0)   AS solde_retard
                FROM tbcredits
                WHERE COALESCE(solde_restant,0) > 0
                AND date_fin < CURDATE()
            """)
            if rows_late:
                n_retard, solde_retard = rows_late[0]
            else:
                n_retard, solde_retard = 0, 0
        except Exception as e:
            print("❌ Erreur stats crédits en retard:", e)
            n_retard, solde_retard = 0, 0

        total = int(total or 0)
        clotures = int(clotures or 0)
        ouverts = int(ouverts or 0)
        montant_total = float(montant_total or 0)
        solde_total = float(solde_total or 0)
        n_retard = int(n_retard or 0)
        solde_retard = float(solde_retard or 0)

        montant_rembourse = montant_total - solde_total
        if hasattr(self, "card_credits_total"):
            self.card_credits_total.configure(
                text=f"{total} crédits • {montant_total:,.0f} FCFA"
            )
        if hasattr(self, "card_credits_ouverts"):
            self.card_credits_ouverts.configure(
                text=f"{ouverts} crédits • {solde_total:,.0f} FCFA restant"
            )
        if hasattr(self, "card_credits_termines"):
            self.card_credits_termines.configure(
                text=f"{clotures} crédits • {montant_rembourse:,.0f} FCFA remboursés"
            )
        if hasattr(self, "card_credits_retard"):
            self.card_credits_retard.configure(
                text=f"{n_retard} crédits • {solde_retard:,.0f} FCFA en retard"
            )

    def load_credits(self):
        """✅ Charge crédits - ÉTAT EN COURS/TERMINÉ + recherche dyn."""
        if not hasattr(self, "credit_tree") or not self.credit_tree:
            return
        try:
            self.credit_tree.winfo_exists()
        except Exception:
            return

        for item in self.credit_tree.get_children():
            self.credit_tree.delete(item)

        # Filtre recherche
        search = ""
        if hasattr(self, "credit_search_entry"):
            search = self.credit_search_entry.get().strip()
        params = []
        where_clauses = []

        if search:
            where_clauses.append("""
                (cl.nom_complet LIKE %s
                OR c.type_credit LIKE %s
                OR DATE_FORMAT(c.date_fin, '%%Y-%%m-%%d') LIKE %s
                OR (CASE 
                        WHEN COALESCE(c.solde_restant,0)=0 THEN 'TERMINÉ' 
                        ELSE 'EN COURS'
                    END) LIKE %s)
            """)
            like = f"%{search}%"
            params.extend([like, like, like, like])

        where_sql = " AND ".join(where_clauses)
        if where_sql:
            where_sql = "WHERE " + where_sql

        try:
            rows = self.db.execute_query(f"""
                SELECT c.id, cl.nom_complet, c.type_credit, 
                    c.montant, c.taux_interet,
                    CONCAT(c.valeur_duree, ' ', c.type_duree) as duree,
                    COALESCE(c.solde_restant,0) AS solde_restant,
                    c.date_fin
                FROM tbcredits c 
                JOIN tbclient cl ON c.client_id = cl.id 
                {where_sql}
                ORDER BY c.date_fin ASC
            """, tuple(params))

            for row in rows:
                credit_id, client, type_credit, montant, taux, duree, solde, echeance = row

                solde_float = float(solde or 0)
                if solde_float == 0:
                    # terminé
                    etat = "✅ TERMINÉ"
                    tag = "etat_termine"
                else:
                    # en cours ou en retard
                    if echeance and echeance < datetime.today().date():
                        etat = "⏰ EN RETARD"
                        tag = "etat_retard"
                    else:
                        etat = "⚠️ EN COURS"
                        tag = "etat_cours"

                formatted_row = (
                    credit_id,
                    client or "N/A",
                    type_credit or "N/A",
                    f"{float(montant or 0):,.0f} FCFA",
                    f"{float(taux or 0):.1f}%",
                    duree or "N/A",
                    f"{solde_float:,.0f} FCFA",
                    echeance.strftime("%d/%m/%Y") if echeance else "N/A",
                    etat
                )
                self.credit_tree.insert("", "end", values=formatted_row, tags=(tag,))

            # styles par état
            self.credit_tree.tag_configure("etat_termine", background="#ecfdf5")
            self.credit_tree.tag_configure("etat_cours", background="#fef2f2")
            self.credit_tree.tag_configure("etat_retard", background="#fef3c7")

            print(f"✅ {len(rows)} crédits chargés - ÉTATS OK")

        except Exception as e:
            print(f"❌ Erreur load_credits: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les crédits")

    def add_credit(self):
        """💳 Nouveau crédit - TYPE_DURÉE UNIQUE"""
        if not self.has_droit("credits", "creer"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de modifier les crédits.")
            return
        
        window = ctk.CTkToplevel(self.root)
        window.title("💳 Nouveau Crédit")
        window.geometry("700x800")
        window.attributes('-topmost', True)
        window.resizable(False, False)

        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(
            main_frame,
            text="💳 NOUVEAU CRÉDIT",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#ef4444"
        ).pack(pady=30)

        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)

        row = 0

        # ✅ CLIENT (une seule fois)
        ctk.CTkLabel(
            form_grid,
            text="👤 CLIENT *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))
        try:
            clients_data = self.db.execute_query(
                "SELECT id, nom_complet FROM tbclient "
                "WHERE nom_complet IS NOT NULL AND nom_complet != '' "
                "ORDER BY nom_complet"
            )
            client_names = [r[1].strip() for r in clients_data if r[1]]
            clients_dict = {r[1].strip(): r[0] for r in clients_data if r[1]}
            client_combo = ctk.CTkComboBox(
                form_grid,
                values=client_names,
                width=450,
                height=45,
                state="readonly"
            )
            client_combo.set(client_names[0] if client_names else "")
            client_combo.grid(row=row, column=1, sticky="ew", pady=15)
        except Exception:
            clients_dict = {}
            client_combo = None
            ctk.CTkLabel(
                form_grid,
                text="❌ Aucun client",
                text_color="red"
            ).grid(row=row, column=1, sticky="w")
        row += 1

        vcmd_float = (self.root.register(self._validate_float), "%P")
        vcmd_int = (self.root.register(self._validate_int), "%P")

        # TYPE CRÉDIT
        ctk.CTkLabel(
            form_grid,
            text="📋 TYPE *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))
        type_combo = ctk.CTkComboBox(
            form_grid,
            values=["Personnel", "Immobilier", "Auto", "Entreprise", "PRIORITAIRE", "INFORMEL"],  # ← AJOUTÉ
            width=450,
            height=45,
            state="readonly"
        )
        type_combo.set("Personnel")
        type_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # MONTANT
        ctk.CTkLabel(
            form_grid,
            text="💰 MONTANT *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        montant_entry = ctk.CTkEntry(
            form_grid,
            width=450,
            height=45,
            placeholder_text="1500000",
            validate="key",
            validatecommand=vcmd_float,
        )
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # ✅ TAUX (champ bien visible ici)
        ctk.CTkLabel(
            form_grid,
            text="📈 TAUX % *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        taux_entry = ctk.CTkEntry(
            form_grid,
            width=450,
            height=45,
            placeholder_text="12.5",
            validate="key",
            validatecommand=vcmd_float,
        )
        taux_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # ⏱️ DURÉE
        ctk.CTkLabel(
            form_grid,
            text="⏱️ DURÉE *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        duree_frame = ctk.CTkFrame(form_grid)
        duree_frame.grid(row=row, column=1, sticky="ew", pady=15)
        duree_frame.grid_columnconfigure(1, weight=1)

        type_duree_combo = ctk.CTkComboBox(
            duree_frame,
            values=["Mois", "Jours", "Années"],
            width=140,
            height=45,
            state="readonly"
        )
        type_duree_combo.set("Mois")
        type_duree_combo.grid(row=0, column=0, padx=(0, 15), pady=5, sticky="w")

        valeur_duree_entry = ctk.CTkEntry(
            duree_frame,
            width=280,
            height=45,
            placeholder_text="ex: 12",
            validate="key",
            validatecommand=vcmd_int,
        )
        valeur_duree_entry.grid(row=0, column=1, sticky="ew", pady=5)
        row += 1

        # DATE DÉBUT (DateEntry)
        ctk.CTkLabel(
            form_grid,
            text="📅 DATE DÉBUT *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        date_debut_frame = ctk.CTkFrame(form_grid)
        date_debut_frame.grid(row=row, column=1, sticky="ew", pady=15)
        date_debut_frame.grid_columnconfigure(0, weight=1)

        debut_entry = DateEntry(
            date_debut_frame,
            width=18,
            date_pattern="yyyy-mm-dd",
            background="white",
            foreground="black",
            borderwidth=1
        )
        debut_entry.set_date(date.today())
        debut_entry.grid(row=0, column=0, sticky="w")
        row += 1

        # DATE FIN (auto)
        ctk.CTkLabel(
            form_grid,
            text="📅 DATE FIN (auto)",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        date_fin_label = ctk.CTkLabel(
            form_grid,
            text="",
            font=ctk.CTkFont(size=16),
            text_color="#10b981"
        )
        date_fin_label.grid(row=row, column=1, sticky="w", pady=15)

        def calculer_date_fin00000000(*args):
            try:
                valeur = int(valeur_duree_entry.get() or 0)
                if valeur > 0:
                    debut = datetime.strptime(debut_entry.get(), "%Y-%m-%d")
                    type_d = type_duree_combo.get()

                    if type_d == "Mois":
                        fin = debut + timedelta(days=valeur * 30)
                    elif type_d == "Jours":
                        fin = debut + timedelta(days=valeur)
                    else:
                        fin = debut + timedelta(days=valeur * 365)

                    date_fin_label.configure(
                        text=f"{valeur} {type_d.lower()} = {fin.strftime('%d/%m/%Y')}"
                    )
                else:
                    date_fin_label.configure(text="Durée invalide")
            except Exception:
                date_fin_label.configure(text="Calcul impossible")
        
        def calculer_date_fin(*args):
            try:
                valeur = int(valeur_duree_entry.get() or 0)
                if valeur > 0:
                    debut = datetime.strptime(debut_entry.get(), "%Y-%m-%d")
                    type_d = type_duree_combo.get()

                    if type_d == "Mois":
                        fin = debut + timedelta(days=valeur * 30)
                    elif type_d == "Jours":
                        fin = debut + timedelta(days=valeur)
                    else:  # Années
                        fin = debut + timedelta(days=valeur * 365)

                    # Affichage pour l'utilisateur (jj/mm/aaaa)
                    texte_affiche = f"{valeur} {type_d.lower()} = {fin.strftime('%d/%m/%Y')}"
                    date_fin_label.configure(text=texte_affiche)

                    # Stockage interne au bon format (aaaa-mm-jj)
                    date_fin_label._date_iso = fin.strftime("%Y-%m-%d")
                else:
                    date_fin_label.configure(text="Durée invalide")
                    date_fin_label._date_iso = None
            except Exception:
                date_fin_label.configure(text="Calcul impossible")
                date_fin_label._date_iso = None

        type_duree_combo.bind("<<ComboboxSelected>>", calculer_date_fin)
        valeur_duree_entry.bind("<KeyRelease>", calculer_date_fin)
        debut_entry.bind("<KeyRelease>", calculer_date_fin)
        calculer_date_fin()

        # SAUVEGARDE
        def save_credit():
            try:
                # Client
                if not client_combo or not client_combo.get():
                    raise Exception("Veuillez choisir un client.")
                client_id = clients_dict[client_combo.get()]

                # Montant
                montant_str = montant_entry.get().strip()
                if not montant_str:
                    raise Exception("Veuillez saisir un montant.")
                montant_str = montant_str.replace(' ', '').replace('\u00A0', '')
                montant = float(montant_str.replace(',', '.'))

                # Taux
                taux_str = taux_entry.get().strip()
                if not taux_str:
                    raise Exception("Veuillez saisir un taux.")
                taux_str = taux_str.replace(' ', '').replace('\u00A0', '')
                taux = float(taux_str.replace(',', '.'))

                # Durée
                type_duree = type_duree_combo.get()
                valeur_duree_str = valeur_duree_entry.get().strip()
                if not valeur_duree_str.isdigit():
                    raise Exception("La durée doit être un entier (ex: 12).")
                valeur_duree = int(valeur_duree_str)

                # Dates
                #date_debut = debut_entry.get()
                #date_fin_text = date_fin_label.cget("text")
                date_debut = debut_entry.get()  # déjà au format yyyy-mm-dd avec DateEntry
                date_fin_iso = getattr(date_fin_label, "_date_iso", None)
                if not date_fin_iso:
                    date_fin = date_debut
                else:
                    date_fin = date_fin_iso

                if " = " in date_fin_iso:
                    date_fin = date_fin_iso.split(" = ")[-1]
                else:
                    date_fin = date_debut

                type_credit = type_combo.get()
                montant_str = montant_entry.get().strip()
                if not montant_str:
                    raise Exception("Veuillez saisir un montant.")
                montant_str = montant_str.replace(' ', '').replace('\u00A0', '')
                montant = float(montant_str.replace(',', '.'))

                # 🔥 VALIDATION INFORMEL (MAX 25000)
                if type_credit == "INFORMEL" and montant > 25000:
                    raise Exception("❌ Crédit INFORMEL : Maximum 25,000 Gdes autorisé!")

                self.db.execute_update("""
                    INSERT INTO tbcredits (
                        client_id, type_credit, montant, taux_interet,
                        type_duree, valeur_duree, date_debut, date_fin, solde_restant
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (client_id, type_credit, montant, taux,
                    type_duree, valeur_duree, date_debut, date_fin, montant))

                self.load_credits()
                window.destroy()
                messagebox.showinfo("✅", f"Crédit créé: {montant:,.0f} FCFA")

            except ValueError:
                messagebox.showerror(
                    "❌",
                    "Montant ou taux invalide. Utilisez uniquement des nombres (ex: 1500000 ou 12.5)."
                )
            except Exception as e:
                messagebox.showerror("❌", str(e))

        # Boutons
        btn_frame = ctk.CTkFrame(main_frame, height=70)
        btn_frame.pack(fill="x", pady=40)
        btn_frame.pack_propagate(False)

        ctk.CTkButton(
            btn_frame,
            text="💾 CRÉER",
            command=save_credit,
            fg_color="#10b981",
            width=250,
            height=55,
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="right", padx=20)

        ctk.CTkButton(
            btn_frame,
            text="❌ ANNULER",
            command=window.destroy,
            fg_color="#6b7280",
            width=180,
            height=55
        ).pack(side="right")

    def edit_credit(self, event):
        """✏️ ÉDITION CRÉDIT - NOUVELLE STRUCTURE type_duree"""
        if not self.has_droit("credits", "modifier"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de modifier les crédits.")
            return
        selection = self.credit_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un crédit")
            return
        
        item = self.credit_tree.item(selection[0])
        credit_id = item['values'][0]
        
        # Charger données crédit
        try:
            credit_data = self.db.execute_query("""
                SELECT c.id, c.client_id, c.type_credit, c.montant, c.taux_interet,
                    c.type_duree, c.valeur_duree, c.date_debut, c.date_fin, c.solde_restant,
                    cl.nom_complet
                FROM tbcredits c 
                JOIN tbclient cl ON c.client_id = cl.id 
                WHERE c.id = %s
            """, (credit_id,))
            
            if not credit_data:
                messagebox.showerror("❌", "Crédit introuvable")
                return
                
            credit = credit_data[0]  # (id, client_id, type_credit, montant_credit, taux, type_duree, valeur_duree, date_debut, date_fin, solde, nom_client)
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur chargement: {e}")
            return
        
        # Fenêtre édition
        window = ctk.CTkToplevel(self.root)
        window.title(f"✏️ Modifier Crédit ID {credit_id}")
        window.geometry("700x900")
        window.attributes('-topmost', True)
        window.resizable(False, False)
        
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text=f"✏️ MODIFIER CRÉDIT ID {credit_id}", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#ef4444").pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # CLIENT (readonly)
        ctk.CTkLabel(form_grid, text="👤 Client", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        ctk.CTkLabel(form_grid, text=credit[10] or "N/A", font=ctk.CTkFont(size=14), 
                    text_color="#6b7280").grid(row=row, column=1, sticky="w", pady=15)
        row += 1
        
        # TYPE CRÉDIT
        ctk.CTkLabel(form_grid, text="📋 Type *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        type_combo = ctk.CTkComboBox(form_grid, values=["Personnel", "Immobilier", "Auto", "Entreprise", "PRIORITAIRE"], 
                                    width=450, height=45, state="readonly")
        type_combo.set(credit[2] or "Personnel")  # credit[2] = type_credit
        type_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # MONTANT CRÉDIT
        ctk.CTkLabel(form_grid, text="💰 Montant Crédit *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        montant_entry.insert(0, str(credit[3] or 0))  # credit[3] = montant_credit
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # TAUX
        ctk.CTkLabel(form_grid, text="📈 Taux Annuel (%) *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        taux_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        taux_entry.insert(0, str(credit[4] or 0))  # credit[4] = taux_interet
        taux_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # 🔥 TYPE_DURÉE + VALEUR_DURÉE
        ctk.CTkLabel(form_grid, text="⏱️ Durée *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        duree_frame = ctk.CTkFrame(form_grid)
        duree_frame.grid(row=row, column=1, sticky="ew", pady=15)
        duree_frame.grid_columnconfigure(1, weight=1)
        
        type_duree_combo = ctk.CTkComboBox(duree_frame, values=["Mois", "Jours", "Années"], 
                                        width=140, height=45, state="readonly")
        type_duree_combo.set(credit[5] or "Mois")  # credit[5] = type_duree
        type_duree_combo.grid(row=0, column=0, padx=(0,15), pady=5, sticky="w")
        
        valeur_duree_entry = ctk.CTkEntry(duree_frame, width=280, height=45, placeholder_text="12")
        valeur_duree_entry.insert(0, str(credit[6] or 0))  # credit[6] = valeur_duree
        valeur_duree_entry.grid(row=0, column=1, sticky="ew", pady=5)
        row += 1
        
        # DATE DÉBUT
        ctk.CTkLabel(form_grid, text="📅 Date Début *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        debut_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        debut_entry.insert(0, credit[7].strftime("%Y-%m-%d") if credit[7] else "")  # credit[7] = date_debut
        debut_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # DATE FIN
        ctk.CTkLabel(form_grid, text="📅 Date Fin *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        fin_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        fin_entry.insert(0, credit[8].strftime("%Y-%m-%d") if credit[8] else "")  # credit[8] = date_fin
        fin_entry.grid(row=row, column=1, sticky="ew", pady=15)
        
        # Calcul auto date fin
        def calcul_date_fin(*args):
            try:
                valeur = int(valeur_duree_entry.get() or 0)
                if valeur > 0:
                    from datetime import datetime, timedelta
                    debut = datetime.strptime(debut_entry.get(), "%Y-%m-%d")
                    type_d = type_duree_combo.get()
                    if type_d == "Mois": fin = debut + timedelta(days=valeur*30)
                    elif type_d == "Jours": fin = debut + timedelta(days=valeur)
                    else: fin = debut + timedelta(days=valeur*365)
                    fin_entry.delete(0, 'end')
                    fin_entry.insert(0, fin.strftime("%Y-%m-%d"))
            except: pass
        
        type_duree_combo.bind("<<ComboboxSelected>>", calcul_date_fin)
        valeur_duree_entry.bind("<KeyRelease>", calcul_date_fin)
        debut_entry.bind("<KeyRelease>", calcul_date_fin)
        
        def save_changes():
            try:
                type_credit = type_combo.get()
                montant = float(montant_entry.get().replace(',', '.'))
                taux = float(taux_entry.get().replace(',', '.'))
                type_duree = type_duree_combo.get()
                valeur_duree = int(valeur_duree_entry.get() or 0)
                date_debut = debut_entry.get()
                date_fin = fin_entry.get()
                
                if montant <= 0 or taux < 0 or taux > 100 or valeur_duree <= 0:
                    raise ValueError("Montant > 0, taux 0-100%, durée > 0")
                
                from datetime import datetime
                datetime.strptime(date_debut, "%Y-%m-%d")
                datetime.strptime(date_fin, "%Y-%m-%d")
                
                # 🔥 UPDATE NOUVELLE STRUCTURE
                self.db.execute_update("""
                    UPDATE tbcredits SET 
                    type_credit=%s, 
                    montant_credit=%s, 
                    taux_interet=%s,
                    type_duree=%s, 
                    valeur_duree=%s,
                    date_debut=%s, 
                    date_fin=%s
                    WHERE id=%s
                """, (type_credit, montant, taux, type_duree, valeur_duree, date_debut, date_fin, credit_id))
                
                self.load_credits()
                window.destroy()
                messagebox.showinfo("✅", f"Crédit {credit_id} modifié!")
                
            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur DB: {e}")
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        
        ctk.CTkButton(btn_frame, text="💾 SAUVEGARDER", command=save_changes,
                    fg_color="#10b981", width=250, height=55, font=ctk.CTkFont(size=16, weight="bold"))\
        .pack(side="right", padx=15)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", width=180, height=55).pack(side="right")

    def credit_details(self, event):
        """Détails crédit sélectionné"""
        selection = self.credit_tree.selection()
        if selection:
            item = self.credit_tree.item(selection[0])
            credit_id = item['values'][0]
            messagebox.showinfo("ℹ️", f"Crédit ID: {credit_id}\nDouble-clic pour modifier")

    def search_credit(self):
        """🔍 Recherche crédit"""
        search_term = ctk.CTkInputDialog(text="Rechercher crédit:", title="🔍").get_input()
        if search_term:
            try:
                rows = self.db.execute_query("""
                    SELECT c.id, cl.nom_complet, c.type_credit, 
                        c.montant, c.taux_interet, c.solde_restant, c.date_fin
                    FROM tbcredits c JOIN tbclient cl ON c.client_id=cl.id
                    WHERE c.type_credit LIKE %s OR cl.nom_complet LIKE %s 
                    ORDER BY c.date_fin ASC
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
                
                for item in self.credit_tree.get_children():
                    self.credit_tree.delete(item)
                
                for row in rows:
                    montant_fmt = f"{float(row[3]):,.2f} €"
                    solde_fmt = f"{float(row[5]):,.2f} €"
                    self.credit_tree.insert("", "end", values=(
                        row[0], row[1], row[2], montant_fmt, f"{row[4]}%", solde_fmt, 
                        row[6].strftime("%d/%m/%Y") if row[6] else "N/A"
                    ))
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Recherche échouée: {e}")

    def credit_stats(self):
        """📊 Statistiques Crédits - SANS font_size"""
        try:
            stats = self.db.execute_query("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN solde_restant=0 THEN 1 ELSE 0 END) as clotures,
                    SUM(CASE WHEN solde_restant>0 THEN 1 ELSE 0 END) as ouverts,
                    AVG(taux_interet) as taux_moyen,
                    SUM(montant) as total_encaisse,
                    SUM(solde_restant) as total_restant
                FROM tbcredits
            """)
            
            if not stats:
                messagebox.showinfo("📊", "Aucune statistique disponible")
                return
            
            stat = stats[0]
            total, clotures, ouverts, taux_moyen, total_encaisse, total_restant = stat
            
            # Modal stats
            stats_window = ctk.CTkToplevel(self.root)
            stats_window.title("📊 Statistiques Crédits")
            stats_window.geometry("500x450")
            stats_window.attributes('-topmost', True)
            stats_window.resizable(False, False)
            
            main_frame = ctk.CTkFrame(stats_window, fg_color="transparent")
            main_frame.pack(fill="both", expand=True, padx=30, pady=30)
            
            ctk.CTkLabel(main_frame, text="📊 STATISTIQUES CRÉDITS", 
                        font=ctk.CTkFont(size=28, weight="bold"), text_color="#8b5cf6").pack(pady=30)
            
            # Grille 2x2
            stats_grid = ctk.CTkFrame(main_frame)
            stats_grid.pack(fill="both", expand=True, pady=20)
            stats_grid.grid_columnconfigure((0,1), weight=1)
            stats_grid.grid_rowconfigure((0,1), weight=1)
            
            # ✅ 6 ARGUMENTS UNIQUEMENT
            self.create_stat_card(stats_grid, 0, 0, "💳 Total Crédits", f"{int(total or 0)}", "#3b82f6")
            self.create_stat_card(stats_grid, 0, 1, "✅ Clôturés", f"{int(clotures or 0)}", "#10b981")
            self.create_stat_card(stats_grid, 1, 0, "⚠️ Ouverts", f"{int(ouverts or 0)}", "#ef4444")
            self.create_stat_card(stats_grid, 1, 1, "📈 Taux Moyen", f"{float(taux_moyen or 0):.1f}%", "#f59e0b")
            
            # Résumé financier
            resume_frame = ctk.CTkFrame(main_frame, fg_color="#f8fafc")
            resume_frame.pack(fill="x", pady=20)
        

            ctk.CTkLabel(resume_frame, text="💰 FINANCIER", 
                        font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20,10))
            ctk.CTkLabel(resume_frame, text=f"Total: {float(total_encaisse or 0):,.0f} FCFA", 
                        font=ctk.CTkFont(size=16)).pack(anchor="w", padx=20)
            ctk.CTkLabel(resume_frame, text=f"Restant: {float(total_restant or 0):,.0f} FCFA", 
                        font=ctk.CTkFont(size=16), text_color="#ef4444").pack(anchor="w", padx=20)
            
            ctk.CTkButton(main_frame, text="❌ FERMER", command=stats_window.destroy,
                        fg_color="#6b7280", width=200, height=45).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur stats: {e}")

    def create_stat_card(self, parent, row, col, title, value, color):
        """🃏 Carte statistique réutilisable - 6 ARGUMENTS UNIQUEMENT"""
        card_frame = ctk.CTkFrame(parent, fg_color=color, height=120)
        card_frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        card_frame.pack_propagate(False)
        
        ctk.CTkLabel(card_frame, text=title, font=ctk.CTkFont(size=14, weight="bold"), 
                    text_color="white").pack(pady=(20, 5))
        ctk.CTkLabel(card_frame, text=value, font=ctk.CTkFont(size=20, weight="bold"), 
                    text_color="white").pack()

    def _validate_float(self, new_value: str) -> bool:
        """Autorise vide ou nombre décimal (ex: 1500, 12.5)."""
        if new_value == "":
            return True
        try:
            float(new_value.replace(",", "."))
            return True
        except ValueError:
            return False

    def _validate_int(self, new_value: str) -> bool:
        """Autorise vide ou entier positif."""
        if new_value == "":
            return True
        return new_value.isdigit()
    #===============================================================
    
    # Gestion Immobilisation
    #=================================================================
    def show_immobilisations(self):
        """🏢 Gestion Immobilisations - Dashboard moderne"""
        self.clear_content()
        self.update_header("🏢 Gestion Immobilisations")

        # ---- 1. TOP: TITRE + BOUTONS ----
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)
        header_frame.grid_columnconfigure(2, weight=0)

        ctk.CTkLabel(
            header_frame,
            text="🏢 GESTION IMMOBILISATIONS HAÏTIENNES",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#8b5cf6"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="➕ Nouvelle Immob.",
            command=self.add_immobilisation,
            height=40,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            corner_radius=10
        ).grid(row=0, column=1, padx=(10, 5), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="💰 Rembourser",
            command=self.rembourser_immobilisation,
            height=40,
            fg_color="#10b981",
            hover_color="#059669",
            corner_radius=10
        ).grid(row=0, column=2, padx=(5, 10), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="📋 Détails",
            command=lambda: self.voir_details_immobilisation_from_selection(),
            height=40,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            corner_radius=10
        ).grid(row=0, column=3, padx=(5, 5), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="✏️ Modifier",
            command=self.edit_immobilisation,
            height=40,
            fg_color="#f59e0b",
            hover_color="#d97706",
            corner_radius=10
        ).grid(row=0, column=4, padx=(5, 10), pady=(10, 5))

        # ---- 2. BARRE DE RECHERCHE RAPIDE ----
        search_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 8), padx=20)
        search_frame.grid_columnconfigure(0, weight=1)

        self.immob_search_var = ctk.StringVar()
        ctk.CTkLabel(
            search_frame,
            text="🔎 Recherche (matériel, type, état) :",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.immob_search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.immob_search_var,
            placeholder_text="Ex: PC Dell, MATERIEL, PERDU, PARTIEL...",
            height=32,
            font=ctk.CTkFont(size=13)
        )
        self.immob_search_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.immob_search_entry.bind("<KeyRelease>", lambda e: self.load_immobilisations())

        clear_btn = ctk.CTkButton(
            search_frame,
            text="❌",
            width=40,
            height=32,
            fg_color="transparent",
            hover_color="#ef4444",
            border_width=2,
            corner_radius=8,
            command=self.clear_immob_search
        )
        clear_btn.grid(row=0, column=2, padx=5, pady=5)

        # ---- 3. CARDS KPI IMMOBILISATIONS ----
        cards_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 10), padx=10)
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Card 1 : Total immobilisations
        total_card = ctk.CTkFrame(cards_frame, fg_color="#f3e8ff",
                                corner_radius=16, border_width=1, border_color="#8b5cf6")
        total_card.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            total_card,
            text="🏢 Total Immob.",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#6d28d9"
        ).pack(pady=(10, 2))
        self.card_immob_total = ctk.CTkLabel(
            total_card,
            text="0 immob.",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.card_immob_total.pack(pady=(0, 12))

        # Card 2 : Valeur totale
        valeur_card = ctk.CTkFrame(cards_frame, fg_color="#ecfdf5",
                                corner_radius=16, border_width=1, border_color="#10b981")
        valeur_card.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            valeur_card,
            text="💰 Valeur Totale",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#065f46"
        ).pack(pady=(10, 2))

        self.card_immob_valeur = ctk.CTkLabel(
            valeur_card,
            text="0 FCFA",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#10b981"
        )
        self.card_immob_valeur.pack(pady=(0, 12))

        # Card 3 : Amortissement cumulé
        amort_card = ctk.CTkFrame(cards_frame, fg_color="#fef3c7",
                                corner_radius=16, border_width=1, border_color="#f59e0b")
        amort_card.grid(row=0, column=2, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            amort_card,
            text="📉 Amort. Cumulée",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b45309"
        ).pack(pady=(10, 2))
        self.card_immob_amort = ctk.CTkLabel(
            amort_card,
            text="0 FCFA",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#f59e0b"
        )
        self.card_immob_amort.pack(pady=(0, 12))

        # Card 4 : Immobilisations perdues
        perdu_card = ctk.CTkFrame(cards_frame, fg_color="#fef2f2",
                                corner_radius=16, border_width=1, border_color="#ef4444")
        perdu_card.grid(row=0, column=3, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(
            perdu_card,
            text="💥 Perdues",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b91c1c"
        ).pack(pady=(10, 2))
        self.card_immob_perdues = ctk.CTkLabel(
            perdu_card,
            text="0 immob.",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#ef4444"
        )
        self.card_immob_perdues.pack(pady=(0, 12))

        # ---- 4. TABLEAU IMMOBILISATIONS ----
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=10, padx=20)

        columns = ("ID", "Type", "Matériel", "Coût", "Durée", "Fin Vie", "Amort.Ann.", "Mois", "Amort.Cum.", "Val.Net", "ÉTAT", "Balance")
        style = ttk.Style()
        style.configure("Immob.Treeview", font=("Segoe UI", 10), rowheight=24)
        style.configure("Immob.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.immob_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=18,
            style="Immob.Treeview"
        )
        for col in columns:
            self.immob_tree.heading(col, text=col)
            width = 90
            if col == "Matériel": width = 140
            if col == "Fin Vie": width = 100
            if col == "ÉTAT": width = 120
            if col in ["Coût", "Amort.Cum.", "Val.Net", "Balance"]: width = 105
            self.immob_tree.column(col, width=width, anchor="center")

        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.immob_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.immob_tree.xview)
        self.immob_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.immob_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        #self.immob_tree.bind("<Double-1>", self.voir_details_immobilisation)

        # Dans show_immobilisations(), ÉVÉNEMENTS :
        self.immob_tree.bind("<Double-1>", self.voir_details_immobilisation)  # Double-click = DÉTAILS
        self.immob_tree.bind("<Button-3>", self.show_immob_context_menu)      # Right-click = MENU
        self.immob_tree.bind("<Return>", self.voir_details_immobilisation)    # Entrée = DÉTAILS

        # INITIALISATION
        self.update_immob_cards()
        self.load_immobilisations()

    def show_immob_context_menu(self, event):
        """🔽 Menu contextuel Right-click"""
        selection = self.immob_tree.selection()
        if not selection:
            return
        
        immob_id = self.immob_tree.item(selection[0])['values'][0]
        
        # Menu contextuel
        context_menu = ctk.CTkFrame(self.root, fg_color="gray90")
        
        ctk.CTkButton(context_menu, text="📋 Voir Détails", 
                    command=lambda: self.voir_details_immobilisation(event),
                    fg_color="#3b82f6", height=30, font=ctk.CTkFont(size=12)).pack(fill="x", padx=5, pady=2)
        
        ctk.CTkButton(context_menu, text="✏️ Modifier", 
                    command=lambda: self.edit_immobilisation(),
                    fg_color="#f59e0b", height=30, font=ctk.CTkFont(size=12)).pack(fill="x", padx=5, pady=2)
        
        ctk.CTkButton(context_menu, text="💰 Rembourser", 
                    command=lambda: self.rembourser_immobilisation(),
                    fg_color="#10b981", height=30, font=ctk.CTkFont(size=12)).pack(fill="x", padx=5, pady=2)
        
        # Position menu sous curseur
        try:
            context_menu.place(x=event.x_root - self.root.winfo_rootx(), 
                            y=event.y_root - self.root.winfo_rooty())
            self.root.after(2000, context_menu.destroy)  # Auto-fermeture
        except:
            pass

    def clear_immob_search(self):
        """❌ Efface recherche immobilisations"""
        self.immob_search_var.set("")
        self.load_immobilisations()

    def update_immob_cards(self):
        """📊 Met à jour cartes stats immobilisations"""
        try:
            today = date.today()
            stats = self.db.execute_query("""
                SELECT 
                    COUNT(*) as total,
                    COALESCE(SUM(cout), 0) as valeur_totale,
                    COALESCE(SUM(amort_cumule), 0) as amort_cumule,
                    SUM(CASE WHEN (date_fin_vie < %s OR statut_vie = 'PERDU') THEN 1 ELSE 0 END) as perdues
                FROM tbimmobilisations
            """, (today,))
            
            total, valeur_tot, amort_tot, perdues = stats[0]
            
            # MISE À JOUR CARTES
            self.card_immob_total.configure(text=f"{total}")
            self.card_immob_valeur.configure(text=f"{int(valeur_tot):,.0f} FCFA")
            self.card_immob_amort.configure(text=f"{int(amort_tot):,.0f} FCFA")
            self.card_immob_perdues.configure(text=f"{perdues}")
            
        except Exception as e:
            print(f"❌ update_immob_cards: {e}")

    def load_immobilisations(self):
        """🏢 Charge + ÉTAT + DATE FIN VIE + PERDU AUTO"""
        for item in self.immob_tree.get_children():
            self.immob_tree.delete(item)
        
        try:
            today = date.today()
            
            query = """
                SELECT i.id, i.type_immob, i.materiel, i.cout, i.duree, i.valeur_residuelle, 
                    i.amort_annual, i.mois_utilises, i.amort_cumule, ABS(i.valeur_nette) as val_net,
                    COALESCE(SUM(r.montant), 0) as total_remb,
                    i.date_fin_vie, i.statut_vie
                FROM tbimmobilisations i 
                LEFT JOIN tbimmob_remboursements r ON i.id = r.immob_id
                GROUP BY i.id
                ORDER BY i.id DESC
            """
            
            rows = self.db.execute_query(query)
            
            for row in rows:
                immob_id, type_imm, materiel, cout, duree, val_res, amort_ann, mois_ut, amort_cum, val_net, total_remb, date_fin_vie, statut_vie = row
                
                val_net = float(val_net or 0)
                total_remb = float(total_remb or 0)
                
                # 🔥 VÉRIFIER SI PERDU (date dépassée)
                is_perdu = False
                if date_fin_vie:
                    date_fin = date.fromisoformat(str(date_fin_vie).split(' ')[0]) if ' ' in str(date_fin_vie) else date.fromisoformat(str(date_fin_vie))
                    if today > date_fin:
                        is_perdu = True
                        statut_vie = "PERDU"
                
                # 🔥 ÉTAT DÉTAILLÉ
                if is_perdu:
                    etat = "💥 PERDU"
                    balance_due = 0
                else:
                    etat = self.calculer_etat_immobilisation(immob_id, val_net, total_remb)
                    balance_due = max(0, val_net - total_remb)
                
                # 🔥 FORMATAGE VALUES (adapté aux nouvelles colonnes)
                values = (
                    immob_id,
                    type_imm or "N/A",
                    str(materiel or "N/A")[:20],
                    f"{float(cout):,.0f}",
                    f"{int(duree)}j",
                    date_fin_vie.strftime('%d/%m/%Y') if date_fin_vie else "N/A",
                    f"{float(amort_ann):,.0f}",
                    f"{int(mois_ut)}m",
                    f"{float(amort_cum):,.0f}",
                    f"{val_net:,.0f}",
                    etat,
                    f"{balance_due:,.0f}"
                )
                
                # 🔥 TAGS COULEURS
                if is_perdu:
                    tags = ("perdu",)
                elif total_remb >= val_net:
                    tags = ("rembourse",)
                elif total_remb > 0:
                    tags = ("partiel",)
                else:
                    tags = ("en_cours",)
                
                self.immob_tree.insert("", "end", values=values, tags=tags)
            
            # 🔥 COULEURS COMPLÈTES
            self.immob_tree.tag_configure("perdu", background="#fee2e2", foreground="#991b1b", font=("Arial", 9, "bold"))
            self.immob_tree.tag_configure("rembourse", background="#d1fae5", foreground="#065f46")
            self.immob_tree.tag_configure("partiel", background="#fef3c7", foreground="#92400e")
            self.immob_tree.tag_configure("en_cours", background="#fef2f2", foreground="#dc2626")
            
            print(f"✅ {len(rows)} immobilisations chargées (dont {sum(1 for row in rows if row[12] == 'PERDU' or (row[11] and today > date.fromisoformat(str(row[11]).split(' ')[0]))) } perdues)")
            
        except Exception as e:
            print(f"❌ load_immobilisations: {e}")
            import traceback
            traceback.print_exc()

    def voir_details_immobilisation(self, event):
        """📋 Détails COMPLETS + Historique Remboursements + Actions"""
        selection = self.immob_tree.selection()
        if not selection:
            return
        
        immob_id = self.immob_tree.item(selection[0])['values'][0]
        
        # Récup détails complets
        immob = self.db.execute_query("""
            SELECT * FROM tbimmobilisations WHERE id = %s
        """, (immob_id,))[0]
        
        rembs = self.db.execute_query("""
            SELECT id, montant, date_paiement, moyen_paiement, remarque, date_creation
            FROM tbimmob_remboursements WHERE immob_id = %s 
            ORDER BY date_paiement DESC
        """, (immob_id,))
        
        # 🔥 CALCULS
        total_remb = sum(float(r[1]) for r in rembs)
        val_net = abs(float(immob[9]))  # valeur_nette
        balance = max(0, val_net - total_remb)
        
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"📋 Détails Immobilisation #{immob_id}")
        dialog.geometry("900x700")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 🔥 MAIN FRAME
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 1️⃣ HEADER DÉTAILS
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0,20))
        
        ctk.CTkLabel(header_frame, text=f"🏢 {immob[2][:50]}...",  # materiel
                    font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        
        statut = "💥 PERDU" if immob[12] == "PERDU" else "✅ ACTIF"
        ctk.CTkLabel(header_frame, text=statut, font=ctk.CTkFont(size=16, weight="bold"),
                    text_color="#991b1b" if "PERDU" in statut else "#10b981").pack(side="right")
        
        # 2️⃣ INFOS TECHNIQUES (GRID)
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=10)
        info_frame.grid_columnconfigure(1, weight=1)
        
        infos = [
            ("Type", immob[1] or "N/A"),
            ("Coût", f"{float(immob[3]):,.0f} FCFA"),
            ("Durée", f"{int(immob[4])} jours"),
            ("Valeur Rés.", f"{float(immob[5]):,.0f} FCFA"),
            ("Amort. Annuel", f"{float(immob[6]):,.0f} FCFA"),
            ("Date Fin Vie", immob[11].strftime("%d/%m/%Y") if immob[11] else "N/A"),
            ("Valeur Nette", f"{val_net:,.0f} FCFA"),
            ("Remb. Total", f"{total_remb:,.0f} FCFA"),
            ("Balance Due", f"{balance:,.0f} FCFA")
        ]
        
        for i, (label, value) in enumerate(infos):
            ctk.CTkLabel(info_frame, text=label, font=ctk.CTkFont(weight="bold")).grid(row=i//2, column=0, padx=15, pady=8, sticky="w")
            ctk.CTkLabel(info_frame, text=value, text_color="#10b981" if "FCFA" in value else "black").grid(row=i//2, column=1, padx=15, pady=8, sticky="w")
        
        # 3️⃣ ACTIONS (si pas PERDU)
        if immob[12] != "PERDU" and balance > 0:
            action_frame = ctk.CTkFrame(main_frame, height=50)
            action_frame.pack(fill="x", pady=10)
            action_frame.pack_propagate(False)
            
            ctk.CTkButton(action_frame, text="💰 NOUVEAU REMBOURSEMENT", 
                        command=lambda: self.rembourser_immobilisation_selec(immob_id),
                        fg_color="#10b981", height=40, font=ctk.CTkFont(size=14)).pack(side="right", padx=10)
        
        # 4️⃣ HISTORIQUE REMBOURSEMENTS
        hist_frame = ctk.CTkFrame(main_frame)
        hist_frame.pack(fill="both", expand=True, pady=10)
        
        ctk.CTkLabel(hist_frame, text="📜 Historique Remboursements", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Treeview remboursements
        tree_frame = ctk.CTkFrame(hist_frame)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        remb_columns = ("ID", "Montant", "Date", "Moyen", "Remarque")
        self.remb_tree_details = ttk.Treeview(tree_frame, columns=remb_columns, show="headings", height=8)
        
        for col in remb_columns:
            self.remb_tree_details.heading(col, text=col)
            self.remb_tree_details.column(col, width=120, anchor="center")
        
        v_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.remb_tree_details.yview)
        self.remb_tree_details.configure(yscrollcommand=v_scroll.set)
        
        self.remb_tree_details.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        
        # Remplir historique
        for remb in rembs:
            values = (
                remb[0],  # id
                f"{float(remb[1]):,.0f} FCFA",
                remb[2].strftime("%d/%m/%Y") if remb[2] else "N/A",
                remb[3] or "CASH",
                remb[4][:30] if remb[4] else ""
            )
            self.remb_tree_details.insert("", "end", values=values)
        
        if not rembs:
            self.remb_tree_details.insert("", "end", values=("", "Aucun remboursement", "", "", ""))
        
        # 5️⃣ FOOTER ACTIONS
        btn_frame = ctk.CTkFrame(main_frame, height=60)
        btn_frame.pack(fill="x", pady=10)
        btn_frame.pack_propagate(False)
        
        ctk.CTkButton(btn_frame, text="🖨️ IMPRIMER RAPPORT", 
                    command=lambda: self.imprimer_rapport_immob(immob_id),
                    fg_color="#3b82f6", height=45).pack(side="right", padx=10)
        
        ctk.CTkButton(btn_frame, text="❌ FERMER", 
                    command=dialog.destroy,
                    fg_color="#6b7280", height=45).pack(side="right")
        
        dialog.focus()

    def rembourser_immobilisation_selec(self, immob_id):
        """Remboursement depuis détails"""
        self.rembourser_immobilisation()  # Réutilise fonction existante
        self.root.after(100, lambda: self.load_immobilisations())  # Refresh

    def imprimer_rapport_immob(self, immob_id):
        """🖨️ Impression rapport (placeholder)"""
        messagebox.showinfo("🖨️", f"Rapport Immobilisation #{immob_id} généré!")

    def calculer_etat_immobilisation(self, immob_id, val_net, total_remb):
        """📊 État PRÉCIS + % + Balance due"""
        if val_net <= 0:
            return "✅ TERMINÉ"
        
        if total_remb >= val_net:
            return f"✅ 100% ({total_remb:,.0f} FCFA)"
        elif total_remb > 0:
            pourcent = (total_remb / val_net) * 100
            balance = val_net - total_remb
            return f"🟡 {pourcent:.0f}% ({balance:,.0f} FCFA)"
        else:
            return f"🔄 0% ({val_net:,.0f} FCFA)"

    def rembourser_immobilisation(self):
        """💰 Remboursement immobilisation - VALIDATION CORRIGÉE"""
        selection = self.immob_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez une immobilisation!")
            return
        
        immob_id = self.immob_tree.item(selection[0])['values'][0]
        
        # 🔥 Récup VALEUR POSITIVE
        immob = self.db.execute_query(
            "SELECT materiel, ABS(valeur_nette) as val_net FROM tbimmobilisations WHERE id = %s", 
            (immob_id,)
        )[0]
        
        materiel, val_net = immob
        val_net = float(val_net or 0)  # Force positif
        
        print(f"DEBUG: val_net = {val_net}")  # Vérif console
        
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("💰 Rembourser Immobilisation")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        dialog.grab_set()
        
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 🔥 AFFICHAGE VALEUR POSITIVE
        ctk.CTkLabel(main_frame, text=f"🏢 {materiel[:40]}...", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        ctk.CTkLabel(main_frame, text=f"Valeur nette: {val_net:,.0f} FCFA", 
                    text_color="#10b981", font=ctk.CTkFont(size=14)).pack(pady=5)
        
        # Montant remboursement
        ctk.CTkLabel(main_frame, text="💰 Montant *", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(20,5))
        montant_entry = ctk.CTkEntry(main_frame, height=40, placeholder_text="ex: 50000")
        montant_entry.pack(fill="x", pady=5)
        
        # Moyen paiement
        ctk.CTkLabel(main_frame, text="💳 Moyen", font=ctk.CTkFont(size=14)).pack(pady=(15,5))
        moyen_combo = ctk.CTkComboBox(main_frame, values=["CASH", "MBE", "WAVE", "OM", "CHEQUE"], state="readonly")
        moyen_combo.set("CASH")
        moyen_combo.pack(fill="x", pady=5)
        
        remarque_entry = ctk.CTkEntry(main_frame, height=35, placeholder_text="Remarque (optionnel)")
        remarque_entry.pack(fill="x", pady=(10,20))
        
        def save_remboursement():
            try:
                # 🔥 VALIDATION CORRIGÉE
                montant_str = montant_entry.get().strip().replace(",", "").replace(" ", "")
                if not montant_str:
                    raise Exception("Veuillez saisir un montant")
                
                montant = float(montant_str)
                
                # 🔥 MAX = VALEUR POSITIVE
                if montant <= 0:
                    raise Exception("Montant doit être > 0")
                if montant > val_net:
                    raise Exception(f"Maximum: {val_net:,.0f} FCFA")
                
                self.db.execute_query("""
                    INSERT INTO tbimmob_remboursements 
                    (immob_id, montant, date_paiement, moyen_paiement, remarque)
                    VALUES (%s, %s, CURDATE(), %s, %s)
                """, (immob_id, montant, moyen_combo.get(), remarque_entry.get().strip() or None))
                
                messagebox.showinfo("✅", f"{montant:,.0f} FCFA enregistré!")
                dialog.destroy()
                self.load_immobilisations()
                
            except ValueError:
                messagebox.showerror("❌", "Montant invalide (utilisez des chiffres)")
            except Exception as e:
                messagebox.showerror("❌", str(e))
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(btn_frame, text="💾 Enregistrer", command=save_remboursement,
                    fg_color="#10b981", height=45, font=ctk.CTkFont(size=14, weight="bold"))\
            .pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="❌ Annuler", command=dialog.destroy,
                    fg_color="#ef4444", height=45).pack(side="right")

    def edit_immobilisation(self, event=None):
        """✏️ Modifier Immobilisation - Formulaire pré-rempli"""
        selection = self.immob_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez une immobilisation!")
            return
        
        immob_id = self.immob_tree.item(selection[0])['values'][0]
        
        # Récup données actuelles
        immob = self.db.execute_query("""
            SELECT * FROM tbimmobilisations WHERE id = %s
        """, (immob_id,))[0]
        
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"✏️ Modifier #{immob_id}")
        dialog.geometry("800x850")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 🔥 VARIABLES PRÉ-REMPLIES
        type_var = ctk.StringVar(value=immob[1] or "")
        materiel_var = ctk.StringVar(value=immob[2] or "")
        cout_var = ctk.StringVar(value=f"{float(immob[3]):,.0f}")
        duree_var = ctk.StringVar(value=str(int(immob[4])))
        val_res_var = ctk.StringVar(value=f"{float(immob[5]):,.0f}")
        amort_ann_var = ctk.StringVar(value=f"{float(immob[6]):,.0f}")
        mois_var = ctk.StringVar(value=str(int(immob[7])))
        amort_cum_var = ctk.StringVar(value=f"{float(immob[8]):,.0f}")
        val_net_var = ctk.StringVar(value=f"{abs(float(immob[9])):,.0f}")
        date_fin_var = ctk.StringVar(value=immob[11].strftime("%d/%m/%Y") if immob[11] else "")
        
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 1️⃣ HEADER
        ctk.CTkLabel(main_frame, text=f"✏️ Modification #{immob_id}", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)
        
        # 2️⃣ INFOS GÉNÉRALES
        ctk.CTkLabel(main_frame, text="📋 Informations Générales", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))
        
        form_frame1 = ctk.CTkFrame(main_frame)
        form_frame1.pack(fill="x", pady=5)
        form_frame1.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(form_frame1, text="Type *").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        type_combo = ctk.CTkComboBox(form_frame1, values=["BATIMENT", "VEHICULE", "MATERIEL", "INFORMATIQUE", "MOBILIER"])
        type_combo.set(type_var.get())
        type_combo.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(form_frame1, text="Matériel *").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        materiel_entry = ctk.CTkEntry(form_frame1, textvariable=materiel_var, width=400)
        materiel_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        # 3️⃣ CALCULS FINANCIERS
        ctk.CTkLabel(main_frame, text="💰 Calculs Amortissement", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))
        
        form_frame2 = ctk.CTkFrame(main_frame)
        form_frame2.pack(fill="x", pady=5)
        
        ctk.CTkLabel(form_frame2, text="Coût *").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        cout_entry = ctk.CTkEntry(form_frame2, textvariable=cout_var, width=150)
        cout_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form_frame2, text="Durée (jours)").grid(row=0, column=2, padx=10, pady=10, sticky="w")
        duree_entry = ctk.CTkEntry(form_frame2, textvariable=duree_var, width=100)
        duree_entry.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form_frame2, text="Valeur Rés.").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        val_res_entry = ctk.CTkEntry(form_frame2, textvariable=val_res_var, width=150)
        val_res_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form_frame2, text="Amort. Annuel", text_color="green").grid(row=1, column=2, padx=10, pady=10, sticky="w")
        amort_ann_label = ctk.CTkLabel(form_frame2, textvariable=amort_ann_var, text_color="green", font=ctk.CTkFont(weight="bold"))
        amort_ann_label.grid(row=1, column=3, padx=10, pady=10, sticky="w")
        
        # 4️⃣ ÉTAT ACTUEL
        ctk.CTkLabel(main_frame, text="📊 État Actuel", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))
        
        form_frame3 = ctk.CTkFrame(main_frame)
        form_frame3.pack(fill="x", pady=5)
        
        ctk.CTkLabel(form_frame3, text="Mois Util.").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(form_frame3, textvariable=mois_var, text_color="orange").grid(row=0, column=1, padx=10, pady=10)
        
        ctk.CTkLabel(form_frame3, text="Amort. Cumulé", text_color="red").grid(row=0, column=2, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(form_frame3, textvariable=amort_cum_var, text_color="red", font=ctk.CTkFont(weight="bold"))\
            .grid(row=0, column=3, padx=10, pady=10)
        
        ctk.CTkLabel(form_frame3, text="Valeur Nette", text_color="#10b981").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(form_frame3, textvariable=val_net_var, text_color="#10b981", font=ctk.CTkFont(weight="bold", size=14))\
            .grid(row=1, column=1, columnspan=3, padx=10, pady=10)
        
        # 🔥 CALCUL DYNAMIQUE
        def calculer_amortissement(*args):
            try:
                cout = float(cout_var.get().replace(",", "").replace(" ", ""))
                duree_jours = float(duree_var.get() or 365)
                val_res = float(val_res_var.get().replace(",", "").replace(" ", ""))
                
                duree_ans = duree_jours / 365
                amort_ann = (cout - val_res) / duree_ans
                
                amort_ann_var.set(f"{amort_ann:,.0f} FCFA")
                
            except:
                pass
        
        for entry in [cout_entry, duree_entry, val_res_entry]:
            entry.bind("<KeyRelease>", calculer_amortissement)
        
        # 🔥 SAUVEGARDE MODIFICATION
        def save_modification():
            try:
                type_imm = type_combo.get()
                materiel = materiel_var.get().strip()
                cout = self.parse_money(cout_var.get())
                duree = int(float(duree_var.get() or 365))
                val_res = self.parse_money(val_res_var.get())
                amort_ann = self.parse_money(amort_ann_var.get())
                mois_ut = int(mois_var.get() or 0)
                amort_cum = self.parse_money(amort_cum_var.get())
                val_net = self.parse_money(val_net_var.get())
                
                if not type_imm or not materiel or cout <= 0:
                    messagebox.showerror("Erreur", "Type, Matériel et Coût obligatoires!")
                    return
                
                # 🔥 DATE FIN VIE recalculée
                date_ajout = date.today() - timedelta(days=mois_ut*30)  # Estimation
                date_fin_vie = date_ajout + timedelta(days=duree)
                
                self.db.execute_query("""
                    UPDATE tbimmobilisations SET 
                    type_immob=%s, materiel=%s, cout=%s, duree=%s, 
                    valeur_residuelle=%s, amort_annual=%s, mois_utilises=%s, 
                    amort_cumule=%s, valeur_nette=%s, date_fin_vie=%s
                    WHERE id=%s
                """, (type_imm, materiel, cout, duree, val_res, amort_ann, mois_ut, amort_cum, val_net, date_fin_vie, immob_id))
                
                messagebox.showinfo("✅", f"Immobilisation #{immob_id} modifiée!")
                dialog.destroy()
                self.load_immobilisations()
                self.update_immob_cards()
                
            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {e}")
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(btn_frame, text="💾 MODIFIER", command=save_modification,
                    height=45, fg_color="#3b82f6", font=ctk.CTkFont(size=14, weight="bold"))\
            .pack(side="right", padx=10)
        
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=dialog.destroy,
                    height=45, fg_color="#ef4444").pack(side="right")

    def voir_details_immobilisation_from_selection(self):
        """📋 Détails depuis bouton sélection"""
        selection = self.immob_tree.selection()
        if selection:
            event = type('Event', (), {'x': 0, 'y': 0})()
            self.voir_details_immobilisation(event)
    
    def parse_money(self, money_str):
        """💰 Convertit '1,000 FCFA' → 1000.0"""
        if not money_str:
            return 0.0
        # Supprime FCFA, espaces, virgules
        clean = money_str.replace("FCFA", "").replace(",", "").replace(" ", "").strip()
        return float(clean) if clean else 0.0

    def add_immobilisation(self):
        """🏢 Formulaire + DATE FIN VIE AUTO"""
        
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("➕ Nouvelle Immobilisation")
        dialog.geometry("800x850")  # Plus grand
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 🔥 VARIABLES
        cout_var = ctk.StringVar(value="0")
        duree_var = ctk.StringVar(value="365")
        val_res_var = ctk.StringVar(value="0")
        amort_ann_var = ctk.StringVar(value="0")
        mois_var = ctk.StringVar(value="0")
        amort_cum_var = ctk.StringVar(value="0")
        val_net_var = ctk.StringVar(value="0")
        date_fin_var = ctk.StringVar(value="")  # 🔥 NOUVEAU
        
        date_ajout = date.today()
        
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 1️⃣ INFOS GÉNÉRALES
        ctk.CTkLabel(main_frame, text="📋 Informations Générales", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        form_frame1 = ctk.CTkFrame(main_frame)
        form_frame1.pack(fill="x", pady=5)
        form_frame1.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(form_frame1, text="Type *").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        type_combo = ctk.CTkComboBox(form_frame1, values=["BATIMENT", "VEHICULE", "MATERIEL", "INFORMATIQUE", "MOBILIER"])
        type_combo.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(form_frame1, text="Matériel *").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        materiel_entry = ctk.CTkEntry(form_frame1, width=400)
        materiel_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        # 🔥 1️⃣ DATE FIN VIE (AUTO)
        ctk.CTkLabel(main_frame, text="📅 Dates Utilisation", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))
        
        date_frame = ctk.CTkFrame(main_frame)
        date_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(date_frame, text="Date Ajout", text_color="#10b981").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(date_frame, text=date_ajout.strftime("%d/%m/%Y"), text_color="#10b981").grid(row=0, column=1, padx=10, pady=10)
        
        ctk.CTkLabel(date_frame, text="Fin Vie (auto)", text_color="#ef4444", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=10, pady=10, sticky="w")
        date_fin_label = ctk.CTkLabel(date_frame, textvariable=date_fin_var, text_color="#ef4444", font=ctk.CTkFont(weight="bold"))
        date_fin_label.grid(row=0, column=3, padx=10, pady=10)
        
        # 2️⃣ CALCULS AMORTISSEMENT
        ctk.CTkLabel(main_frame, text="💰 Calculs Amortissement", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))
        
        form_frame2 = ctk.CTkFrame(main_frame)
        form_frame2.pack(fill="x", pady=5)
        
        ctk.CTkLabel(form_frame2, text="Coût *").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        cout_entry = ctk.CTkEntry(form_frame2, textvariable=cout_var, width=150)
        cout_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form_frame2, text="Durée (jours)").grid(row=0, column=2, padx=10, pady=10, sticky="w")
        duree_entry = ctk.CTkEntry(form_frame2, textvariable=duree_var, width=100)
        duree_entry.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form_frame2, text="Valeur Rés.").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        val_res_entry = ctk.CTkEntry(form_frame2, textvariable=val_res_var, width=150)
        val_res_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form_frame2, text="Amort. Annuel", text_color="green").grid(row=1, column=2, padx=10, pady=10, sticky="w")
        amort_ann_label = ctk.CTkLabel(form_frame2, textvariable=amort_ann_var, text_color="green", font=ctk.CTkFont(weight="bold"))
        amort_ann_label.grid(row=1, column=3, padx=10, pady=10, sticky="w")
        
        # 3️⃣ ÉTAT ACTUEL
        ctk.CTkLabel(main_frame, text="📊 État Actuel", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20,10))
        
        form_frame3 = ctk.CTkFrame(main_frame)
        form_frame3.pack(fill="x", pady=5)
        
        ctk.CTkLabel(form_frame3, text="Mois Util.").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(form_frame3, textvariable=mois_var, text_color="orange").grid(row=0, column=1, padx=10, pady=10)
        
        ctk.CTkLabel(form_frame3, text="Amort. Cumulé", text_color="red").grid(row=0, column=2, padx=10, pady=10)
        ctk.CTkLabel(form_frame3, textvariable=amort_cum_var, text_color="red", font=ctk.CTkFont(weight="bold"))\
            .grid(row=0, column=3, padx=10, pady=10)
        
        ctk.CTkLabel(form_frame3, text="Valeur Nette", text_color="#10b981").grid(row=1, column=0, padx=10, pady=10)
        ctk.CTkLabel(form_frame3, textvariable=val_net_var, text_color="#10b981", font=ctk.CTkFont(weight="bold", size=14))\
            .grid(row=1, column=1, columnspan=3, padx=10, pady=10)
        
        # 🔥 CALCUL DYNAMIQUE + DATE FIN VIE
        def calculer_amortissement(*args):
            try:
                cout = float(cout_var.get().replace(",", "").replace(" ", ""))
                duree_jours = float(duree_var.get() or 365)
                val_res = float(val_res_var.get().replace(",", "").replace(" ", ""))
                
                duree_ans = duree_jours / 365
                amort_ann = (cout - val_res) / duree_ans
                
                mois_util = 0  # Nouvelle = 0 mois
                amort_cum = amort_ann * (mois_util / 12)
                val_net = cout - amort_cum
                
                # 🔥 DATE FIN VIE = AJOUT + DURÉE
                date_fin_vie = date_ajout + timedelta(days=int(duree_jours))
                date_fin_var.set(date_fin_vie.strftime("%d/%m/%Y"))
                
                amort_ann_var.set(f"{amort_ann:,.0f} FCFA")
                amort_cum_var.set(f"{amort_cum:,.0f} FCFA")
                val_net_var.set(f"{val_net:,.0f} FCFA")
                mois_var.set("0")
                
            except:
                pass
        
        for entry in [cout_entry, duree_entry, val_res_entry]:
            entry.bind("<KeyRelease>", calculer_amortissement)
        calculer_amortissement()
        
        # 🔥 SAUVEGARDE + DATE FIN VIE
        def save_immobilisation():
            try:
                type_imm = type_combo.get()
                materiel = materiel_entry.get().strip()
                cout = self.parse_money(cout_var.get())
                duree = int(float(duree_var.get() or 365))
                val_res = self.parse_money(val_res_var.get())
                amort_ann = self.parse_money(amort_ann_var.get())
                
                if not type_imm or not materiel or cout <= 0:
                    messagebox.showerror("Erreur", "Type, Matériel et Coût obligatoires!")
                    return
                
                # 🔥 CALCUL DATE FIN VIE
                date_fin_vie = date_ajout + timedelta(days=duree)
                
                self.db.execute_query("""
                    INSERT INTO tbimmobilisations 
                    (type_immob, materiel, cout, duree, valeur_residuelle, 
                    amort_annual, mois_utilises, amort_cumule, valeur_nette, date_fin_vie, statut_vie)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'ACTIF')
                """, (type_imm, materiel, cout, duree, val_res, amort_ann, 0, 0, cout, date_fin_vie))
                
                messagebox.showinfo("✅", f"Immobilisation ajoutée!\nFin vie: {date_fin_vie.strftime('%d/%m/%Y')}")
                dialog.destroy()
                self.load_immobilisations()
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Échec: {e}")
        
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(btn_frame, text="💾 Enregistrer", command=save_immobilisation,
                    height=40, fg_color="#10b981", font=ctk.CTkFont(size=14, weight="bold"))\
            .pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="❌ Annuler", command=dialog.destroy,
                    height=40, fg_color="#ef4444").pack(side="right")

    
    # GESTION Remboursements
    # ===================================================== 

    def show_remboursements000000(self):
        """💸 Gestion remboursements - Dashboard moderne"""
        self.clear_content()
        self.update_header("💸 Gestion Remboursements")

        today = date.today()

        # ---- 1. TOP: TITRE + BOUTONS ----
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)
        header_frame.grid_columnconfigure(2, weight=0)

        ctk.CTkLabel(
            header_frame,
            text="💸 GESTION REMBOURSEMENTS",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#10b981"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="➕ Nouveau Remb.",
            command=self.add_remboursement,
            height=40,
            fg_color="#10b981",
            hover_color="#059669",
            corner_radius=10
        ).grid(row=0, column=1, padx=(10, 5), pady=(10, 5))

        ctk.CTkButton(
            header_frame,
            text="📊 Stats globales",
            command=self.remb_stats,
            height=40,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            corner_radius=10
        ).grid(row=0, column=2, padx=(5, 10), pady=(10, 5))

        # ---- 2. FILTRES + CARTES JOURNALIERES ----
        filters_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        filters_frame.pack(fill="x", pady=(0, 5))
        filters_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Date pour les cartes
        ctk.CTkLabel(
            filters_frame,
            text="📅 Date (cartes)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 2))

        date_frame = ctk.CTkFrame(filters_frame, fg_color="transparent")
        date_frame.grid(row=1, column=0, sticky="w", padx=10, pady=(0, 8))

        self.remb_date_entry = DateEntry(
            date_frame,
            width=12,
            date_pattern="yyyy-mm-dd",
            background="white",
            foreground="black",
            borderwidth=1
        )
        self.remb_date_entry.set_date(today)
        self.remb_date_entry.pack(side="left")

        ctk.CTkButton(
            filters_frame,
            text="🔄 Mettre à jour les cartes",
            height=32,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            command=self.update_remb_cards
        ).grid(row=1, column=1, sticky="ew", padx=10, pady=(0, 8))

        # Recherche pour filtrer le tableau
        ctk.CTkLabel(
            filters_frame,
            text="🔍 Recherche (client / crédit / date)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=2, sticky="w", padx=10, pady=(8, 2))

        self.remb_search_entry = ctk.CTkEntry(
            filters_frame,
            height=32,
            placeholder_text="Nom client, ID crédit, date (AAAA-MM-JJ)..."
        )
        self.remb_search_entry.grid(row=1, column=2, sticky="ew", padx=10, pady=(0, 8))
        self.remb_search_entry.bind("<KeyRelease>", lambda e: self.load_remboursements())

        # ---- 3. CARDS JOURNALIERES ----
        cards_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 10))
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Card 1 : Total attendu aujourd'hui
        due_card = ctk.CTkFrame(cards_frame, fg_color="#eff6ff",
                                corner_radius=16, border_width=1, border_color="#3b82f6")
        due_card.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            due_card,
            text="📅 Remboursements prévus (Jour)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#1d4ed8"
        ).pack(pady=(10, 2))
        self.card_remb_prevus = ctk.CTkLabel(
            due_card,
            text="0 remboursements • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_remb_prevus.pack(pady=(0, 12))

        # Card 2 : Total encaissé aujourd'hui
        paid_card = ctk.CTkFrame(cards_frame, fg_color="#ecfdf5",
                                corner_radius=16, border_width=1, border_color="#22c55e")
        paid_card.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            paid_card,
            text="✅ Remboursements reçus (Jour)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#166534"
        ).pack(pady=(10, 2))
        self.card_remb_recus = ctk.CTkLabel(
            paid_card,
            text="0 remboursements • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_remb_recus.pack(pady=(0, 12))

        # Card 3 : Reste à encaisser aujourd'hui
        balance_card = ctk.CTkFrame(cards_frame, fg_color="#fef2f2",
                                    corner_radius=16, border_width=1, border_color="#ef4444")
        balance_card.grid(row=0, column=2, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            balance_card,
            text="⏳ Reste à encaisser (Jour)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b91c1c"
        ).pack(pady=(10, 2))
        self.card_remb_restant = ctk.CTkLabel(
            balance_card,
            text="0 remboursements • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_remb_restant.pack(pady=(0, 12))

        # ---- 4. TABLEAU DES REMBOURSEMENTS ----
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("ID", "Crédit ID", "Client", "Montant", "Date", "Pénalité", "Balance Après")

        style = ttk.Style()
        style.configure("Remb.Treeview", font=("Segoe UI", 11), rowheight=26)
        style.configure("Remb.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.remb_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=16,
            style="Remb.Treeview"
        )
        for col in columns:
            self.remb_tree.heading(col, text=col)
            width = 120
            if col == "Client":
                width = 180
            if col == "Montant":
                width = 110
            self.remb_tree.column(col, width=width, anchor="w")

        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.remb_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.remb_tree.xview)
        self.remb_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.remb_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        self.remb_tree.bind("<Double-1>", self.edit_remboursement)

        # Charger cartes + tableau
        self.update_remb_cards()
        self.load_remboursements()
    
    def update_remb_cards000000(self):
        """Met à jour les cartes remboursements pour la date sélectionnée."""
        try:
            if hasattr(self, "remb_date_entry"):
                selected_date = self.remb_date_entry.get()
            else:
                from datetime import date
                selected_date = date.today().strftime("%Y-%m-%d")

            # Exemple: r.date_paiement = selected_date
            rows_recus = self.db.execute_query(
                """
                SELECT COUNT(*), COALESCE(SUM(montant),0)
                FROM tbremboursements
                WHERE date_paiement = %s
                """,
                (selected_date,)
            )
            n_recus, sum_recus = rows_recus[0] if rows_recus else (0, 0)

            # Si tu as une table d'échéancier, tu peux calculer les "prévus" ici
            # Pour l'exemple, on suppose que prévus = reçus
            n_prevus, sum_prevus = n_recus, sum_recus
            reste = float(sum_prevus or 0) - float(sum_recus or 0)

            if hasattr(self, "card_remb_prevus"):
                self.card_remb_prevus.configure(
                    text=f"{int(n_prevus)} remboursements • {float(sum_prevus or 0):,.0f} FCFA"
                )
            if hasattr(self, "card_remb_recus"):
                self.card_remb_recus.configure(
                    text=f"{int(n_recus)} remboursements • {float(sum_recus or 0):,.0f} FCFA"
                )
            if hasattr(self, "card_remb_restant"):
                self.card_remb_restant.configure(
                    text=f"{int(max(0, n_prevus - n_recus))} remboursements • {max(0, reste):,.0f} FCFA"
                )

        except Exception as e:
            print("❌ update_remb_cards:", e)

    def show_remboursements(self):
        """💸 Gestion remboursements - 9 CARTES MOYENS PAIEMENT"""
        self.clear_content()
        self.update_header("💸 Gestion Remboursements")

        today = date.today()

        # ---- 1. TOP: TITRE + BOUTONS ----
        header_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(header_frame, text="💸 GESTION REMBOURSEMENTS", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#10b981")\
        .pack(side="left", padx=10, pady=10)
        
        ctk.CTkButton(header_frame, text="➕ Nouveau Remb.", command=self.add_remboursement,
                    height=40, fg_color="#10b981").pack(side="right", padx=10, pady=10)
        ctk.CTkButton(header_frame, text="📊 Stats globales", command=self.remb_stats,
                    height=40, fg_color="#3b82f6").pack(side="right", padx=5, pady=10)

        # ---- 2. FILTRES + DATE CARDS ----
        filters_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        filters_frame.pack(fill="x", pady=(0, 10))
        
        self.remb_date_entry = DateEntry(filters_frame, width=12, date_pattern="yyyy-mm-dd")
        self.remb_date_entry.set_date(today)
        self.remb_date_entry.pack(side="left", padx=10)
        
        ctk.CTkButton(filters_frame, text="🔄 Mettre à jour cartes", 
                    command=self.update_remb_cards, height=32, fg_color="#3b82f6")\
        .pack(side="left", padx=10)
        
        self.remb_search_entry = ctk.CTkEntry(filters_frame, height=32, 
                                            placeholder_text="🔍 Recherche...")
        self.remb_search_entry.pack(side="right", padx=10, fill="x", expand=True)
        self.remb_search_entry.bind("<KeyRelease>", lambda e: self.load_remboursements())

        # 🔥 ---- 3. 9 CARTES MOYENS PAIEMENT (3x3) ----
        cards_container = ctk.CTkFrame(self.content_frame)
        cards_container.pack(fill="x", pady=10)
        cards_container.grid_columnconfigure((0,1,2), weight=1)
        cards_container.grid_rowconfigure((0,1), weight=1)

        # ROW 1
        self.create_moyen_card(cards_container, 0, 0, "💵 CASH", "#10b981", "vert")
        self.create_moyen_card(cards_container, 0, 1, "💸 VIREMENT", "#3b82f6", "bleu")
        self.create_moyen_card(cards_container, 0, 2, "📄 CHÈQUE", "#f59e0b", "orange")

        # ROW 2  
        self.create_moyen_card(cards_container, 1, 0, "📱 MONCASH", "#ef4444", "rouge")
        self.create_moyen_card(cards_container, 1, 1, "📱 NATCASH", "#8b5cf6", "violet")
        self.create_moyen_card(cards_container, 1, 2, "💳 CARTE", "#10b981", "vert")


        # ROW 3 - Stats globales MANUELLES
        total_frame = ctk.CTkFrame(cards_container, fg_color="#f0f9ff", corner_radius=12)
        total_frame.grid(row=2, column=0, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(total_frame, text="📊 TOTAL JOUR", font=ctk.CTkFont(size=14, weight="bold"), 
                    text_color="#3b82f6").pack(pady=(12, 4))
        self.card_total_jour = ctk.CTkLabel(total_frame, text="0 remb. • 0 FCFA", font=ctk.CTkFont(size=14))
        self.card_total_jour.pack(pady=(0, 12))

        encaisse_frame = ctk.CTkFrame(cards_container, fg_color="#ecfdf5", corner_radius=12)
        encaisse_frame.grid(row=2, column=1, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(encaisse_frame, text="✅ ENCAISSÉ", font=ctk.CTkFont(size=14, weight="bold"), 
                    text_color="#10b981").pack(pady=(12, 4))
        self.card_encaisse_jour = ctk.CTkLabel(encaisse_frame, text="0 FCFA", font=ctk.CTkFont(size=14))
        self.card_encaisse_jour.pack(pady=(0, 12))

        restant_frame = ctk.CTkFrame(cards_container, fg_color="#fef2f2", corner_radius=12)
        restant_frame.grid(row=2, column=2, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(restant_frame, text="⏳ RESTANT", font=ctk.CTkFont(size=14, weight="bold"), 
                    text_color="#ef4444").pack(pady=(12, 4))
        self.card_restant_jour = ctk.CTkLabel(restant_frame, text="0 FCFA", font=ctk.CTkFont(size=14))
        self.card_restant_jour.pack(pady=(0, 12))
        
        # ---- 4. TABLEAU ----
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, pady=10)

        # 🔥 AJOUT COLONNE MOYEN
        columns = ("ID", "Crédit ID", "Client", "Montant", "Date", "Moyen", "Pénalité", "Balance")

        self.remb_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)

        # 🔥 LARGEURS ADAPTÉES
        for col in columns:
            self.remb_tree.heading(col, text=col)
            width = 100
            if col == "Client": width = 180
            if col == "Montant": width = 120
            if col == "Moyen": width = 130
            self.remb_tree.column(col, width=width, anchor="center")


        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.remb_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.remb_tree.xview)
        self.remb_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.remb_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        self.remb_tree.bind("<Double-1>", self.edit_remboursement)

        # Initialisation
        self.update_remb_cards()

        self.load_remboursements()

    def create_moyen_card(self, parent, row, col, title, color, theme):
        """🃏 Carte moyen paiement CORRIGÉE"""
        card = ctk.CTkFrame(parent, fg_color={
            "vert": "#ecfdf5", "bleu": "#eff6ff", "orange": "#fff7ed",
            "rouge": "#fef2f2", "violet": "#f5f3ff", "jaune": "#fef3c7"
        }.get(theme, "#f8fafc"), corner_radius=12, border_width=1, border_color=color)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        
        # Titre
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14, weight="bold"), text_color=color)\
        .pack(pady=(12, 4))
        
        # 🔥 LABEL SANS __setattr__ écrasant
        card_label = ctk.CTkLabel(card, text="0 remb. • 0 FCFA", font=ctk.CTkFont(size=12))
        card_label.pack(pady=(0, 12))
        
        # 🔥 SAUVEGARDE RÉFÉRENCE CORRECTE
        moyen_key = title.lower().replace(' ', '_').replace('💵', '').replace('💸', '').replace('📄', '').replace('📱', '')
        setattr(self, f"card_{moyen_key}", card_label)  # UNIQUEMENT card_label

    def update_remb_cards(self):
        """📊 Met à jour cartes - SANS create_stat_card()"""
        date_str = self.remb_date_entry.get()
        
        try:
            # Stats moyens
            stats = self.db.execute_query("""
                SELECT COALESCE(moyen_paiement, 'CASH'), COUNT(*), COALESCE(SUM(montant), 0)
                FROM tbremboursements WHERE date_paiement = %s GROUP BY moyen_paiement
            """, (date_str,))
            
            stats_dict = {row[0].lower(): (row[1], row[2]) for row in stats}
            
            # Met à jour cartes moyens
            for moyen in ["cash", "virement", "chèque", "moncash", "natcash"]:
                nb, mt = stats_dict.get(moyen, (0, 0))
                card = getattr(self, f"card_{moyen}", None)
                if card:
                    card.configure(text=f"{nb} remb. • {mt:,.0f} FCFA")
            
            # Stats globales
            total = self.db.execute_query("SELECT COUNT(*), COALESCE(SUM(montant), 0) FROM tbremboursements WHERE date_paiement = %s", (date_str,))[0]
            self.card_total_jour.configure(text=f"{total[0]} remb. • {total[1]:,.0f} FCFA")
            self.card_encaisse_jour.configure(text=f"{total[1]:,.0f} FCFA")
            
        except Exception as e:
            print(f"❌ update_remb_cards: {e}")

    def create_stat_card(self, parent, row, col, title, value, color):
        """Retourne (frame, label_value)"""
        frame = ctk.CTkFrame(parent, fg_color="#f8fafc", corner_radius=12, border_width=1, border_color=color)
        frame.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        
        ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=14, weight="bold"), text_color=color)\
        .pack(pady=(12, 4))
        
        label = ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=14, weight="bold"))
        label.pack(pady=(0, 12))
        
        return frame, label  # 🔥 RETOURNE LES DEUX

    def load_remboursements000000(self):
        """✅ Charge remboursements - avec recherche texte (client / crédit / date)"""

        # Vérifier que le treeview existe encore
        if not hasattr(self, "remb_tree") or not self.remb_tree:
            return
        try:
            self.remb_tree.winfo_exists()
        except Exception:
            return

        # Effacer les anciennes lignes
        for item in self.remb_tree.get_children():
            self.remb_tree.delete(item)

        # Filtre recherche
        search = ""
        if hasattr(self, "remb_search_entry"):
            search = self.remb_search_entry.get().strip()
        params = []
        where_clauses = []

        if search:
            where_clauses.append("""
                (cl.nom_complet LIKE %s
                OR CAST(r.credit_id AS CHAR) LIKE %s
                OR DATE_FORMAT(r.date_paiement, '%%Y-%%m-%%d') LIKE %s)
            """)
            like = f"%{search}%"
            params.extend([like, like, like])

        where_sql = " AND ".join(where_clauses)
        if where_sql:
            where_sql = "WHERE " + where_sql

        try:
            rows = self.db.execute_query(f"""
                SELECT r.id, r.credit_id, cl.nom_complet, r.montant, 
                    r.date_paiement, r.penalites, r.balance_apres
                FROM tbremboursements r 
                JOIN tbcredits c ON r.credit_id = c.id 
                JOIN tbclient cl ON c.client_id = cl.id 
                {where_sql}
                ORDER BY r.date_paiement DESC
            """, tuple(params))

            for row in rows:
                id_remb, credit_id, client, montant, date_paiement, penalites, balance = row

                montant_fmt = f"{float(montant or 0):,.0f} FCFA"
                penalite_fmt = f"{float(penalites or 0):,.0f} FCFA"
                balance_fmt = f"{float(balance or 0):,.0f} FCFA"
                date_fmt = date_paiement.strftime("%d/%m/%Y") if date_paiement else "N/A"

                formatted_row = (
                    id_remb,
                    credit_id,
                    client or "N/A",
                    montant_fmt,
                    date_fmt,
                    penalite_fmt,
                    balance_fmt,
                )
                self.remb_tree.insert("", "end", values=formatted_row)

            print(f"✅ {len(rows)} remboursements chargés")
        except Exception as e:
            print(f"❌ Erreur load_remboursements: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les remboursements")

    def load_remboursements(self):
        """💸 Charge TOUS remboursements - DEBUG ACTIVÉ"""
        # Vider tableau
        for item in self.remb_tree.get_children():
            self.remb_tree.delete(item)
        
        # Récupérer filtres (avec fallback)
        search = getattr(self, 'remb_search_entry', None) and self.remb_search_entry.get().lower() or ""
        date_filter = getattr(self, 'remb_date_entry', None) and self.remb_date_entry.get() or None
        
        print(f"🔍 DEBUG - Search: '{search}' | Date: {date_filter}")
        
        try:
            # 🔥 REQUÊTE SIMPLE SANS FILTRE d'abord
            rows = self.db.execute_query("""
                SELECT r.id, r.credit_id, cl.nom_complet, r.montant, 
                    r.date_paiement, COALESCE(r.moyen_paiement, 'CASH') as moyen, 
                    r.penalites, r.balance_apres
                FROM tbremboursements r 
                JOIN tbcredits c ON r.credit_id = c.id
                JOIN tbclient cl ON c.client_id = cl.id
                ORDER BY r.date_paiement DESC
                LIMIT 50
            """)
            
            print(f"✅ {len(rows)} remboursements trouvés en DB")
            
            if not rows:
                print("❌ AUCUN remboursement trouvé - Vérifiez tbremboursements")
                return
            
            # 🔥 VÉRIFIER COLONNES TREEVIEW
            columns = ("ID", "Crédit ID", "Client", "Montant", "Date", "Moyen", "Pénalité", "Balance")
            print(f"📋 Colonnes attendues: {columns}")
            
            for row in rows:
                print(f"RAW ROW: {row}")  # DEBUG
                
                # 🔥 EXTRACTION SÉCURISÉE
                remb_id = row[0] or 0
                credit_id = row[1] or 0
                client = str(row[2] or "N/A")[:25]
                montant = float(row[3] or 0)
                date = row[4]
                moyen = str(row[5] or "CASH")
                penalite = float(row[6] or 0)
                balance = float(row[7] or 0)
                
                # FORMATAGE
                date_str = date.strftime("%d/%m/%Y") if date else "N/A"
                values = (
                    remb_id,
                    credit_id,
                    client,
                    f"{montant:,.0f} FCFA",
                    date_str,
                    moyen,
                    f"{penalite:,.0f} FCFA",
                    f"{balance:,.0f} FCFA"
                )
                
                print(f"INSERT: {values}")  # DEBUG
                
                # 🔥 INSERT DANS TREEVIEW
                self.remb_tree.insert("", "end", values=values)
            
            print(f"✅ {len(rows)} remboursements AFFICHERES")
            
        except Exception as e:
            print(f"💥 ERREUR load_remboursements: {e}")
            import traceback
            traceback.print_exc()


    def add_remboursement(self):
        """💸 Remboursement PRO - MOYENS PAIEMENT + VIREMENT"""
        if not self.has_droit("remboursements", "ajouter"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit d'ajouter un remboursement.")
            return
            
        window = ctk.CTkToplevel(self.root)
        window.title("💸 Nouveau Remboursement")
        window.geometry("850x850")  # Agrandi pour moyens paiement
        window.attributes('-topmost', True)
        window.resizable(False, False)

        vcmd_float = (self.root.register(self._validate_float), "%P")

        # Vérif DB (identique)
        if not hasattr(self, 'db') or not self.db:
            messagebox.showerror("❌", "DatabaseManager non disponible")
            window.destroy()
            return
        try:
            self.db.execute_query("SELECT 1")
        except:
            messagebox.showerror("❌", "Connexion DB cassée")
            window.destroy()
            return

        # Chargement crédits (identique jusqu'à credits_dict...)
        try:
            credits_data = self.db.execute_query("""
                SELECT c.id, cl.nom_complet, COALESCE(c.montant, c.montant) AS montant,
                    COALESCE(c.taux_interet, 0) AS taux, COALESCE(c.valeur_duree, 0) AS duree,
                    COALESCE(c.type_duree, 'Mois') AS type_duree, c.type_credit, 
                    COALESCE(c.solde_restant, 0) AS solde
                FROM tbcredits c JOIN tbclient cl ON c.client_id = cl.id
                WHERE COALESCE(c.solde_restant, 0) > 0 ORDER BY cl.nom_complet
            """)
        except Exception as e:
            messagebox.showerror("❌ Erreur SQL", str(e))
            window.destroy()
            return

        if not credits_data:
            messagebox.showwarning("⚠️", "Aucun crédit avec solde restant.")
            window.destroy()
            return

        # Dictionnaire crédits (identique)
        credits_dict = {}
        credit_display_list = []
        for row in credits_data:
            credit_id, nom, montant, taux, duree, type_duree, type_credit, solde = row
            display = f"{nom} | {type_credit} | {duree} {type_duree} | Solde: {float(solde):,.0f} FCFA"
            credit_display_list.append(display)
            credits_dict[display] = {
                'id': credit_id, 'montant': float(montant or 0), 'taux': float(taux or 0),
                'duree': int(duree or 0), 'type_duree': type_duree or 'Mois', 
                'type': type_credit or 'N/A', 'solde': float(solde or 0)
            }

        # Interface
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(main_frame, text="💸 NOUVEAU REMBOURSEMENT", 
                    font=ctk.CTkFont(size=32, weight="bold"), text_color="#10b981").pack(pady=30)

        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)

        row = 0

        # Crédit combo (identique)
        ctk.CTkLabel(form_grid, text="💳 Crédit *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        credit_combo = ctk.CTkComboBox(form_grid, values=credit_display_list, width=500, height=45, state="readonly")
        credit_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # Détails crédit (identique jusqu'à date...)
        details_frame = ctk.CTkFrame(form_grid, fg_color="#066aad")
        details_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=10)
        detail_labels = []
        for i, label in enumerate(["💰 Montant:", "📈 Taux:", "⏱️ Durée:", "🏷️ Type:"]):
            lbl = ctk.CTkLabel(details_frame, text=f"{label} ...", font=ctk.CTkFont(size=14))
            lbl.grid(row=0, column=i, padx=10, pady=12, sticky="w")
            detail_labels.append(lbl)
        row += 1

        # Montant (identique)
        ctk.CTkLabel(form_grid, text="💵 Montant *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_entry = ctk.CTkEntry(form_grid, width=500, height=45, validate="key", validatecommand=vcmd_float)
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # 🔥 4️⃣ MONTANT RECOMMANDÉ (MANQUANT)
        ctk.CTkLabel(form_grid, text="🧮 Recommandé:", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_reco_label = ctk.CTkLabel(form_grid, text="0 FCFA", 
                                        font=ctk.CTkFont(size=16, weight="bold"), 
                                        text_color="#10b981")
        montant_reco_label.grid(row=row, column=1, sticky="w", pady=15)
        row += 1

        # 🔥 5️⃣ MOYEN DE PAIEMENT
        ctk.CTkLabel(form_grid, text="💳 Moyen *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        moyens_paiement = ["💵 CASH", "💸 VIREMENT", "📄 CHÈQUE", "📱 MONCASH", "📱 NATCASH"]
        moyen_combo = ctk.CTkComboBox(form_grid, values=moyens_paiement, width=500, height=45, state="readonly")
        moyen_combo.set("💵 CASH")
        moyen_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # 🔥 DÉTAILS VIREMENT (cachés par défaut)
        virement_frame = ctk.CTkFrame(form_grid, fg_color="#f3f4f6")
        virement_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=10)
        virement_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(virement_frame, text="🏦 Compte client:", font=ctk.CTkFont(size=14, weight="bold"))\
        .grid(row=0, column=0, sticky="w", padx=15, pady=10)
        
        compte_client_entry = ctk.CTkEntry(virement_frame, width=300, height=35, placeholder_text="N° compte client...")
        compte_client_entry.grid(row=0, column=1, sticky="w", padx=15, pady=10)
        
        ctk.CTkLabel(virement_frame, text="🏦 Compte institution: BP-INST-001", font=ctk.CTkFont(size=14))\
        .grid(row=1, column=0, columnspan=2, sticky="w", padx=15, pady=5)
        row += 1

        # Date (identique)
        ctk.CTkLabel(form_grid, text="📅 Date *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        from tkcalendar import DateEntry
        from datetime import date
        date_entry = DateEntry(form_grid, width=30, date_pattern="yyyy-mm-dd", background="white")
        date_entry.set_date(date.today())
        date_entry.grid(row=row, column=1, sticky="w", pady=15)
        row += 1

        # Calculs live (identique)
        def update_details000(*args):
            try:
                selected = credit_combo.get()
                if selected in credits_dict:
                    credit = credits_dict[selected]
                    detail_labels[0].configure(text=f"💰 Montant: {credit['montant']:,.0f} FCFA")
                    detail_labels[1].configure(text=f"📈 Taux: {credit['taux']:.1f}%")
                    detail_labels[2].configure(text=f"⏱️ Durée: {credit['duree']} {credit['type_duree']}")
                    detail_labels[3].configure(text=f"🏷️ Type: {credit['type']}")
                    
                    # Montant recommandé (10% solde)
                    reco = credit['solde'] * 0.1
                    montant_reco_label.configure(text=f"{reco:,.0f} FCFA")
            except: pass

        def update_details(*args):
            try:
                selected = credit_combo.get()
                if selected in credits_dict:
                    credit = credits_dict[selected]
                    detail_labels[0].configure(text=f"💰 Montant: {credit['montant']:,.0f} FCFA")
                    detail_labels[1].configure(text=f"📈 Taux: {credit['taux']:.1f}%")
                    detail_labels[2].configure(text=f"⏱️ Durée: {credit['duree']} {credit['type_duree']}")
                    detail_labels[3].configure(text=f"🏷️ Type: {credit['type']}")
                    
                    # 🔥 MONTANT RECOMMANDÉ ✅
                    reco = credit['solde'] * 0.1
                    montant_reco_label.configure(text=f"{reco:,.0f} FCFA")  # ✅ MAINTENANT DÉFINI
            except Exception as e:
                print(f"❌ update_details: {e}")

        credit_combo.bind("<<ComboboxSelected>>", update_details)
        if credit_display_list: credit_combo.set(credit_display_list[0]); update_details()

       


        # 🔥 Toggle virement frame
        def toggle_virement(*args):
            moyen = moyen_combo.get()
            virement_frame.grid_remove() if moyen != "💸 Virement" else virement_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)

        moyen_combo.bind("<<ComboboxSelected>>", toggle_virement)

        # Sauvegarde
        def save_remb():
            try:
                selected = credit_combo.get()
                if selected not in credits_dict: raise ValueError("Sélectionnez un crédit valide")
                
                credit = credits_dict[selected]
                montant = float(montant_entry.get().replace(',', '.') or 0)
                if montant <= 0 or montant > credit['solde']: raise ValueError(f"Montant invalide (max: {credit['solde']:,.0f} FCFA)")
                
                date_paiement = date_entry.get()
                moyen = moyen_combo.get()
                
                # 🔥 VIREMENT : Popup confirmation
                if moyen == "💸 Virement":
                    compte_client = compte_client_entry.get().strip()
                    if not compte_client: raise ValueError("N° compte client requis pour virement")
                    
                    # Popup virement
                    virement_dialog = ctk.CTkToplevel(window)
                    virement_dialog.title("💸 Confirmer Virement")
                    virement_dialog.geometry("500x300")
                    virement_dialog.attributes('-topmost', True)
                    virement_dialog.resizable(False, False)
                    virement_dialog.transient(window)
                    
                    ctk.CTkLabel(virement_dialog, text="💳 VIREMENT CONFIRMATION", 
                            font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
                    
                    info_frame = ctk.CTkFrame(virement_dialog)
                    info_frame.pack(pady=20, padx=30, fill="x")
                    
                    ctk.CTkLabel(info_frame, text=f"👤 Client: {selected.split(' | ')[0]}", 
                            font=ctk.CTkFont(size=14)).pack(pady=5)
                    ctk.CTkLabel(info_frame, text=f"💰 Montant: {montant:,.0f} FCFA", 
                            font=ctk.CTkFont(size=16, weight="bold"), text_color="#10b981").pack(pady=5)
                    ctk.CTkLabel(info_frame, text=f"🏦 De: {compte_client}", font=ctk.CTkFont(size=14)).pack(pady=5)
                    ctk.CTkLabel(info_frame, text="🏦 Vers: BP-INST-001 (Institution)", font=ctk.CTkFont(size=14)).pack(pady=5)
                    
                    def confirm_virement():
                        virement_dialog.destroy()
                        _save_final()
                    
                    ctk.CTkButton(virement_dialog, text="✅ CONFIRMER VIREMENT", command=confirm_virement,
                                fg_color="#10b981", width=200, height=45).pack(pady=20)
                    return  # Attend confirmation
                
                def _save_final():
                    new_solde = max(0, credit['solde'] - montant)
                    
                    # Transaction
                    self.db.execute_update("UPDATE tbcredits SET solde_restant = %s WHERE id = %s", (new_solde, credit['id']))
                    self.db.execute_update("""
                        INSERT INTO tbremboursements (credit_id, date_paiement, montant, balance_apres, moyen_paiement)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (credit['id'], date_paiement, montant, new_solde, moyen))
                    
                    if hasattr(self, 'load_credits'): self.load_credits()
                    if hasattr(self, 'load_remboursements'): self.load_remboursements()
                    
                    window.destroy()
                    messagebox.showinfo("✅", f"{montant:,.0f} FCFA via {moyen} enregistré!")
                
                _save_final()
                
            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {e}")

        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        ctk.CTkButton(btn_frame, text="💾 ENREGISTRER", command=save_remb, fg_color="#10b981", width=250, height=55)\
        .pack(side="right", padx=15)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy, fg_color="#6b7280", width=180, height=55)\
        .pack(side="right")


    def add_remboursement0000(self):
        if not self.has_droit("remboursements", "ajouter"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit d'ajouter un remboursement.")
            return
        """💸 Remboursement PRO - DateEntry + capital / intérêt séparés"""
        window = ctk.CTkToplevel(self.root)
        window.title("💸 Nouveau Remboursement")
        window.geometry("700x650")
        window.attributes('-topmost', True)
        window.resizable(False, False)

        vcmd_float = (self.root.register(self._validate_float), "%P")

        # Vérif DB
        if not hasattr(self, 'db') or not self.db:
            messagebox.showerror("❌", "DatabaseManager non disponible")
            window.destroy()
            return

        try:
            self.db.execute_query("SELECT 1")
        except Exception as e:
            messagebox.showerror("❌", f"Connexion DB cassée: {e}")
            window.destroy()
            return

        # Chargement crédits avec solde > 0
        try:
            credits_data = self.db.execute_query("""
                SELECT c.id,
                    cl.nom_complet,
                    COALESCE(c.montant, c.montant) AS montant,
                    COALESCE(c.taux_interet, 0)          AS taux,
                    COALESCE(c.valeur_duree, 0)          AS duree,
                    COALESCE(c.type_duree, 'Mois')       AS type_duree,
                    c.type_credit,
                    COALESCE(c.solde_restant, 0)         AS solde
                FROM tbcredits c
                JOIN tbclient cl ON c.client_id = cl.id
                WHERE COALESCE(c.solde_restant, 0) > 0
                ORDER BY cl.nom_complet
            """)
        except Exception as e:
            messagebox.showerror(
                "❌ Erreur SQL",
                f"Détails:\n{e}\n\nVérifiez tbcredits / colonnes / solde_restant."
            )
            window.destroy()
            return

        if not credits_data:
            messagebox.showwarning("⚠️", "Aucun crédit avec solde restant.\nCréez des crédits d'abord!")
            window.destroy()
            return

        # Dictionnaire crédits
        credits_dict = {}
        credit_display_list = []
        for row in credits_data:
            credit_id, nom, montant, taux, duree, type_duree, type_credit, solde = row
            display = f"{nom} | {type_credit} | {duree} {type_duree} | Solde: {float(solde):,.0f} FCFA"
            credit_display_list.append(display)
            credits_dict[display] = {
                'id': credit_id,
                'montant': float(montant or 0),
                'taux': float(taux or 0),
                'duree': int(duree or 0),
                'type_duree': type_duree or 'Mois',
                'type': type_credit or 'N/A',
                'solde': float(solde or 0)
            }

        # Interface
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(
            main_frame,
            text="💸 NOUVEAU REMBOURSEMENT",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#10b981"
        ).pack(pady=30)

        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)

        row = 0

        # Crédit combo
        ctk.CTkLabel(
            form_grid,
            text="💳 Crédit *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        credit_combo = ctk.CTkComboBox(
            form_grid,
            values=credit_display_list,
            width=500,
            height=45,
            state="readonly"
        )
        credit_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # Détails crédit
        details_frame = ctk.CTkFrame(form_grid, fg_color="#066aad")
        details_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=10)
        detail_labels = []
        for i, label in enumerate(["💰 Montant:", "📈 Taux:", "⏱️ Durée:", "🏷️ Type:"]):
            lbl = ctk.CTkLabel(details_frame, text=f"{label} ...", font=ctk.CTkFont(size=14))
            lbl.grid(row=0, column=i, padx=10, pady=12, sticky="w")
            detail_labels.append(lbl)
        row += 1

       # Montant remboursé
        ctk.CTkLabel(
            form_grid,
            text="💵 Montant *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        montant_entry = ctk.CTkEntry(
            form_grid,
            width=500,
            height=45,
            validate="key",
            validatecommand=vcmd_float,   # 🔒 chiffres + ,/. uniquement
        )
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1

        # Montant recommandé
        ctk.CTkLabel(
            form_grid,
            text="🧮 Recommandé (Capital + Intérêt):",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 20))

        montant_reco_label = ctk.CTkLabel(
            form_grid,
            text="0 FCFA",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#10b981"
        )
        montant_reco_label.grid(row=row, column=1, sticky="w", pady=10)
        row += 1

        # Détail capital / intérêt
        ctk.CTkLabel(
            form_grid,
            text="📊 Détail de la mensualité:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 20))

        detail_mensu_label = ctk.CTkLabel(
            form_grid,
            text="Capital: 0 FCFA | Intérêt: 0 FCFA",
            font=ctk.CTkFont(size=14),
            text_color="#111827"
        )
        detail_mensu_label.grid(row=row, column=1, sticky="w", pady=10)
        row += 1

        # Date paiement avec DateEntry
        ctk.CTkLabel(
            form_grid,
            text="📅 Date *",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=row, column=0, sticky="w", pady=15, padx=(0, 20))

        date_frame = ctk.CTkFrame(form_grid)
        date_frame.grid(row=row, column=1, sticky="ew", pady=15)
        date_frame.grid_columnconfigure(0, weight=1)

        date_entry = DateEntry(
            date_frame,
            width=18,
            date_pattern="yyyy-mm-dd",
            background="white",
            foreground="black",
            borderwidth=1
        )
        date_entry.set_date(date.today())
        date_entry.grid(row=0, column=0, sticky="w")
        row += 1

        # Calculs live
        def update_details(*args):
            try:
                selected = credit_combo.get()
                if selected in credits_dict:
                    credit = credits_dict[selected]
                    principal = credit['montant']
                    taux = credit['taux']
                    duree = credit['duree']
                    type_duree = credit['type_duree']
                    solde = credit['solde']

                    detail_labels[0].configure(text=f"💰 Montant: {principal:,.0f} FCFA")
                    detail_labels[1].configure(text=f"📈 Taux: {taux:.1f}%")
                    detail_labels[2].configure(text=f"⏱️ Durée: {duree} {type_duree}")
                    detail_labels[3].configure(text=f"🏷️ Type: {credit['type']}")

                    if duree > 0:
                        base = principal / duree
                        interet_par_periode = principal * (taux / 100) / duree
                        reco = base + interet_par_periode
                    else:
                        base = solde
                        interet_par_periode = 0
                        reco = solde

                    montant_reco_label.configure(text=f"{reco:,.0f} FCFA")
                    detail_mensu_label.configure(
                        text=f"Capital: {base:,.0f} FCFA | Intérêt: {interet_par_periode:,.0f} FCFA"
                    )
            except Exception as e:
                print(f"❌ update_details: {e}")

        credit_combo.bind("<<ComboboxSelected>>", update_details)
        if credit_display_list:
            credit_combo.set(credit_display_list[0])
            update_details()

        # Sauvegarde
        def save_remb():
            try:
                selected = credit_combo.get()
                if selected not in credits_dict:
                    raise ValueError("Sélectionnez un crédit valide.")

                credit = credits_dict[selected]
                credit_id = credit['id']
                principal = credit['montant']
                taux = credit['taux']
                duree = credit['duree']
                solde = credit['solde']

                # Montant saisi
                montant_str = montant_entry.get().strip()
                if not montant_str:
                    raise ValueError("Veuillez saisir un montant.")
                montant_str = montant_str.replace(' ', '').replace('\u00A0', '')
                montant = float(montant_str.replace(',', '.'))

                if montant <= 0:
                    raise ValueError("Le montant doit être > 0.")

                # Intérêt de la période (approximation simple, même formule que recommandé)
                if duree > 0:
                    interet_periode = principal * (taux / 100) / duree
                else:
                    interet_periode = 0.0

                principal_rembourse = montant - interet_periode
                if principal_rembourse < 0:
                    principal_rembourse = 0

                # Nouveau solde = solde - principal_rembourse
                new_solde = solde - principal_rembourse
                if new_solde < 0:
                    new_solde = 0

                date_paiement = date_entry.get()
                datetime.strptime(date_paiement, "%Y-%m-%d")

                # 1. Mise à jour DB: solde_restant diminue uniquement du capital remboursé
                self.db.execute_update(
                    "UPDATE tbcredits SET solde_restant = %s WHERE id = %s",
                    (new_solde, credit_id)
                )

                # 2. Enregistrer le remboursement complet (montant total payé)
                self.db.execute_update(
                    """
                    INSERT INTO tbremboursements (credit_id, date_paiement, montant, balance_apres, penalites)
                    VALUES (%s, %s, %s, %s, 0)
                    """,
                    (credit_id, date_paiement, montant, new_solde)
                )

                # 3. Rafraîchir UI
                try:
                    if hasattr(self, "load_credits"):
                        self.load_credits()
                    if hasattr(self, "load_remboursements"):
                        self.load_remboursements()
                except Exception as e:
                    print("⚠️ Erreur refresh UI:", e)

                window.destroy()
                messagebox.showinfo("✅", f"{montant:,.0f} FCFA enregistré!")

            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur sauvegarde: {e}")

        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        ctk.CTkButton(
            btn_frame,
            text="💾 ENREGISTRER",
            command=save_remb,
            fg_color="#10b981",
            width=250,
            height=55
        ).pack(side="right", padx=15)
        ctk.CTkButton(
            btn_frame,
            text="❌ ANNULER",
            command=window.destroy,
            fg_color="#6b7280",
            width=180,
            height=55
        ).pack(side="right")

    def edit_remboursement(self, event):
        """✏️ MODIFIER REMBOURSEMENT - MOYENS PAIEMENT ✅"""
        if not self.has_droit("remboursements", "modifier"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de modifier un remboursement.")
            return
        
        selection = self.remb_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un remboursement")
            return
        
        item = self.remb_tree.item(selection[0])
        remb_id = item['values'][0]
        
        # 🔥 REQUÊTE SIMPLIFIÉE SANS compte_client
        try:
            remb_data = self.db.execute_query("""
                SELECT r.id, r.credit_id, r.montant, r.date_paiement, r.penalites, 
                    r.balance_apres, r.moyen_paiement, c.solde_restant
                FROM tbremboursements r 
                JOIN tbcredits c ON r.credit_id = c.id 
                WHERE r.id = %s
            """, (remb_id,))
            
            if not remb_data:
                messagebox.showerror("❌", "Remboursement introuvable")
                return
                
            remboursement = remb_data[0]  # (0:id, 1:credit_id, 2:montant, 3:date, 4:penalites, 5:balance, 6:moyen, 7:solde_credit)
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur chargement: {e}")
            return
        
        # Fenêtre
        window = ctk.CTkToplevel(self.root)
        window.title(f"✏️ Modifier Remb. ID {remb_id}")
        window.geometry("900x1000")
        window.attributes('-topmost', True)
        window.resizable(False, False)
        
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text=f"✏️ MODIFIER REMBOURSEMENT #{remb_id}", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#ef4444").pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # 1️⃣ CRÉDIT INFO (readonly)
        ctk.CTkLabel(form_grid, text="💳 Crédit", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        credit_info = None
        try:
            credit_info = self.db.execute_query("""
                SELECT cl.nom_complet, c.type_credit, c.solde_restant
                FROM tbcredits c JOIN tbclient cl ON c.client_id=cl.id 
                WHERE c.id = %s
            """, (remboursement[1],))
            
            if credit_info:
                nom, type_c, solde_actuel = credit_info[0]
                credit_display = f"{nom} | {type_c} | Solde actuel: {float(solde_actuel):,.0f} FCFA"
                ctk.CTkLabel(form_grid, text=credit_display, font=ctk.CTkFont(size=14), 
                            text_color="#6b7280").grid(row=row, column=1, sticky="w", pady=15)
            else:
                ctk.CTkLabel(form_grid, text="❌ Crédit introuvable", text_color="red")\
                .grid(row=row, column=1, sticky="w", pady=15)
        except:
            ctk.CTkLabel(form_grid, text="❌ Erreur crédit", text_color="red")\
            .grid(row=row, column=1, sticky="w", pady=15)
        row += 1
        
        # 2️⃣ MONTANT
        ctk.CTkLabel(form_grid, text="💵 Montant *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_entry = ctk.CTkEntry(form_grid, width=450, height=45, font=ctk.CTkFont(size=16))
        montant_entry.insert(0, f"{remboursement[2]:.2f}")
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # 3️⃣ DATE
        ctk.CTkLabel(form_grid, text="📅 Date *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        date_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        date_entry.insert(0, remboursement[3].strftime("%Y-%m-%d") if remboursement[3] else "")
        date_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # 4️⃣ MOYEN PAIEMENT
        ctk.CTkLabel(form_grid, text="💳 Moyen *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        moyens_paiement = ["💵 CASH", "💸 VIREMENT", "📄 CHÈQUE", "📱 MONCASH", "📱 NATCASH"]
        moyen_combo = ctk.CTkComboBox(form_grid, values=moyens_paiement, width=450, height=45, state="readonly")
        moyen_actuel = remboursement[6] or "💵 CASH"
        moyen_combo.set(moyen_actuel)
        moyen_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # 5️⃣ DÉTAILS VIREMENT
        virement_frame = ctk.CTkFrame(form_grid, fg_color="#f3f4f6")
        virement_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=10)
        virement_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(virement_frame, text="🏦 Détails virement (optionnel)", 
                    font=ctk.CTkFont(size=14, weight="bold"), text_color="#1e40af")\
        .grid(row=0, column=0, columnspan=2, pady=10)
        
        ctk.CTkLabel(virement_frame, text="N° Compte Client:", font=ctk.CTkFont(size=13))\
        .grid(row=1, column=0, sticky="w", padx=20, pady=5)
        compte_client_entry = ctk.CTkEntry(virement_frame, width=350, height=35, 
                                        placeholder_text="BP20251227-0001 (optionnel)")
        compte_client_entry.grid(row=1, column=1, sticky="ew", padx=20, pady=5)
        
        ctk.CTkLabel(virement_frame, text="N° Institution:", font=ctk.CTkFont(size=13))\
        .grid(row=2, column=0, sticky="w", padx=20, pady=5)
        ctk.CTkLabel(virement_frame, text="BP-INST-001", font=ctk.CTkFont(size=13, weight="bold"), 
                    text_color="#10b981").grid(row=2, column=1, sticky="w", padx=20, pady=5)
        row += 1
        
        # Toggle virement
        def toggle_virement(*args):
            moyen = moyen_combo.get()
            if "VIREMENT" in moyen:
                virement_frame.grid()
            else:
                virement_frame.grid_remove()
                compte_client_entry.delete(0, "end")
        
        moyen_combo.bind("<<ComboboxSelected>>", toggle_virement)
        if "VIREMENT" in moyen_actuel:
            virement_frame.grid()
        
        # 6️⃣ PÉNALITÉS
        ctk.CTkLabel(form_grid, text="⚠️ Pénalités", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        penalite_entry = ctk.CTkEntry(form_grid, width=450, height=45, font=ctk.CTkFont(size=16))
        penalite_entry.insert(0, f"{remboursement[4] or 0:.2f}")
        penalite_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # 7️⃣ BALANCE LIVE
        ctk.CTkLabel(form_grid, text="📊 Nouveau solde après:", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        balance_label = ctk.CTkLabel(form_grid, text=f"{float(remboursement[7]):,.0f} FCFA", 
                                    font=ctk.CTkFont(size=18, weight="bold"), text_color="#10b981")
        balance_label.grid(row=row, column=1, sticky="w", pady=15)
        
        # Update balance live
        def update_balance(*args):
            try:
                montant = float(montant_entry.get().replace(',', '.') or 0)
                solde_actuel = float(credit_info[0][2] if credit_info and credit_info[0] else remboursement[7])
                new_balance = max(0, solde_actuel - montant)
                balance_label.configure(text=f"{new_balance:,.0f} FCFA")
            except:
                pass
        
        montant_entry.bind("<KeyRelease>", update_balance)
        
        # SAUVEGARDE
        def save_changes():
            try:
                # Validation
                montant_str = montant_entry.get().strip().replace(' ', '').replace('\u00A0', '')
                montant = float(montant_str.replace(',', '.'))
                if montant <= 0:
                    raise ValueError("Montant doit être > 0")
                
                date_paiement = date_entry.get().strip()
                from datetime import datetime
                datetime.strptime(date_paiement, "%Y-%m-%d")
                
                penalites = float(penalite_entry.get().replace(',', '.') or 0)
                if penalites < 0:
                    raise ValueError("Pénalités ne peuvent pas être négatives")
                
                moyen = moyen_combo.get()
                if not moyen:
                    raise ValueError("Sélectionnez un moyen de paiement")
                
                compte_client = compte_client_entry.get().strip() if "VIREMENT" in moyen else None
                
                # Nouveau solde
                solde_actuel = float(credit_info[0][2] if credit_info and credit_info[0] else remboursement[7])
                new_balance = max(0, solde_actuel - montant)
                
                # 🔥 TRANSACTION
                self.db.execute_update("UPDATE tbcredits SET solde_restant = %s WHERE id = %s", 
                                    (new_balance, remboursement[1]))
                
                self.db.execute_update("""
                    UPDATE tbremboursements SET 
                    montant = %s, date_paiement = %s, penalites = %s, 
                    balance_apres = %s, moyen_paiement = %s
                    WHERE id = %s
                """, (montant, date_paiement, penalites, new_balance, moyen, remb_id))
                
                # Refresh
                if hasattr(self, 'load_credits'):
                    self.load_credits()
                if hasattr(self, 'load_remboursements'):
                    self.load_remboursements()
                    
                window.destroy()
                messagebox.showinfo("✅", f"Remboursement {remb_id} MODIFIÉ\n{montant:,.0f} FCFA via {moyen}")
                
            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur sauvegarde: {e}")
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        
        ctk.CTkLabel(btn_frame, text=f"👤 {getattr(self, 'user_role', 'unknown').upper()}", 
                    font=ctk.CTkFont(size=14), text_color="#10b981").pack(side="left", padx=10)
        
        ctk.CTkButton(btn_frame, text="💾 SAUVEGARDER", command=save_changes,
                    fg_color="#10b981", width=250, height=55, font=ctk.CTkFont(size=16, weight="bold"))\
        .pack(side="right", padx=15)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", width=180, height=55).pack(side="right")


    def edit_remboursement000000(self, event):
        """✏️ MODIFIER REMBOURSEMENT - ADMIN/SYSTEM UNIQUEMENT"""
        
        # 🔥 VÉRIFICATION DROITS - Admin/System seulement
        #if not hasattr(self, 'user_role') or self.user_role not in ['admin', 'system']:
            #messagebox.showwarning("🚫", "❌ Droit réservé ADMIN/SYSTEM")
            #return
        if not self.has_droit("remboursements", "modifier"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de modifier un remboursement.")
            return
        
        selection = self.remb_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un remboursement")
            return
        
        item = self.remb_tree.item(selection[0])
        remb_id = item['values'][0]  # ID remboursement
        
        # Charger données remboursement COMPLETES
        try:
            remb_data = self.db.execute_query("""
                SELECT r.id, r.credit_id, r.montant, r.date_paiement, 
                    r.penalites, r.balance_apres, c.solde_restant
                FROM tbremboursements r 
                JOIN tbcredits c ON r.credit_id = c.id 
                WHERE r.id = %s
            """, (remb_id,))
            
            if not remb_data:
                messagebox.showerror("❌", "Remboursement introuvable")
                return
                
            remboursement = remb_data[0]
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur chargement: {e}")
            return
        
        # Fenêtre édition
        window = ctk.CTkToplevel(self.root)
        window.title(f"✏️ Modifier Remb. ID {remb_id}")
        window.geometry("850x950")
        window.attributes('-topmost', True)
        window.resizable(False, False)
        
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text=f"✏️ MODIFIER REMBOURSEMENT ID {remb_id}", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#ef4444").pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # CRÉDIT (readonly - sécurité)
        ctk.CTkLabel(form_grid, text="💳 Crédit", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        try:
            credit_info = self.db.execute_query("""
                SELECT cl.nom_complet, c.type_credit, c.solde_restant
                FROM tbcredits c JOIN tbclient cl ON c.client_id=cl.id 
                WHERE c.id = %s
            """, (remboursement[1],))
            
            if credit_info:
                nom, type_c, solde_actuel = credit_info[0]
                credit_display = f"{nom} | {type_c} | Solde actuel: {float(solde_actuel):,.0f} FCFA"
            else:
                credit_display = "N/A"
                
            ctk.CTkLabel(form_grid, text=credit_display, font=ctk.CTkFont(size=14), 
                        text_color="#6b7280").grid(row=row, column=1, sticky="w", pady=15)
        except:
            ctk.CTkLabel(form_grid, text="❌ Erreur crédit", text_color="red").grid(row=row, column=1, sticky="w")
        row += 1
        
        # MONTANT (MODIFIABLE)
        ctk.CTkLabel(form_grid, text="💵 Montant *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_entry = ctk.CTkEntry(form_grid, width=450, height=45, font=ctk.CTkFont(size=16))
        montant_entry.insert(0, str(remboursement[2]))  # montant actuel
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # DATE
        ctk.CTkLabel(form_grid, text="📅 Date *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        date_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        date_entry.insert(0, remboursement[3].strftime("%Y-%m-%d") if remboursement[3] else "")
        date_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # PÉNALITÉS
        ctk.CTkLabel(form_grid, text="⚠️ Pénalités", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        penalite_entry = ctk.CTkEntry(form_grid, width=450, height=45, font=ctk.CTkFont(size=16))
        penalite_entry.insert(0, str(remboursement[4] or 0))  # pénalités actuelles
        penalite_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # BALANCE APRÈS (calcul live)
        ctk.CTkLabel(form_grid, text="📊 Balance après:", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        balance_label = ctk.CTkLabel(form_grid, text=f"{float(remboursement[6] or 0):,.0f} FCFA", 
                                    font=ctk.CTkFont(size=18, weight="bold"), text_color="#10b981")
        balance_label.grid(row=row, column=1, sticky="w", pady=15)
        row += 1
        
        # Calcul balance live
        def update_balance(*args):
            try:
                montant = float(montant_entry.get().replace(',', '.') or 0)
                solde_actuel = float(credit_info[0][2] if credit_info else 0)
                new_balance = max(0, solde_actuel - montant)
                balance_label.configure(text=f"{new_balance:,.0f} FCFA")
            except:
                pass
        
        montant_entry.bind("<KeyRelease>", update_balance)
        
        def save_changes():
            try:
                montant = float(montant_entry.get().replace(',', '.'))
                if montant <= 0:
                    raise ValueError("Montant doit être > 0")
                
                date_paiement = date_entry.get().strip()
                from datetime import datetime
                datetime.strptime(date_paiement, "%Y-%m-%d")
                
                penalites = float(penalite_entry.get().replace(',', '.') or 0)
                if penalites < 0:
                    raise ValueError("Pénalités ne peuvent pas être négatives")
                
                # Calcul NOUVELLE balance
                solde_actuel = float(credit_info[0][2] if credit_info else 0)
                new_balance = max(0, solde_actuel - montant)
                
                # 🔥 TRANSACTION ATOMIQUE
                # 1. Mettre à jour crédit
                self.db.execute_update("""
                    UPDATE tbcredits SET solde_restant = %s WHERE id = %s
                """, (new_balance, remboursement[1]))
                
                # 2. Mettre à jour remboursement
                self.db.execute_update("""
                    UPDATE tbremboursements SET 
                    montant = %s, date_paiement = %s, penalites = %s, balance_apres = %s
                    WHERE id = %s
                """, (montant, date_paiement, penalites, new_balance, remb_id))
                
                self.load_credits()
                self.load_remboursements()
                window.destroy()
                messagebox.showinfo("✅", f"Remb. {remb_id} modifié!\n{montant:,.0f} FCFA")
                
            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur DB: {e}")
        
        # Boutons ADMIN
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        
        ctk.CTkLabel(btn_frame, text=f"👤 {getattr(self, 'user_role', 'unknown').upper()}", 
                    font=ctk.CTkFont(size=14), text_color="#10b981").pack(side="left")
        
        ctk.CTkButton(btn_frame, text="💾 SAUVEGARDER", command=save_changes,
                    fg_color="#10b981", width=250, height=55, font=ctk.CTkFont(size=16, weight="bold"))\
        .pack(side="right", padx=15)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", width=180, height=55).pack(side="right")

    def remb_details(self, event):
        """Détails remboursement sélectionné"""
        selection = self.remb_tree.selection()
        if selection:
            item = self.remb_tree.item(selection[0])
            remb_id = item['values'][0]
            messagebox.showinfo("ℹ️", f"Remboursement ID: {remb_id}")

    def remb_stats(self):
        """📊 Stats remboursements"""
        try:
            stats = self.db.execute_query("""
                SELECT COUNT(*), SUM(montant), SUM(penalites), AVG(montant)
                FROM tbremboursements
            """)
            if stats:
                total, encaisse, penalites, moyenne = stats[0]
                messagebox.showinfo("📊 Stats", 
                    f"Total: {total}\nEncaissé: {float(encaisse):,.0f} FCFA\n"
                    f"Pénalités: {float(penalites):,.0f} FCFA\nMoyenne: {float(moyenne):,.0f} FCFA")
        except Exception as e:
            messagebox.showerror("❌", f"Erreur stats: {e}")
    
    #===============================================================
    # GESTION Activites
    # ===================================================== 
    def show_activites(self):
        """📈 Dashboard des activités (cards jour + historique complet)"""
        self.clear_content()
        self.update_header("📈 Activités & Transactions")

        today = date.today()

        # ---- 1. FILTRES HAUT (date pour cartes + recherche pour tableau) ----
        top_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 10))
        top_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Date pour les cartes
        ctk.CTkLabel(
            top_frame,
            text="📅 Date (cartes)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 2))

        # DateEntry à la place du CTkEntry
        date_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        date_frame.grid(row=1, column=0, sticky="w", padx=10, pady=(0, 8))

        self.activ_date_entry = DateEntry(
            date_frame,
            width=12,
            date_pattern="yyyy-mm-dd",   # pour avoir directement YYYY-MM-DD
            background="white",
            foreground="black",
            borderwidth=1
        )
        self.activ_date_entry.set_date(today)   # valeur par défaut = aujourd'hui
        self.activ_date_entry.pack(side="left")

        # Bouton MAJ cartes
        ctk.CTkButton(
            top_frame,
            text="🔄 Mettre à jour les cartes",
            height=32,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            command=self.update_activite_cards
        ).grid(row=1, column=1, sticky="ew", padx=10, pady=(0, 8))

        # Recherche (pour filtrer le tableau uniquement)
        ctk.CTkLabel(
            top_frame,
            text="🔍 Recherche (client / compte / type)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=2, sticky="w", padx=10, pady=(8, 2))

        self.activ_search_entry = ctk.CTkEntry(
            top_frame,
            height=32,
            placeholder_text="Nom client, numéro de compte, DÉPÔT, RETRAIT..."
        )
        self.activ_search_entry.grid(row=1, column=2, sticky="ew", padx=10, pady=(0, 8))
        self.activ_search_entry.bind("<KeyRelease>", lambda e: self.load_activites())

        # ---- 2. CARDS JOURNALIÈRES ----
        cards_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, 10))
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Dépôts
        depots_card = ctk.CTkFrame(cards_frame, fg_color="#ecfdf5",
                                corner_radius=16, border_width=1, border_color="#22c55e")
        depots_card.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            depots_card,
            text="🟢 DÉPÔTS (Jour)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#166534"
        ).pack(pady=(10, 2))
        self.card_depots = ctk.CTkLabel(
            depots_card,
            text="0 opérations • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_depots.pack(pady=(0, 12))

        # Retraits
        retraits_card = ctk.CTkFrame(cards_frame, fg_color="#fef2f2",
                                    corner_radius=16, border_width=1, border_color="#ef4444")
        retraits_card.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            retraits_card,
            text="🔴 RETRAITS (Jour)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#b91c1c"
        ).pack(pady=(10, 2))
        self.card_retraits = ctk.CTkLabel(
            retraits_card,
            text="0 opérations • 0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_retraits.pack(pady=(0, 12))

        # Total
        total_card = ctk.CTkFrame(cards_frame, fg_color="#eff6ff",
                                corner_radius=16, border_width=1, border_color="#3b82f6")
        total_card.grid(row=0, column=2, padx=8, pady=8, sticky="nsew")
        ctk.CTkLabel(
            total_card,
            text="📊 VOLUME TOTAL (Jour)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#1d4ed8"
        ).pack(pady=(10, 2))
        self.card_total = ctk.CTkLabel(
            total_card,
            text="0 FCFA",
            font=ctk.CTkFont(size=14)
        )
        self.card_total.pack(pady=(0, 12))

        # ---- 3. BARRE DE RECHERCHE RAPIDE ----
        search_bar = ctk.CTkFrame(self.content_frame, fg_color="#f9fafb")
        search_bar.pack(fill="x", pady=(0, 5))
        search_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            search_bar,
            text="🔎 Filtre rapide:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#111827"
        ).grid(row=0, column=0, sticky="w", padx=10, pady=5)

        self.activ_quick_search = ctk.CTkEntry(
            search_bar,
            height=30,
            placeholder_text="Tapez un client, un compte, un type d'opération..."
        )
        self.activ_quick_search.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        self.activ_quick_search.bind("<KeyRelease>", lambda e: self.filter_activites_tree())

        # ---- 4. TABLEAU DES ACTIVITÉS ----
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=(5, 10))

        columns = ("ID", "Compte", "Client", "Opération", "Montant", "Date", "Description")

        style = ttk.Style()
        style.configure("Activ.Treeview", font=("Segoe UI", 11), rowheight=28)
        style.configure("Activ.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.activite_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=18,
            style="Activ.Treeview"
        )

        for col in columns:
            self.activite_tree.heading(col, text=col)
            width = 120
            if col == "Description":
                width = 260
            elif col == "Montant":
                width = 120
            self.activite_tree.column(col, width=width, anchor="w")
        self.activite_tree.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.activite_tree.yview)
        self.activite_tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        # Charger cartes + historique
        self.update_activite_cards()
        self.load_activites()
    
    def update_activite_cards(self):
        """Met à jour les cartes Dépôts / Retraits / Total pour la date sélectionnée."""
        try:
            # Date au format string YYYY-MM-DD
            if hasattr(self, "activ_date_entry"):
                selected_date = self.activ_date_entry.get()
            else:
                from datetime import date
                selected_date = date.today().strftime("%Y-%m-%d")

            # Exemple de requêtes en utilisant selected_date
            rows_depots = self.db.execute_query(
                """
                SELECT COUNT(*), COALESCE(SUM(montant),0)
                FROM tbactivites
                WHERE type_operation = 'DÉPÔT' AND date_operation = %s
                """,
                (selected_date,)
            )
            rows_retraits = self.db.execute_query(
                """
                SELECT COUNT(*), COALESCE(SUM(montant),0)
                FROM tbactivites
                WHERE type_operation = 'RETRAIT' AND date_operation = %s
                """,
                (selected_date,)
            )

            n_dep, sum_dep = rows_depots[0] if rows_depots else (0, 0)
            n_ret, sum_ret = rows_retraits[0] if rows_retraits else (0, 0)
            total = float(sum_dep or 0) + float(sum_ret or 0)

            if hasattr(self, "card_depots"):
                self.card_depots.configure(
                    text=f"{int(n_dep)} opérations • {float(sum_dep or 0):,.0f} FCFA"
                )
            if hasattr(self, "card_retraits"):
                self.card_retraits.configure(
                    text=f"{int(n_ret)} opérations • {float(sum_ret or 0):,.0f} FCFA"
                )
            if hasattr(self, "card_total"):
                self.card_total.configure(text=f"{total:,.0f} FCFA")

        except Exception as e:
            print("❌ update_activite_cards:", e)

    def load_activites(self):
        """Charge l'historique des activités.
        - Par défaut: toutes dates (limite 1000)
        - Si self.activ_search_entry non vide: filtre par client / compte / type
        """
        if not hasattr(self, "activite_tree"):
            return

        for item in self.activite_tree.get_children():
            self.activite_tree.delete(item)

        search_filter = self.activ_search_entry.get().strip() if hasattr(self, "activ_search_entry") else ""

        params = []
        where_clauses = []

        if search_filter:
            where_clauses.append("""
                (co.numero_compte LIKE %s
                OR cl.nom_complet LIKE %s
                OR a.type_operation LIKE %s)
            """)
            like = f"%{search_filter}%"
            params.extend([like, like, like])

        where_sql = " AND ".join(where_clauses)
        if where_sql:
            where_sql = "WHERE " + where_sql

        try:
            rows = self.db.execute_query(f"""
                SELECT a.id,
                    co.numero_compte,
                    cl.nom_complet,
                    a.type_operation,
                    a.montant,
                    a.date_operation,
                    a.description
                FROM tbactivites a
                JOIN tbcomptes co ON a.compte_id = co.id
                JOIN tbclient  cl ON co.client_id = cl.id
                {where_sql}
                ORDER BY a.date_operation DESC
                LIMIT 1000
            """, tuple(params))

            for row in rows:
                id_act, num_compte, nom_client, type_op, montant, date_op, desc = row

                if type_op == "DÉPÔT":
                    montant_fmt = f"+{float(montant or 0):,.0f} FCFA"
                elif type_op == "RETRAIT":
                    montant_fmt = f"-{float(montant or 0):,.0f} FCFA"
                else:
                    montant_fmt = f"{float(montant or 0):,.0f} FCFA"

                date_fmt = date_op.strftime("%d/%m/%Y %H:%M") if date_op else "N/A"
                description = desc[:60] + "..." if desc and len(desc) > 60 else (desc or "N/A")

                formatted_row = (
                    id_act,
                    num_compte or "N/A",
                    nom_client or "N/A",
                    type_op or "N/A",
                    montant_fmt,
                    date_fmt,
                    description
                )
                self.activite_tree.insert("", "end", values=formatted_row)

            print(f"✅ {len(rows)} activités chargées")
        except Exception as e:
            print(f"❌ Erreur load_activites:", e)
            messagebox.showerror("Erreur", "Impossible de charger les activités")

    def reset_activites_filters(self):
        from datetime import date
        self.activ_date_entry.delete(0, "end")
        self.activ_date_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        self.activ_search_entry.delete(0, "end")
        self.activ_quick_search.delete(0, "end")
        self.load_activites()

    def filter_activites_tree(self):
        """Filtre rapide sur le Treeview côté client (texte tapé)"""
        if not hasattr(self, "activite_tree"):
            return
        query = self.activ_quick_search.get().strip().lower()
        # Remettre les données depuis la DB pour un vrai filtre, ou ici simple refiltrage:
        # pour rester simple, on relance load_activites avec le texte dans activ_search_entry
        self.activ_search_entry.delete(0, "end")
        self.activ_search_entry.insert(0, query)
        self.load_activites()

    
    #===============================================================
    # GESTION Investissements
    # ===================================================== 
    def show_investissements(self):
        """💰 Gestion investissements – vue dashboard"""
        self.clear_content()
        self.update_header("💰 Gestion investissements")

        ctk.CTkLabel(
            self.content_frame,
            text="💰 GESTION DES INVESTISSEMENTS",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#111827"
        ).pack(pady=(10, 5))

        # 🔹 Bouton "Nouvel investissement" juste sous le titre
        top_btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        top_btn_frame.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkButton(
            top_btn_frame,
            text="➕ Nouvel investissement",
            command=self.add_investissement,
            width=220,
            height=40,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            top_btn_frame,
            text="✏️ Modifier l'investissement",
            command=self.edit_investissement,
            width=230,
            height=40,
            fg_color="#0ea5e9",
            hover_color="#0369a1",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left", padx=5)

        # ====== Ligne de cartes KPI ======
        stats_frame = ctk.CTkFrame(self.content_frame)
        stats_frame.pack(fill="x", pady=10, padx=20)
        stats_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Récup stats globales
        total_rows = self.db.execute_query("SELECT COUNT(*), COALESCE(SUM(montant),0) FROM tbinvestissements")
        nb_invest = total_rows[0][0] if total_rows else 0
        total_montant = float(total_rows[0][1]) if total_rows else 0.0

        # Top investisseur (par montant total)
        top_client_rows = self.db.execute_query("""
            SELECT cl.nom_complet, SUM(i.montant) AS total
            FROM tbinvestissements i
            JOIN tbclient cl ON cl.id = i.client_id
            GROUP BY i.client_id
            ORDER BY total DESC
            LIMIT 1
        """)
        top_client = top_client_rows[0][0] if top_client_rows else "N/A"
        top_client_total = float(top_client_rows[0][1]) if top_client_rows else 0.0

        # Montant moyen par investissement
        avg_rows = self.db.execute_query("SELECT COALESCE(AVG(montant),0) FROM tbinvestissements")
        avg_montant = float(avg_rows[0][0]) if avg_rows else 0.0

        # Petites cartes élégantes
        def stat_card(parent, col, title, value, subtitle, color):
            card = ctk.CTkFrame(parent, fg_color=color, corner_radius=12)
            card.grid(row=0, column=col, padx=8, pady=5, sticky="nsew")
            card.grid_propagate(False)
            card.configure(height=90)

            ctk.CTkLabel(
                card, text=title,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="white"
            ).pack(anchor="w", padx=15, pady=(10, 0))

            ctk.CTkLabel(
                card, text=value,
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color="white"
            ).pack(anchor="w", padx=15, pady=(2, 0))

            if subtitle:
                ctk.CTkLabel(
                    card, text=subtitle,
                    font=ctk.CTkFont(size=11),
                    text_color="#e5e7eb"
                ).pack(anchor="w", padx=15, pady=(0, 8))

        stat_card(
            stats_frame, 0,
            "Nombre d'investissements",
            f"{nb_invest}",
            "Tous statuts confondus",
            "#2563eb"
        )
        stat_card(
            stats_frame, 1,
            "Montant total investi",
            f"{total_montant:,.2f} €",
            "Encours cumulé",
            "#16a34a"
        )
        stat_card(
            stats_frame, 2,
            "Top investisseur",
            top_client,
            f"{top_client_total:,.2f} €",
            "#7c3aed"
        )

        # ====== Zone filtres / recherche ======
        filters_frame = ctk.CTkFrame(self.content_frame)
        filters_frame.pack(fill="x", padx=20, pady=(5, 5))
        filters_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(filters_frame, text="🔎 Rechercher client",
                    font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=(5, 5), pady=(5, 0)
        )
        self.search_invest_entry = ctk.CTkEntry(
            filters_frame, placeholder_text="Nom du client...",
            height=32
        )
        self.search_invest_entry.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        self.search_invest_entry.bind("<KeyRelease>", lambda e: self.load_investissements())

        # Filtre activité
        ctk.CTkLabel(filters_frame, text="💼 Activité",
                    font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=1, sticky="w", padx=(5, 5), pady=(5, 0)
        )
        self.filter_activite_combo = ctk.CTkComboBox(
            filters_frame,
            values=["Toutes", "Immobilier", "Actions", "Obligations",
                    "Startups", "Cryptomonnaies", "Matériel", "Autres"],
            state="readonly", height=32
        )
        self.filter_activite_combo.set("Toutes")
        self.filter_activite_combo.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.filter_activite_combo.bind("<<ComboboxSelected>>", lambda e: self.load_investissements())

        # Filtre statut
        ctk.CTkLabel(filters_frame, text="📌 Statut",
                    font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=2, sticky="w", padx=(5, 5), pady=(5, 0)
        )
        self.filter_statut_combo = ctk.CTkComboBox(
            filters_frame,
            values=["Tous", "En cours", "Clos", "Annulé"],
            state="readonly", height=32
        )
        self.filter_statut_combo.set("Tous")
        self.filter_statut_combo.grid(row=1, column=2, sticky="ew", padx=5, pady=5)
        self.filter_statut_combo.bind("<<ComboboxSelected>>", lambda e: self.load_investissements())

        # Bouton reset filtres
        ctk.CTkButton(
            filters_frame, text="♻️ Réinitialiser",
            command=self.reset_invest_filters,
            height=32, fg_color="#6b7280"
        ).grid(row=1, column=3, sticky="e", padx=5, pady=5)

        # ====== Tableau des investissements ======
        columns = ("ID", "Client", "Activité", "Montant", "Risque",
                "Horizon", "Statut", "Date")
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        self.invest_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        for col in columns:
            self.invest_tree.heading(col, text=col)
            self.invest_tree.column(col, width=120)
        self.invest_tree.pack(side="left", fill="both", expand=True)

        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.invest_tree.yview)
        self.invest_tree.configure(yscrollcommand=v_scroll.set)
        v_scroll.pack(side="right", fill="y")

        self.load_investissements()

    def reset_invest_filters(self):
        self.search_invest_entry.delete(0, "end")
        self.filter_activite_combo.set("Toutes")
        self.filter_statut_combo.set("Tous")
        self.load_investissements()

    def load_investissements(self):
        """✅ Charge investissements avec filtres (client, activité, statut)"""
        if not hasattr(self, "invest_tree"):
            return

        for item in self.invest_tree.get_children():
            self.invest_tree.delete(item)

        try:
            # Récup critères
            search_text = ""
            if hasattr(self, "search_invest_entry"):
                search_text = self.search_invest_entry.get().strip()

            activite_filter = ""
            if hasattr(self, "filter_activite_combo"):
                activite_filter = self.filter_activite_combo.get()

            statut_filter = ""
            if hasattr(self, "filter_statut_combo"):
                statut_filter = self.filter_statut_combo.get()

            # Construction dynamique du WHERE
            where_clauses = []
            params = []

            if search_text:
                where_clauses.append("cl.nom_complet LIKE %s")
                params.append(f"%{search_text}%")

            if activite_filter and activite_filter != "Toutes":
                where_clauses.append("i.activite = %s")
                params.append(activite_filter)

            if statut_filter and statut_filter != "Tous":
                where_clauses.append("i.statut = %s")
                params.append(statut_filter)

            where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

            query = f"""
                SELECT i.id,
                    cl.nom_complet,
                    i.activite,
                    i.montant,
                    i.risque,
                    i.horizon,
                    i.statut,
                    i.date_invest
                FROM tbinvestissements i
                JOIN tbclient cl ON i.client_id = cl.id
                {where_sql}
                ORDER BY i.date_invest DESC, i.id DESC
            """

            rows = self.db.execute_query(query, params)

            for row in rows:
                montant_fmt = f"{float(row[3]):,.2f} €" if row[3] else "0 €"
                risque = row[4] or "N/A"
                horizon = row[5] or "N/A"
                statut = row[6] or "En cours"
                date_fmt = row[7].strftime("%d/%m/%Y") if row[7] else "N/A"

                formatted = (
                    row[0],
                    row[1] or "N/A",
                    row[2] or "N/A",
                    montant_fmt,
                    risque,
                    horizon,
                    statut,
                    date_fmt,
                )
                self.invest_tree.insert("", "end", values=formatted)

            print(f"✅ {len(rows)} investissements chargés (filtres appliqués)")

        except Exception as e:
            print(f"❌ Erreur load_investissements: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les investissements")

    def add_investissement(self):
        """💰 Nouvel investissement complet avec DateEntry"""
        if not self.has_droit("investissements", "creer"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit d'ajouter un investissement.")
            return

        window = ctk.CTkToplevel(self.root)
        window.title("💰 Nouvel Investissement")
        w, h = 650, 750
        window.geometry(f"{w}x{h}")
        window.attributes("-topmost", True)
        window.resizable(False, False)

        # ✅ Centrer la fenêtre
        window.update_idletasks()
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = int((screen_width - w) / 2)
        y = int((screen_height - h) / 2)
        window.geometry(f"{w}x{h}+{x}+{y}")

        vcmd_float = (self.root.register(self._validate_float), "%P")

        # ===== Layout principal : formulaire scrollable + barre de boutons fixe =====
        root_frame = ctk.CTkFrame(window)
        root_frame.pack(fill="both", expand=True)

        form_frame = ctk.CTkScrollableFrame(root_frame)
        form_frame.pack(fill="both", expand=True, padx=30, pady=(20, 10))
        form_frame.grid_columnconfigure(1, weight=1)

        buttons_bar = ctk.CTkFrame(root_frame)
        buttons_bar.pack(fill="x", padx=30, pady=(0, 20))
        buttons_bar.grid_columnconfigure((0, 1), weight=1)

        # ====== Clients ======
        try:
            clients_data = self.db.execute_query(
                "SELECT id, nom_complet FROM tbclient ORDER BY nom_complet"
            )
            clients = {row[1].strip(): row[0] for row in clients_data if row[1] and row[1].strip()}
        except Exception as e:
            print(f"Erreur clients: {e}")
            clients = {}

        ctk.CTkLabel(form_frame, text="👤 Client *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, sticky="w", pady=10, padx=10
        )
        if clients:
            client_combo = ctk.CTkComboBox(
                form_frame, values=list(clients.keys()),
                width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
            )
            client_combo.set(list(clients.keys())[0])
        else:
            client_combo = ctk.CTkEntry(
                form_frame, width=400, height=40,
                placeholder_text="Aucun client disponible", state="disabled"
            )
            ctk.CTkLabel(
                form_frame, text="❌ Créez des clients d'abord",
                text_color="red", font=ctk.CTkFont(size=12)
            ).grid(row=0, column=1, sticky="w", pady=(0, 5))
        client_combo.grid(row=0, column=1, sticky="ew", pady=10)

        # ====== Activité ======
        activities_list = ["Immobilier", "Actions", "Obligations",
                        "Startups", "Cryptomonnaies", "Matériel", "Autres"]
        ctk.CTkLabel(form_frame, text="💼 Activité *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=1, column=0, sticky="w", pady=10, padx=10
        )
        activite_combo = ctk.CTkComboBox(
            form_frame, values=activities_list,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        activite_combo.set(activities_list[0])
        activite_combo.grid(row=1, column=1, sticky="ew", pady=10)

        # ====== Type d'investissement ======
        types_invest = ["Versement unique", "Versements réguliers", "Réinvestissement"]
        ctk.CTkLabel(form_frame, text="📂 Type d'investissement *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=2, column=0, sticky="w", pady=10, padx=10
        )
        type_combo = ctk.CTkComboBox(
            form_frame, values=types_invest,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        type_combo.set(types_invest[0])
        type_combo.grid(row=2, column=1, sticky="ew", pady=10)

        # ====== Montant ======
        ctk.CTkLabel(form_frame, text="💰 Montant (€) *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=3, column=0, sticky="w", pady=10, padx=10
        )
        montant_entry = ctk.CTkEntry(
            form_frame,
            width=400,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="ex: 15000.00",
            validate="key",
            validatecommand=vcmd_float,   # 🔒 chiffres + ,/. uniquement
        )
        montant_entry.grid(row=3, column=1, sticky="ew", pady=10)

        # ====== Risque ======
        risques = ["Faible", "Moyen", "Élevé"]
        ctk.CTkLabel(form_frame, text="⚠️ Niveau de risque *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=4, column=0, sticky="w", pady=10, padx=10
        )
        risque_combo = ctk.CTkComboBox(
            form_frame, values=risques,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        risque_combo.set("Moyen")
        risque_combo.grid(row=4, column=1, sticky="ew", pady=10)

        # ====== Horizon ======
        horizons = ["Court", "Moyen", "Long"]
        ctk.CTkLabel(form_frame, text="⏳ Horizon *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=5, column=0, sticky="w", pady=10, padx=10
        )
        horizon_combo = ctk.CTkComboBox(
            form_frame, values=horizons,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        horizon_combo.set("Moyen")
        horizon_combo.grid(row=5, column=1, sticky="ew", pady=10)

        # ====== Rendement attendu ======
        ctk.CTkLabel(form_frame, text="📈 Rendement attendu (%)",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=6, column=0, sticky="w", pady=10, padx=10
        )
        rendement_entry = ctk.CTkEntry(
            form_frame,
            width=400,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="ex: 5.00",
            validate="key",
            validatecommand=vcmd_float,   # même validation décimale
        )
        rendement_entry.grid(row=6, column=1, sticky="ew", pady=10)

        # ====== Dates avec DateEntry (format ISO) ======
        from datetime import date, datetime

        ctk.CTkLabel(form_frame, text="📅 Date d'investissement *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=7, column=0, sticky="w", pady=10, padx=10
        )

        invest_date_var = tk.StringVar()
        invest_date_var.set(date.today().strftime("%Y-%m-%d"))

        date_entry = DateEntry(
            form_frame,
            textvariable=invest_date_var,
            date_pattern="y-mm-dd",   # 2025-12-17
            year=date.today().year,
            month=date.today().month,
            day=date.today().day,
            background="white",
            foreground="black",
            borderwidth=1,
        )
        date_entry.grid(row=7, column=1, sticky="ew", pady=10)

        ctk.CTkLabel(form_frame, text="📅 Date fin prévue",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=8, column=0, sticky="w", pady=10, padx=10
        )

        invest_date_fin_var = tk.StringVar()
        date_fin_entry = DateEntry(
            form_frame,
            textvariable=invest_date_fin_var,
            date_pattern="y-mm-dd",
            background="white",
            foreground="black",
            borderwidth=1,
        )
        date_fin_entry.grid(row=8, column=1, sticky="ew", pady=10)

        # ====== Commentaire ======
        ctk.CTkLabel(form_frame, text="📝 Commentaire",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=9, column=0, sticky="nw", pady=10, padx=10
        )
        commentaire_text = ctk.CTkTextbox(form_frame, height=80)
        commentaire_text.grid(row=9, column=1, sticky="ew", pady=10)

        # ====== Boutons (barre fixe) ======
        def save_invest():
            try:
                if not clients:
                    raise ValueError("Aucun client disponible")

                client_name = client_combo.get()
                if not client_name or client_name not in clients:
                    raise ValueError("Sélectionnez un client valide")
                client_id = clients[client_name]

                activite = activite_combo.get().strip()
                if not activite:
                    raise ValueError("Sélectionnez une activité")

                type_invest = type_combo.get().strip()
                if not type_invest:
                    raise ValueError("Sélectionnez un type d'investissement")

                montant_str = montant_entry.get().replace(",", ".").strip()
                if not montant_str:
                    raise ValueError("Entrez un montant")
                montant = float(montant_str)
                if montant <= 0:
                    raise ValueError("Le montant doit être supérieur à zéro")

                risque = risque_combo.get()
                horizon = horizon_combo.get()

                rendement_val = rendement_entry.get().replace(",", ".").strip()
                rendement_attendu = float(rendement_val) if rendement_val else None

                date_invest = invest_date_var.get().strip()
                datetime.strptime(date_invest, "%Y-%m-%d")  # validation format

                date_fin = invest_date_fin_var.get().strip() or None
                if date_fin:
                    datetime.strptime(date_fin, "%Y-%m-%d")

                commentaire = commentaire_text.get("1.0", "end").strip() or None

                self.db.execute_update("""
                    INSERT INTO tbinvestissements
                    (client_id, activite, type_invest, montant, risque,
                    rendement_attendu, horizon, statut, date_invest, date_fin_prevue, commentaire)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'En cours', %s, %s, %s)
                """, (
                    client_id, activite, type_invest, montant, risque,
                    rendement_attendu, horizon, date_invest, date_fin, commentaire
                ))

                self.load_investissements()
                window.destroy()

            except ValueError as ve:
                messagebox.showerror("❌ Valeurs invalides", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur DB: {e}")

        ctk.CTkButton(
            buttons_bar, text="❌ Annuler", command=window.destroy,
            fg_color="gray", height=45, font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        ctk.CTkButton(
            buttons_bar, text="💾 Enregistrer", command=save_invest,
            fg_color="#8b5cf6", height=45, font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=1, sticky="e", padx=5, pady=5)
    
    def edit_investissement(self):
        """✏️ Modifier un investissement existant (via sélection du tableau)"""
        if not self.has_droit("investissements", "modifier"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit de modifier un investissement.")
            return

        # Récupérer la sélection dans le Treeview
        if not hasattr(self, "invest_tree"):
            messagebox.showwarning("⚠️", "Tableau des investissements non disponible.")
            return

        selection = self.invest_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un investissement dans la liste.")
            return

        item_id = selection[0]
        values = self.invest_tree.item(item_id, "values")
        invest_id = values[0]  # colonne "ID"

        # Charger les données complètes depuis la DB
        try:
            row = self.db.execute_query("""
                SELECT 
                    i.client_id,
                    cl.nom_complet,
                    i.activite,
                    i.type_invest,
                    i.montant,
                    i.risque,
                    i.rendement_attendu,
                    i.horizon,
                    i.date_invest,
                    i.date_fin_prevue,
                    i.commentaire
                FROM tbinvestissements i
                JOIN tbclient cl ON cl.id = i.client_id
                WHERE i.id = %s
            """, (invest_id,))
            if not row:
                messagebox.showerror("❌", "Investissement introuvable.")
                return
            data = row[0]
        except Exception as e:
            messagebox.showerror("❌", f"Erreur de chargement: {e}")
            return

        # Ouvrir la fenêtre modale (même design que add_investissement)
        window = ctk.CTkToplevel(self.root)
        window.title(f"✏️ Modifier Investissement #{invest_id}")
        w, h = 650, 750
        window.geometry(f"{w}x{h}")
        window.attributes("-topmost", True)
        window.resizable(False, False)

        window.update_idletasks()
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = int((screen_width - w) / 2)
        y = int((screen_height - h) / 2)
        window.geometry(f"{w}x{h}+{x}+{y}")

        root_frame = ctk.CTkFrame(window)
        root_frame.pack(fill="both", expand=True)

        form_frame = ctk.CTkScrollableFrame(root_frame)
        form_frame.pack(fill="both", expand=True, padx=30, pady=(20, 10))
        form_frame.grid_columnconfigure(1, weight=1)

        buttons_bar = ctk.CTkFrame(root_frame)
        buttons_bar.pack(fill="x", padx=30, pady=(0, 20))
        buttons_bar.grid_columnconfigure((0, 1), weight=1)

        # ====== Clients ======
        try:
            clients_data = self.db.execute_query(
                "SELECT id, nom_complet FROM tbclient ORDER BY nom_complet"
            )
            clients = {row[1].strip(): row[0] for row in clients_data if row[1] and row[1].strip()}
        except Exception as e:
            print(f"Erreur clients: {e}")
            clients = {}

        ctk.CTkLabel(form_frame, text="👤 Client *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, sticky="w", pady=10, padx=10
        )

        client_combo = ctk.CTkComboBox(
            form_frame, values=list(clients.keys()),
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        # Pré-sélectionner le client
        current_client_name = data[1] or ""
        if current_client_name in clients:
            client_combo.set(current_client_name)
        elif clients:
            client_combo.set(list(clients.keys())[0])
        client_combo.grid(row=0, column=1, sticky="ew", pady=10)

        # ====== Activité ======
        activities_list = ["Immobilier", "Actions", "Obligations",
                        "Startups", "Cryptomonnaies", "Matériel", "Autres"]
        ctk.CTkLabel(form_frame, text="💼 Activité *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=1, column=0, sticky="w", pady=10, padx=10
        )
        activite_combo = ctk.CTkComboBox(
            form_frame, values=activities_list,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        activite_combo.set(data[2] if data[2] in activities_list else activities_list[0])
        activite_combo.grid(row=1, column=1, sticky="ew", pady=10)

        # ====== Type d'investissement ======
        types_invest = ["Versement unique", "Versements réguliers", "Réinvestissement"]
        ctk.CTkLabel(form_frame, text="📂 Type d'investissement *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=2, column=0, sticky="w", pady=10, padx=10
        )
        type_combo = ctk.CTkComboBox(
            form_frame, values=types_invest,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        type_combo.set(data[3] if data[3] in types_invest else types_invest[0])
        type_combo.grid(row=2, column=1, sticky="ew", pady=10)

        # ====== Montant ======
        ctk.CTkLabel(form_frame, text="💰 Montant (€) *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=3, column=0, sticky="w", pady=10, padx=10
        )
        montant_entry = ctk.CTkEntry(
            form_frame, width=400, height=40,
            font=ctk.CTkFont(size=14)
        )
        montant_entry.insert(0, f"{float(data[4] or 0):.2f}")
        montant_entry.grid(row=3, column=1, sticky="ew", pady=10)

        # ====== Risque ======
        risques = ["Faible", "Moyen", "Élevé"]
        ctk.CTkLabel(form_frame, text="⚠️ Niveau de risque *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=4, column=0, sticky="w", pady=10, padx=10
        )
        risque_combo = ctk.CTkComboBox(
            form_frame, values=risques,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        risque_combo.set(data[5] if data[5] in risques else "Moyen")
        risque_combo.grid(row=4, column=1, sticky="ew", pady=10)

        # ====== Horizon ======
        horizons = ["Court", "Moyen", "Long"]
        ctk.CTkLabel(form_frame, text="⏳ Horizon *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=5, column=0, sticky="w", pady=10, padx=10
        )
        horizon_combo = ctk.CTkComboBox(
            form_frame, values=horizons,
            width=400, height=40, state="readonly", font=ctk.CTkFont(size=14)
        )
        horizon_combo.set(data[7] if data[7] in horizons else "Moyen")
        horizon_combo.grid(row=5, column=1, sticky="ew", pady=10)

        # ====== Rendement attendu ======
        ctk.CTkLabel(form_frame, text="📈 Rendement attendu (%)",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=6, column=0, sticky="w", pady=10, padx=10
        )
        rendement_entry = ctk.CTkEntry(
            form_frame, width=400, height=40,
            font=ctk.CTkFont(size=14)
        )
        if data[6] is not None:
            rendement_entry.insert(0, f"{float(data[6]):.2f}")
        rendement_entry.grid(row=6, column=1, sticky="ew", pady=10)

        # ====== Dates ======
        from datetime import datetime

        ctk.CTkLabel(form_frame, text="📅 Date d'investissement *",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=7, column=0, sticky="w", pady=10, padx=10
        )

        invest_date_var = tk.StringVar()
        invest_date_var.set(data[8].strftime("%Y-%m-%d") if data[8] else "")

        date_entry = DateEntry(
            form_frame,
            textvariable=invest_date_var,
            date_pattern="y-mm-dd",
            background="white",
            foreground="black",
            borderwidth=1,
        )
        # Pré-remplir avec set_date si valeur
        if data[8]:
            date_entry.set_date(data[8])
        date_entry.grid(row=7, column=1, sticky="ew", pady=10)

        ctk.CTkLabel(form_frame, text="📅 Date fin prévue",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=8, column=0, sticky="w", pady=10, padx=10
        )

        invest_date_fin_var = tk.StringVar()
        if data[9]:
            invest_date_fin_var.set(data[9].strftime("%Y-%m-%d"))

        date_fin_entry = DateEntry(
            form_frame,
            textvariable=invest_date_fin_var,
            date_pattern="y-mm-dd",
            background="white",
            foreground="black",
            borderwidth=1,
        )
        if data[9]:
            date_fin_entry.set_date(data[9])
        date_fin_entry.grid(row=8, column=1, sticky="ew", pady=10)

        # ====== Commentaire ======
        ctk.CTkLabel(form_frame, text="📝 Commentaire",
                    font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=9, column=0, sticky="nw", pady=10, padx=10
        )
        commentaire_text = ctk.CTkTextbox(form_frame, height=80)
        if data[10]:
            commentaire_text.insert("1.0", data[10])
        commentaire_text.grid(row=9, column=1, sticky="ew", pady=10)

        # ====== Boutons (UPDATE) ======
        def update_invest():
            try:
                if not clients:
                    raise ValueError("Aucun client disponible")

                client_name = client_combo.get()
                if not client_name or client_name not in clients:
                    raise ValueError("Sélectionnez un client valide")
                client_id = clients[client_name]

                activite = activite_combo.get().strip()
                if not activite:
                    raise ValueError("Sélectionnez une activité")

                type_invest = type_combo.get().strip()
                if not type_invest:
                    raise ValueError("Sélectionnez un type d'investissement")

                montant_str = montant_entry.get().replace(",", ".").strip()
                if not montant_str:
                    raise ValueError("Entrez un montant")
                montant = float(montant_str)
                if montant <= 0:
                    raise ValueError("Le montant doit être supérieur à zéro")

                risque = risque_combo.get()
                horizon = horizon_combo.get()

                rendement_val = rendement_entry.get().replace(",", ".").strip()
                rendement_attendu = float(rendement_val) if rendement_val else None

                date_invest = invest_date_var.get().strip()
                datetime.strptime(date_invest, "%Y-%m-%d")

                date_fin = invest_date_fin_var.get().strip() or None
                if date_fin:
                    datetime.strptime(date_fin, "%Y-%m-%d")

                commentaire = commentaire_text.get("1.0", "end").strip() or None

                self.db.execute_update("""
                    UPDATE tbinvestissements
                    SET client_id=%s, activite=%s, type_invest=%s,
                        montant=%s, risque=%s, rendement_attendu=%s,
                        horizon=%s, date_invest=%s, date_fin_prevue=%s,
                        commentaire=%s
                    WHERE id=%s
                """, (
                    client_id, activite, type_invest, montant, risque,
                    rendement_attendu, horizon, date_invest, date_fin,
                    commentaire, invest_id
                ))

                self.load_investissements()
                window.destroy()

            except ValueError as ve:
                messagebox.showerror("❌ Valeurs invalides", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur DB: {e}")

        ctk.CTkButton(
            buttons_bar, text="❌ Annuler", command=window.destroy,
            fg_color="gray", height=45,
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        ctk.CTkButton(
            buttons_bar, text="💾 Mettre à jour", command=update_invest,
            fg_color="#0ea5e9", height=45,
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=1, sticky="e", padx=5, pady=5)
    
    #===============================================================
    # GESTION Rapport
    # ===================================================== 

    def show_reports(self):
        """📊 RAPPORTS PROFESSIONNELS - FILTRES + EXPORT CSV/PDF/EXCEL"""
        if not self.has_droit("rapports", "afficher"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit d'afficher des rapports.")
            return
        self.clear_content()
        self.update_header("📊 Rapports & Analyses")

        # Titre principal
        ctk.CTkLabel(
            self.content_frame,
            text="📊 RAPPORTS ET ANALYSES",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1e40af"
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            self.content_frame,
            text="Générez, filtrez et exportez vos rapports professionnels",
            font=ctk.CTkFont(size=16),
            text_color="#64748b"
        ).pack(pady=(0, 20))

        # =====================================================
        # FILTRES & SÉLECTION
        # =====================================================
        filter_frame = ctk.CTkFrame(self.content_frame)
        filter_frame.pack(fill="x", padx=20, pady=(0, 15))
        filter_frame.grid_columnconfigure(0, weight=1)

        # Ligne 1: Type rapport + Période + bouton
        row1 = ctk.CTkFrame(filter_frame)
        row1.pack(fill="x", pady=10)

        # Type de rapport
        ctk.CTkLabel(
            row1,
            text="📋 Type de rapport:",
            font=ctk.CTkFont(weight="bold")
        ).pack(side="left", padx=(20, 10))

        self.report_type = ctk.CTkComboBox(
            row1,
            values=[
                "👥 Clients",
                "🏦 Comptes",
                "💳 Crédits",
                "💸 Remboursements",
                "💰 Investissements",
                "📈 Activités",
                "📊 Synthèse Mensuelle",
            ],
            state="readonly",
            width=220,
        )
        self.report_type.set("👥 Clients")
        self.report_type.pack(side="left", padx=10)

        # Période
        ctk.CTkLabel(
            row1,
            text="📅 Période:",
            font=ctk.CTkFont(weight="bold")
        ).pack(side="left", padx=(30, 10))

        self.period_combo = ctk.CTkComboBox(
            row1,
            values=["Aujourd'hui", "Semaine", "Mois", "Année", "Tout"],
            state="readonly",
            width=150,
        )
        self.period_combo.set("Mois")
        self.period_combo.pack(side="left", padx=10)

        # Bouton Générer
        ctk.CTkButton(
            row1,
            text="🔍 Générer",
            command=self.generate_report,
            fg_color="#10b981",
            hover_color="#059669",
            width=120,
            height=40,
        ).pack(side="right", padx=20)

        # Ligne 2: Critères avancés (Statut, Montant min/max, Client ID)
        row2 = ctk.CTkFrame(filter_frame)
        row2.pack(fill="x", pady=5)

        self.report_filters = {}

        labels = ["Statut", "Montant min", "Montant max", "Client ID"]
        for i, label in enumerate(labels):
            ctk.CTkLabel(
                row2,
                text=f"{label}:",
                font=ctk.CTkFont(size=13)
            ).grid(row=0, column=i * 2, padx=10, pady=8, sticky="e")

            if label == "Statut":
                combo = ctk.CTkComboBox(
                    row2,
                    values=["Tous", "Actif", "Inactif", "En cours", "Remboursé", "Pénalité"],
                    width=130,
                    state="readonly",
                )
                combo.set("Tous")
                combo.grid(row=0, column=i * 2 + 1, padx=5, pady=8)
                self.report_filters[label.lower()] = combo
            else:
                entry = ctk.CTkEntry(
                    row2,
                    width=130,
                    placeholder_text="0"
                )
                entry.grid(row=0, column=i * 2 + 1, padx=5, pady=8)
                self.report_filters[label.lower()] = entry

        # =====================================================
        # PRÉVISUALISATION + KPI
        # =====================================================
        preview_frame = ctk.CTkFrame(self.content_frame)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=15)

        # Résumé KPI
        self.report_kpi_label = ctk.CTkLabel(
            preview_frame,
            text="Aucun rapport généré.",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#4b5563",
            anchor="w",
            justify="left",
        )
        self.report_kpi_label.pack(fill="x", pady=(10, 5), padx=10)

        ctk.CTkLabel(
            preview_frame,
            text="👀 Prévisualisation",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(0, 10))

        # Tableau scrollable
        table_container = ctk.CTkFrame(preview_frame)
        table_container.pack(fill="both", expand=True, pady=5)

        # Treeview avec scrollbars
        self.report_tree = ttk.Treeview(
            table_container,
            columns=("ID", "Nom", "Date", "Montant", "Statut"),
            show="headings",
            height=12,
        )

        for col in ("ID", "Nom", "Date", "Montant", "Statut"):
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=130, anchor="center")

        v_scroll = ttk.Scrollbar(table_container, orient="vertical", command=self.report_tree.yview)
        h_scroll = ttk.Scrollbar(table_container, orient="horizontal", command=self.report_tree.xview)
        self.report_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.report_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        # =====================================================
        # BOUTONS EXPORT
        # =====================================================
        export_frame = ctk.CTkFrame(self.content_frame)
        export_frame.pack(fill="x", padx=20, pady=15)

        for text, cmd in [
            ("📊 Aperçu", self.print_report_preview),
            ("💾 CSV", self.export_csv),
            ("📄 PDF", self.export_pdf),
            ("📈 Excel", self.export_excel),
        ]:
            ctk.CTkButton(
                export_frame,
                text=text,
                command=cmd,
                width=150,
                height=45,
                fg_color="#3b82f6",
                hover_color="#2563eb",
            ).pack(side="left", padx=8)

    def generate_report(self):
        """🔍 RAPPORTS COMPLETS - Filtres pro + KPI en-tête."""
        # Type et période
        report_label_full = self.report_type.get()
        report_type = report_label_full.replace("👥 ", "").replace("🏦 ", "").replace("💳 ", "") \
                                    .replace("💸 ", "").replace("💰 ", "").replace("📈 ", "") \
                                    .replace("📊 ", "")
        period = self.period_combo.get()

        # Filtres
        try:
            statut_filter = self.report_filters["statut"].get()
            montant_min = float(self.report_filters["montant min"].get() or 0)
            montant_max = float(self.report_filters["montant max"].get() or 999999999)
            client_id_filter = self.report_filters["client id"].get().strip() or None
        except Exception:
            statut_filter = "Tous"
            montant_min = 0
            montant_max = 999999999
            client_id_filter = None

        # Requêtes SQL (adapter aux noms réels de tes tables/colonnes)
        queries = {
            "Clients": """
                SELECT c.id,
                    c.nom_complet,
                    c.date_naissance,
                    COALESCE(c.salaire_mensuel, 0) AS montant,
                    c.etat_civil
                FROM tbclient c
                WHERE 1=1
            """,
            "Comptes": """
                SELECT c.id,
                    c.numero_compte,
                    c.date_ouverture,
                    COALESCE(c.solde, 0) AS montant,
                    CASE WHEN COALESCE(c.est_bloque,0) = 1 THEN '🔒 Bloqué' ELSE '🔓 Actif' END AS statut
                FROM tbcomptes c
                WHERE 1=1
            """,
            "Crédits": """
                SELECT cr.id,
                    cl.nom_complet AS client,
                    cr.date_debut,
                    COALESCE(cr.solde_restant, 0) AS montant,
                    CASE WHEN COALESCE(cr.solde_restant,0) = 0 THEN '✅ Remboursé' ELSE '⏳ En cours' END AS statut
                FROM tbcredits cr
                JOIN tbclient cl ON cr.client_id = cl.id
                WHERE 1=1
            """,
            "Remboursements": """
                SELECT r.id,
                    cl.nom_complet AS client,
                    r.date_paiement,
                    COALESCE(r.montant,0) AS montant,
                    CASE WHEN COALESCE(r.penalites,0) > 0 THEN '⚠️ Pénalité' ELSE '✅ Normal' END AS statut
                FROM tbremboursements r
                JOIN tbcredits cr ON r.credit_id = cr.id
                JOIN tbclient cl ON cr.client_id = cl.id
                WHERE 1=1
            """,
            "Investissements": """
                SELECT i.id,
                    cl.nom_complet AS client,
                    i.date_invest,
                    COALESCE(i.montant,0) AS montant,
                    '💰 Actif' AS statut
                FROM tbinvestissements i
                JOIN tbclient cl ON i.client_id = cl.id
                WHERE 1=1
            """,
            "Activités": """
                SELECT a.id,
                    a.type_operation,
                    a.date_operation,
                    COALESCE(a.montant,0) AS montant,
                    CASE WHEN a.montant > 0 THEN '💰 Crédit'
                            WHEN a.montant < 0 THEN '💸 Débit'
                            ELSE '➖ Neutre' END AS statut
                FROM tbactivites a
                WHERE 1=1
            """,
            "Synthèse Mensuelle": """
                SELECT '📊 Synthèse' AS libelle,
                    COUNT(DISTINCT cl.id) AS nb_clients,
                    COUNT(DISTINCT co.id) AS nb_comptes,
                    COUNT(DISTINCT cr.id) AS nb_credits,
                    COALESCE(SUM(co.solde),0) AS total_solde,
                    CURDATE() AS date_calc,
                    '📈 Global' AS statut
                FROM tbclient cl
                LEFT JOIN tbcomptes co ON cl.id = co.client_id
                LEFT JOIN tbcredits cr ON cl.id = cr.client_id
                WHERE 1=1
            """,
        }

        base_query = queries.get(report_type, queries["Clients"])

        # Filtre de période (colonne date par type)
        date_col_map = {
            "Clients": "c.date_naissance",
            "Comptes": "c.date_ouverture",
            "Crédits": "cr.date_debut",
            "Remboursements": "r.date_paiement",
            "Investissements": "i.date_invest",
            "Activités": "a.date_operation",
            "Synthèse Mensuelle": "CURDATE()",
        }
        date_col = date_col_map.get(report_type, "CURDATE()")

        date_condition = ""
        if period == "Aujourd'hui":
            date_condition = f" AND DATE({date_col}) = CURDATE()"
        elif period == "Semaine":
            date_condition = f" AND {date_col} >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)"
        elif period == "Mois":
            date_condition = f" AND {date_col} >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)"
        elif period == "Année":
            date_condition = f" AND {date_col} >= DATE_SUB(CURDATE(), INTERVAL 365 DAY)"
        # "Tout" => pas de condition

        base_query += date_condition

        # Filtres dynamiques
        conditions = []
        params = []

        if montant_min > 0:
            conditions.append("COALESCE(montant,0) >= %s")
            params.append(montant_min)

        if montant_max < 999999999:
            conditions.append("COALESCE(montant,0) <= %s")
            params.append(montant_max)

        if statut_filter and statut_filter != "Tous":
            conditions.append("statut LIKE %s")
            params.append(f"%{statut_filter}%")

        if client_id_filter:
            # selon type, cela pointe sur client_id si présent
            if report_type in ("Comptes", "Investissements", "Crédits", "Remboursements"):
                conditions.append("(cl.id = %s)")
                params.append(client_id_filter)

        if conditions:
            base_query += " AND " + " AND ".join(conditions)

        # Tri et limite (sauf synthèse qui n'a qu'une ligne)
        if report_type != "Synthèse Mensuelle":
            base_query += " ORDER BY 3 DESC, 1 DESC LIMIT 200"

        # Exécution requête
        print(f"🔍 SQL: {base_query[:200]}...")
        print("Params:", params)

        try:
            data = self.db.execute_query(base_query, tuple(params))

            # Nettoyer table
            for item in self.report_tree.get_children():
                self.report_tree.delete(item)

            # Colonnes dynamiques
            if report_type == "Synthèse Mensuelle":
                columns = ("Type", "Clients", "Comptes", "Crédits", "Total solde", "Date", "Statut")
            else:
                columns = ("ID", "Nom/Client", "Date", "Montant", "Statut")

            self.report_tree["columns"] = columns
            for col in columns:
                self.report_tree.heading(col, text=col)
                self.report_tree.column(col, width=130, anchor="center")

            # Insertion des données + KPI
            total_montant = 0.0
            nb_lignes = 0

            for row in data:
                nb_lignes += 1
                formatted_row = []
                montant_added = False
                for value in row:
                    if isinstance(value, (int, float)):
                        # stock brut pour KPI, format FCFA pour affichage
                        if not montant_added:
                            total_montant += float(value or 0)
                            montant_added = True
                        formatted_row.append(f"{float(value):,.0f} FCFA")
                    elif hasattr(value, "strftime"):
                        formatted_row.append(value.strftime("%d/%m/%Y"))
                    else:
                        text = str(value or "")
                        formatted_row.append(text[:40] + "..." if len(text) > 40 else text)

                # tronquer/adapter à la définition de colonnes
                self.report_tree.insert("", "end", values=formatted_row[: len(columns)])

            # Mise à jour du résumé KPI
            if nb_lignes == 0:
                kpi_text = f"Aucune donnée pour {report_label_full} • Période: {period}"
            else:
                kpi_text = (
                    f"{nb_lignes} ligne(s) • "
                    f"Total ≈ {total_montant:,.0f} FCFA • "
                    f"Période: {period} • Type: {report_label_full}"
                )
            if hasattr(self, "report_kpi_label"):
                self.report_kpi_label.configure(text=kpi_text)

            print(f"✅ {nb_lignes} lignes affichées")

        except Exception as e:
            print("❌ ERREUR generate_report:", e)
            messagebox.showerror("❌", f"Erreur SQL:\n{str(e)}")

    def export_csv(self):
        """💾 Export CSV avec nom fichier intelligent"""
        try:
            import csv
            from datetime import datetime
            
            report_type = self.report_type.get()
            filename = f"rapport_{report_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
            
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                columns = list(self.report_tree["columns"])
                writer.writerow(columns)
                for item in self.report_tree.get_children():
                    writer.writerow(self.report_tree.item(item)['values'])
            
            messagebox.showinfo("✅", f"Exporté: {filename}")
        except Exception as e:
            messagebox.showerror("❌", f"Erreur export CSV: {e}")

    def export_pdf(self):
        """📄 Export PDF (nécessite reportlab)"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas
            from reportlab.lib import colors
            
            report_type = self.report_type.get()
            filename = f"rapport_{report_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
            
            c = canvas.Canvas(filename, pagesize=letter)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(100, 750, f"📊 Rapport: {report_type}")
            c.setFont("Helvetica", 10)
            
            y = 720
            columns = list(self.report_tree["columns"])
            for i, col in enumerate(columns[:5]):  # Limite à 5 colonnes
                c.drawString(50 + i*100, y, col[:15])
            
            y -= 20
            for item in self.report_tree.get_children()[:20]:  # 20 lignes max
                values = self.report_tree.item(item)['values'][:5]
                for i, value in enumerate(values):
                    c.drawString(50 + i*100, y, str(value)[:15])
                y -= 15
                if y < 100:
                    c.showPage()
                    y = 750
            
            c.save()
            messagebox.showinfo("✅", f"PDF créé: {filename}")
        except ImportError:
            messagebox.showwarning("⚠️", "Installez reportlab:\npip install reportlab")
        except Exception as e:
            messagebox.showerror("❌", f"Erreur PDF: {e}")

    def export_excel(self):
        """📈 Export Excel (nécessite openpyxl)"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill
            
            report_type = self.report_type.get()
            filename = f"rapport_{report_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = report_type[:31]  # Excel limite
            
            columns = list(self.report_tree["columns"])
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
            
            for col, header in enumerate(columns, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
            
            for row_idx, item in enumerate(self.report_tree.get_children(), 2):
                values = self.report_tree.item(item)['values']
                for col, value in enumerate(values, 1):
                    ws.cell(row=row_idx, column=col, value=value)
            
            wb.save(filename)
            messagebox.showinfo("✅", f"Excel créé: {filename}")
        except ImportError:
            messagebox.showwarning("⚠️", "Installez openpyxl:\npip install openpyxl")
        except Exception as e:
            messagebox.showerror("❌", f"Erreur Excel: {e}")

    def print_report_preview(self):
        """👀 Aperçu imprimable"""
        data = [self.report_tree.item(item)['values'] for item in self.report_tree.get_children()]
        
        if data:
            preview_window = ctk.CTkToplevel(self.root)
            preview_window.title("👀 Aperçu Impression")
            preview_window.geometry("900x700")
            preview_window.resizable(True, True)
            
            # Header
            header_frame = ctk.CTkFrame(preview_window)
            header_frame.pack(fill="x", padx=20, pady=10)
            ctk.CTkLabel(header_frame, text=f"📊 RAPPORT: {self.report_type.get()}", 
                        font=ctk.CTkFont(size=20, weight="bold")).pack()
            
            # Tableau texte
            text_area = ctk.CTkTextbox(preview_window, height=550, font=ctk.CTkFont(size=11))
            text_area.pack(fill="both", expand=True, padx=20, pady=10)
            
            preview_text = f"RAPPORT {self.report_type.get()} - {len(data)} lignes\n"
            preview_text += "=" * 90 + "\n"
            
            columns = list(self.report_tree["columns"])
            col_widths = [max(len(str(col)), 10) for col in columns]
            for row in data:
                for i, val in enumerate(row):
                    col_widths[i] = max(col_widths[i], len(str(val)))
            
            header_line = "│ " + " │ ".join(f"{col:<{w}}" for col, w in zip(columns, col_widths)) + " │"
            separator = "├" + "─"*(len(header_line)-2) + "┤"
            
            preview_text += header_line + "\n"
            preview_text += separator + "\n"
            
            for row in data[:50]:  # 50 lignes max
                line = "│ " + " │ ".join(f"{str(val):<{w}}" for val, w in zip(row, col_widths)) + " │"
                preview_text += line + "\n"
            
            text_area.insert("1.0", preview_text)
            text_area.configure(state="disabled")
        else:
            messagebox.showwarning("⚠️", "Génèrez un rapport d'abord!")

    #===============================================================
    # GESTION Instution / Utilisateur / Parametre
    # ===================================================== 
    def show_institution(self):
        """⚙️ Paramètres système - vue pro, épurée."""
        if not self.has_droit("instutitions", "afficher"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit d'afficher une instutition.")
            return
        self.clear_content()
        self.update_header("⚙️ Paramètres Système")

        # Titre principal
        ctk.CTkLabel(
            self.content_frame,
            text="⚙️ PARAMÈTRES SYSTÈME",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#111827"
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            self.content_frame,
            text="Configuration de l'institution, des utilisateurs et des droits d'accès",
            font=ctk.CTkFont(size=14),
            text_color="#6b7280"
        ).pack(pady=(0, 15))

        # ====== Bandeau de boutons essentiels ======
        btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=5, padx=20)
        btn_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(
            btn_frame,
            text="🏦 Institution (créer/modifier)",
            command=self.edit_institution,
            fg_color="#10b981",
            hover_color="#059669",
            height=42
        ).grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="👥 Gestion utilisateurs",
            command=self.show_utilisateurs,
            fg_color="#3b82f6",
            hover_color="#1d4ed8",
            height=42
        ).grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="🔐 Droits d'accès",
            command=self.gestion_droits_avancee,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            height=42
        ).grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="🔄 Actualiser",
            command=self.refresh_parametres,
            fg_color="#64748b",
            hover_color="#4b5563",
            height=42
        ).grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        # ====== Tableau de synthèse des paramètres ======
        table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=15, padx=20)

        columns = ("Paramètre", "Valeur", "Statut", "Détail")
        style = ttk.Style()
        style.configure("Params.Treeview", font=("Segoe UI", 11), rowheight=24)
        style.configure("Params.Treeview.Heading", font=("Segoe UI", 11, "bold"))

        self.parametre_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12,
            style="Params.Treeview"
        )
        for col in columns:
            self.parametre_tree.heading(col, text=col)
            width = 180 if col == "Paramètre" else 220
            self.parametre_tree.column(col, width=width, anchor="center")

        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.parametre_tree.yview)
        self.parametre_tree.configure(yscrollcommand=v_scrollbar.set)

        self.parametre_tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")

        self.parametre_tree.bind("<<TreeviewSelect>>", self.parametre_details)
        self.load_parametres()

    def load_parametres(self):
        """✅ Charge la synthèse des paramètres système (institution, utilisateurs, base)."""
        if not hasattr(self, "parametre_tree") or not self.parametre_tree:
            return

        for item in self.parametre_tree.get_children():
            self.parametre_tree.delete(item)

        try:
            # Institution (id=1)
            inst_data = self.db.execute_query(
                "SELECT nom, sigle, adresse, telephone, email FROM institution WHERE id=1"
            )
            if inst_data:
                nom, sigle, adresse, tel, email = inst_data[0]
                valeur = f"{nom} ({sigle or 'N/A'})"
                detail = (adresse or "")[:40]
                self.parametre_tree.insert(
                    "",
                    "end",
                    values=(
                        "🏦 Institution",
                        valeur,
                        "✅ Configurée",
                        detail if detail else (tel or email or "N/A"),
                    ),
                )
            else:
                self.parametre_tree.insert(
                    "",
                    "end",
                    values=("🏦 Institution", "Non configurée", "⚠️ À définir", "Double-clic pour configurer"),
                )

            # Utilisateurs
            stats = self.db.execute_query(
                "SELECT COUNT(*), SUM(CASE WHEN actif=1 THEN 1 ELSE 0 END) FROM utilisateurs"
            )
            total_users = stats[0][0] if stats else 0
            actifs = stats[0][1] if stats and len(stats[0]) > 1 else 0

            self.parametre_tree.insert(
                "",
                "end",
                values=(
                    "👥 Utilisateurs",
                    f"{total_users} au total",
                    f"{actifs} actifs",
                    "Gestion détaillée dans l'écran Utilisateurs",
                ),
            )

            # Base de données
            self.parametre_tree.insert(
                "",
                "end",
                values=("💾 Base de données", "banque_pro", "✅ Connectée", "Paramétrage dans config DB"),
            )

        except Exception as e:
            print(f"❌ Erreur load_parametres: {e}")

    def parametre_details(self, event):
        """Double-clic sur une ligne de paramètres → action adaptée."""
        selection = self.parametre_tree.selection()
        if not selection:
            return
        values = self.parametre_tree.item(selection[0])["values"]
        if not values:
            return

        param_type = str(values[0])

        if "Institution" in param_type:
            self.edit_institution()
        elif "Utilisateurs" in param_type:
            self.show_utilisateurs()
        elif "Base de données" in param_type:
            messagebox.showinfo(
                "💾 Base de données",
                "La configuration de la base se fait dans le fichier de configuration ou la fenêtre de connexion."
            )

    def add_institution(self):
        """➕ CRÉATION NOUVELLE INSTITUTION + logo"""
        window = ctk.CTkToplevel(self.root)
        window.title("➕ Nouvelle Institution")
        window.geometry("600x750")
        window.attributes('-topmost', True)

        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(
            main_frame,
            text="➕ NOUVELLE INSTITUTION",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#10b981"
        ).pack(pady=20)

        fields = ["nom", "sigle", "adresse", "telephone", "email", "site_web"]
        entries = {}
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="x")
        form_grid.grid_columnconfigure(1, weight=1)

        for i, field in enumerate(fields):
            ctk.CTkLabel(
                form_grid,
                text=field.replace('_', ' ').title(),
                font=ctk.CTkFont(size=15, weight="bold")
            ).grid(row=i, column=0, sticky="w", pady=10, padx=(0, 20))
            entries[field] = ctk.CTkEntry(
                form_grid, width=400, height=40,
                placeholder_text=f"Entrez {field.replace('_', ' ')}"
            )
            entries[field].grid(row=i, column=1, sticky="ew", pady=10)

        # ===== Zone logo =====
        logo_frame = ctk.CTkFrame(main_frame)
        logo_frame.pack(fill="x", pady=20)

        ctk.CTkLabel(
            logo_frame,
            text="🖼️ Logo (optionnel)",
            font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 10))

        self.new_inst_logo_path = None
        self.new_inst_logo_image = None  # garder une référence pour éviter le GC

        logo_preview = ctk.CTkLabel(logo_frame, text="Aucun logo")
        logo_preview.grid(row=1, column=0, columnspan=2, pady=5)

        def choose_logo():
            path = filedialog.askopenfilename(
                title="Choisir un logo",
                filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")]
            )
            if not path:
                return
            self.new_inst_logo_path = path
            try:
                img = Image.open(path)
                img.thumbnail((160, 160))
                self.new_inst_logo_image = ImageTk.PhotoImage(img)
                logo_preview.configure(image=self.new_inst_logo_image, text="")
            except Exception as e:
                messagebox.showerror("❌", f"Impossible de charger le logo: {e}")
                self.new_inst_logo_path = None
                logo_preview.configure(image=None, text="Aucun logo")

        ctk.CTkButton(
            logo_frame,
            text="📂 Choisir un logo...",
            command=choose_logo,
            fg_color="#3b82f6"
        ).grid(row=0, column=1, sticky="e", padx=10)

        def save_new_institution():
            try:
                values = [entries[field].get().strip() for field in fields]
                if not values[0]:
                    raise ValueError("Nom obligatoire")

                logo_path = self.new_inst_logo_path or None

                self.db.execute_update("""
                    INSERT INTO institution (nom, sigle, adresse, telephone, email, site_web, logo_path) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, values + [logo_path])

                window.destroy()
                self.load_parametres()

            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {str(e)}")

        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=20)

        ctk.CTkButton(
            btn_frame, text="💾 CRÉER", command=save_new_institution,
            fg_color="#10b981", width=300, height=50
        ).pack(side="right", padx=10)
        ctk.CTkButton(
            btn_frame, text="❌ ANNULER", command=window.destroy,
            fg_color="#6b7280", width=150, height=50
        ).pack(side="right")

    def edit_institution(self):
        """✏️ ÉDITION INSTITUTION - DONNÉES + logo"""
        window = ctk.CTkToplevel(self.root)
        window.title("✏️ Modifier Institution")
        window.geometry("600x750")
        window.attributes('-topmost', True)

        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(
            main_frame,
            text="✏️ MODIFIER INSTITUTION",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#3b82f6"
        ).pack(pady=20)

        fields = ["nom", "sigle", "adresse", "telephone", "email", "site_web"]
        entries = {}
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="x")
        form_grid.grid_columnconfigure(1, weight=1)

        for i, field in enumerate(fields):
            ctk.CTkLabel(
                form_grid,
                text=field.replace('_', ' ').title(),
                font=ctk.CTkFont(size=15, weight="bold")
            ).grid(row=i, column=0, sticky="w", pady=10, padx=(0, 20))
            entries[field] = ctk.CTkEntry(form_grid, width=400, height=40)
            entries[field].grid(row=i, column=1, sticky="ew", pady=10)

        # ===== Zone logo =====
        logo_frame = ctk.CTkFrame(main_frame)
        logo_frame.pack(fill="x", pady=20)

        ctk.CTkLabel(
            logo_frame,
            text="🖼️ Logo institution",
            font=ctk.CTkFont(size=15, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 10))

        self.edit_inst_logo_path = None
        self.edit_inst_logo_image = None

        logo_preview = ctk.CTkLabel(logo_frame, text="Aucun logo")
        logo_preview.grid(row=1, column=0, columnspan=2, pady=5)

        def load_logo_preview(path):
            if not path:
                logo_preview.configure(image=None, text="Aucun logo")
                return
            try:
                img = Image.open(path)
                img.thumbnail((160, 160))
                self.edit_inst_logo_image = ImageTk.PhotoImage(img)
                logo_preview.configure(image=self.edit_inst_logo_image, text="")
            except Exception as e:
                print(f"❌ Aperçu logo: {e}")
                logo_preview.configure(image=None, text="Aucun logo")

        def choose_logo_edit():
            path = filedialog.askopenfilename(
                title="Choisir un logo",
                filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")]
            )
            if not path:
                return
            self.edit_inst_logo_path = path
            load_logo_preview(path)

        ctk.CTkButton(
            logo_frame,
            text="📂 Changer de logo...",
            command=choose_logo_edit,
            fg_color="#3b82f6"
        ).grid(row=0, column=1, sticky="e", padx=10)

        # ✅ CHARGEMENT DONNÉES EXISTANTES (y compris logo_path)
        try:
            inst_data = self.db.execute_query(
                "SELECT nom, sigle, adresse, telephone, email, site_web, logo_path "
                "FROM institution WHERE id=1"
            )
            if inst_data:
                data = inst_data[0]
                entries["nom"].insert(0, data[0] or "")
                entries["sigle"].insert(0, data[1] or "")
                entries["adresse"].insert(0, data[2] or "")
                entries["telephone"].insert(0, data[3] or "")
                entries["email"].insert(0, data[4] or "")
                entries["site_web"].insert(0, data[5] or "")
                self.edit_inst_logo_path = data[6]
                load_logo_preview(self.edit_inst_logo_path)
            else:
                messagebox.showwarning("⚠️", "Aucune institution trouvée. Créez-en une d'abord.")
                window.destroy()
                return
        except Exception as e:
            print(f"❌ Chargement institution: {e}")

        def save_institution():
            try:
                values = [entries[field].get().strip() for field in fields]
                if not values[0]:
                    raise ValueError("Nom de l'institution obligatoire")

                logo_path = self.edit_inst_logo_path or None

                self.db.execute_update("""
                    UPDATE institution
                    SET nom=%s, sigle=%s, adresse=%s,
                        telephone=%s, email=%s, site_web=%s, logo_path=%s
                    WHERE id=1
                """, values + [logo_path])

                window.destroy()
                self.load_parametres()

            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {str(e)}")

        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=20)

        ctk.CTkButton(
            btn_frame, text="💾 SAUVEGARDER", command=save_institution,
            fg_color="#3b82f6", width=300, height=50
        ).pack(side="right", padx=10)
        ctk.CTkButton(
            btn_frame, text="❌ ANNULER", command=window.destroy,
            fg_color="#6b7280", width=150, height=50
        ).pack(side="right")


    def add_institution11111(self):
        """➕ CRÉATION NOUVELLE INSTITUTION"""
        window = ctk.CTkToplevel(self.root)
        window.title("➕ Nouvelle Institution")
        window.geometry("600x700")
        window.attributes('-topmost', True)
        
        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text="➕ NOUVELLE INSTITUTION", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#10b981").pack(pady=30)
        
        fields = ["nom", "sigle", "adresse", "telephone", "email", "site_web"]
        entries = {}
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="x")
        form_grid.grid_columnconfigure(1, weight=1)
        
        for i, field in enumerate(fields):
            ctk.CTkLabel(form_grid, text=field.replace('_', ' ').title(),
                        font=ctk.CTkFont(size=15, weight="bold")).grid(
                row=i, column=0, sticky="w", pady=15, padx=(0,20))
            entries[field] = ctk.CTkEntry(form_grid, width=400, height=40, 
                                        placeholder_text=f"Entrez {field.replace('_', ' ')}")
            entries[field].grid(row=i, column=1, sticky="ew", pady=15)
        
        def save_new_institution():
            try:
                values = [entries[field].get().strip() for field in fields]
                if not values[0]:  # nom obligatoire
                    raise ValueError("Nom obligatoire")
                
                self.db.execute_update("""
                    INSERT INTO institution (nom, sigle, adresse, telephone, email, site_web) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, values)
                
                window.destroy()
                self.load_parametres()
                #messagebox.showinfo("✅", "🏦 Nouvelle institution créée!")
                
            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {str(e)}")
        
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        
        ctk.CTkButton(btn_frame, text="💾 CRÉER", command=save_new_institution,
                    fg_color="#10b981", width=300, height=50).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", width=150, height=50).pack(side="right")

    def edit_institution111111(self):
        """✏️ ÉDITION INSTITUTION - DONNÉES CHARGÉES ✅"""
        window = ctk.CTkToplevel(self.root)
        window.title("✏️ Modifier Institution")
        window.geometry("600x700")
        window.attributes('-topmost', True)
        
        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text="✏️ MODIFIER INSTITUTION", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#3b82f6").pack(pady=30)
        
        fields = ["nom", "sigle", "adresse", "telephone", "email", "site_web"]
        entries = {}
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="x")
        form_grid.grid_columnconfigure(1, weight=1)
        
        for i, field in enumerate(fields):
            ctk.CTkLabel(form_grid, text=field.replace('_', ' ').title(),
                        font=ctk.CTkFont(size=15, weight="bold")).grid(
                row=i, column=0, sticky="w", pady=15, padx=(0,20))
            entries[field] = ctk.CTkEntry(form_grid, width=400, height=40)
            entries[field].grid(row=i, column=1, sticky="ew", pady=15)
        
        # ✅ CHARGEMENT DONNÉES EXISTANTES (CORRIGÉ)
        try:
            inst_data = self.db.execute_query("SELECT nom, sigle, adresse, telephone, email, site_web FROM institution WHERE id=1")
            if inst_data:
                data = inst_data[0]
                entries["nom"].insert(0, data[0] or "")
                entries["sigle"].insert(0, data[1] or "")
                entries["adresse"].insert(0, data[2] or "")
                entries["telephone"].insert(0, data[3] or "")
                entries["email"].insert(0, data[4] or "")
                entries["site_web"].insert(0, data[5] or "")
            else:
                messagebox.showwarning("⚠️", "Aucune institution trouvée. Créez-en une d'abord.")
                window.destroy()
                return
        except Exception as e:
            print(f"❌ Chargement institution: {e}")
        
        def save_institution():
            try:
                values = [entries[field].get().strip() for field in fields]
                if not values[0]:  # nom obligatoire
                    raise ValueError("Nom de l'institution obligatoire")
                
                # ✅ UPDATE ID=1
                self.db.execute_update("""
                    UPDATE institution SET nom=%s, sigle=%s, adresse=%s, 
                    telephone=%s, email=%s, site_web=%s WHERE id=1
                """, values)
                
                window.destroy()
                self.load_parametres()
                #messagebox.showinfo("✅", "🏦 Institution mise à jour!")
                
            except Exception as e:
                messagebox.showerror("❌", f"Erreur: {str(e)}")
        
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        
        ctk.CTkButton(btn_frame, text="💾 SAUVEGARDER", command=save_institution,
                    fg_color="#3b82f6", width=300, height=50).pack(side="right", padx=10)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", width=150, height=50).pack(side="right")

    def refresh_parametres(self):
        """🔄 Actualise"""
        self.load_parametres()

    def gestion_droits_avancee(self):
        """🔐 GESTION DROITS - INTERFACE CLASSIQUE COMPACTE"""
        window = ctk.CTkToplevel(self.root)
        window.title("🔐 Gestion Droits Avancés")
        window.geometry("1000x700")
        window.minsize(900, 600)
        window.attributes('-topmost', True)

        # ===== HEADER =====
        header_frame = ctk.CTkFrame(window)
        header_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            header_frame,
            text="🔐 GESTION DROITS UTILISATEURS",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1e40af"
        ).pack(pady=20)

        # ===== LIGNE UTILISATEUR + BOUTONS =====
        actions_frame = ctk.CTkFrame(window)
        actions_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            actions_frame,
            text="👤 Utilisateur:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left", padx=(0, 10))

        try:
            users_data = self.db.execute_query(
                """
                SELECT id,
                    CONCAT(username, ' (', COALESCE(type_utilisateur,'ADMIN'), ')') AS label,
                    username
                FROM utilisateurs
                WHERE actif=1
                ORDER BY username
                """
            )
            users_list = [row[1] for row in users_data]
        except Exception:
            users_list = ["Aucun utilisateur"]

        self.droits_user_combo = ctk.CTkComboBox(
            actions_frame,
            values=users_list,
            width=300,
            height=40,
            state="readonly"
        )
        self.droits_user_combo.pack(side="left", padx=(0, 20))
        if users_list and users_list[0] != "Aucun utilisateur":
            self.droits_user_combo.set(users_list[0])

        ctk.CTkButton(
            actions_frame,
            text="🔄 Charger",
            command=self.load_selected_user_droits,
            width=100,
            height=40,
            fg_color="#3b82f6"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions_frame,
            text="💾 Sauvegarder",
            command=self.save_user_droits,
            width=120,
            height=40,
            fg_color="#10b981"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions_frame,
            text="🗑️ Reset",
            command=self.reset_user_droits,
            width=100,
            height=40,
            fg_color="#ef4444"
        ).pack(side="left", padx=5)

        # ===== MATRICE DES MODULES =====
        matrix_frame = ctk.CTkScrollableFrame(window)
        matrix_frame.pack(fill="both", expand=True, padx=20, pady=20)

        header_row = ctk.CTkFrame(matrix_frame)
        header_row.pack(fill="x", pady=(20, 10))

        ctk.CTkLabel(
            header_row,
            text="Module",
            font=ctk.CTkFont(size=16, weight="bold"),
            width=180
        ).pack(side="left", padx=25)
        ctk.CTkLabel(header_row, text="👁️ Lire",     font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_row, text="➕ Créer",    font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_row, text="✏️ Modifier", font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_row, text="🗑️ Supprimer", font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)

        self.droits_checkboxes = {}

        # Chargement dynamique des modules depuis la table "modules"
        try:
            modules_rows = self.db.execute_query(
                "SELECT code, libelle FROM modules ORDER BY categorie, libelle"
            )
            modules = [(row[1], row[0]) for row in modules_rows]  # (libelle, code)
        except Exception as e:
            import traceback
            print("❌ Erreur chargement modules:", type(e), e)
            traceback.print_exc()
            modules = []
            ctk.CTkLabel(
                matrix_frame,
                text="❌ Impossible de charger les modules.\nVérifiez la table 'modules'.",
                text_color="red"
            ).pack(pady=20)

        for display_name, module_key in modules:
            row_frame = ctk.CTkFrame(matrix_frame)
            row_frame.pack(fill="x", pady=8)

            ctk.CTkLabel(
                row_frame,
                text=display_name,
                font=ctk.CTkFont(size=14, weight="bold"),
                width=180,
                anchor="w"
            ).pack(side="left", padx=25, pady=12)

            self.droits_checkboxes[module_key] = {}
            for action in ["lire", "creer", "modifier", "supprimer"]:
                var = ctk.BooleanVar()
                cb = ctk.CTkCheckBox(
                    row_frame,
                    text="",
                    variable=var,
                    width=120,
                    height=30,
                    command=lambda m=module_key, a=action: self.on_droit_change(m, a)
                )
                cb.pack(side="left", padx=5, pady=12)
                self.droits_checkboxes[module_key][action] = (var, cb)

        ctk.CTkButton(
            window,
            text="❌ Fermer",
            command=window.destroy,
            fg_color="#6b7280",
            width=150,
            height=45
        ).pack(pady=10)

        # Charger les droits de l'utilisateur sélectionné
        self.load_selected_user_droits()

    def load_selected_user_droits(self):
        try:
            user_text = self.droits_user_combo.get()
            if not user_text or "Aucun" in user_text:
                return
            username = user_text.split(" (")[0]

            user_data = self.db.execute_query(
                "SELECT id FROM utilisateurs WHERE username=%s", (username,)
            )
            if not user_data:
                raise ValueError("Utilisateur introuvable")

            user_id = user_data[0][0]

            # remettre toutes les cases à False
            for m, actions in self.droits_checkboxes.items():
                for a, (var, cb) in actions.items():
                    var.set(False)

            rows = self.db.execute_query(
                "SELECT module, lire, creer, modifier, supprimer "
                "FROM droits_utilisateurs WHERE utilisateur_id=%s",
                (user_id,)
            )
            for module, lire, creer, modifier, supprimer in rows:
                if module in self.droits_checkboxes:
                    self.droits_checkboxes[module]["lire"][0].set(bool(lire))
                    self.droits_checkboxes[module]["creer"][0].set(bool(creer))
                    self.droits_checkboxes[module]["modifier"][0].set(bool(modifier))
                    self.droits_checkboxes[module]["supprimer"][0].set(bool(supprimer))

        except Exception as e:
            print("❌ load_selected_user_droits:", e)

    def reset_user_droits(self):
        """🗑️ Reset tous droits"""
        if messagebox.askyesno("⚠️", "Réinitialiser TOUS les droits ?"):
            try:
                user_text = self.droits_user_combo.get()
                username = user_text.split(" (")[0]
                user_data = self.db.execute_query("SELECT id FROM utilisateurs WHERE username=%s", (username,))
                user_id = user_data[0][0]
                
                self.db.execute_update("DELETE FROM droits_utilisateurs WHERE utilisateur_id=%s", (user_id,))
                
                for module in self.droits_checkboxes:
                    for action in self.droits_checkboxes[module]:
                        self.droits_checkboxes[module][action][0].set(False)
                
                messagebox.showinfo("✅", f"Droits réinitialisés pour {username}")
            except:
                messagebox.showerror("❌", "Erreur reset")

    def load_users_list(self, parent):
        """Charge liste utilisateurs dans sidebar"""
        try:
            users_data = self.db.execute_query("""
                SELECT id, username, type_utilisateur FROM utilisateurs 
                WHERE actif=1 ORDER BY username
            """)
            
            for widget in parent.winfo_children():
                widget.destroy()
                
            for user_id, username, user_type in users_data[:15]:  # Max 15
                frame = ctk.CTkFrame(parent, fg_color="transparent", height=50)
                frame.pack(fill="x", pady=3)
                
                # Badge couleur selon type
                type_colors = {"ADMIN": "#ef4444", "GESTIONNAIRE": "#f59e0b", 
                            "CAISSIER": "#10b981", "CONSULTANT": "#3b82f6"}
                badge_color = type_colors.get(user_type, "#6b7280")
                
                ctk.CTkLabel(frame, text=f"👤 {username}", font=ctk.CTkFont(size=14, weight="bold"),
                            width=250).pack(side="left", padx=15, pady=12)
                ctk.CTkLabel(frame, text=f"({user_type})", font=ctk.CTkFont(size=12),
                            fg_color=badge_color, text_color="white", 
                            width=80, height=25, corner_radius=12).pack(side="right", padx=10, pady=12)
                
                frame.bind("<Button-1>", lambda e, u=username: self.select_user_from_list(u))
                
        except Exception as e:
            print(f"❌ Erreur users list: {e}")

    def select_user_from_list(self, username):
        """Sélection utilisateur depuis sidebar"""
        self.droits_user_combo.set(username)
        self.load_selected_user_droits()


   
        """✅ Charge 11 modules"""
        try:
            user_text = self.droits_user_combo.get()
            if not user_text or "Aucun" in user_text:
                return
            
            username = user_text.split(" (")[0]
            user_data = self.db.execute_query("SELECT id FROM utilisateurs WHERE username=%s AND actif=1", (username,))
            
            if not user_data:
                messagebox.showwarning("⚠️", "Utilisateur introuvable")
                return
                
            user_id = user_data[0][0]
            
            droits_data = self.db.execute_query("""
                SELECT module, lire, creer, modifier, supprimer 
                FROM droits_utilisateurs WHERE utilisateur_id=%s
            """, (user_id,))
            
            droits = {row[0]: row[1:] for row in droits_data}
            
            # Update 11 modules
            modules = ["dashboard", "clients", "comptes", "credits", "remboursements", 
                    "investissements", "activites", "rapports", "parametres", "utilisateurs"]
            
            for module in modules:
                row_droits = droits.get(module, (0,0,0,0))
                for i, action in enumerate(["lire", "creer", "modifier", "supprimer"]):
                    var, _ = self.droits_checkboxes[module][action]
                    var.set(bool(row_droits[i]))
            
            print(f"✅ Droits chargés pour {username} (ID: {user_id})")
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur chargement: {e}")

    def create_stat_card(self, parent, row, col, title, value, color):
        """Crée carte stat responsive"""
        card = ctk.CTkFrame(parent, fg_color=color, width=200, height=80)
        card.grid(row=row, column=col, padx=10, pady=10)
        card.grid_propagate(False)
        
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14, weight="bold"), 
                    text_color="white").pack(pady=(15,5))
        ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=24, weight="bold"), 
                    text_color="white").pack()

    def on_droit_change(self, module, action):
        """Callback changement droit (log)"""
        print(f"🔄 Droit modifié: {module}.{action}")
    
        """Callback changement checkbox"""
        pass  # Pour futures animations
    
    #------------------------------------------------------------------------
    def show_utilisateurs(self):
        """👥 Gestion Utilisateurs - INTERFACE COMPLÈTE CRUD"""
        if not self.has_droit("utilisateurs", "afficher"):
            messagebox.showwarning("🚫", "Vous n'avez pas le droit d'affichers les utilisateurs.")
            return
        self.clear_content()
        #self.update_header("👥 Gestion Utilisateurs")
        #self.header_label.configure(text="👥 Gestion Utilisateurs")
        
        # Titre
        ctk.CTkLabel(self.content_frame, text="👥 GESTION UTILISATEURS", 
                    font=ctk.CTkFont(size=36, weight="bold")).pack(pady=20)
        
        # Boutons actions COMPLETS
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)
        
        ctk.CTkButton(btn_frame, text="➕ Nouvel Utilisateur", command=self.add_utilisateur,
                    width=200, height=50, fg_color="#10b981").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="🔄 Actualiser", command=self.load_utilisateurs,
                    width=150, height=50, fg_color="#3b82f6").pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔐 Gestion Droits", command=self.gestion_droits_avancee,
                    width=180, height=50, fg_color="#8b5cf6").pack(side="left", padx=5)
        
        ctk.CTkButton(self.content_frame, text="⬅️ Retour Paramètres", 
                    command=self.show_institution, width=200, height=50,
                    fg_color="#6b7280").pack(pady=10)
        
        # Stats rapides
        stats_frame = ctk.CTkFrame(self.content_frame)
        stats_frame.pack(fill="x", pady=10)
        stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        try:
            stats = self.db.execute_query("SELECT COUNT(*), SUM(CASE WHEN actif=1 THEN 1 ELSE 0 END), COUNT(*) FROM utilisateurs")
            total, actifs, _ = stats[0] if stats else (0,0,0)
            self.create_stat_card(stats_frame, 0, 0, "👥 Total", f"{total}", "#3b82f6")
            self.create_stat_card(stats_frame, 0, 1, "✅ Actifs", f"{actifs}", "#10b981")
            self.create_stat_card(stats_frame, 0, 2, "❌ Inactifs", f"{total-actifs}", "#ef4444")
        except:
            pass
        
        # Tableau utilisateurs avec scrollbars
        columns = ("ID", "Username", "Nom", "Type", "Statut", "Connexion")
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, pady=20)
        
        self.utilisateur_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.utilisateur_tree.heading(col, text=col)
            self.utilisateur_tree.column(col, width=130)
        
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.utilisateur_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.utilisateur_tree.xview)
        self.utilisateur_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.utilisateur_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        
        # ✅ BINDINGS COMPLÈTS
        self.utilisateur_tree.bind("<<TreeviewSelect>>", self.on_user_select)
        self.utilisateur_tree.bind("<Double-1>", self.edit_selected_user)  # ✅ DOUBLE-CLIC = ÉDITION
        
        self.load_utilisateurs()

    def on_user_select(self, event):
        """Sélection utilisateur → boutons contextuels"""
        selection = self.utilisateur_tree.selection()
        if selection:
            self.selected_user_id = self.utilisateur_tree.item(selection[0])['values'][0]

    def edit_selected_user(self, event):
        """✅ DOUBLE-CLIC → ÉDITION COMPLÈTE"""
        selection = self.utilisateur_tree.selection()
        if selection:
            user_id = self.utilisateur_tree.item(selection[0])['values'][0]
            self.edit_utilisateur(user_id)

    def edit_utilisateur(self, user_id):
        """✏️ ÉDITION COMPLÈTE - SQL CORRIGÉ"""
        try:
            # Charger données utilisateur
            user_data = self.db.execute_query("SELECT * FROM utilisateurs WHERE id=%s", (user_id,))
            if not user_data:
                messagebox.showwarning("⚠️", "Utilisateur introuvable")
                return
            user = user_data[0]
            
            # Fenêtre édition
            window = ctk.CTkToplevel(self.root)
            window.title(f"✏️ Modifier {user[1]}")
            window.geometry("550x750")
            window.attributes('-topmost', True)
            window.resizable(False, False)
            
            main_frame = ctk.CTkFrame(window, fg_color="transparent")
            main_frame.pack(fill="both", expand=True, padx=30, pady=30)
            
            ctk.CTkLabel(main_frame, text=f"✏️ MODIFIER UTILISATEUR", 
                        font=ctk.CTkFont(size=28, weight="bold"), text_color="#10b981").pack(pady=30)
            
            form_grid = ctk.CTkFrame(main_frame)
            form_grid.pack(fill="x")
            form_grid.grid_columnconfigure(1, weight=1)
            
            # ✅ TOUS LES CHAMPS ÉDITABLES
            entries = {}
            fields = [
                ("👤 Username", user[1] or ""),      # index 1
                ("👤 Nom", user[3] or ""),           # index 3
                ("📛 Prénom", user[4] or ""),        # index 4
                ("✉️ Email", user[5] or ""),         # index 5
                ("📱 Téléphone", user[6] or ""),     # index 6
                ("🎛️ Type", user[10] or "CAISSIER"), # index 7
            ]
            
            row = 0
            for label_text, value in fields:
                ctk.CTkLabel(form_grid, text=label_text, font=ctk.CTkFont(size=15, weight="bold"))\
                .grid(row=row, column=0, sticky="w", pady=12, padx=(0,15))
                
                if label_text == "🎛️ Type":
                    widget = ctk.CTkComboBox(form_grid, values=["CAISSIER", "GESTIONNAIRE", "CONSULTANT", "ADMIN"], 
                                    state="readonly", width=350)
                    widget.set(value)
                else:
                    widget = ctk.CTkEntry(form_grid, width=350)
                    widget.insert(0, value)
                
                widget.grid(row=row, column=1, sticky="ew", pady=12)
                entries[label_text] = widget
                row += 1
            
            # ✅ NOUVEAU MOT DE PASSE (optionnel)
            ctk.CTkLabel(form_grid, text="🔐 Nouveau Mot de Passe (optionnel)", 
                        font=ctk.CTkFont(size=15, weight="bold")).grid(row=row, column=0, sticky="w", pady=12, padx=(0,15))
            password_entry = ctk.CTkEntry(form_grid, show="*", width=350, placeholder_text="Laisser vide = garder ancien")
            password_entry.grid(row=row, column=1, sticky="ew", pady=12)
            row += 1
            
            # ✅ STATUT ACTIF/INACTIF
            ctk.CTkLabel(form_grid, text="✅ Statut", font=ctk.CTkFont(size=15, weight="bold"))\
            .grid(row=row, column=0, sticky="w", pady=12, padx=(0,15))
            statut_combo = ctk.CTkComboBox(form_grid, values=["ACTIF", "INACTIF"], state="readonly", width=350)
            statut_combo.set("ACTIF" if user[8] else "INACTIF")  # index 8 = actif
            statut_combo.grid(row=row, column=1, sticky="ew", pady=12)
            
            def save_changes():
                try:
                    # Récupérer données
                    username = entries["👤 Username"].get().strip()
                    nom = entries["👤 Nom"].get().strip()
                    prenom = entries["📛 Prénom"].get().strip()
                    email = entries["✉️ Email"].get().strip()
                    telephone = entries["📱 Téléphone"].get().strip()
                    user_type = entries["🎛️ Type"].get()
                    new_statut = 1 if statut_combo.get() == "ACTIF" else 0
                    
                    # ✅ REQUÊTE 1 : BASE SANS PASSWORD
                    self.db.execute_update("""
                        UPDATE utilisateurs SET 
                        username=%s, nom=%s, prenom=%s, 
                        email=%s, telephone=%s, type_utilisateur=%s, actif=%s 
                        WHERE id=%s
                    """, (username, nom, prenom, email, telephone, user_type, new_statut, user_id))
                    
                    # ✅ REQUÊTE 2 : PASSWORD UNIQUEMENT si saisi
                    new_pwd = password_entry.get().strip()
                    if new_pwd:
                        import hashlib
                        pwd_hash = hashlib.sha256(new_pwd.encode()).hexdigest()
                        self.db.execute_update("""
                            UPDATE utilisateurs SET password_hash=%s WHERE id=%s
                        """, (pwd_hash, user_id))
                        print(f"🔐 Mot de passe changé pour {username}")
                    
                    window.destroy()
                    self.load_utilisateurs()
                    messagebox.showinfo("✅", f"Utilisateur {username} mis à jour!")
                    
                except Exception as e:
                    messagebox.showerror("❌", f"Erreur sauvegarde: {e}")
            
            # Boutons sauvegarde
            btn_frame = ctk.CTkFrame(main_frame)
            btn_frame.pack(fill="x", pady=40)
            
            ctk.CTkButton(btn_frame, text="💾 SAUVEGARDER", command=save_changes,
                        fg_color="#10b981", width=300, height=50, font=ctk.CTkFont(size=18)).pack(side="right", padx=10)
            ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                        fg_color="#6b7280", width=150, height=50).pack(side="right")
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur chargement: {e}")

    def user_quick_actions(self, user_id):
        """🚀 MENU ACTIONS RAPIDES (Activer/Désactiver/Supprimer/Reset MDP)"""
        user_data = self.db.execute_query("SELECT username, actif FROM utilisateurs WHERE id=%s", (user_id,))
        if not user_data:
            return
        username, actif = user_data[0]
        
        action_window = ctk.CTkToplevel(self.root)
        action_window.title(f"⚙️ Actions {username}")
        action_window.geometry("400x300")
        action_window.attributes('-topmost', True)
        
        ctk.CTkLabel(action_window, text=f"Utilisateur: {username}", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Boutons actions
        btn_frame = ctk.CTkFrame(action_window)
        btn_frame.pack(fill="x", padx=30, pady=20)
        
        def toggle_actif():
            new_statut = 0 if actif else 1
            self.db.execute_update("UPDATE utilisateurs SET actif=%s WHERE id=%s", (new_statut, user_id))
            messagebox.showinfo("✅", f"Utilisateur {'activé' if new_statut else 'désactivé'}")
            action_window.destroy()
            self.load_utilisateurs()
        
        def reset_password():
            import hashlib
            new_pwd = hashlib.sha256("123456".encode()).hexdigest()
            self.db.execute_update("UPDATE utilisateurs SET password_hash=%s WHERE id=%s", (new_pwd, user_id))
            messagebox.showinfo("🔑", "Mot de passe réinitialisé: 123456")
            action_window.destroy()
        
        def delete_user():
            if messagebox.askyesno("⚠️", f"Supprimer définitivement {username} ?"):
                self.db.execute_update("DELETE FROM utilisateurs WHERE id=%s", (user_id,))
                self.db.execute_update("DELETE FROM droits_utilisateurs WHERE utilisateur_id=%s", (user_id,))
                messagebox.showinfo("🗑️", "Utilisateur supprimé")
                action_window.destroy()
                self.load_utilisateurs()
        
        ctk.CTkButton(btn_frame, text=f"{'❌ Désactiver' if actif else '✅ Activer'}", 
                    command=toggle_actif, fg_color="#ef4444" if actif else "#10b981",
                    width=350, height=45).pack(pady=10, fill="x")
        
        ctk.CTkButton(btn_frame, text="🔑 Reset Mot de Passe (123456)", 
                    command=reset_password, fg_color="#f59e0b",
                    width=350, height=45).pack(pady=10, fill="x")
        
        ctk.CTkButton(btn_frame, text="🗑️ Supprimer Définitivement", 
                    command=delete_user, fg_color="#dc2626",
                    width=350, height=45).pack(pady=10, fill="x")

    def add_utilisateur(self):
        """➕ Création utilisateur complète"""
        window = ctk.CTkToplevel(self.root)
        window.title("👤 Nouvel Utilisateur")
        window.geometry("500x650")
        window.attributes('-topmost', True)
        
        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text="👤 NOUVEL UTILISATEUR", 
                    font=ctk.CTkFont(size=28, weight="bold")).pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="x")
        form_grid.grid_columnconfigure(1, weight=1)
        
        entries = {}
        fields = [
            ("Nom", "nom"), ("Prénom", "prenom"), ("Email", "email"), 
            ("Téléphone", "telephone"), ("Username", "username"), 
            ("Mot de passe", "password"), ("Type", "type")
        ]
        
        for i, (label, key) in enumerate(fields):
            ctk.CTkLabel(form_grid, text=label, font=ctk.CTkFont(size=15, weight="bold"))\
            .grid(row=i, column=0, sticky="w", pady=12, padx=(0,15))
            
            if key == "type":
                combo = ctk.CTkComboBox(form_grid, values=["CAISSIER", "GESTIONNAIRE", "CONSULTANT", "ADMIN"], 
                                    state="readonly")
                combo.set("CAISSIER")
                combo.grid(row=i, column=1, sticky="ew", pady=12)
                entries[key] = combo
            elif key == "password":
                entry = ctk.CTkEntry(form_grid, show="*", width=350)
                entry.grid(row=i, column=1, sticky="ew", pady=12)
                entries[key] = entry
            else:
                entry = ctk.CTkEntry(form_grid, width=350)
                entry.grid(row=i, column=1, sticky="ew", pady=12)
                entries[key] = entry
        
        def save_new_user():
            try:
                username = entries["username"].get().strip()
                password = entries["password"].get().strip()
                if not username or not password:
                    raise ValueError("Username et mot de passe obligatoires")
                
                import hashlib
                pwd_hash = hashlib.sha256(password.encode()).hexdigest()
                
                self.db.execute_update("""
                    INSERT INTO utilisateurs (username, password_hash, nom, prenom, email, telephone, type_utilisateur, actif)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 1)
                """, (
                    username, pwd_hash,
                    entries["nom"].get().strip(),
                    entries["prenom"].get().strip(),
                    entries["email"].get().strip(),
                    entries["telephone"].get().strip(),
                    entries["type"].get()
                ))
                
                window.destroy()
                self.load_utilisateurs()
                messagebox.showinfo("✅", f"Utilisateur {username} créé!")
                
            except Exception as e:
                messagebox.showerror("❌", str(e))
        
        ctk.CTkButton(main_frame, text="💾 CRÉER", command=save_new_user,
                    fg_color="#10b981", width=300, height=50, font=ctk.CTkFont(size=18)).pack(pady=40)
        
    def load_utilisateurs(self):
        """✅ Charge utilisateurs - DATES CORRECTES"""
        for item in self.utilisateur_tree.get_children():
            self.utilisateur_tree.delete(item)
        
        try:
            users_data = self.db.execute_query("""
                SELECT u.id, u.username, CONCAT(COALESCE(u.prenom,''), ' ', COALESCE(u.nom,'')), 
                    u.type_utilisateur, u.actif, u.derniere_connexion
                FROM utilisateurs u ORDER BY u.id DESC
            """)
            
            for row in users_data:
                # ✅ INDEX EXACTS (0=id, 1=username, 2=nom, 3=type, 4=actif, 5=derniere_connexion)
                user_id, username, nom_complet, type_utilisateur, actif, derniere_connexion = row
                
                # ✅ FORMAT DATE CORRECT (index 5)
                if derniere_connexion and derniere_connexion != "":
                    try:
                        # Si c'est déjà datetime
                        if hasattr(derniere_connexion, 'strftime'):
                            date_str = derniere_connexion.strftime("%d/%m/%Y %H:%M")
                        else:
                            # Si c'est string MySQL
                            date_str = derniere_connexion.strftime("%d/%m/%Y %H:%M")
                    except:
                        date_str = str(derniere_connexion)[:16]  # "2025-12-10 11:32"
                else:
                    date_str = "Jamais"
                
                statut = "✅ ACTIF" if actif == 1 else "❌ INACTIF"
                
                # ✅ ORDRE Treeview : id, username, nom, TYPE_UTILISATEUR, statut, DATE
                formatted_row = (
                    user_id,                    # 0: ID
                    username,                   # 1: Username  
                    nom_complet or "N/A",       # 2: Nom complet
                    type_utilisateur or "N/A",  # 3: TYPE_UTILISATEUR (index 3)
                    statut,                     # 4: Statut
                    date_str                    # 5: Date (index 5)
                )
                
                self.utilisateur_tree.insert("", "end", values=formatted_row)
            
            print(f"✅ {len(users_data)} utilisateurs chargés")
            
        except Exception as e:
            print(f"❌ Erreur load_utilisateurs: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les utilisateurs")

    def utilisateur_details(self, event):
        """Détails + édition utilisateur sélectionné"""
        selection = self.utilisateur_tree.selection()
        if selection:
            item = self.utilisateur_tree.item(selection[0])
            user_id = item['values'][0]
            self.edit_utilisateur(user_id)

    def sort_tree(self, tree, col):
        """Tri colonne Treeview (stub - implémenter si besoin)"""
        print(f"🔄 Tri colonne: {col}")

    def get_institution(self):
        """🏦 Récupère données institution via DatabaseManager"""
        try:
            rows = self.db.execute_query("SELECT * FROM institution WHERE id=1")
            return rows[0] if rows else None
        except:
            return None
    # Autres méthodes utilitaires (recherche...)
    def refresh_all_data(self):
        self.show_dashboard()
        print("✅ Données actualisées")

    def logout(self):
        self.current_user = None
        self.user_droits = {}
        self.show_login_screen()

if __name__ == "__main__":
    app = BanqueApp()
    app.root.mainloop()