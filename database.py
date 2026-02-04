import pymysql
from contextlib import contextmanager
import hashlib


class DatabaseManager:
    def __init__(self, host='localhost', user='root', password='samcyn198822', database='banque_pro'):
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database,
            'charset': 'utf8mb4',
            'autocommit': False,
        }
        self.database = database
        self._ensure_database()
        self._create_tables()

    @contextmanager
    def get_conn_cursor(self):
        """Nouvelle connexion + cursor pour CHAQUE requête → pas de problème de séquence."""
        conn = None
        cursor = None
        try:
            conn = pymysql.connect(**self.config)
            cursor = conn.cursor()
            yield conn, cursor
            conn.commit()
        except Exception:
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # ================== UTILITAIRES GÉNÉRIQUES ==================

    def execute_query(self, query, params=None):
        with self.get_conn_cursor() as (conn, cursor):
            cursor.execute(query, params or ())
            return cursor.fetchall()

    def execute_update(self, query, params=None):
        with self.get_conn_cursor() as (conn, cursor):
            cursor.execute(query, params or ())

    # ================== INIT DB ==================

    def _ensure_database(self):
        """Créer la base si besoin."""
        tmp_cfg = self.config.copy()
        tmp_db = tmp_cfg.pop("database")
        with pymysql.connect(**tmp_cfg) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS {tmp_db} "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            conn.commit()
        print("✅ Base vérifiée")

    def _create_tables(self):
        tables = [
            """CREATE TABLE IF NOT EXISTS institution (
                id INT PRIMARY KEY DEFAULT 1, nom VARCHAR(100), adresse TEXT,
                telephone VARCHAR(20), email VARCHAR(100), site_web VARCHAR(100),
                sigle VARCHAR(10), logo_path VARCHAR(255)
            )""",
            """CREATE TABLE IF NOT EXISTS clients (
                id INT AUTO_INCREMENT PRIMARY KEY, nom VARCHAR(50), prenom VARCHAR(50),
                telephone VARCHAR(20), email VARCHAR(100), adresse TEXT,
                date_naissance DATE, solde DECIMAL(12,2) DEFAULT 0,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            """CREATE TABLE IF NOT EXISTS comptes (
                id INT AUTO_INCREMENT PRIMARY KEY, client_id INT, numero_compte VARCHAR(20) UNIQUE,
                type_compte VARCHAR(20), solde DECIMAL(12,2) DEFAULT 0, date_ouverture DATE,
                FOREIGN KEY(client_id) REFERENCES clients(id)
            )""",
            """CREATE TABLE IF NOT EXISTS activites (
                id INT AUTO_INCREMENT PRIMARY KEY, compte_id INT, type_operation VARCHAR(30),
                montant DECIMAL(12,2), date_operation DATE, description TEXT,
                FOREIGN KEY(compte_id) REFERENCES comptes(id)
            )""",
            """CREATE TABLE IF NOT EXISTS utilisateurs (
                id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL, prenom VARCHAR(50), nom VARCHAR(50),
                email VARCHAR(100), telephone VARCHAR(20), date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                derniere_connexion TIMESTAMP NULL, actif BOOLEAN DEFAULT TRUE,
                type_utilisateur ENUM('ADMIN', 'SYSTEM', 'CAISSIER', 'GESTIONNAIRE', 'CONSULTANT') DEFAULT 'CAISSIER'
            )""",
            """CREATE TABLE IF NOT EXISTS droits_utilisateurs (
                id INT AUTO_INCREMENT PRIMARY KEY, utilisateur_id INT, module VARCHAR(50),
                lire BOOLEAN DEFAULT FALSE, creer BOOLEAN DEFAULT FALSE,
                modifier BOOLEAN DEFAULT FALSE, supprimer BOOLEAN DEFAULT FALSE,
                FOREIGN KEY(utilisateur_id) REFERENCES utilisateurs(id) ON DELETE CASCADE
            )""",
            """CREATE TABLE IF NOT EXISTS modules (
                id INT AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(50) UNIQUE NOT NULL,
                libelle VARCHAR(100) NOT NULL,
                categorie VARCHAR(50) DEFAULT 'AUTRES'
            )"""
        ]
        with self.get_conn_cursor() as (conn, cursor):
            for sql in tables:
                cursor.execute(sql)

    # ================== USERS / DROITS ==================

    def create_default_users(self):
        users_data = [
            ("admin", "admin123", "Super", "Admin", "admin@banquepro.fr", "+33612345678", "ADMIN"),
            ("system", "system123", "Système", "Auto", "system@banquepro.fr", "+33600000000", "SYSTEM")
        ]
        modules = ['dashboard', 'clients', 'comptes', 'credits', 'remboursements',
                   'investissements', 'activites', 'rapports', 'parametres', 'utilisateurs']
        with self.get_conn_cursor() as (conn, cursor):
            for username, pwd, prenom, nom, email, telephone, type_u in users_data:
                pwd_hash = hashlib.sha256(pwd.encode('utf-8')).hexdigest()
                cursor.execute("""
                    INSERT IGNORE INTO utilisateurs 
                    (username, password_hash, prenom, nom, email, telephone, type_utilisateur, actif)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)
                """, (username, pwd_hash, prenom, nom, email, telephone, type_u))
            for username in ['admin', 'system']:
                cursor.execute("SELECT id FROM utilisateurs WHERE username=%s", (username,))
                row = cursor.fetchone()
                if not row:
                    continue
                user_id = row[0]
                cursor.execute("DELETE FROM droits_utilisateurs WHERE utilisateur_id=%s", (user_id,))
                for module in modules:
                    cursor.execute("""
                        INSERT INTO droits_utilisateurs (utilisateur_id, module, lire, creer, modifier, supprimer)
                        VALUES (%s, %s, TRUE, TRUE, TRUE, TRUE)
                    """, (user_id, module))

    def authenticate_user(self, username, password):
        pwd_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        with self.get_conn_cursor() as (conn, cursor):
            cursor.execute("""
                SELECT id, username, prenom, nom, type_utilisateur 
                FROM utilisateurs WHERE username=%s AND password_hash=%s AND actif=1
            """, (username, pwd_hash))
            user = cursor.fetchone()
            if user:
                cursor.execute(
                    "UPDATE utilisateurs SET derniere_connexion=NOW() WHERE id=%s", (user[0],)
                )
            return user

    def get_user_droits(self, user_id):
        droits = {}
        with self.get_conn_cursor() as (conn, cursor):
            cursor.execute("""
                SELECT module, lire, creer, modifier, supprimer 
                FROM droits_utilisateurs WHERE utilisateur_id=%s
            """, (user_id,))
            for row in cursor.fetchall():
                droits[row[0]] = {
                    'lire': bool(row[1]),
                    'creer': bool(row[2]),
                    'modifier': bool(row[3]),
                    'supprimer': bool(row[4])
                }
        return droits

    # Utilitaires divers (get_institution, etc.) peuvent utiliser execute_query/execute_update