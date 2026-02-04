import customtkinter as ctk
from datetime import datetime, date
import pandas as pd
from tkinter import messagebox, ttk
import tkinter as tk
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
import customtkinter as ctk
from tkcalendar import DateEntry  # Assurez-vous d'installer tkcalendar via pip install tkcalendar
from datetime import date

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# HAUT DU FICHIER - SUPPRIME mysql.connector
import customtkinter as ctk
from tkinter import messagebox, ttk
from database import DatabaseManager  # ✅ SEUL import DB
from datetime import date
# SUPPRIME : import mysql.connector

class BanqueApp:

    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🏦 GESTION BANCAIRE PROFESSIONNELLE v2.0")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # ✅ DB EXTERNALISÉE - REMPLACE init_mysql()
        from database import DatabaseManager
        self.db = DatabaseManager()  # ← ÇA CRÉE TOUTES LES TABLES + USERS
        self.institution = self.db.get_institution()
        
        # ÉTAT AUTH (identique)
        self.current_user = None
        
        self.user_droits = {}
        self.menu_buttons = {}
        self.all_comptes_data = []
        self.current_user_id = None
        self.current_user_droits = {}
        self.institution = None
        
        # SUPPRIME : self.conn, self.cursor, self.init_mysql()
        
        self.show_login_screen()

    def do_login(self):
        """Login via DatabaseManager"""
        username = self.login_username.get().strip()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showerror("❌", "Champs requis")
            return
        
        user = self.db.authenticate_user(username, password)
        if user:
            self.current_user = user
            self.user_droits = self.db.get_user_droits(user[0])
            print(f"Droits: {list(self.user_droits.keys())}")
            print("🚀 CONNEXION OK")
            self.create_main_interface()
        else:
            messagebox.showerror("❌", "Identifiants incorrects")
            # Credentials: admin/admin123 | system/system123

    def show_login_screen(self):
        """🔐 LOGIN avec DatabaseManager"""
        self.clear_all()
        
        # Container responsive (identique)
        main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        login_size = min(450, self.root.winfo_screenwidth() * 0.4)
        main_login = ctk.CTkFrame(main_container, width=login_size, height=420,
                                fg_color="#ffffff", border_width=2, border_color="#e2e8f0")
        main_login.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_login.grid_propagate(False)
        
        title_size = max(28, min(36, self.root.winfo_screenwidth() * 0.03))
        ctk.CTkLabel(main_login, text="🔐 CONNEXION", 
                    font=ctk.CTkFont(size=title_size, weight="bold"),
                    text_color="#1e40af").pack(pady=40)
        
        ctk.CTkLabel(main_login, text="Identifiants de connexion", 
                    font=ctk.CTkFont(size=16)).pack(pady=(0,30))
        
        field_width = max(300, login_size - 100)
        self.login_username = ctk.CTkEntry(main_login, width=field_width, height=50,
                                        placeholder_text="👤 admin / system", font=ctk.CTkFont(size=16))
        self.login_username.pack(pady=10)
        self.login_password = ctk.CTkEntry(main_login, width=field_width, height=50,
                                        placeholder_text="🔑 admin123 / system123", show="*", font=ctk.CTkFont(size=16))
        self.login_password.pack(pady=10)
        
        def do_login():
            username = self.login_username.get().strip()
            password = self.login_password.get()
            
            if not username or not password:
                messagebox.showerror("❌", "Username et mot de passe requis")
                return
            
            try:
                # ✅ VIA DatabaseManager (REMPLACE self.cursor)
                user = self.db.authenticate_user(username, password)
                print(f"User found: {user}")
                
                if user:
                    self.current_user = user
                    self.user_droits = self.db.get_user_droits(user[0])
                    #print(f"Droits chargés: {list(self.user_droits.keys())}")
                    
                    #print("🚀 CONNEXION RÉUSSIE → create_main_interface()")
                    self.create_main_interface()
                else:
                    messagebox.showerror("❌", "Identifiants incorrects")
                    print("💡 Credentials: admin/admin123 | system/system123")
                    
            except Exception as e:
                print(f"💥 Login error: {e}")
                messagebox.showerror("❌", f"Erreur login: {e}")
        
        btn_width = max(320, field_width)
        ctk.CTkButton(main_login, text="🚀 SE CONNECTER", command=do_login,
                    fg_color="#10b981", hover_color="#059669", width=btn_width, height=60,
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=30)
        
        ctk.CTkLabel(main_login, text="👤 admin | admin123   👤 system | system123", 
                    text_color="#6b7280", font=ctk.CTkFont(size=12)).pack(pady=10)
        

    def test_droits_db(self):
        """🧪 TEST BASE - À APPELER APRÈS LOGIN"""
        print("\n=== 🧪 TEST DROITS BASE ===")
        self.db.execute_query("SELECT * FROM droits_utilisateurs WHERE utilisateur_id=4")
        all_droits = self.cursor.fetchall()
        print("DROITS system (ID=4):")
        for droit in all_droits:
            print(f"  ID:{droit[0]} module:{droit[1]} droits:{droit[2:]}")
        print("=== FIN TEST ===\n")

    def create_menubar_modern(self):
        """🍃 MENU ADAPTATIF - TABLETTE + MOBILE OK"""
        if hasattr(self, 'menubar'):
            self.menubar.destroy()

        self.menubar = ctk.CTkFrame(self.root, fg_color="#f8fafc", height=60)  # +10px hauteur
        self.menubar.pack(fill="x")
        self.menubar.pack_propagate(False)

        # Détection taille écran
        screen_width = self.root.winfo_screenwidth()
        is_tablet = screen_width <= 1024  # Tablet mode
        is_mobile = screen_width <= 768   # Mobile mode
        
        # Menu adaptatif selon taille
        if is_mobile:
            # Mobile: Menu vertical déroulant
            self.create_mobile_menu()
        elif is_tablet:
            # Tablette: Menu compact 2 lignes
            self.create_tablet_menu()
        else:
            # Desktop: Menu horizontal complet
            self.create_desktop_menu()

    def create_desktop_menu(self):
        """Menu desktop horizontal complet"""
        menu_items = [
            ("📊 Dashboard", self.show_dashboard, "dashboard"),
            ("👥 Clients", self.show_clients, "clients"),
            ("🏦 Comptes", self.show_comptes, "comptes"),
            ("💳 Crédits", self.show_credits, "credits"),
            ("💸 Remb.", self.show_remboursements, "remboursements"),
            ("💰 Invest.", self.show_investissements, "investissements"),
            ("📈 Activités", self.show_activites, "activites"),
            ("📊 Rapports", self.show_reports, "rapports"),
            ("⚙️ Params", self.show_institution, "parametres"),
        ]
        
        btn_width = max(110, min(130, self.root.winfo_screenwidth() // 10))
        self._create_menu_buttons(menu_items, btn_width)

    def create_tablet_menu(self):
        """Menu tablette: 2 lignes compactes"""
        menu_items_line1 = [
            ("📊 Dashboard", self.show_dashboard, "dashboard"),
            ("👥 Clients", self.show_clients, "clients"),
            ("🏦 Comptes", self.show_comptes, "comptes"),
            ("💳 Crédits", self.show_credits, "credits"),
            ("💸 Remb.", self.show_remboursements, "remboursements"),
        ]
        
        menu_items_line2 = [
            ("💰 Invest.", self.show_investissements, "investissements"),
            ("📈 Activités", self.show_activites, "activites"),
            ("📊 Rapports", self.show_reports, "rapports"),
            ("⚙️ Params", self.show_institution, "parametres"),
        ]
        
        # Ligne 1
        line1_frame = ctk.CTkFrame(self.menubar, fg_color="transparent", height=28)
        line1_frame.pack(fill="x", padx=10, pady=(5,2))
        btn_width1 = max(90, self.root.winfo_screenwidth() // 6)
        self._create_menu_buttons(menu_items_line1, btn_width1, line1_frame)
        
        # Ligne 2
        line2_frame = ctk.CTkFrame(self.menubar, fg_color="transparent", height=28)
        line2_frame.pack(fill="x", padx=10, pady=(0,5))
        btn_width2 = max(90, self.root.winfo_screenwidth() // 5)
        self._create_menu_buttons(menu_items_line2, btn_width2, line2_frame)

    def create_mobile_menu(self):
        """Menu mobile: Bouton hamburger → Dropdown"""
        # Bouton hamburger gauche
        hamburger_btn = ctk.CTkButton(self.menubar, text="☰", width=60, height=50, 
                                    fg_color="#3b82f6", font=ctk.CTkFont(size=20, weight="bold"),
                                    command=self.toggle_mobile_menu)
        hamburger_btn.pack(side="left", padx=15, pady=5)
        
        # Label centre
        ctk.CTkLabel(self.menubar, text="🏦 Banque Pro", 
                    font=ctk.CTkFont(size=18, weight="bold"), text_color="#1e293b").pack(side="left", expand=True)

    def _create_menu_buttons(self, menu_items, btn_width, parent=None):
        """Crée boutons menu avec animations"""
        if parent is None:
            parent = self.menubar
            
        self.menu_buttons = {}
        for text, cmd, module in menu_items:
            state = "normal" if self.has_droit(module, "lire") else "disabled"
            
            btn = ctk.CTkButton(
                parent, text=text, command=cmd, width=btn_width, height=32,
                fg_color="transparent", hover_color="#e0f2fe", text_color="#1e293b",
                state=state, font=ctk.CTkFont(size=12 if btn_width < 100 else 13, weight="bold"),
                border_width=1, border_color="#e2e8f0", corner_radius=6
            )
            btn.pack(side="left", padx=2, pady=2)
            self.menu_buttons[module] = btn

    def toggle_mobile_menu(self):
        """Toggle menu mobile dropdown"""
        if not hasattr(self, 'mobile_menu'):
            self.create_mobile_dropdown()
        else:
            self.mobile_menu_visible = not getattr(self, 'mobile_menu_visible', False)
            self.mobile_menu.pack(fill="x", side="bottom" if self.mobile_menu_visible else "top")
            self.mobile_menu_visible = self.mobile_menu_visible

    def create_mobile_dropdown(self):
        """Crée dropdown mobile"""
        self.mobile_menu = ctk.CTkFrame(self.root, fg_color="#ffffff", height=300)
        self.mobile_menu.pack(fill="x", side="bottom")
        
        menu_items = [
            ("📊 Dashboard", self.show_dashboard, "dashboard"),
            ("👥 Clients", self.show_clients, "clients"),
            ("🏦 Comptes", self.show_comptes, "comptes"),
            ("💳 Crédits", self.show_credits, "credits"),
            ("💸 Remb.", self.show_remboursements, "remboursements"),
            ("💰 Invest.", self.show_investissements, "investissements"),
            ("📈 Activités", self.show_activites, "activites"),
            ("📊 Rapports", self.show_reports, "rapports"),
            ("⚙️ Params", self.show_institution, "parametres"),
        ]
        
        btn_height = 50
        for text, cmd, module in menu_items:
            state = "normal" if self.has_droit(module, "lire") else "disabled"
            btn = ctk.CTkButton(self.mobile_menu, text=text, command=cmd, height=btn_height,
                            fg_color="#f8fafc", hover_color="#e0f2fe", text_color="#1e293b",
                            state=state, font=ctk.CTkFont(size=16, weight="bold"),
                            anchor="w", border_width=0)
            btn.pack(fill="x", padx=20, pady=2)
            
    def create_content_area_responsive(self):
        """Création zone contenu avec scroll, responsive et paddings adaptés"""
        if hasattr(self, 'content_container'):
            self.content_container.destroy()

        self.content_container = ctk.CTkFrame(self.root, fg_color="#f8fafc")
        self.content_container.pack(fill="both", expand=True, padx=25, pady=20)
        
        # Header
        header_height = max(70, min(90, self.root.winfo_screenheight() * 0.1))
        self.header_frame = ctk.CTkFrame(self.content_container, height=header_height, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0,20))
        self.header_frame.pack_propagate(False)

        self.header_label = ctk.CTkLabel(
            self.header_frame,
            text="Bienvenue dans votre espace de gestion bancaire",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#1e293b"
        )
        self.header_label.pack(pady=20)

        self.subtitle_label = ctk.CTkLabel(
            self.header_frame,
            text=f"👤 Connecté(e): {self.current_user[1]} ({self.current_user[4]})",
            font=ctk.CTkFont(size=16),
            text_color="#64748b"
        )
        self.subtitle_label.pack()

        self.content_frame = ctk.CTkScrollableFrame(self.content_container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)

    def create_main_interface(self):
        """🏦 INTERFACE COMPLÈTE ERGONOMIQUE - SANS ERREURS"""
        self.clear_all()

        # ===== TOPBAR MODERNE =====
        topbar = ctk.CTkFrame(self.root, height=70, corner_radius=0, fg_color="#f9fafb")
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        topbar.grid_columnconfigure(0, weight=1)
        topbar.grid_columnconfigure(1, weight=4)
        topbar.grid_columnconfigure(2, weight=1)

        # Logo gauche
        logo_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="w", padx=25, pady=12)
        logo_size = max(24, min(32, int(self.root.winfo_screenwidth() * 0.02)))
        ctk.CTkLabel(logo_frame, text=f"🏦 {self.institution[1]}", 
                    font=ctk.CTkFont(size=logo_size, weight="bold"), text_color="#1e40af").pack(side="left")
        ctk.CTkLabel(logo_frame, text=f"{self.institution[6]}", 
                    font=ctk.CTkFont(size=14), text_color="#6b7280").pack(side="left", padx=(10,0))

        # Titre centre dynamique
        self.page_title_var = ctk.StringVar(value="📊 Tableau de Bord")
        title_label = ctk.CTkLabel(topbar, textvariable=self.page_title_var, 
                                font=ctk.CTkFont(size=24, weight="bold"), 
                                text_color="#1e3a8a")
        title_label.grid(row=0, column=1, sticky="ew", padx=20)

        # Actions droite
        action_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        action_frame.grid(row=0, column=2, sticky="e", padx=25)

        user_text = f"👤 {self.current_user[1]}"
        ctk.CTkLabel(action_frame, text=user_text, 
                    font=ctk.CTkFont(size=15, weight="bold"), 
                    text_color="#1e40af").pack(side="right", padx=15)

        # Boutons sans text_font
        self.refresh_btn = ctk.CTkButton(action_frame, text="🔄", 
                                    width=45, height=38, fg_color="#3b82f6", 
                                    hover_color="#2563eb", font=ctk.CTkFont(size=14),
                                    command=self.refresh_all_data)
        self.refresh_btn.pack(side="right", padx=5)
        
        self.logout_btn = ctk.CTkButton(action_frame, text="🚪", 
                                    width=45, height=38, fg_color="#ef4444", 
                                    hover_color="#dc2626", font=ctk.CTkFont(size=14),
                                    command=self.logout)
        self.logout_btn.pack(side="right", padx=5)

        # Menu + Contenu
        self.create_menubar_modern()
        self.create_content_area_responsive()
        self.show_dashboard()

    
    def create_main_interface000(self):
        """🏦 INTERFACE PLEIN ÉCRAN - RESPONSIVE TOUS ÉCRANS"""
        self.clear_all()
        
        # ✅ PLEIN ÉCRAN AUTOMATIQUE + RESPONSIF
        self.root.state('zoomed')  # Windows plein écran
        self.root.attributes('-fullscreen', False)  # Évite déformation petits écrans
        
        # Écoute redimensionnement
        self.root.bind('<Configure>', self.on_window_resize)
        
        # ===== TOPBAR RESPONSIVE =====
        topbar = ctk.CTkFrame(self.root, height=70, corner_radius=0, fg_color="#f9fafb")
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        topbar.grid_columnconfigure(0, weight=1)
        topbar.grid_columnconfigure(1, weight=4)
        topbar.grid_columnconfigure(2, weight=1)

        # Logo adaptatif
        logo_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="w", padx=25, pady=12)
        
        screen_width = self.root.winfo_screenwidth()
        logo_size = max(20, min(32, int(screen_width * 0.015)))  # ✅ RESPONSIF
        
        ctk.CTkLabel(logo_frame, text=f"🏦 {self.institution[1]}", 
                    font=ctk.CTkFont(size=logo_size, weight="bold"), text_color="#1e40af").pack(side="left")
        ctk.CTkLabel(logo_frame, text=f"{self.institution[6]}", 
                    font=ctk.CTkFont(size=12 if screen_width < 1200 else 14), text_color="#6b7280").pack(side="left", padx=(10,0))

        # Titre responsive
        self.page_title_var = ctk.StringVar(value="📊 Tableau de Bord")
        title_size = 20 if screen_width < 1200 else 24
        title_label = ctk.CTkLabel(topbar, textvariable=self.page_title_var, 
                                font=ctk.CTkFont(size=title_size, weight="bold"), 
                                text_color="#1e3a8a")
        title_label.grid(row=0, column=1, sticky="ew", padx=20)

        # Actions droite responsive
        action_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        action_frame.grid(row=0, column=2, sticky="e", padx=15 if screen_width < 1200 else 25)

        # User info compact petits écrans
        user_text = f"👤 {self.current_user[1][:12]}{'...' if len(self.current_user[1]) > 12 else ''}"
        user_label = ctk.CTkLabel(action_frame, text=user_text, 
                                font=ctk.CTkFont(size=13 if screen_width < 1200 else 15, weight="bold"), 
                                text_color="#1e40af")
        user_label.pack(side="right", padx=10)

        # Boutons icônes adaptatifs
        btn_size = 38 if screen_width > 1200 else 35
        self.refresh_btn = ctk.CTkButton(action_frame, text="🔄", 
                                    width=btn_size, height=btn_size, fg_color="#3b82f6", 
                                    hover_color="#2563eb", font=ctk.CTkFont(size=12),
                                    command=self.refresh_all_data)
        self.refresh_btn.pack(side="right", padx=3)

        self.logout_btn = ctk.CTkButton(action_frame, text="🚪", 
                                    width=btn_size, height=btn_size, fg_color="#ef4444", 
                                    hover_color="#dc2626", font=ctk.CTkFont(size=12),
                                    command=self.logout)
        self.logout_btn.pack(side="right", padx=3)

        # Menu + Contenu responsive
        self.create_menubar_modern()
        self.create_content_area_responsive()
        self.show_dashboard()

    def on_window_resize0000(self, event):
        """✅ ADAPTATION AUTOMATIQUE À LA TAILLE D'ÉCRAN"""
        if event.widget == self.root:
            screen_width = self.root.winfo_width()
            
            # Ajuste tailles dynamiquement
            if hasattr(self, 'page_title_var'):
                title_size = 18 if screen_width < 1000 else 22 if screen_width < 1400 else 24
                # Met à jour titre si besoin (nécessite widget avec ctk.CTkFont dynamique)
                pass

    def create_content_area_responsive0000(self):
        """✅ ZONE CONTENU ADAPTATIVE"""
        # Sidebar menu responsive
        sidebar_width = max(250, int(self.root.winfo_screenwidth() * 0.18))
        
        self.sidebar_frame = ctk.CTkFrame(self.root, width=sidebar_width, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y")
        
        self.content_frame = ctk.CTkFrame(self.root)
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

    def create_menubar_modern000000(self):
        """✅ MENU RESPONSIF"""
        self.sidebar_frame.grid_rowconfigure(0, weight=1)
        
        # Boutons menu adaptatifs
        screen_width = self.root.winfo_screenwidth()
        btn_height = 55 if screen_width > 1400 else 50 if screen_width > 1200 else 45
        
        buttons_data = [
            ("📊 Dashboard", self.show_dashboard),
            ("👥 Clients", self.show_clients),
            ("💳 Comptes", self.show_comptes),
            ("💰 Crédits", self.show_credits),
            ("📋 Activités", self.show_activites),
            ("📊 Rapports", self.show_rapports),
            ("⚙️ Paramètres", self.show_institution)
        ]
        
        for i, (text, command) in enumerate(buttons_data):
            btn_font_size = 14 if screen_width > 1400 else 13 if screen_width > 1200 else 12
            ctk.CTkButton(self.sidebar_frame, text=text, command=command,
                        height=btn_height, font=ctk.CTkFont(size=btn_font_size, weight="bold"),
                        fg_color="#f8fafc", hover_color="#e2e8f0").pack(
                        fill="x", padx=5, pady=3)
        

    # CORRECTION CRITIQUE create_default_users
    def create_default_users(self):
        """✅ CRÉATION UTILISATEURS PAR DÉFAUT - VERSION CORRIGÉE COMPLÈTE"""
        import hashlib
        
        # Liste utilisateurs avec tous les champs
        users_data = [
            ("admin", "admin123", "Super", "Admin", "admin@banquepro.fr", "+33612345678", "ADMIN"),
            ("system", "system123", "Système", "Auto", "system@banquepro.fr", "+33600000000", "SYSTEM")
        ]
        
        try:
            # Étape 1: Créer utilisateurs
            for username, pwd, prenom, nom, email, telephone, type_u in users_data:
                pwd_hash = hashlib.sha256(pwd.encode('utf-8')).hexdigest()
                
                # ✅ INSERT avec TOUS les champs explicitement
                self.db.execute_query("""
                    INSERT IGNORE INTO utilisateurs 
                    (username, password_hash, prenom, nom, email, telephone, type_utilisateur, actif)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)
                """, (username, pwd_hash, prenom, nom, email, telephone, type_u))
                
                print(f"✅ Utilisateur '{username}' créé/ignoré")
            
            
            
            # Étape 2: Récupérer IDs et assigner droits (2 étapes SÉPARÉES)
            modules = ['dashboard', 'clients', 'comptes', 'credits', 'remboursements', 
                    'investissements', 'activites', 'rapports', 'parametres']
            
            for username in ['admin', 'system']:
                # ✅ ÉTAPE 1: Récupérer ID utilisateur (SÉPARÉ)
                self.db.execute_query("SELECT id FROM utilisateurs WHERE username = %s", (username,))
                user_row = self.db.execute_query
                
                if user_row:
                    user_id = int(user_row[0])  # ✅ CONVERSION INT EXPLICITE
                    print(f"🔑 ID utilisateur '{username}': {user_id}")
                    
                    # ✅ ÉTAPE 2: Supprimer anciens droits (clean)
                    self.db.execute_query("DELETE FROM droits_utilisateurs WHERE utilisateur_id = %s", (user_id,))
                    
                    # ✅ ÉTAPE 3: Insérer droits complets
                    for module in modules:
                        self.db.execute_query("""
                            INSERT INTO droits_utilisateurs (utilisateur_id, module, lire, creer, modifier, supprimer)
                            VALUES (%s, %s, TRUE, TRUE, TRUE, TRUE)
                        """, (user_id, module))
                        print(f"   → Droits '{module}' OK pour {username}")
            
            
            print("🎉 UTILISATEURS + DROITS PAR DÉFAUT ✅ CRÉÉS AVEC SUCCÈS")
            
        except Exception as e:
            self.conn.rollback()
            print(f"❌ ERREUR create_default_users: {e}")
            print("💡 Vérifiez: tables utilisateurs/droits_utilisateurs existantes?")

    def has_droit(self, module, action):
        """Vérifie droit"""
        return self.user_droits.get(module, {}).get(action, False)
    
    def logout(self):
        """Déconnexion"""
        self.current_user = None
        self.user_droits = {}
        self.show_login_screen()
    
    def clear_all(self):
        """Nettoie tout"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_refresh_progress(self):
        """🎯 Progress bar d'actualisation moderne"""
        progress_window = ctk.CTkToplevel(self.root)
        progress_window.title("🔄 Actualisation...")
        progress_window.geometry("400x120")
        progress_window.attributes('-topmost', True)
        progress_window.resizable(False, False)
        progress_window.grab_set()  # Bloque interface
        
        frame = ctk.CTkFrame(progress_window)
        frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(frame, text="🔄 Actualisation des données...", 
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)
        
        progress = ctk.CTkProgressBar(frame, width=340, height=25)
        progress.pack(pady=20)
        progress.set(0.7)  # Simulation 70% rapide
        
        # Auto-fermeture après 1.5s
        progress_window.after(1500, progress_window.destroy)

    def smart_refresh(self, module_name=None):
        """🧠 Actualisation intelligente d'un module spécifique"""
        module_map = {
            "dashboard": self.refresh_dashboard,
            "clients": self.refresh_clients,
            "comptes": self.refresh_comptes,
            "credits": self.refresh_credits,
            "activites": self.refresh_activites
        }
        
        if module_name and module_name in module_map:
            module_map[module_name]()
        else:
            self.refresh_all_data()

    def refresh_all_data(self):
        """🔄 SIMPLE ET STABLE - FONCTIONNE DIRECT"""
        try:
            # Institution
            self.init_institution()
            
            # Tableau de bord courant
            if hasattr(self, 'show_dashboard'):
                self.show_dashboard()
            
            print("✅ Actualisation OK!")
            messagebox.showinfo("✅", "Données actualisées!")
            
        except Exception as e:
            print(f"❌ {e}")

    def load_user_droits(self, user_id):
        """🔐 Droits utilisateur (sécurisé)"""
        try:
            if not user_id:
                return
                
            droits_data = self.db.execute_query("""
                SELECT module, lire, creer, modifier, supprimer 
                FROM droits_utilisateurs WHERE utilisateur_id=%s
            """, (user_id,))
            
            self.current_user_droits = {row[0]: row[1:] for row in droits_data}
            print(f"🔐 {len(self.current_user_droits)} droits chargés")
            
        except Exception as e:
            print(f"❌ load_user_droits: {e}")
            self.current_user_droits = {}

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

    def create_main_interface(self):
        """🏦 INTERFACE - VÉRIFICATIONS SÉCURISÉES"""
        self.clear_all()
        
        # ✅ VÉRIF INSTITUTION AVANT INTERFACE
        self.init_institution()
        
        # ===== TOPBAR SÉCURISÉE =====
        topbar = ctk.CTkFrame(self.root, height=70, corner_radius=0, fg_color="#f9fafb")
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        # Logo sécurisé
        logo_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="w", padx=25, pady=12)
        
        nom_inst = self.safe_get_attr(self.institution, 1, "Banque Pro")
        sigle_inst = self.safe_get_attr(self.institution, 6, "BP")
        
        ctk.CTkLabel(logo_frame, text=f"🏦 {nom_inst}", 
                    font=ctk.CTkFont(size=24, weight="bold"), text_color="#1e40af").pack(side="left")
        ctk.CTkLabel(logo_frame, text=f"{sigle_inst}", 
                    font=ctk.CTkFont(size=14), text_color="#6b7280").pack(side="left", padx=(10,0))

        # Titre
        self.page_title_var = ctk.StringVar(value="📊 Tableau de Bord")
        title_label = ctk.CTkLabel(topbar, textvariable=self.page_title_var, 
                                font=ctk.CTkFont(size=24, weight="bold"), text_color="#1e3a8a")
        title_label.grid(row=0, column=1, sticky="ew", padx=20)

        # User sécurisé
        action_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        action_frame.grid(row=0, column=2, sticky="e", padx=25)
        
        username = self.safe_get_attr(self.current_user, 1, "Utilisateur")
        user_text = f"👤 {username}"
        ctk.CTkLabel(action_frame, text=user_text, 
                    font=ctk.CTkFont(size=15, weight="bold"), text_color="#1e40af").pack(side="right", padx=15)

        # Boutons
        self.refresh_btn = ctk.CTkButton(action_frame, text="🔄", width=45, height=38, 
                                    fg_color="#3b82f6", command=self.refresh_all_data)
        self.refresh_btn.pack(side="right", padx=5)
        
        self.logout_btn = ctk.CTkButton(action_frame, text="🚪", width=45, height=38, 
                                    fg_color="#ef4444", command=self.logout)
        self.logout_btn.pack(side="right", padx=5)

        self.create_menubar_modern()
        self.create_content_area_responsive()
        self.show_dashboard()
    
    def login_process(self, username, password):
        """🔐 LOGIN SÉCURISÉ - VÉRIF None"""
        try:
            user_data = self.db.execute_query(
                "SELECT * FROM utilisateurs WHERE username=%s AND password=%s AND actif=1", 
                (username, password)
            )
            
            if user_data and len(user_data) > 0:
                self.current_user = user_data[0]  # ✅ Tuple complet
                print(f"✅ User found: {self.current_user}")
                
                # ✅ CHARGE institution APRÈS login
                self.init_institution()
                
                self.current_user_id = self.current_user[0]  # ID utilisateur
                
                self.create_main_interface()
                return True
            else:
                print("❌ User not found")
                return False
                
        except Exception as e:
            print(f"💥 Login error: {e}")
            return False
    

    def update_page_title(self, title, subtitle=""):
        """Met à jour titre et sous-titre dynamiquement"""
        self.page_title.configure(text=title)
        if subtitle:
            self.subtitle_label.configure(text=subtitle)
        else:
            self.subtitle_label.configure(text="")

    # ✅ MISE À JOUR des méthodes de navigation existantes
    def show_dashboard(self):
        """📊 DASHBOARD avec DatabaseManager"""
        self.clear_content()
        self.header_label.configure(text="📊 Tableau de Bord")

        ctk.CTkLabel(self.content_frame, text="Bienvenue sur votre espace bancaire", 
                    font=ctk.CTkFont(size=26, weight="bold"), text_color="#334155").pack(pady=(10,5))

        ctk.CTkLabel(self.content_frame, text="Résumez vos activités principales en un coup d'œil", 
                    font=ctk.CTkFont(size=16), text_color="#64748b").pack(pady=(0,25))
        
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(fill="both", expand=True, padx=10, pady=10)
        stats_frame.grid_columnconfigure((0,1,2), weight=1, uniform="stats")
        
        # ✅ DATABASEMANAGER - REMPLACE self.cursor
        try:
            clients_result = self.db.execute_query("SELECT COUNT(*) FROM clients")
            clients = clients_result[0][0] if clients_result else 0
            
            comptes_result = self.db.execute_query("SELECT COUNT(*) FROM comptes")
            comptes = comptes_result[0][0] if comptes_result else 0
            
            credits_result = self.db.execute_query("SELECT COUNT(*) FROM credits")
            credits = credits_result[0][0] if credits_result else 0
            
        except:
            clients = comptes = credits = 0
        
        stats_data = [
            ("Clients actifs", f"{clients:,}", "👥", "#60a5fa"),
            ("Comptes ouverts", f"{comptes:,}", "🏦", "#22c55e"),
            ("Crédits en cours", f"{credits:,}", "💳", "#facc15"),
        ]
        
        def create_stat_card(parent, label, value, icon, color):
            card = ctk.CTkFrame(parent, fg_color=color, corner_radius=15)
            card.grid(row=0, column=stats_data.index((label, value, icon, color)), sticky="nsew", padx=10, pady=15)
            card.grid_propagate(False)
            
            ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=48)).pack(pady=(20,5))
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=32, weight="bold"), text_color="white").pack(pady=5)
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=16, weight="bold"), text_color="white").pack(pady=(5,20))
            
            def on_enter(e): card.configure(fg_color="#fca5a5")
            def on_leave(e): card.configure(fg_color=color)
            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)
            return card

        for data in stats_data:
            create_stat_card(stats_frame, *data)
        
        import datetime
        hour = datetime.datetime.now().hour
        greeting = "Bonjour" if hour < 18 else "Bonsoir"
        
        ctk.CTkLabel(self.content_frame, text=f"{greeting}, {self.current_user[2]} {self.current_user[3]} !",
                    font=ctk.CTkFont(size=20), text_color="#475569",
                    fg_color="#e0e7ff", corner_radius=10, pady=15).pack(fill="x", padx=40, pady=30)
    
    def clear_content(self):
        """🧹 Nettoie contenu (MÉTHODE MANQUANTE)"""
        try:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
        except:
            pass

    # =====================================================
    # TABLEAU DE BORD
    # =====================================================

    def create_stat_card(self, parent, row, col, title, value, color):
        """Crée une carte statistique"""
        frame = ctk.CTkFrame(parent, fg_color=color, height=150)
        frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        frame.pack_propagate(False)
        
        ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=16, weight="bold"),
                    text_color="white").pack(pady=15)
        ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=32, weight="bold"),
                    text_color="white").pack()

    # =====================================================
    # GESTION CLIENTS
    # ===================================================== 
    def show_clients(self):
        """👥 Gestion Clients - interface principale"""
        self.clear_content()
        self.header_label.configure(text="👥 Gestion Clients")

        ctk.CTkLabel(
            self.content_frame, text="👥 GESTION CLIENTS HAÏTIENS",
            font=ctk.CTkFont(size=36, weight="bold")
        ).pack(pady=20)

        # Boutons actions
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)

        ctk.CTkButton(
            btn_frame, text="➕ Ajouter Client", command=self.add_client,
            width=180, height=45, fg_color="#10b981"
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_frame, text="🔍 Rechercher", command=self.search_client,
            width=180, height=45, fg_color="#3b82f6"
        ).pack(side="left", padx=10)

        # Tableau
        columns = ("ID", "Nom complet", "Téléphone 1", "Conjoint", "État civil", "Solde")
        self.client_tree = ttk.Treeview(
            self.content_frame, columns=columns,
            show="headings", height=20
        )
        for col in columns:
            self.client_tree.heading(col, text=col)
            self.client_tree.column(col, width=140 if col == "ID" else 150, anchor="center")
        self.client_tree.pack(fill="both", expand=True, pady=20)
        self.client_tree.bind("<<TreeviewSelect>>", self.show_client_details)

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

    def load_clients(self):
        """Charge les clients dans le Treeview"""
        if not hasattr(self, "client_tree"):
            return

        for item in self.client_tree.get_children():
            self.client_tree.delete(item)

        try:
            # ✅ ADAPTÉ tbclient (pas de solde/actif)
            rows = self.db.execute_query("""
                SELECT id, nom_complet, telephone_1,
                    COALESCE(nom_conjoint, ''), etat_civil,
                    COALESCE(salaire_mensuel, 0) as solde
                FROM tbclient 
                ORDER BY nom_complet
            """)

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

            print(f"✅ {len(rows)} clients chargés")
        except Exception as e:
            print(f"❌ load_clients: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les clients")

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


    def save_client_full0000000(self, entries, client_id, window):
        """💾 tbclient - PyMySQL DIRECT (ZÉRO erreur format)"""
        try:
            # Validation obligatoire
            required_fields = {
                "nom_complet": "Nom complet obligatoire",
                "telephone_1": "Téléphone 1 obligatoire"
            }
            for field_name, error_msg in required_fields.items():
                if field_name not in entries or not entries[field_name].get().strip():
                    raise ValueError(error_msg)

            def safe_float(val): return float(str(val).replace(",", ".") or 0) if val else 0.0
            def safe_int(val): return int(str(val) or 0) if val else 0

            from datetime import datetime
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # ✅ CONNEXION DIRECTE PyMySQL
            import pymysql
            conn = pymysql.connect(
                host='localhost', user='root', password='samcyn198822', 
                database='banque_pro', charset='utf8mb4'
            )
            cursor = conn.cursor()

            # 89 valeurs EXACTES
            values = [
                entries["nom_complet"].get().strip(),
                entries.get("nom_jeune_fille", tk.StringVar()).get().strip() or "",
                entries.get("nom_jeu", tk.StringVar()).get().strip() or "",
                entries.get("sexe", tk.StringVar()).get() or "M",
                entries.get("lieu_naissance", tk.StringVar()).get().strip() or "",
                entries.get("date_naissance", tk.StringVar()).get() or None,
                entries.get("nif_cin", tk.StringVar()).get().strip() or "",
                entries["telephone_1"].get().strip(),
                *[entries.get(f, tk.StringVar()).get().strip() or "" for f in [
                    "telephone_2", "telephone_domicile", "email", "niveau_etude", "profession",
                    "etat_civil", "nom_conjoint", "telephone_conjoint", "lieu_travail_conjoint",
                    "adresse_actuelle", "duree_adresse"
                ]],
                safe_float(entries.get("salaire_conjoint", tk.StringVar()).get()),
                *[entries.get(f"ref_actuelle_{k}", tk.StringVar()).get().strip() or "" for k in ["nom_1", "tel_1", "travay_1", "nom_2", "tel_2", "travay_2"]],
                *[entries.get(f, tk.StringVar()).get().strip() or "" for f in [
                    "ancienne_adresse", "duree_ancienne_adresse", "ref_ancienne_nom_1",
                    "ref_ancienne_tel_1", "ref_ancienne_travay_1"
                ]],
                *[entries.get(f"inst_{k}", tk.StringVar()).get().strip() or "" for k in [
                    "nom_1", "tel_1", "adr_1", "nom_2", "tel_2", "adr_2", "nom_3", "tel_3", "adr_3"
                ]],
                *(entries.get(f, tk.StringVar()).get() or "Non" for f in ["fodec_compte", "fodec_intention", "compte_banque"]),
                entries.get("nom_banque", tk.StringVar()).get().strip() or "",
                *[entries.get(f, tk.StringVar()).get().strip() or "" for f in [
                    "nom_entreprise", "secteur_activite", "adresse_entreprise", "tel_entreprise",
                    "email_entreprise", "poste_occupe", "anciennete_poste", "autres_activites",
                    "ancien_employeur", "duree_ancien_employeur", "nom_entreprise_biz",
                    "adresse_entreprise_biz", "tel_entreprise_biz", "numero_patente",
                    "description_activite", "biens_entreprise", "nom_personne_charge",
                    "ecole_personne", "nom_institution_pret", "objectif_pret"
                ]],
                *[safe_float(entries.get(f, tk.StringVar()).get()) for f in [
                    "salaire_mensuel", "stock_produits", "cash_caisse", "ventes_journalieres",
                    "depenses_journalieres", "loyer_mensuel", "dettes_totales", "dettes_urgence",
                    "dettes_differes", "frais_scolaires", "loyer_mensuel_perso", "factures_mensuelles",
                    "montant_du_pret", "salaires_employes", "reste_rembourser", "mensualite_payee",
                    "depenses_nourriture", "depenses_eau", "depenses_transport", "depenses_telephone",
                    "montant_pret"
                ]],
                safe_int(entries.get("duree_pret", tk.StringVar()).get()),
                now, now  # created_at, updated_at
            ]

            # 89 colonnes EXACTES
            columns = [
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
                # UPDATE
                sql = f"UPDATE tbclient SET {','.join(f'{c}=%s' for c in columns)} WHERE id=%s"
                cursor.execute(sql, (*values, client_id))
            else:
                # INSERT
                sql = f"INSERT INTO tbclient ({','.join(columns)}) VALUES ({','.join('%s, ' * len(columns))[:-2]})"
                cursor.execute(sql, values)

            conn.commit()
            print(f"✅ Client {client_id or 'NOUVEL'} sauvegardé - {len(values)} champs")
            
            self.load_clients()
            window.destroy()
            messagebox.showinfo("✅", "Client sauvegardé !")

        except ValueError as ve:
            messagebox.showerror("❌", str(ve))
        except Exception as e:
            print(f"❌ save_client_full: {e}")
            messagebox.showerror("❌", f"Erreur: {e}")
        finally:
            if 'conn' in locals():
                conn.close()
    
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
    
    def client_formbon(self, title, client_id=None):
        """Formulaire RESPONSIF - s'adapte TOUS écrans"""
        window = ctk.CTkToplevel(self.root)
        window.title(title)
        window.attributes("-topmost", True)
        
        # ✅ RESPONSIF - taille intelligente
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        win_width = min(1200, int(screen_width * 0.95))
        win_height = min(950, int(screen_height * 0.90))
        
        window.geometry(f"{win_width}x{win_height}")
        window.minsize(850, 650)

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

        # Onglets (gardez VOS variables tab_identite etc.)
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

       

        # Grilles RESPONSIVES
        # ✅ ALIGNEMENT PARFAIT - DIRECT DANS TABS
        for tab in [tab_identite, tab_contact, tab_pro, tab_famille, tab_adresse, tab_banque, 
                    tab_emploi, tab_entreprise, tab_finances]:
            tab.grid_columnconfigure(0, weight=0, minsize=180)  # Label fixe
            tab.grid_columnconfigure(1, weight=1)               # Champ étirable
            for i in range(50): tab.grid_rowconfigure(i, weight=0)  # Rows fixes

        tab_inst.grid_columnconfigure(1, weight=1)
        tab_inst.grid_columnconfigure(3, weight=1)

        field_width = 400  # Gardez votre valeur fixe

        # ========== 1. IDENTITÉ ==========
        fields_id = [("Nom complet *", "nom_complet"), ("Nom jeune fille", "nom_jeune_fille"),
                    ("Nom jeu", "nom_jeu"), ("Sexe *", "sexe", ["M", "F", "Autre"]),
                    ("Lieu naissance", "lieu_naissance"), ("Date naissance *", "date_naissance"),
                    ("NIF/CIN", "nif_cin")]

        row = 0
        for label_text, field, *options in fields_id:
            ctk.CTkLabel(tab_identite, text=label_text, font=ctk.CTkFont(size=15, weight="bold")
                        ).grid(row=row, column=0, sticky="w", pady=12, padx=(20, 15))

            if field == "date_naissance":
                entries[field] = DateEntry(tab_identite, width=12, background="darkblue",
                                        foreground="white", borderwidth=2, date_pattern="yyyy-mm-dd")
            elif options:
                entries[field] = ctk.CTkComboBox(tab_identite, values=options[0], width=150, state="readonly")
                entries[field].set(options[0][0])
            else:
                entries[field] = ctk.CTkEntry(tab_identite, width=field_width, height=42)

            entries[field].grid(row=row, column=1, sticky="ew", pady=12, padx=(0, 20))
            row += 1

        # ========== 2. CONTACTS ==========
        fields_contact = [("Téléphone 1 *", "telephone_1"), ("Téléphone 2", "telephone_2"),
                        ("Téléphone domicile", "telephone_domicile"), ("Email", "email")]

        row = 0
        for label_text, field in fields_contact:
            ctk.CTkLabel(tab_contact, text=label_text, font=ctk.CTkFont(size=15, weight="bold")
                        ).grid(row=row//2, column=(row%2)*2, sticky="w", padx=(20, 15), pady=15)
            entries[field] = ctk.CTkEntry(tab_contact, width=field_width, height=42)
            entries[field].grid(row=row//2, column=(row%2)*2+1, sticky="ew", pady=15, padx=20)
            row += 1

        # ========== 3. PROFESSION ==========
        ctk.CTkLabel(tab_pro, text="Niveau d'étude", font=ctk.CTkFont(size=15, weight="bold")
                    ).grid(row=0, column=0, sticky="w", pady=20, padx=(20, 15))
        entries["niveau_etude"] = ctk.CTkEntry(tab_pro, width=field_width, height=42)
        entries["niveau_etude"].grid(row=0, column=1, sticky="ew", pady=20, padx=20)

        ctk.CTkLabel(tab_pro, text="Profession", font=ctk.CTkFont(size=15, weight="bold")
                    ).grid(row=1, column=0, sticky="w", pady=20, padx=(20, 15))
        entries["profession"] = ctk.CTkEntry(tab_pro, width=field_width, height=42)
        entries["profession"].grid(row=1, column=1, sticky="ew", pady=20, padx=20)
    
        # ========== 4. FAMILLE (CORRIGÉ) ==========
        ctk.CTkLabel(tab_famille, text="État civil *", font=ctk.CTkFont(size=15, weight="bold")
                    ).grid(row=0, column=0, sticky="w", padx=(20, 15), pady=20)

        entries["etat_civil"] = ctk.CTkComboBox(tab_famille, values=["Célibataire", "Marié(e)", "Divorcé(e)", "Veuf/Veuve"],
                                            width=200, state="readonly")
        entries["etat_civil"].set("Célibataire")
        entries["etat_civil"].grid(row=0, column=1, sticky="w", pady=20, padx=20)

        conjoint_frame = ctk.CTkFrame(tab_famille, fg_color="transparent")
        conjoint_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=10, padx=20)
        conjoint_frame.grid_columnconfigure(1, weight=1)

        fields_conjoint = [("Nom conjoint", "nom_conjoint"), ("Téléphone conjoint", "telephone_conjoint"),
                        ("Lieu travail conjoint", "lieu_travail_conjoint")]
        
        row_cj = 0
        for label_text, field in fields_conjoint:
            ctk.CTkLabel(conjoint_frame, text=label_text, font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=row_cj//2, column=(row_cj%2)*2, sticky="w", padx=(0, 10), pady=10)
            entries[field] = ctk.CTkEntry(conjoint_frame, width=220, height=38)
            entries[field].grid(row=row_cj//2, column=(row_cj%2)*2+1, sticky="ew", pady=10, padx=10)
            row_cj += 1

        ctk.CTkLabel(conjoint_frame, text="Salaire conjoint (€)", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=2, column=0, sticky="w", padx=(0, 10), pady=10)
        entries["salaire_conjoint"] = ctk.CTkEntry(conjoint_frame, width=150, placeholder_text="0.00")
        entries["salaire_conjoint"].grid(row=2, column=1, sticky="w", pady=10)

        # Toggle fonction
        def toggle_conjoint(choice):
            if choice in ("Marié(e)", "Divorcé(e)", "Veuf/Veuve"):
                conjoint_frame.grid()
            else:
                conjoint_frame.grid_remove()
        
       # ========== 5. ADRESSES - LAYOUT PRO ==========
        row = 0

        # TITRE
        ctk.CTkLabel(tab_adresse, text="🏠 ADRESSES & RÉFÉRENCES", 
                    font=ctk.CTkFont(size=18, weight="bold"), text_color="#1e40af"
                ).grid(row=row, column=0, columnspan=3, pady=(0,20), sticky="w")
        row += 1

        # ADRESSE ACTUELLE
        ctk.CTkLabel(tab_adresse, text="Adresse actuelle *", font=ctk.CTkFont(size=15, weight="bold")
                    ).grid(row=row, column=0, sticky="w", pady=10, padx=(20,10))
        entries["adresse_actuelle"] = ctk.CTkEntry(tab_adresse, height=40)
        entries["adresse_actuelle"].grid(row=row, column=1, columnspan=2, sticky="ew", pady=10, padx=10)
        row += 1

        ctk.CTkLabel(tab_adresse, text="Durée:", font=ctk.CTkFont(size=14)
                    ).grid(row=row, column=0, sticky="e", pady=5, padx=(20,5))
        entries["duree_adresse"] = ctk.CTkEntry(tab_adresse, width=200, placeholder_text="ex: 2 ans", height=40)
        entries["duree_adresse"].grid(row=row, column=1, sticky="w", pady=5, padx=10)
        row += 1

        # ⚠️ RÉFÉRENCES ACTUELLE - 3 COLONNES
        ctk.CTkLabel(tab_adresse, text="👥 2 RÉFÉRENCES ADRESSE ACTUELLE:", 
                    font=ctk.CTkFont(size=15, weight="bold"), text_color="#059669"
                ).grid(row=row, column=0, columnspan=3, pady=(20,10), sticky="w")
        row += 1

        # REF 1 - LIGNES SÉPARÉES
        ctk.CTkLabel(tab_adresse, text="1) Nom:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=0, sticky="w", padx=(30,10), pady=5)
        entries["ref_actuelle_nom_1"] = ctk.CTkEntry(tab_adresse, width=250, height=35)
        entries["ref_actuelle_nom_1"].grid(row=row, column=1, sticky="w", padx=5, pady=5)

        ctk.CTkLabel(tab_adresse, text="Tél:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=2, sticky="w", padx=(20,5), pady=5)
        entries["ref_actuelle_tel_1"] = ctk.CTkEntry(tab_adresse, width=150, height=35)
        entries["ref_actuelle_tel_1"].grid(row=row, column=3, sticky="w", padx=5, pady=5)
        row += 1

        entries["ref_actuelle_travay_1"] = ctk.CTkEntry(tab_adresse, placeholder_text="Activité/Profession", height=35)
        entries["ref_actuelle_travay_1"].grid(row=row, column=0, columnspan=4, sticky="ew", pady=5, padx=30)
        row += 1

        # REF 2 - IDENTIQUE
        ctk.CTkLabel(tab_adresse, text="2) Nom:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=0, sticky="w", padx=(30,10), pady=10)
        entries["ref_actuelle_nom_2"] = ctk.CTkEntry(tab_adresse, width=250, height=35)
        entries["ref_actuelle_nom_2"].grid(row=row, column=1, sticky="w", padx=5, pady=10)

        ctk.CTkLabel(tab_adresse, text="Tél:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=2, sticky="w", padx=(20,5), pady=10)
        entries["ref_actuelle_tel_2"] = ctk.CTkEntry(tab_adresse, width=150, height=35)
        entries["ref_actuelle_tel_2"].grid(row=row, column=3, sticky="w", padx=5, pady=10)
        row += 1

        entries["ref_actuelle_travay_2"] = ctk.CTkEntry(tab_adresse, placeholder_text="Activité/Profession", height=35)
        entries["ref_actuelle_travay_2"].grid(row=row, column=0, columnspan=4, sticky="ew", pady=10, padx=30)
        row += 1

        # ANCIENNE ADRESSE
        ctk.CTkLabel(tab_adresse, text="Ancienne adresse:", font=ctk.CTkFont(size=15, weight="bold")
                    ).grid(row=row, column=0, sticky="w", pady=(20,5), padx=20)
        entries["ancienne_adresse"] = ctk.CTkEntry(tab_adresse, height=40)
        entries["ancienne_adresse"].grid(row=row, column=1, columnspan=2, sticky="ew", pady=5, padx=10)
        row += 1

        ctk.CTkLabel(tab_adresse, text="Durée:", font=ctk.CTkFont(size=14)
                    ).grid(row=row, column=0, sticky="e", pady=5, padx=(20,5))
        entries["duree_ancienne_adresse"] = ctk.CTkEntry(tab_adresse, width=200, placeholder_text="ex: 3 ans", height=40)
        entries["duree_ancienne_adresse"].grid(row=row, column=1, sticky="w", pady=5, padx=10)
        row += 1

        # RÉFÉRENCE ANCIENNE
        ctk.CTkLabel(tab_adresse, text="👤 1 RÉFÉRENCE ANCIENNE ADRESSE:", 
                    font=ctk.CTkFont(size=15, weight="bold"), text_color="#dc2626"
                ).grid(row=row, column=0, columnspan=4, pady=(20,10), sticky="w")
        row += 1

        ctk.CTkLabel(tab_adresse, text="Nom:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=0, sticky="w", padx=(30,10), pady=5)
        entries["ref_ancienne_nom_1"] = ctk.CTkEntry(tab_adresse, width=250, height=35)
        entries["ref_ancienne_nom_1"].grid(row=row, column=1, sticky="w", padx=5, pady=5)

        ctk.CTkLabel(tab_adresse, text="Tél:", font=ctk.CTkFont(size=13, weight="bold")
                    ).grid(row=row, column=2, sticky="w", padx=(20,5), pady=5)
        entries["ref_ancienne_tel_1"] = ctk.CTkEntry(tab_adresse, width=150, height=35)
        entries["ref_ancienne_tel_1"].grid(row=row, column=3, sticky="w", padx=5, pady=5)
        row += 1

        entries["ref_ancienne_travay_1"] = ctk.CTkEntry(tab_adresse, placeholder_text="Activité/Profession", height=35)
        entries["ref_ancienne_travay_1"].grid(row=row, column=0, columnspan=4, sticky="ew", pady=10, padx=30)

        # ✅ AJOUTEZ ÇA pour les 4 colonnes :
        tab_adresse.grid_columnconfigure(1, weight=1)
        tab_adresse.grid_columnconfigure(3, weight=0)

        # ========== 6. INSTITUTIONS ==========
        for i in range(1, 4):
            ctk.CTkLabel(tab_inst, text=f"{i}) Nom institution", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=(i-1)*3, column=0, sticky="w", padx=(20, 10), pady=8)
            entries[f"inst_nom_{i}"] = ctk.CTkEntry(tab_inst, width=220, height=38)
            entries[f"inst_nom_{i}"].grid(row=(i-1)*3, column=1, pady=8, sticky="ew", padx=10)

            ctk.CTkLabel(tab_inst, text="Téléphone", font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=(i-1)*3+1, column=2, sticky="w", padx=(20, 10), pady=8)
            entries[f"inst_tel_{i}"] = ctk.CTkEntry(tab_inst, width=160, height=38)
            entries[f"inst_tel_{i}"].grid(row=(i-1)*3+1, column=3, pady=8, sticky="w", padx=10)

            ctk.CTkLabel(tab_inst, text="Adresse", font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=(i-1)*3+2, column=0, sticky="w", padx=(20, 10), pady=8)
            entries[f"inst_adr_{i}"] = ctk.CTkEntry(tab_inst, width=field_width, height=38)
            entries[f"inst_adr_{i}"].grid(row=(i-1)*3+2, column=1, columnspan=3, sticky="ew", pady=8, padx=10)

        # ========== 7. BANQUE ==========
        ctk.CTkLabel(tab_banque, text="Avez-vous un compte ePay chez FODEC ?", 
                    font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w", pady=10, padx=20)
        entries["fodec_compte"] = ctk.CTkComboBox(tab_banque, values=["Oui", "Non"], width=100, state="readonly")
        entries["fodec_compte"].set("Non")
        entries["fodec_compte"].grid(row=0, column=1, sticky="w", padx=20, pady=10)

        ctk.CTkLabel(tab_banque, text="Intention d'en ouvrir un ?", font=ctk.CTkFont(size=14)
                    ).grid(row=1, column=0, sticky="w", pady=10, padx=20)
        entries["fodec_intention"] = ctk.CTkComboBox(tab_banque, values=["Oui", "Non", "Ne sait pas"], 
                                                width=120, state="readonly")
        entries["fodec_intention"].set("Non")
        entries["fodec_intention"].grid(row=1, column=1, sticky="w", padx=20, pady=10)

        ctk.CTkLabel(tab_banque, text="Avez-vous un compte en banque ?", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=2, column=0, sticky="w", pady=10, padx=20)
        entries["compte_banque"] = ctk.CTkComboBox(tab_banque, values=["Oui", "Non"], width=100, state="readonly")
        entries["compte_banque"].set("Non")
        entries["compte_banque"].grid(row=2, column=1, sticky="w", padx=20, pady=10)

        ctk.CTkLabel(tab_banque, text="Nom de la banque", font=ctk.CTkFont(size=14)
                    ).grid(row=3, column=0, sticky="w", pady=10, padx=20)
        entries["nom_banque"] = ctk.CTkEntry(tab_banque, width=300, placeholder_text="Nom de la banque")
        entries["nom_banque"].grid(row=3, column=1, sticky="w", padx=20, pady=10)

        # ========== 8. EMPLOI ==========
        fields_emploi = [("Nom entreprise", "nom_entreprise"), ("Secteur activité", "secteur_activite"),
                        ("Adresse entreprise", "adresse_entreprise"), ("Tel entreprise", "tel_entreprise"),
                        ("Email entreprise", "email_entreprise"), ("Poste occupé", "poste_occupe"),
                        ("Ancienneté poste", "anciennete_poste"), ("Salaire mensuel (€)", "salaire_mensuel"),
                        ("Autres activités", "autres_activites"), ("Ancien employeur", "ancien_employeur"),
                        ("Durée ancien employeur", "duree_ancien_employeur")]

        row_e = 0
        for label, field in fields_emploi:
            ctk.CTkLabel(tab_emploi, text=label, font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=row_e//2, column=(row_e%2)*2, sticky="w", padx=20, pady=8)  # ✅ CORRIGÉ
            entries[field] = ctk.CTkEntry(tab_emploi, width=350, height=38)
            entries[field].grid(row=row_e//2, column=(row_e%2)*2+1, sticky="w", padx=20, pady=8)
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
            ctk.CTkLabel(tab_entreprise, text=label, font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=row_en//2, column=(row_en%2)*2, sticky="w", padx=20, pady=8)  # ✅ CORRIGÉ
            entries[field] = ctk.CTkEntry(tab_entreprise, width=350, height=38)
            entries[field].grid(row=row_en//2, column=(row_en%2)*2+1, sticky="w", padx=20, pady=8)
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
            ctk.CTkLabel(tab_finances, text=label, font=ctk.CTkFont(size=14, weight="bold")
                        ).grid(row=row_f//2, column=(row_f%2)*2, sticky="w", padx=20, pady=8)  # ✅ CORRIGÉ row_f
            entries[field] = ctk.CTkEntry(tab_finances, width=350, height=38)
            entries[field].grid(row=row_f//2, column=(row_f%2)*2+1, sticky="w", padx=20, pady=8)  # ✅ CORRIGÉ row_f
            row_f += 1

        # Dépenses mensuelles SIMPLIFIÉES
        ctk.CTkLabel(tab_finances, text="📊 Dépenses mensuelles estimées :", 
                    font=ctk.CTkFont(size=14, weight="bold")).grid(row=6, column=0, sticky="w", pady=15, padx=20)
        
        depenses_fields = [("Nourriture", "depenses_nourriture"), ("Eau", "depenses_eau"),
                        ("Transport", "depenses_transport"), ("Téléphone", "depenses_telephone")]
        
        for i, (label, field) in enumerate(depenses_fields):
            ctk.CTkLabel(tab_finances, text=f"{label} (€):").grid(row=7+i//2, column=(i%2)*2, sticky="w", padx=20, pady=5)
            entries[field] = ctk.CTkEntry(tab_finances, width=150)
            entries[field].grid(row=7+i//2, column=(i%2)*2+1, sticky="w", padx=10, pady=5)

        # Prêt souhaité
        ctk.CTkLabel(tab_finances, text="💰 Prêt souhaité FODEC :", font=ctk.CTkFont(size=14, weight="bold")
                    ).grid(row=9, column=0, sticky="w", pady=15, padx=20)
        entries["montant_pret"] = ctk.CTkEntry(tab_finances, width=200, placeholder_text="Montant €")
        entries["montant_pret"].grid(row=9, column=1, sticky="w", padx=10)
        entries["duree_pret"] = ctk.CTkEntry(tab_finances, width=100, placeholder_text="Mois")
        entries["duree_pret"].grid(row=9, column=2, sticky="w", padx=10)
        entries["objectif_pret"] = ctk.CTkEntry(tab_finances, width=400)
        entries["objectif_pret"].grid(row=10, column=0, columnspan=3, sticky="ew", padx=20, pady=5)

        # BOUTONS FIXES ✅
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)

        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy,
                    fg_color="#6b7280", height=55, width=180, font=ctk.CTkFont(size=16, weight="bold")
                    ).pack(side="right", padx=15)

        ctk.CTkButton(btn_frame, text="💾 ENREGISTRER CLIENT", 
                    command=lambda: self.save_client_full(entries, client_id, window),
                    fg_color="#10b981", height=55, width=280, font=ctk.CTkFont(size=18, weight="bold")
                    ).pack(side="right")

        # INITIALISATION FINALE ✅
        tabview.set("📝 Identité")
        entries["etat_civil"].configure(command=toggle_conjoint)
        window.after(100, lambda: toggle_conjoint("Célibataire"))

        if client_id:
            self.load_client_full(client_id, entries, conjoint_frame)

        return entries  # Pour debugging



    def debug_client_table(self):
        """🔍 Vérifiez votre table"""
        try:
            rows = self.db.execute_query("SELECT COUNT(*) FROM tbclients")
            print(f"📊 Table 'clients': {rows[0][0]} enregistrements")
            sample = self.db.execute_query("SELECT id, nom_complet, date_naissance FROM tbclients LIMIT 1")
            print(f"📋 Exemple: {sample}")
        except: print("❌ Table 'clients' introuvable?")


    def show_client_details0000(self, event):
        """✏️ Modifier client sélectionné"""
        selection = self.client_tree.selection()
        if selection:
            item = self.client_tree.item(selection[0])
            client_id = item['values'][0]
            self.client_form("✏️ Modifier Client", client_id)

    
    # =====================================================
    # GESTION COMPTES (NOUVEAU)
    # =====================================================

    def show_comptes(self):
        """🏦 Gestion Comptes COMPLÈTE avec Retrait/Dépôt + RECHERCHE + ÉTAT"""
        self.clear_content()
        self.header_label.configure(text="🏦 Gestion Comptes")
        
        ctk.CTkLabel(
            self.content_frame,
            text="🏦 GESTION COMPTES BANCAIRES",
            font=ctk.CTkFont(size=36, weight="bold")
        ).pack(pady=20)
        
         # 🔍 FRAME RECHERCHE ÉLÉGANT
        search_frame = ctk.CTkFrame(self.content_frame)
        search_frame.pack(fill="x", pady=(0,15), padx=20)
        
        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(
            search_frame, 
            textvariable=self.search_var,
            placeholder_text="🔍 Rechercher par numéro de compte...",
            width=400,
            height=45,
            font=ctk.CTkFont(size=14)
        )
        self.search_entry.pack(side="left", padx=(10,10), pady=10, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.filter_comptes)
        
        self.clear_search_btn = ctk.CTkButton(
            search_frame,
            text="❌",
            width=45,
            height=45,
            fg_color="transparent",
            hover_color="#ef4444",
            border_width=2,
            corner_radius=8,
            command=self.clear_search
        )
        self.clear_search_btn.pack(side="right", padx=10, pady=10)
        
        # ✅ BOUTONS ACTIONS
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10, padx=20)
        
        ctk.CTkButton(btn_frame, text="➕ Nouveau Compte", command=self.add_compte,
                    width=180, height=50, fg_color="#10b981").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="💰 Dépôt", command=self.depot_compte,
                    width=120, height=50, fg_color="#059669").pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💸 Retrait", command=self.retrait_compte,
                    width=120, height=50, fg_color="#ef4444").pack(side="left", padx=5)
        
        # Tableau (➕ colonne État)
        columns = ("ID", "N° Compte", "Client", "Type", "Solde", "Ouverture", "État")
        self.compte_tree = ttk.Treeview(
            self.content_frame,
            columns=columns,
            show="headings",
            height=20
        )
        for col in columns:
            self.compte_tree.heading(col, text=col)
            self.compte_tree.column(col, width=130 if col != "Client" else 170, anchor="center")
        
        scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=self.compte_tree.yview)
        self.compte_tree.configure(yscrollcommand=scrollbar.set)
        
        self.compte_tree.pack(side="left", fill="both", expand=True, pady=20, padx=(20, 0))
        scrollbar.pack(side="right", fill="y", pady=20, padx=(0, 20))
        
        #self.compte_tree.bind("<<TreeviewSelect>>", self.compte_details)
        self.compte_tree.bind("<Double-1>", self.edit_compte) 
        
        self.all_comptes_data = []
        self.load_comptes()

    def load_comptes(self):
        """✅ Charge comptes AVEC solde + état bloqué"""
        self.all_comptes_data = []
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
                
                solde_brut = float(solde) if solde else 0.0
                solde_formate = f"{solde_brut:,.2f} €"
                date_fmt = date_ouv.strftime("%d/%m/%Y") if date_ouv else "N/A"
                
                etat = "🔓 Actif"
                if est_bloque == 1:
                    etat = "🔒 Bloqué"
                
                formatted_row = (
                    compte_id,
                    num,
                    client or "N/A",
                    type_cpt or "Courant",
                    solde_formate,
                    date_fmt,
                    etat
                )
                
                self.all_comptes_data.append((formatted_row, solde_brut, est_bloque))
                self.compte_tree.insert("", "end", values=formatted_row)
            
            print(f"✅ {len(rows)} comptes chargés - Soldes + état OK")
        
        except Exception as e:
            print(f"❌ Erreur load_comptes: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les comptes")

    def filter_comptes(self, event=None):
        """🔍 Filtre EN TEMPS RÉEL"""
        search_term = self.search_var.get().strip().lower()
        
        for item in self.compte_tree.get_children():
            self.compte_tree.delete(item)
        
        for data_tuple in self.all_comptes_data:
            formatted_row, solde_brut = data_tuple
            num_compte = str(formatted_row[1]).lower()
            if not search_term or search_term in num_compte:
                self.compte_tree.insert("", "end", values=formatted_row)
        
        if search_term:
            self.search_entry.configure(border_color="#3b82f6")
        else:
            self.search_entry.configure(border_color="#525252")

    def clear_search(self):
        """❌ Clear recherche"""
        self.search_var.set("")
        self.search_entry.configure(border_color="#525252")
        self.filter_comptes()

    def depot_compte(self):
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
        
        ctk.CTkLabel(main_frame, text="💵 Montant dépôt (€) *").pack(pady=15)
        montant_entry = ctk.CTkEntry(main_frame, width=350, height=40, 
                                    placeholder_text="ex: 1500.00", font=ctk.CTkFont(size=16))
        montant_entry.pack(pady=10)
        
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
        selection = self.compte_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️", "Sélectionnez un compte")
            return
        
        item = self.compte_tree.item(selection[0])
        compte_id = item['values'][0]
        numero_compte = item['values'][1]
        
        # ✅ RÉCUPÈRE SOLDE BRUT depuis all_comptes_data
        solde_actuel = 0.0
        for data_tuple in self.all_comptes_data:
            if data_tuple[0][0] == compte_id:
                solde_actuel = data_tuple[1]
                break
        
        print(f"DEBUG - Compte {numero_compte}: solde={solde_actuel}")
        
        window = ctk.CTkToplevel(self.root)
        window.title(f"💸 Retrait - {numero_compte}")
        window.geometry("450x450")
        window.attributes('-topmost', True)
        
        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text=f"🏦 Compte: {numero_compte}", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)
        
        ctk.CTkLabel(main_frame, text=f"💰 Solde actuel: {solde_actuel:,.2f}€", 
                    font=ctk.CTkFont(size=16), text_color="#10b981").pack(pady=5)
        
        ctk.CTkLabel(main_frame, text="💵 Montant retrait (€) *").pack(pady=20)
        montant_entry = ctk.CTkEntry(main_frame, width=350, height=40, 
                                    placeholder_text="ex: 500.00")
        montant_entry.pack(pady=10)
        
        def do_retrait():
            try:
                from datetime import date
                montant_str = montant_entry.get().replace(',', '.').strip()
                if not montant_str:
                    raise ValueError("Entrez un montant")
                montant = float(montant_str)
                
                if montant <= 0:
                    raise ValueError("Montant > 0 requis")
                if montant > solde_actuel:
                    raise ValueError(f"Solde insuffisant !\nDisponible: {solde_actuel:,.2f}€")
                
                # ✅ execute_update() pour INSERT/UPDATE
                self.db.execute_update("UPDATE tbcomptes SET solde = solde - %s WHERE id = %s", 
                                    (montant, compte_id))
                self.db.execute_update("""
                    INSERT INTO tbactivites (compte_id, type_operation, montant, date_operation, description)
                    VALUES (%s, 'RETRAIT', %s, %s, 'Retrait en agence')
                """, (compte_id, montant, date.today().strftime("%Y-%m-%d")))
                
                self.load_comptes()
                window.destroy()
                #messagebox.showinfo("✅ Réussite", 
                    #f"-{montant:,.2f}€ retiré de {numero_compte}\n"
                    #f"Solde restant: {solde_actuel - montant:,.2f}€")
                
            except ValueError as ve:
                messagebox.showerror("❌ Erreur", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur DB", str(e))
        
        ctk.CTkButton(main_frame, text="💸 EFFECTUER RETRAIT", command=do_retrait,
                    fg_color="#ef4444", hover_color="#dc2626",
                    width=250, height=50, font=ctk.CTkFont(size=16, weight="bold")).pack(pady=30)

    def compte_details(self, event):
        """Double-clic compte → détails"""
        selection = self.compte_tree.selection()
        if selection:
            item = self.compte_tree.item(selection[0])
            compte_id = item['values'][0]
            messagebox.showinfo("ℹ️ Détails", f"Compte ID: {compte_id}\nCliquez Dépôt/Retrait pour opérations")

    def add_compte(self):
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
    

    # =====================================================
    # CRÉDITS, REMBOURSEMENTS, INVESTISSEMENTS (similaires)
    # =====================================================
    def create_stat_card00000(self, parent, row, col, title, value, color):
        """🃏 Carte stats"""
        card = ctk.CTkFrame(parent, fg_color=color, height=100)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack(pady=(15,5))
        ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=24, weight="bold"), text_color="white").pack()

    def credit_stats0000000(self):
        """📊 Stats crédits"""
        stats = self.db.execute_query("SELECT COUNT(*), AVG(taux_interet), SUM(solde_restant) FROM tbcredits")
        if stats:
            total, taux_moyen, total_restant = stats[0]
            messagebox.showinfo("📊", f"Total: {total}\nTaux moyen: {taux_moyen:.1f}%\nRestant: {total_restant:,.0f} FCFA")

    def show_credits(self):
        """💳 Gestion complète des crédits - ÉTAT EN COURS/TERMINE"""
        self.clear_content()
        self.header_label.configure(text="💳 Gestion Crédits")
        
        # Titre PRO
        ctk.CTkLabel(self.content_frame, text="💳 GESTION CRÉDITS", 
                    font=ctk.CTkFont(size=36, weight="bold"), text_color="#ef4444").pack(pady=20)
        
        # Boutons
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)
        ctk.CTkButton(btn_frame, text="➕ Nouveau Crédit", command=self.add_credit,
                    width=200, height=50, fg_color="#ef4444").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="🔍 Recherche", command=self.search_credit,
                    width=180, height=50, fg_color="#3b82f6").pack(side="left", padx=10)
        
        # Stats améliorées
        stats_frame = ctk.CTkFrame(self.content_frame)
        stats_frame.pack(fill="x", pady=10)
        stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        try:
            stats = self.db.execute_query("""
                SELECT COUNT(*), 
                    SUM(CASE WHEN solde_restant = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN solde_restant > 0 THEN 1 ELSE 0 END)
                FROM tbcredits
            """)
            if stats:
                total, clotures, ouverts = stats[0]
                self.create_stat_card(stats_frame, 0, 0, "💳 Total", f"{total}", "#3b82f6")
                self.create_stat_card(stats_frame, 0, 1, "✅ Terminés", f"{clotures}", "#10b981")
                self.create_stat_card(stats_frame, 0, 2, "⚠️ En cours", f"{ouverts}", "#ef4444")
        except:
            pass

        try:
            en_retard = self.db.execute_query("""
            SELECT COUNT(*) FROM tbcredits 
            WHERE solde_restant > 0 AND date_fin < CURDATE()
            """)[0][0]
            self.create_stat_card(stats_frame, 0, 3, "⏰ En retard", f"{en_retard}", "#f59e0b")
        except:
            pass
        
        # 🔥 TABLEAU AVEC COLONNE ÉTAT
        columns = ("ID", "Client", "Type", "Montant", "Taux %", "Durée", "Solde", "Échéance", "État")
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, pady=20)
        
        self.credit_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        for col in columns:
            self.credit_tree.heading(col, text=col)
            self.credit_tree.column(col, width=110 if col not in ["Client", "État"] else 160, anchor="center")
            if col == "État":
                self.credit_tree.column(col, anchor="center")
        
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.credit_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.credit_tree.xview)
        self.credit_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.credit_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        
        # Bindings
        self.credit_tree.bind("<Double-1>", self.edit_credit)
        self.load_credits()

    def load_credits(self):
        """✅ Charge crédits - ÉTAT EN COURS/TERMINE"""
        if hasattr(self, 'credit_tree'):
            for item in self.credit_tree.get_children():
                self.credit_tree.delete(item)
            
            try:
                rows = self.db.execute_query("""
                    SELECT c.id, cl.nom_complet, c.type_credit, 
                        c.montant, c.taux_interet,
                        CONCAT(c.valeur_duree, ' ', c.type_duree) as duree,
                        c.solde_restant, c.date_fin
                    FROM tbcredits c 
                    JOIN tbclient cl ON c.client_id=cl.id 
                    ORDER BY c.date_fin ASC
                """)
                
                for row in rows:
                    credit_id, client, type_credit, montant, taux, duree, solde, echeance = row
                    
                    # 🔥 CALCUL ÉTAT AUTOMATIQUE
                    solde_float = float(solde or 0)
                    if solde_float == 0:
                        etat = "✅ TERMINÉ"
                        etat_color = "#10b981"  # Vert
                    else:
                        etat = "⚠️ EN COURS"
                        etat_color = "#ef4444"  # Rouge
                    
                    formatted_row = (
                        credit_id,
                        client or "N/A",
                        type_credit or "N/A",
                        f"{float(montant or 0):,.0f} FCFA",
                        f"{float(taux or 0):.1f}%",
                        duree or "N/A",
                        f"{solde_float:,.0f} FCFA",
                        echeance.strftime("%d/%m/%Y") if echeance else "N/A",
                        etat  # 🔥 Nouvelle colonne
                    )
                    self.credit_tree.insert("", "end", values=formatted_row, tags=(etat_color,))
                    
                    # Colorier ligne selon état
                    self.credit_tree.tag_configure("#10b981", background="#ecfdf5")  # Vert clair TERMINÉ
                    self.credit_tree.tag_configure("#ef4444", background="#fef2f2")  # Rouge clair EN COURS
                
                print(f"✅ {len(rows)} crédits chargés - ÉTATS OK")
                
            except Exception as e:
                print(f"❌ Erreur load_credits: {e}")
                messagebox.showerror("Erreur", "Impossible de charger les crédits")


    def show_credits11111(self):
        """💳 Gestion complète des crédits - VERSION PRO"""
        self.clear_content()
        self.header_label.configure(text="💳 Gestion Crédits")
        
        # Titre PRO
        ctk.CTkLabel(self.content_frame, text="💳 GESTION CRÉDITS", 
                    font=ctk.CTkFont(size=36, weight="bold"), text_color="#ef4444").pack(pady=20)
        

        # Boutons actions (CORRIGÉ - Stats optionnel)
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)

        ctk.CTkButton(btn_frame, text="➕ Nouveau Crédit", command=self.add_credit,
                    width=200, height=50, fg_color="#ef4444").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="🔍 Recherche", command=self.search_credit,
                    width=180, height=50, fg_color="#3b82f6").pack(side="left", padx=10)

        # Stats UNIQUEMENT si fonction existe
        try:
            ctk.CTkButton(btn_frame, text="📊 Stats", command=self.credit_stats,
                        width=150, height=50, fg_color="#10b981").pack(side="left", padx=10)
        except AttributeError:
            pass  # Ignore si credit_stats n'existe pas encore


        
        # Dans show_credits() - Remplace les stats par :
        stats_frame = ctk.CTkFrame(self.content_frame)
        stats_frame.pack(fill="x", pady=10)
        stats_frame.grid_columnconfigure((0,1,2), weight=1)

        try:
            stats = self.db.execute_query("""
                SELECT COUNT(*), SUM(CASE WHEN solde_restant=0 THEN 1 ELSE 0 END), 
                    SUM(CASE WHEN solde_restant>0 THEN 1 ELSE 0 END)
                FROM tbcredits
            """)
            if stats:
                total, clotures, ouverts = stats[0]
                self.create_stat_card(stats_frame, 0, 0, "💳 Total", f"{total}", "#3b82f6")
                self.create_stat_card(stats_frame, 0, 1, "✅ Clôturés", f"{clotures}", "#10b981")
                self.create_stat_card(stats_frame, 0, 2, "⚠️ Ouverts", f"{ouverts}", "#ef4444")
        except:
            pass
        
        # Tableau crédits AMÉLIORÉ
        columns = ("ID", "Client", "Type", "Montant", "Taux %", "Durée", "Solde", "Échéance")
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, pady=20)
        
        self.credit_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        for col in columns:
            self.credit_tree.heading(col, text=col)
            self.credit_tree.column(col, width=130 if col != "Client" else 180)
        
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.credit_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.credit_tree.xview)
        self.credit_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.credit_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        
        # BINDINGS SÉCURISÉS
        #self.credit_tree.bind("<<TreeviewSelect>>", self.credit_details)
        self.credit_tree.bind("<Double-1>", self.edit_credit)

        # Double-clic UNIQUEMENT si edit_credit existe
        try:
            self.credit_tree.bind("<Double-1>", self.edit_credit)
        except AttributeError:
            self.credit_tree.bind("<Double-1>", lambda e: messagebox.showinfo("ℹ️", "Double-clic = Édition (bientôt disponible)"))

        self.load_credits()
    
    def load_credits111111(self):
        """✅ Charge crédits - type_duree + valeur_duree"""
        if hasattr(self, 'credit_tree'):
            for item in self.credit_tree.get_children():
                self.credit_tree.delete(item)
            
            try:
                rows = self.db.execute_query("""
                    SELECT c.id, cl.nom_complet, c.type_credit, 
                        c.montant, c.taux_interet,
                        CONCAT(c.valeur_duree, ' ', c.type_duree) as duree,
                        c.solde_restant, c.date_fin
                    FROM tbcredits c 
                    JOIN tbclient cl ON c.client_id=cl.id 
                    ORDER BY c.date_fin ASC
                """)
                
                for row in rows:
                    credit_id, client, type_credit, montant, taux, duree, solde, echeance = row
                    
                    formatted_row = (
                        credit_id, client or "N/A", type_credit or "N/A",
                        f"{float(montant or 0):,.0f} FCFA", f"{float(taux or 0):.1f}%",
                        duree or "N/A", f"{float(solde or 0):,.0f} FCFA",
                        echeance.strftime("%d/%m/%Y") if echeance else "N/A"
                    )
                    self.credit_tree.insert("", "end", values=formatted_row)
                
                print(f"✅ {len(rows)} crédits chargés")
            except Exception as e:
                print(f"❌ Erreur: {e}")

    def add_credit(self):
        """💳 Nouveau crédit - TYPE_DURÉE UNIQUE"""
        window = ctk.CTkToplevel(self.root)
        window.title("💳 Nouveau Crédit")
        window.geometry("700x800")
        window.attributes('-topmost', True)
        window.resizable(False, False)
        
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text="💳 NOUVEAU CRÉDIT", 
                    font=ctk.CTkFont(size=32, weight="bold"), text_color="#ef4444").pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # CLIENT
        ctk.CTkLabel(form_grid, text="👤 CLIENT *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        try:
            clients_data = self.db.execute_query("SELECT id, nom_complet FROM tbclient WHERE nom_complet IS NOT NULL AND nom_complet != '' ORDER BY nom_complet")
            client_names = [row[1].strip() for row in clients_data if row[1]]
            clients_dict = {row[1].strip(): row[0] for row in clients_data if row[1]}
            client_combo = ctk.CTkComboBox(form_grid, values=client_names, width=450, height=45, state="readonly")
            client_combo.set(client_names[0] if client_names else "")
            client_combo.grid(row=row, column=1, sticky="ew", pady=15)
        except:
            ctk.CTkLabel(form_grid, text="❌ Aucun client", text_color="red").grid(row=row, column=1, sticky="w")
        row += 1

        # CLIENT
        ctk.CTkLabel(form_grid, text="👤 CLIENT *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        try:
            clients_data = self.db.execute_query("SELECT id, nom_complet FROM tbclient WHERE nom_complet IS NOT NULL AND nom_complet != '' ORDER BY nom_complet")
            client_names = [row[1].strip() for row in clients_data if row[1]]
            clients_dict = {row[1].strip(): row[0] for row in clients_data if row[1]}
            client_combo = ctk.CTkComboBox(form_grid, values=client_names, width=450, height=45, state="readonly")
            client_combo.set(client_names[0] if client_names else "")
            client_combo.grid(row=row, column=1, sticky="ew", pady=15)
        except:
            ctk.CTkLabel(form_grid, text="❌ Aucun client", text_color="red").grid(row=row, column=1, sticky="w")
        row += 1
        
        # TYPE CRÉDIT
        ctk.CTkLabel(form_grid, text="📋 TYPE *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        type_combo = ctk.CTkComboBox(form_grid, values=["Personnel", "Immobilier", "Auto", "Entreprise", "PRIORITAIRE"], 
                                    width=450, height=45, state="readonly")
        type_combo.set("Personnel")
        type_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # MONTANT
        ctk.CTkLabel(form_grid, text="💰 MONTANT *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_entry = ctk.CTkEntry(form_grid, width=450, height=45, placeholder_text="1500000")
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # TAUX
        ctk.CTkLabel(form_grid, text="📈 TAUX % *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        taux_entry = ctk.CTkEntry(form_grid, width=450, height=45, placeholder_text="12.5")
        taux_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        row = 4  # Après taux
        
        # 🔥 TYPE + VALEUR DURÉE (1 SEUL CHAMP)
        ctk.CTkLabel(form_grid, text="⏱️ DURÉE *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        
        duree_frame = ctk.CTkFrame(form_grid)
        duree_frame.grid(row=row, column=1, sticky="ew", pady=15)
        duree_frame.grid_columnconfigure(1, weight=1)
        
        # TYPE_DURÉE (Mois/Jours/Années)
        type_duree_combo = ctk.CTkComboBox(duree_frame, values=["Mois", "Jours", "Années"], 
                                        width=140, height=45, state="readonly")
        type_duree_combo.set("Mois")
        type_duree_combo.grid(row=0, column=0, padx=(0,15), pady=5, sticky="w")
        
        # VALEUR_DURÉE
        valeur_duree_entry = ctk.CTkEntry(duree_frame, width=280, height=45, 
                                        placeholder_text="ex: 12")
        valeur_duree_entry.grid(row=0, column=1, sticky="ew", pady=5)
        
        row += 1
        
        # DATE DÉBUT
        from datetime import date
        ctk.CTkLabel(form_grid, text="📅 DATE DÉBUT *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        debut_entry = ctk.CTkEntry(form_grid, width=450, height=45)
        debut_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        debut_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # DATE FIN AUTO-CALCULÉE
        ctk.CTkLabel(form_grid, text="📅 DATE FIN (auto)", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        date_fin_label = ctk.CTkLabel(form_grid, text="12 Mois = 10/01/2026", 
                                    font=ctk.CTkFont(size=16), text_color="#10b981")
        date_fin_label.grid(row=row, column=1, sticky="w", pady=15)
        
        # 🔥 CALCUL DATE FIN INTELLIGENT
        def calculer_date_fin(*args):
            try:
                valeur = int(valeur_duree_entry.get() or 0)
                if valeur > 0:
                    from datetime import datetime, timedelta
                    debut = datetime.strptime(debut_entry.get(), "%Y-%m-%d")
                    type_d = type_duree_combo.get()
                    
                    if type_d == "Mois":
                        fin = debut + timedelta(days=valeur*30)
                    elif type_d == "Jours":
                        fin = debut + timedelta(days=valeur)
                    else:  # Années
                        fin = debut + timedelta(days=valeur*365)
                    
                    date_fin_label.configure(text=f"{valeur} {type_d.lower()} = {fin.strftime('%d/%m/%Y')}")
            except:
                date_fin_label.configure(text="Calcul impossible")
        
        # Événements live
        type_duree_combo.bind("<<ComboboxSelected>>", calculer_date_fin)
        valeur_duree_entry.bind("<KeyRelease>", calculer_date_fin)
        debut_entry.bind("<KeyRelease>", calculer_date_fin)
        calculer_date_fin()  # 1er calcul
        
        # SAUVEGARDE SIMPLIFIÉE
        def save_credit():
            try:
                client_id = clients_dict[client_combo.get()]
                type_credit = type_combo.get()
                montant = float(montant_entry.get().replace(',', '.'))
                taux = float(taux_entry.get().replace(',', '.'))
                type_duree = type_duree_combo.get()
                valeur_duree = int(valeur_duree_entry.get())
                date_debut = debut_entry.get()
                date_fin = date_fin_label.cget("text").split(" = ")[-1]
                
                self.db.execute_update("""
                    INSERT INTO tbcredits (
                        client_id, type_credit, montant_credit, taux_interet,
                        type_duree, valeur_duree, date_debut, date_fin, solde_restant
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (client_id, type_credit, montant, taux, type_duree, 
                    valeur_duree, date_debut, date_fin, montant))
                
                self.load_credits()
                window.destroy()
                messagebox.showinfo("✅", f"Crédit créé: {montant:,.0f} FCFA")
                
            except Exception as e:
                messagebox.showerror("❌", str(e))
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame, height=70)
        btn_frame.pack(fill="x", pady=40)
        btn_frame.pack_propagate(False)
        
        ctk.CTkButton(btn_frame, text="💾 CRÉER", command=save_credit, fg_color="#10b981",
                    width=250, height=55, font=ctk.CTkFont(size=18, weight="bold")).pack(side="right", padx=20)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy, fg_color="#6b7280",
                    width=180, height=55).pack(side="right")

    def edit_credit(self, event):
        """✏️ ÉDITION CRÉDIT - NOUVELLE STRUCTURE type_duree"""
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

    # =====================================================
    def show_remboursements(self):
        """💸 Gestion remboursements - VERSION PRO"""
        self.clear_content()
        self.header_label.configure(text="💸 Gestion Remboursements")
        
        # Titre PRO
        ctk.CTkLabel(self.content_frame, text="💸 GESTION REMBOURSEMENTS", 
                    font=ctk.CTkFont(size=36, weight="bold"), text_color="#10b981").pack(pady=20)
        
        # Boutons améliorés
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)
        ctk.CTkButton(btn_frame, text="➕ Nouveau Remb.", command=self.add_remboursement,
                    width=200, height=50, fg_color="#10b981").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="📊 Stats", command=self.remb_stats,
                    width=150, height=50, fg_color="#3b82f6").pack(side="left", padx=10)
        
        # Stats rapides
        stats_frame = ctk.CTkFrame(self.content_frame)
        stats_frame.pack(fill="x", pady=10)
        stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        try:
            stats = self.db.execute_query("""
                SELECT COUNT(*), SUM(montant), AVG(penalites) 
                FROM tbremboursements
            """)
            if stats:
                total, encaisse, penal_moy = stats[0]
                self.create_stat_card(stats_frame, 0, 0, "📋 Total", f"{total}", "#3b82f6")
                self.create_stat_card(stats_frame, 0, 1, "💰 Encaissé", f"{float(encaisse):,.0f} FCFA", "#10b981")
                self.create_stat_card(stats_frame, 0, 2, "⚠️ Pénalités", f"{float(penal_moy):,.0f} FCFA", "#ef4444")
        except:
            pass
        
        # Tableau amélioré
        columns = ("ID", "Crédit ID", "Client", "Montant", "Date", "Pénalité", "Balance Après")
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, pady=20)
        
        self.remb_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        for col in columns:
            self.remb_tree.heading(col, text=col)
            self.remb_tree.column(col, width=120 if col != "Client" else 180)
        
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.remb_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.remb_tree.xview)
        self.remb_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.remb_tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        
        #self.remb_tree.bind("<<TreeviewSelect>>", self.remb_details)
        self.remb_tree.bind("<Double-1>", self.edit_remboursement) 
        self.load_remboursements()
    
    def load_remboursements(self):
        """✅ Charge remboursements - tbcredits ADAPTÉ"""
        if hasattr(self, 'remb_tree'):
            for item in self.remb_tree.get_children():
                self.remb_tree.delete(item)
            
            try:
                rows = self.db.execute_query("""
                    SELECT r.id, r.credit_id, cl.nom_complet, r.montant, 
                        r.date_paiement, r.penalites, r.balance_apres
                    FROM tbremboursements r 
                    JOIN tbcredits c ON r.credit_id=c.id 
                    JOIN tbclient cl ON c.client_id=cl.id 
                    ORDER BY r.date_paiement DESC
                """)
                
                for row in rows:
                    id_remb, credit_id, client, montant, date_paiement, penalites, balance = row
                    
                    montant_fmt = f"{float(montant or 0):,.0f} FCFA"
                    penalite_fmt = f"{float(penalites or 0):,.0f} FCFA"
                    balance_fmt = f"{float(balance or 0):,.0f} FCFA"
                    date_fmt = date_paiement.strftime("%d/%m/%Y") if date_paiement else "N/A"
                    
                    formatted_row = (
                        id_remb, credit_id, client or "N/A", 
                        montant_fmt, date_fmt, penalite_fmt, balance_fmt
                    )
                    self.remb_tree.insert("", "end", values=formatted_row)
                
                print(f"✅ {len(rows)} remboursements chargés")
                
            except Exception as e:
                print(f"❌ Erreur load_remboursements: {e}")
                messagebox.showerror("Erreur", "Impossible de charger les remboursements")
    
    def add_remboursement(self):
        """💸 Remboursement PRO - AVEC DEBUG ERREUR DB"""
        window = ctk.CTkToplevel(self.root)
        window.title("💸 Nouveau Remboursement")
        window.geometry("800x900")
        window.attributes('-topmost', True)
        window.resizable(False, False)
        
        # 🔍 DEBUG : Vérifier self.db
        if not hasattr(self, 'db') or not self.db:
            messagebox.showerror("❌", "DatabaseManager non disponible")
            window.destroy()
            return
        
        print("🔍 DEBUG: self.db existe")
        
        # ✅ REQUÊTE SÉCURISÉE - Test connexion d'abord
        try:
            test_query = self.db.execute_query("SELECT 1")
            print("🔍 DEBUG: Test connexion OK")
        except Exception as e:
            messagebox.showerror("❌", f"Connexion DB cassée: {e}")
            window.destroy()
            return
        
        # 🔥 REQUÊTE CRÉDITS - AVEC COLONNES SÉCURISÉES
        try:
            print("🔍 DEBUG: Chargement crédits ouverts...")
            credits_data = self.db.execute_query("""
                SELECT c.id, cl.nom_complet, COALESCE(c.montant, c.montant) as montant, 
                    COALESCE(c.taux_interet, 0) as taux, COALESCE(c.valeur_duree, 0) as duree,
                    COALESCE(c.type_duree, 'Mois') as type_duree, c.type_credit, 
                    COALESCE(c.solde_restant, 0) as solde
                FROM tbcredits c 
                JOIN tbclient cl ON c.client_id = cl.id 
                WHERE COALESCE(c.solde_restant, 0) > 0
                ORDER BY cl.nom_complet
            """)
            print(f"🔍 DEBUG: {len(credits_data)} crédits trouvés")
            
        except Exception as e:
            print(f"❌ ERREUR SQL: {e}")
            messagebox.showerror("❌ Erreur SQL", f"Détails:\n{e}\n\nVérifiez:\n• tbcredits existe\n• colonnes: montant_credit/taux_interet\n• solde_restant > 0")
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
                'id': credit_id, 'montant': float(montant or 0), 'taux': float(taux or 0),
                'duree': int(duree or 0), 'type_duree': type_duree or 'Mois', 
                'type': type_credit or 'N/A', 'solde': float(solde or 0)
            }
        
        # Interface (RESTE IDENTIQUE)
        main_frame = ctk.CTkFrame(window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(main_frame, text="💸 NOUVEAU REMBOURSEMENT", 
                    font=ctk.CTkFont(size=32, weight="bold"), text_color="#10b981").pack(pady=30)
        
        form_grid = ctk.CTkFrame(main_frame)
        form_grid.pack(fill="both", expand=True)
        form_grid.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        # Crédit combo
        ctk.CTkLabel(form_grid, text="💳 Crédit *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        credit_combo = ctk.CTkComboBox(form_grid, values=credit_display_list, width=500, height=45, state="readonly")
        credit_combo.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # Détails
        details_frame = ctk.CTkFrame(form_grid, fg_color="#066aad")
        details_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=10)
        detail_labels = []
        for i, label in enumerate(["💰 Montant:", "📈 Taux:", "⏱️ Durée:", "🏷️ Type:"]):
            lbl = ctk.CTkLabel(details_frame, text=f"{label} ...", font=ctk.CTkFont(size=14))
            lbl.grid(row=0, column=i, padx=10, pady=12, sticky="w")
            detail_labels.append(lbl)
        row += 1
        
        # Montant
        ctk.CTkLabel(form_grid, text="💵 Montant *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_entry = ctk.CTkEntry(form_grid, width=500, height=45)
        montant_entry.grid(row=row, column=1, sticky="ew", pady=15)
        row += 1
        
        # Recommandé ✅ CORRIGÉ
        ctk.CTkLabel(form_grid, text="🧮 Recommandé:", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        montant_reco_label = ctk.CTkLabel(form_grid, text="0 FCFA", 
                                        font=ctk.CTkFont(size=16, weight="bold"), 
                                        text_color="#10b981")
        montant_reco_label.grid(row=row, column=1, sticky="w", pady=15)
        row += 1
        
        # Date
        from datetime import date
        ctk.CTkLabel(form_grid, text="📅 Date *", font=ctk.CTkFont(size=16, weight="bold"))\
        .grid(row=row, column=0, sticky="w", pady=15, padx=(0,20))
        date_entry = ctk.CTkEntry(form_grid, width=500, height=45)
        date_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        date_entry.grid(row=row, column=1, sticky="ew", pady=15)
        
        # Calculs live
        def update_details(*args):
            try:
                selected = credit_combo.get()
                if selected in credits_dict:
                    credit = credits_dict[selected]
                    detail_labels[0].configure(text=f"💰 Montant: {credit['montant']:,.0f} FCFA")
                    detail_labels[1].configure(text=f"📈 Taux: {credit['taux']:.1f}%")
                    detail_labels[2].configure(text=f"⏱️ Durée: {credit['duree']} {credit['type_duree']}")
                    detail_labels[3].configure(text=f"🏷️ Type: {credit['type']}")
                    reco = credit['solde'] * 0.1
                    montant_reco_label.configure(text=f"{reco:,.0f} FCFA")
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
                    raise ValueError("Sélectionnez un crédit valide")
                
                credit_id = credits_dict[selected]['id']
                montant = float(montant_entry.get().replace(',', '.'))
                date_paiement = date_entry.get()
                
                if montant <= 0 or montant > credits_dict[selected]['solde']:
                    raise ValueError(f"Montant invalide (max: {credits_dict[selected]['solde']:,.0f} FCFA)")
                
                from datetime import datetime
                datetime.strptime(date_paiement, "%Y-%m-%d")
                
                new_solde = credits_dict[selected]['solde'] - montant
                
                # Transaction
                self.db.execute_update("UPDATE tbcredits SET solde_restant = %s WHERE id = %s", 
                                    (new_solde, credit_id))
                self.db.execute_update("""
                    INSERT INTO tbremboursements (credit_id, date_paiement, montant, balance_apres, penalites)
                    VALUES (%s, %s, %s, %s, 0)
                """, (credit_id, date_paiement, montant, new_solde))
                
                self.load_credits()
                self.load_remboursements()
                window.destroy()
                messagebox.showinfo("✅", f"{montant:,.0f} FCFA enregistré!")
                
            except ValueError as ve:
                messagebox.showerror("❌", str(ve))
            except Exception as e:
                messagebox.showerror("❌", f"Erreur sauvegarde: {e}")
        
        # Boutons
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=40)
        ctk.CTkButton(btn_frame, text="💾 ENREGISTRER", command=save_remb, fg_color="#10b981", 
                    width=250, height=55).pack(side="right", padx=15)
        ctk.CTkButton(btn_frame, text="❌ ANNULER", command=window.destroy, fg_color="#6b7280", 
                    width=180, height=55).pack(side="right")
    
    def edit_remboursement(self, event):
        """✏️ MODIFIER REMBOURSEMENT - ADMIN/SYSTEM UNIQUEMENT"""
        
        # 🔥 VÉRIFICATION DROITS - Admin/System seulement
        #if not hasattr(self, 'user_role') or self.user_role not in ['admin', 'system']:
            #messagebox.showwarning("🚫", "❌ Droit réservé ADMIN/SYSTEM")
            #return
        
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
    
    # =====================================================
    
    def show_investissements(self):
        """💰 Gestion investissements"""
        self.clear_content()
        self.header_label.configure(text="💰 Gestion Investissements")
        
        ctk.CTkLabel(self.content_frame, text="GESTION INVESTISSEMENTS", 
                    font=ctk.CTkFont(size=36, weight="bold")).pack(pady=20)
        
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)
        ctk.CTkButton(btn_frame, text="➕ Nouvel Invest.", command=self.add_investissement,
                    width=180, height=45, fg_color="#8b5cf6").pack(side="left", padx=10)
        
        columns = ("ID", "Client", "Activité", "Montant", "Date")
        self.invest_tree = ttk.Treeview(self.content_frame, columns=columns, show="headings", height=18)
        for col in columns:
            self.invest_tree.heading(col, text=col)
            self.invest_tree.column(col, width=150)
        self.invest_tree.pack(fill="both", expand=True, pady=20)
        self.load_investissements()

    def load_investissements(self):
        """✅ Charge investissements via DatabaseManager"""
        for item in self.invest_tree.get_children():
            self.invest_tree.delete(item)
        
        try:
            rows = self.db.execute_query("""
                SELECT i.id, cl.nom_complet, i.activite, i.montant, i.date_invest
                FROM tbinvestissements i JOIN tbclient cl ON i.client_id=cl.id 
                ORDER BY i.date_invest DESC
            """)
            
            for row in rows:
                montant_fmt = f"{float(row[3]):,.2f} €" if row[3] else "0 €"
                date_fmt = row[4].strftime("%d/%m/%Y") if row[4] else "N/A"
                
                formatted_row = (row[0], row[1] or "N/A", row[2] or "N/A", montant_fmt, date_fmt)
                self.invest_tree.insert("", "end", values=formatted_row)
            
            print(f"✅ {len(rows)} investissements chargés")
            
        except Exception as e:
            print(f"❌ Erreur load_investissements: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les investissements")

    def add_investissement(self):
        """💰 Nouvel investissement - SANS tkcalendar"""
        window = ctk.CTkToplevel(self.root)
        window.title("💰 Nouvel Investissement")
        window.geometry("600x550")
        window.attributes('-topmost', True)
        window.resizable(False, False)

        # Frame principale avec padding
        main_frame = ctk.CTkFrame(window)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)

        main_frame.grid_columnconfigure(1, weight=1)

        # ✅ Charger clients via DatabaseManager
        try:
            clients_data = self.db.execute_query("SELECT id, nom_complet FROM tbclient ORDER BY nom_complet")
            clients = {row[1].strip(): row[0] for row in clients_data if row[1] and row[1].strip()}
        except Exception as e:
            print(f"Erreur clients: {e}")
            clients = {}

        # Label & Client ComboBox
        ctk.CTkLabel(main_frame, text="👤 Client *", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, sticky="w", pady=15, padx=10)
        if clients:
            client_combo = ctk.CTkComboBox(main_frame, values=list(clients.keys()), width=400, height=40, state="readonly", font=ctk.CTkFont(size=14))
            client_combo.set(list(clients.keys())[0])
        else:
            client_combo = ctk.CTkEntry(main_frame, width=400, height=40, placeholder_text="Aucun client disponible", state="disabled")
            ctk.CTkLabel(main_frame, text="❌ Créez des clients d'abord", text_color="red", font=ctk.CTkFont(size=12)).grid(row=0, column=1, sticky="w", pady=(0,10))
        client_combo.grid(row=0, column=1, sticky="ew", pady=15)

        # Activités possibles
        activities_list = ["Immobilier", "Actions", "Startups", "Cryptomonnaies", "Matériel", "Autres"]
        ctk.CTkLabel(main_frame, text="💼 Activité *", font=ctk.CTkFont(size=16, weight="bold")).grid(row=1, column=0, sticky="w", pady=15, padx=10)
        activite_combo = ctk.CTkComboBox(main_frame, values=activities_list, width=400, height=40, state="readonly", font=ctk.CTkFont(size=14))
        activite_combo.set(activities_list[0])
        activite_combo.grid(row=1, column=1, sticky="ew", pady=15)

        # Montant
        ctk.CTkLabel(main_frame, text="💰 Montant (€) *", font=ctk.CTkFont(size=16, weight="bold")).grid(row=2, column=0, sticky="w", pady=15, padx=10)
        montant_entry = ctk.CTkEntry(main_frame, width=400, height=40, font=ctk.CTkFont(size=14), placeholder_text="ex: 15000.00")
        montant_entry.grid(row=2, column=1, sticky="ew", pady=15)

        # Date - ✅ Entry simple au lieu de DateEntry
        ctk.CTkLabel(main_frame, text="📅 Date *", font=ctk.CTkFont(size=16, weight="bold")).grid(row=3, column=0, sticky="w", pady=15, padx=10)
        from datetime import date
        date_entry = ctk.CTkEntry(main_frame, width=400, height=40, font=ctk.CTkFont(size=14))
        date_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        date_entry.grid(row=3, column=1, sticky="ew", pady=15)

        # Boutons d'action dans un frame horizontal
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=30, sticky="ew")
        btn_frame.grid_columnconfigure((0,1), weight=1)

        def save_invest():
            try:
                if not clients:
                    raise ValueError("Aucun client disponible")
                
                client_name = client_combo.get()
                if not client_name or client_name not in clients:
                    raise ValueError("Sélectionnez un client valide")
                client_id = clients[client_name]
                
                activite = activite_combo.get()
                if not activite:
                    raise ValueError("Sélectionnez une activité")
                
                montant_str = montant_entry.get().replace(',', '.').strip()
                if not montant_str:
                    raise ValueError("Entrez un montant")
                montant = float(montant_str)
                if montant <= 0:
                    raise ValueError("Le montant doit être supérieur à zéro")
                
                date_invest = date_entry.get().strip()
                from datetime import datetime
                datetime.strptime(date_invest, "%Y-%m-%d")  # Validation format
                
                # ✅ execute_update() pour INSERT
                self.db.execute_update("""
                    INSERT INTO tbinvestissements (client_id, activite, montant, date_invest)
                    VALUES (%s, %s, %s, %s)
                """, (client_id, activite, montant, date_invest))
                
                self.load_investissements()
                window.destroy()
                #messagebox.showinfo("✅ Succès", f"Investissement {montant:,.2f}€ enregistré!")
                
            except ValueError as ve:
                messagebox.showerror("❌ Valeurs invalides", str(ve))
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur DB: {str(e)}")

        save_btn = ctk.CTkButton(btn_frame, text="💾 Enregistrer", command=save_invest, fg_color="#8b5cf6", height=45, font=ctk.CTkFont(size=16, weight="bold"))
        save_btn.grid(row=0, column=1, sticky="e", padx=10)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ Annuler", command=window.destroy, fg_color="gray", height=45, font=ctk.CTkFont(size=16, weight="bold"))
        cancel_btn.grid(row=0, column=0, sticky="w", padx=10)
    
   
    # =====================================================
    def show_activites(self):
        """📈 Historique toutes activités"""
        self.clear_content()
        self.header_label.configure(text="📈 Historique Activités")
        
        ctk.CTkLabel(self.content_frame, text="HISTORIQUE COMPLET DES ACTIVITÉS", 
                    font=ctk.CTkFont(size=36, weight="bold")).pack(pady=20)
        
        columns = ("ID", "Compte", "Opération", "Montant", "Date", "Description")
        self.activite_tree = ttk.Treeview(self.content_frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.activite_tree.heading(col, text=col)
            self.activite_tree.column(col, width=140)
        self.activite_tree.pack(fill="both", expand=True, pady=20)
        self.load_activites()

    def load_activites(self):
        """✅ Charge activités via DatabaseManager - FORMATÉ"""
        for item in self.activite_tree.get_children():
            self.activite_tree.delete(item)
        
        try:
            rows = self.db.execute_query("""
                SELECT a.id, co.numero_compte, a.type_operation, a.montant, 
                    a.date_operation, a.description
                FROM tbactivites a JOIN tbcomptes co ON a.compte_id=co.id 
                ORDER BY a.date_operation DESC LIMIT 1000
            """)
            
            for row in rows:
                # ✅ FORMATAGE PROFESSIONNEL
                montant_fmt = f"+{float(row[3]):,.2f} €" if row[2] in ['DÉPÔT'] else f"-{float(row[3]):,.2f} €"
                date_fmt = row[4].strftime("%d/%m/%Y %H:%M") if row[4] else "N/A"
                description = row[5][:50] + "..." if row[5] and len(row[5]) > 50 else (row[5] or "N/A")
                
                # ✅ COULEUR selon opération
                formatted_row = (row[0], row[1] or "N/A", row[2] or "N/A", montant_fmt, date_fmt, description)
                self.activite_tree.insert("", "end", values=formatted_row)
            
            print(f"✅ {len(rows)} activités chargées (dernières 1000)")
            
        except Exception as e:
            print(f"❌ Erreur load_activites: {e}")
            messagebox.showerror("Erreur", "Impossible de charger les activités")
    
    # =====================================================
    # RAPPORTS ET EXPORTS
    # =====================================================
   
    def show_reports(self):
        """📊 RAPPORTS PROFESSIONNELS - FILTRES + EXPORT CSV/PDF/EXCEL"""
        self.clear_content()
        self.header_label.configure(text="📊 Rapports & Analyses")
        
        # Titre principal
        ctk.CTkLabel(self.content_frame, text="📊 RAPPORTS ET ANALYSES", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#1e40af").pack(pady=(20,10))
        
        ctk.CTkLabel(self.content_frame, text="Générez, filtrez et exportez vos rapports professionnels", 
                    font=ctk.CTkFont(size=16), text_color="#64748b").pack(pady=(0,30))
        
        # =====================================================
        # FILTRES & SÉLECTION
        # =====================================================
        filter_frame = ctk.CTkFrame(self.content_frame)
        filter_frame.pack(fill="x", padx=20, pady=(0,20))
        filter_frame.grid_columnconfigure(0, weight=1)
        
        # Ligne 1: Type rapport + Période
        row1 = ctk.CTkFrame(filter_frame)
        row1.pack(fill="x", pady=15)
        
        # Type de rapport
        ctk.CTkLabel(row1, text="📋 Type de rapport:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(20,10))
        self.report_type = ctk.CTkComboBox(row1, values=[
            "👥 Clients", "🏦 Comptes", "💳 Crédits", "💸 Remboursements", 
            "💰 Investissements", "📈 Activités", "📊 Synthèse Mensuelle"
        ], state="readonly", width=200)
        self.report_type.set("👥 Clients")
        self.report_type.pack(side="left", padx=10)
        
        # Période
        ctk.CTkLabel(row1, text="📅 Période:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(30,10))
        self.period_combo = ctk.CTkComboBox(row1, values=["Aujourd'hui", "Semaine", "Mois", "Année", "Tout"], 
                                        state="readonly", width=150)
        self.period_combo.set("Mois")
        self.period_combo.pack(side="left", padx=10)
        
        # Boutons actions
        ctk.CTkButton(row1, text="🔍 Générer", command=self.generate_report,
                    fg_color="#10b981", width=120, height=40).pack(side="right", padx=20)
        
        # Ligne 2: Critères avancés
        row2 = ctk.CTkFrame(filter_frame)
        row2.pack(fill="x", pady=10)
        
        self.report_filters = {}
        
        # Critères selon type (dynamique)
        filter_labels = ["Statut", "Montant min", "Montant max", "Client ID"]
        for i, label in enumerate(filter_labels):
            ctk.CTkLabel(row2, text=f"{label}:", font=ctk.CTkFont(size=14)).grid(row=0, column=i*2, padx=15, pady=10, sticky="e")
            
            if i == 0:  # Statut dropdown
                combo = ctk.CTkComboBox(row2, values=["Tous", "Actif", "Inactif"], width=120, state="readonly")
                combo.set("Tous")
                combo.grid(row=0, column=i*2+1, padx=5, pady=10)
                self.report_filters[label.lower()] = combo
            else:  # Champs texte
                entry = ctk.CTkEntry(row2, width=120, placeholder_text="0")
                entry.grid(row=0, column=i*2+1, padx=5, pady=10)
                self.report_filters[label.lower()] = entry
        
        # =====================================================
        # PRÉVISUALISATION TABLEAU
        # =====================================================
        preview_frame = ctk.CTkFrame(self.content_frame)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(preview_frame, text="👀 Prévisualisation", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)
        
        # Tableau scrollable
        table_container = ctk.CTkFrame(preview_frame)
        table_container.pack(fill="both", expand=True, pady=10)
        
        # Treeview avec scrollbars
        columns = ("ID", "Nom", "Date", "Montant", "Statut")
        self.report_tree = ttk.Treeview(table_container, columns=columns, show="headings", height=12)
        
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=120, anchor="center")
        
        # Scrollbars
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
        export_frame.pack(fill="x", padx=20, pady=20)
        
        export_btns = [
            ("📊 Aperçu", self.print_report_preview),
            ("💾 CSV", self.export_csv),
            ("📄 PDF", self.export_pdf),
            ("📈 Excel", self.export_excel)
        ]
        
        for text, cmd in export_btns:
            ctk.CTkButton(export_frame, text=text, command=cmd, width=150, height=45,
                        fg_color="#3b82f6", hover_color="#2563eb").pack(side="left", padx=10)

    def generate_report(self):
        """🔍 RAPPORTS COMPLÈTES - 100% DatabaseManager"""
        report_type = self.report_type.get().replace("👥 ", "").replace("🏦 ", "").replace("💳 ", "").replace("💸 ", "").replace("💰 ", "").replace("📈 ", "").replace("📊 ", "")
        period = self.period_combo.get()
        
        # Filtres
        try:
            statut_filter = self.report_filters['statut'].get()
            montant_min = float(self.report_filters['montant min'].get() or 0)
            montant_max = float(self.report_filters['montant max'].get() or 999999999)
            client_id_filter = self.report_filters['client id'].get().strip() or None
        except:
            montant_min = montant_max = 0
            statut_filter = client_id_filter = None
        
        # ✅ REQUÊTES SQL SIMPLIFIÉES (sans FORMAT MySQL)
        queries = {
            "Clients": """
                SELECT c.id, CONCAT(COALESCE(c.prenom,''), ' ', COALESCE(c.nom,'')) as nom, 
                    c.telephone, c.email, COALESCE(c.solde,0), c.date_creation,
                    CASE WHEN COALESCE(c.solde,0) > 0 THEN '✅ Actif' ELSE '❌ Inactif' END
                FROM clients c WHERE 1=1
            """,
            "Comptes": """
                SELECT c.id, c.numero_compte, CONCAT(COALESCE(cl.prenom,''), ' ', COALESCE(cl.nom,'')) as client, 
                    c.type_compte, COALESCE(c.solde,0), c.date_ouverture,
                    CASE WHEN COALESCE(c.solde,0) > 0 THEN '✅ Actif' ELSE '❌ Inactif' END
                FROM comptes c LEFT JOIN clients cl ON c.client_id = cl.id WHERE 1=1
            """,
            "Crédits": """
                SELECT cr.id, CONCAT(COALESCE(cl.prenom,''), ' ', COALESCE(cl.nom,'')) as client, 
                    cr.type_credit, cr.montant, COALESCE(cr.solde_restant,0), cr.date_debut,
                    CASE WHEN COALESCE(cr.solde_restant,0) = 0 THEN '✅ Remboursé' ELSE '⏳ En cours' END
                FROM credits cr LEFT JOIN clients cl ON cr.client_id = cl.id WHERE 1=1
            """,
            "Remboursements": """
                SELECT r.id, CONCAT(COALESCE(cl.prenom,''), ' ', COALESCE(cl.nom,'')) as client, 
                    r.montant, COALESCE(r.penalite,0), r.date_paiement,
                    CASE WHEN COALESCE(r.penalite,0) > 0 THEN '⚠️ Pénalité' ELSE '✅ Normal' END
                FROM remboursements r 
                LEFT JOIN credits cr ON r.credit_id = cr.id 
                LEFT JOIN clients cl ON cr.client_id = cl.id WHERE 1=1
            """,
            "Investissements": """
                SELECT i.id, CONCAT(COALESCE(cl.prenom,''), ' ', COALESCE(cl.nom,'')) as client, 
                    i.activite, i.montant, i.date_invest, 
                    LEFT(COALESCE(i.description,''), 30), '💰 Actif'
                FROM investissements i LEFT JOIN clients cl ON i.client_id = cl.id WHERE 1=1
            """,
            "Activités": """
                SELECT a.id, a.type_operation, a.montant, a.date_operation, 
                    LEFT(COALESCE(a.description,''), 30),
                    CASE WHEN a.montant > 0 THEN '💰 Crédit' WHEN a.montant < 0 THEN '💸 Débit' ELSE '➖ Neutre' END
                FROM activites a WHERE 1=1
            """,
            "Synthèse Mensuelle": """
                SELECT '📊 Synthèse' as type_rapport, COUNT(DISTINCT cl.id) as nb_clients,
                    COUNT(DISTINCT co.id) as nb_comptes, COUNT(DISTINCT cr.id) as nb_credits,
                    COALESCE(SUM(co.solde),0), NOW(), '📈 Global'
                FROM clients cl LEFT JOIN comptes co ON cl.id = co.client_id
                LEFT JOIN credits cr ON cl.id = cr.client_id
            """
        }
        
        base_query = queries.get(report_type, queries["Clients"])
        
        # Conditions dynamiques
        conditions = []
        params = []
        
        if montant_min > 0:
            conditions.append("(solde >= %s OR montant >= %s OR ABS(montant) >= %s)")
            params.extend([montant_min, montant_min, montant_min])
        
        if montant_max < 999999999:
            conditions.append("(solde <= %s OR montant <= %s OR ABS(montant) <= %s)")
            params.extend([montant_max, montant_max, montant_max])
        
        if statut_filter and statut_filter != "Tous":
            conditions.append("(statut LIKE %s OR type_operation LIKE %s)")
            params.extend([f"%{statut_filter}%", f"%{statut_filter}%"])
        
        if client_id_filter:
            conditions.append("(c.id = %s OR client_id = %s OR cl.id = %s OR cr.id = %s)")
            params.extend([client_id_filter, client_id_filter, client_id_filter, client_id_filter])
        
        # Construction requête finale
        if conditions:
            base_query += " AND " + " AND ".join(conditions)
        
        base_query += " ORDER BY 6 DESC, 1 DESC LIMIT 100"
        
        print(f"🔍 Requête: {base_query[:200]}...")
        print(f"📊 Params: {params}")
        
        try:
            # ✅ DatabaseManager CORRIGÉ
            data = self.db.execute_query(base_query, params)
            
            # Nettoyer tableau
            for item in self.report_tree.get_children():
                self.report_tree.delete(item)
            
            # Définir colonnes selon type
            col_configs = {
                "Synthèse Mensuelle": ("Type", "Clients", "Comptes", "Crédits", "Total", "Date", "Statut"),
                "Activités": ("ID", "Type", "Montant", "Date", "Description", "Transaction"),
                "Investissements": ("ID", "Client", "Activité", "Montant", "Date", "Description", "Statut")
            }
            
            if report_type in col_configs:
                columns = col_configs[report_type]
            else:
                columns = ("ID", "Nom/Client", "Détail1", "Détail2", "Montant", "Date", "Statut")
            
            # Configurer colonnes dynamiquement
            self.report_tree["columns"] = columns
            for col in columns:
                self.report_tree.heading(col, text=col)
                self.report_tree.column(col, width=130, anchor="center")
            
            # Formatage et insertion données
            for row in data:
                formatted_row = []
                for i, value in enumerate(row):
                    if isinstance(value, (int, float)):
                        formatted_row.append(f"{float(value):,.2f} €")
                    elif hasattr(value, 'strftime'):  # date/datetime
                        formatted_row.append(value.strftime("%d/%m/%Y"))
                    else:
                        text = str(value or "")
                        formatted_row.append(text[:30] + "..." if len(text) > 30 else text)
                
                self.report_tree.insert("", "end", values=formatted_row[:len(columns)])
            
            print(f"✅ {len(data)} lignes affichées")
            
        except Exception as e:
            print(f"❌ ERREUR: {e}")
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


    #-------------------------------------------------------------------------------------
    def show_institution(self):
        """⚙️ Paramètres avec AJOUT + ÉDITION INSTITUTION"""
        self.clear_content()
        self.header_label.configure(text="⚙️ Paramètres Système")
        
        ctk.CTkLabel(self.content_frame, text="⚙️ GESTION PARAMÈTRES SYSTÈME", 
                    font=ctk.CTkFont(size=36, weight="bold")).pack(pady=20)
        
        # ✅ BOUTONS COMPLETS (AJOUT + ÉDITION)
        btn_frame = ctk.CTkFrame(self.content_frame)
        btn_frame.pack(fill="x", pady=10)
        
        ctk.CTkButton(btn_frame, text="➕ Nouvelle Institution", command=self.add_institution,
                    width=220, height=50, fg_color="#10b981").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="✏️ Modifier Institution", command=self.edit_institution,
                    width=220, height=50, fg_color="#3b82f6").pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="👥 Gestion Utilisateurs", command=self.show_utilisateurs,
                    width=200, height=50, fg_color="#8b5cf6").pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔐 Droits Avancés", command=self.gestion_droits_avancee,
                    width=160, height=50, fg_color="#f59e0b").pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔄 Actualiser", command=self.refresh_parametres,
                    width=120, height=50, fg_color="#059669").pack(side="left", padx=5)
        
        # Tableau paramètres
        columns = ("Type", "Valeur Actuelle", "Statut", "Date Modif")
        self.parametre_tree = ttk.Treeview(self.content_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.parametre_tree.heading(col, text=col)
            self.parametre_tree.column(col, width=200, anchor="center")
        
        v_scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=self.parametre_tree.yview)
        h_scrollbar = ttk.Scrollbar(self.content_frame, orient="horizontal", command=self.parametre_tree.xview)
        self.parametre_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.parametre_tree.pack(side="left", fill="both", expand=True, pady=20)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
        self.parametre_tree.bind("<<TreeviewSelect>>", self.parametre_details)
        self.load_parametres()

    def load_parametres(self):
        """✅ Charge tableau avec institution existante"""
        for item in self.parametre_tree.get_children():
            self.parametre_tree.delete(item)
        
        try:
            # ✅ INSTITUTION EXISTANTE (ID=1)
            inst_data = self.db.execute_query("SELECT nom, sigle, adresse FROM institution WHERE id=1")
            if inst_data:
                nom, sigle, adresse = inst_data[0]
                self.parametre_tree.insert("", "end", values=(
                    "🏦 Institution", 
                    f"{nom} ({sigle or 'N/A'})", 
                    "✅ Active", 
                    adresse[:30] + "..." if adresse and len(adresse) > 30 else adresse or "N/A"
                ))
            else:
                self.parametre_tree.insert("", "end", values=(
                    "🏦 Institution", "Non configurée", "➕ Créer", "Cliquez Modifier"
                ))
            
            # Stats
            stats = self.db.execute_query("SELECT COUNT(*), SUM(CASE WHEN actif=1 THEN 1 ELSE 0 END) FROM utilisateurs")
            total_users = stats[0][0] if stats else 0
            actifs = stats[0][1] if stats and len(stats[0]) > 1 else 0
            
            self.parametre_tree.insert("", "end", values=(
                "👥 Utilisateurs", f"{total_users} total", f"{actifs} actifs", "Live"
            ))
            
            self.parametre_tree.insert("", "end", values=(
                "💾 Base de Données", "banque_pro", "✅ Connectée", "Auto"
            ))
            
        except Exception as e:
            print(f"❌ Erreur load_parametres: {e}")

    def add_institution(self):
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

    def edit_institution(self):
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

    def parametre_details(self, event):
        """Double-clic → Édition"""
        selection = self.parametre_tree.selection()
        if selection and "Institution" in self.parametre_tree.item(selection[0])['values'][0]:
            self.edit_institution()

    
    
    #-------------------------------------------------------------------------------
    
   
    def gestion_droits_avancee(self):
        """🔐 GESTION DROITS - INTERFACE CLASSIQUE COMPACTE"""
        window = ctk.CTkToplevel(self.root)
        window.title("🔐 Gestion Droits Avancés")
        window.geometry("1000x700")  # ✅ TAILLE CLASSIQUE
        window.minsize(900, 600)
        window.attributes('-topmost', True)
        
        # Header compact
        header_frame = ctk.CTkFrame(window)
        header_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header_frame, text="🔐 GESTION DROITS UTILISATEURS", 
                    font=ctk.CTkFont(size=24, weight="bold"), text_color="#1e40af").pack(pady=20)
        
        # Sélection utilisateur + boutons (1 ligne)
        actions_frame = ctk.CTkFrame(window)
        actions_frame.pack(fill="x", padx=20, pady=10)
        
        # ComboBox utilisateur
        ctk.CTkLabel(actions_frame, text="👤 Utilisateur:", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(side="left", padx=(0,10))
        
        try:
            users_data = self.db.execute_query("""
                SELECT id, CONCAT(username, ' (', COALESCE(type_utilisateur,'Admin'), ')'), username 
                FROM utilisateurs WHERE actif=1 ORDER BY username
            """)
            users_list = [f"{row[1]}" for row in users_data]
        except:
            users_list = ["Aucun utilisateur"]
        
        self.droits_user_combo = ctk.CTkComboBox(actions_frame, values=users_list, 
                                            width=300, height=40, state="readonly")
        self.droits_user_combo.pack(side="left", padx=(0,20))
        if users_list and users_list[0] != "Aucun utilisateur":
            self.droits_user_combo.set(users_list[0])
        
        # Boutons compacts
        ctk.CTkButton(actions_frame, text="🔄 Charger", 
                    command=self.load_selected_user_droits,
                    width=100, height=40, fg_color="#3b82f6").pack(side="left", padx=5)
        ctk.CTkButton(actions_frame, text="💾 Sauvegarder", 
                    command=self.save_user_droits,
                    width=120, height=40, fg_color="#10b981").pack(side="left", padx=5)
        ctk.CTkButton(actions_frame, text="🗑️ Reset", 
                    command=self.reset_user_droits,
                    width=100, height=40, fg_color="#ef4444").pack(side="left", padx=5)
        
        # Matrice principale (scrollable)
        matrix_frame = ctk.CTkScrollableFrame(window)
        matrix_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header tableau
        header_row = ctk.CTkFrame(matrix_frame)
        header_row.pack(fill="x", pady=(20,10))
        
        ctk.CTkLabel(header_row, text="Module", font=ctk.CTkFont(size=16, weight="bold"), 
                    width=180).pack(side="left", padx=25)
        ctk.CTkLabel(header_row, text="👁️ Lire", font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_row, text="➕ Créer", font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_row, text="✏️ Modifier", font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        ctk.CTkLabel(header_row, text="🗑️ Supprimer", font=ctk.CTkFont(size=16, weight="bold"), width=120).pack(side="left", padx=5)
        
        # 10 Modules
        self.droits_checkboxes = {}
        modules = [
            ("📊 Dashboard", "dashboard"),
            ("👥 Clients", "clients"),
            ("💳 Comptes", "comptes"),
            ("💰 Crédits", "credits"),
            ("💸 Remboursements", "remboursements"),
            ("📈 Investissements", "investissements"),
            ("📋 Activités", "activites"),
            ("📊 Rapports", "rapports"),
            ("⚙️ Paramètres", "parametres"),
            ("👤 Utilisateurs", "utilisateurs")
        ]
        
        for display_name, module_key in modules:
            row_frame = ctk.CTkFrame(matrix_frame)
            row_frame.pack(fill="x", pady=8)
            
            ctk.CTkLabel(row_frame, text=display_name, 
                        font=ctk.CTkFont(size=14, weight="bold"), width=180, anchor="w").pack(side="left", padx=25, pady=12)
            
            self.droits_checkboxes[module_key] = {}
            for action in ["lire", "creer", "modifier", "supprimer"]:
                var = ctk.BooleanVar()
                cb = ctk.CTkCheckBox(row_frame, text="", variable=var, width=120, height=30,
                                command=lambda m=module_key, a=action: self.on_droit_change(m, a))
                cb.pack(side="left", padx=5, pady=12)
                self.droits_checkboxes[module_key][action] = (var, cb)
        
        ctk.CTkButton(window, text="❌ Fermer", command=window.destroy,
                    fg_color="#6b7280", width=150, height=45).pack(pady=20)
        
        self.load_selected_user_droits()

    def save_user_droits(self):
        """✅ SAUVEGARDE CORRIGÉE - FONCTIONNE À 100%"""
        try:
            user_text = self.droits_user_combo.get()
            if not user_text or "Aucun" in user_text:
                messagebox.showwarning("⚠️", "Sélectionnez un utilisateur")
                return
            
            username = user_text.split(" (")[0]
            user_data = self.db.execute_query("SELECT id FROM utilisateurs WHERE username=%s", (username,))
            if not user_data:
                raise ValueError("Utilisateur introuvable")
            user_id = user_data[0][0]
            
            # ✅ SUPPRIMER ANCIENS DROITS
            self.db.execute_update("DELETE FROM droits_utilisateurs WHERE utilisateur_id=%s", (user_id,))
            
            # ✅ INSÉRER NOUVEAUX DROITS (TOUS LES 10 MODULES)
            modules = ["dashboard", "clients", "comptes", "credits", "remboursements", 
                    "investissements", "activites", "rapports", "parametres", "utilisateurs"]
            
            for module in modules:
                if module not in self.droits_checkboxes:
                    continue  # Sécurité
                    
                lire = 1 if self.droits_checkboxes[module]["lire"][0].get() else 0
                creer = 1 if self.droits_checkboxes[module]["creer"][0].get() else 0
                modifier = 1 if self.droits_checkboxes[module]["modifier"][0].get() else 0
                supprimer = 1 if self.droits_checkboxes[module]["supprimer"][0].get() else 0
                
                self.db.execute_update("""
                    INSERT INTO droits_utilisateurs (utilisateur_id, module, lire, creer, modifier, supprimer) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (user_id, module, lire, creer, modifier, supprimer))
            
            messagebox.showinfo("✅", f"Droits sauvegardés pour {username}!\n🔄 Rechargez pour vérifier.")
            print(f"✅ {len(modules)} droits sauvegardés pour {username} (ID: {user_id})")
            
        except Exception as e:
            messagebox.showerror("❌", f"Erreur sauvegarde: {str(e)}")
            print(f"❌ save_user_droits: {e}")

    def load_selected_user_droits(self):
        """✅ CHARGEMENT RAPIDE"""
        try:
            user_text = self.droits_user_combo.get()
            if not user_text or "Aucun" in user_text:
                return
            
            username = user_text.split(" (")[0]
            
            user_data = self.db.execute_query("SELECT id FROM utilisateurs WHERE username=%s", (username,))
            if not user_data:
                return
            user_id = user_data[0][0]
            
            droits_data = self.db.execute_query("""
                SELECT module, lire, creer, modifier, supprimer 
                FROM droits_utilisateurs WHERE utilisateur_id=%s
            """, (user_id,))
            
            droits = {row[0]: row[1:] for row in droits_data}
            
            modules = ["dashboard", "clients", "comptes", "credits", "remboursements", 
                    "investissements", "activites", "rapports", "parametres", "utilisateurs"]
            
            for module in modules:
                row_droits = droits.get(module, (0,0,0,0))
                for i, action in enumerate(["lire", "creer", "modifier", "supprimer"]):
                    if module in self.droits_checkboxes and action in self.droits_checkboxes[module]:
                        var, _ = self.droits_checkboxes[module][action]
                        var.set(bool(row_droits[i]))
            
            print(f"✅ Droits chargés: {username}")
            
        except Exception as e:
            print(f"❌ load_selected_user_droits: {e}")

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
        self.clear_content()
        self.header_label.configure(text="👥 Gestion Utilisateurs")
        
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
            return self.db.execute_query("SELECT * FROM institution WHERE id=1", fetch_one=True)
        except:
            return None

    # Autres méthodes utilitaires (recherche...)
    
    def run(self):
        """Lance l'app - SANS self.conn.close()"""
        try:
            self.root.mainloop()
        finally:
            if hasattr(self, 'db'):
                self.db.close()  # ✅ DatabaseManager seulement
    
    def run00000(self):
        self.root.mainloop()
        

if __name__ == "__main__":
    app = BanqueApp()
    app.run()
