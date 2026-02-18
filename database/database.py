# database/database.py
import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name='database/ru_reservation.db'):
        self.db_name = db_name
        self.init_database()
        self.insert_default_data()
    
    def get_connection(self):
        """Retourne une connexion à la base de données"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialise la base de données avec les tables"""
        # Créer le répertoire si nécessaire
        os.makedirs(os.path.dirname(self.db_name), exist_ok=True)
        
        with self.get_connection() as conn:
            # Table utilisateur
            conn.execute('''
                CREATE TABLE IF NOT EXISTS utilisateur (
                    id_utilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricule TEXT UNIQUE,
                    nom TEXT NOT NULL,
                    prenom TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    telephone TEXT,
                    mot_de_passe TEXT NOT NULL,
                    formation TEXT,
                    type_utilisateur TEXT NOT NULL DEFAULT 'etudiant',
                    statut TEXT NOT NULL DEFAULT 'actif',
                    date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    date_modification TIMESTAMP
                )
            ''')
            
            # Table categorie
            conn.execute('''
                CREATE TABLE IF NOT EXISTS categorie (
                    id_categorie INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom_categorie TEXT NOT NULL,
                    icone TEXT,
                    description TEXT
                )
            ''')
            
            # Table plat - CORRECTED: Added id_categorie column
            conn.execute('''
                CREATE TABLE IF NOT EXISTS plat (
                    id_plat INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom_plat TEXT NOT NULL,
                    description TEXT,
                    prix REAL NOT NULL,
                    image TEXT,
                    id_categorie INTEGER,
                    calories INTEGER,
                    temps_preparation INTEGER,
                    disponible INTEGER DEFAULT 1,
                    stock INTEGER DEFAULT 100,
                    statut TEXT DEFAULT 'disponible',
                    FOREIGN KEY (id_categorie) REFERENCES categorie(id_categorie)
                )
            ''')
            
            # Table menu
            conn.execute('''
                CREATE TABLE IF NOT EXISTS menu (
                    id_menu INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom_menu TEXT NOT NULL,
                    date_menu DATE NOT NULL,
                    type_service TEXT NOT NULL,
                    description TEXT,
                    statut TEXT DEFAULT 'actif'
                )
            ''')
            
            # Table menu_plat
            conn.execute('''
                CREATE TABLE IF NOT EXISTS menu_plat (
                    id_menu_plat INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_menu INTEGER,
                    id_plat INTEGER,
                    quantite_max INTEGER DEFAULT 50,
                    quantite_reservee INTEGER DEFAULT 0,
                    prix_menu REAL,
                    FOREIGN KEY (id_menu) REFERENCES menu(id_menu),
                    FOREIGN KEY (id_plat) REFERENCES plat(id_plat)
                )
            ''')
            
            # Table reservation
            conn.execute('''
                CREATE TABLE IF NOT EXISTS reservation (
                    id_reservation INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_utilisateur INTEGER,
                    id_menu INTEGER,
                    date_reservation DATE NOT NULL,
                    heure_reservation TIME,
                    nombre_personnes INTEGER DEFAULT 1,
                    statut TEXT DEFAULT 'en_attente',
                    total REAL DEFAULT 0,
                    mode_consommation TEXT DEFAULT 'sur_place',
                    commentaire TEXT,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur),
                    FOREIGN KEY (id_menu) REFERENCES menu(id_menu)
                )
            ''')
            
            # Table reservation_detail
            conn.execute('''
                CREATE TABLE IF NOT EXISTS reservation_detail (
                    id_detail INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_reservation INTEGER,
                    id_plat INTEGER,
                    quantite INTEGER NOT NULL,
                    prix_unitaire REAL NOT NULL,
                    total_ligne REAL GENERATED ALWAYS AS (quantite * prix_unitaire) VIRTUAL,
                    FOREIGN KEY (id_reservation) REFERENCES reservation(id_reservation),
                    FOREIGN KEY (id_plat) REFERENCES plat(id_plat)
                )
            ''')
            
            # Table stock_historique
            conn.execute('''
                CREATE TABLE IF NOT EXISTS stock_historique (
                    id_historique INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_plat INTEGER,
                    ancien_stock INTEGER,
                    nouveau_stock INTEGER,
                    type_operation TEXT,
                    quantite INTEGER,
                    commentaire TEXT,
                    date_operation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_plat) REFERENCES plat(id_plat)
                )
            ''')
            
            conn.commit()
            print("✅ Base de données initialisée")
    
    def insert_default_data(self):
        """Insère les données par défaut"""
        import hashlib
        
        with self.get_connection() as conn:
            try:
                # Insert default admin user if not exists
                cursor = conn.execute("SELECT COUNT(*) FROM utilisateur WHERE email = 'admin@ru.com'")
                if cursor.fetchone()[0] == 0:
                    conn.execute('''
                        INSERT INTO utilisateur (matricule, nom, prenom, email, mot_de_passe, type_utilisateur)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        'ADMIN001',
                        'Admin',
                        'System',
                        'admin@ru.com',
                        hashlib.md5('admin123'.encode()).hexdigest(),
                        'admin'
                    ))
                    print("✅ Utilisateur admin créé")
                
                # Insert "er er" user if not exists
                cursor = conn.execute("SELECT COUNT(*) FROM utilisateur WHERE email = 'er@student.com'")
                if cursor.fetchone()[0] == 0:
                    conn.execute('''
                        INSERT INTO utilisateur (matricule, nom, prenom, email, mot_de_passe, type_utilisateur)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        'ETU001',
                        'er',
                        'er',
                        'er@student.com',
                        hashlib.md5('er123'.encode()).hexdigest(),
                        'etudiant'
                    ))
                    print("✅ Utilisateur er er créé")
                
                # Insert categories
                categories = [
                    ('Entrées', '🥗', 'Plats légers pour commencer'),
                    ('Plats principaux', '🍲', 'Plats copieux et nourrissants'),
                    ('Desserts', '🍰', 'Douceurs pour terminer'),
                    ('Boissons', '🥤', 'Rafraîchissements')
                ]
                
                for cat in categories:
                    cursor = conn.execute("SELECT COUNT(*) FROM categorie WHERE nom_categorie = ?", (cat[0],))
                    if cursor.fetchone()[0] == 0:
                        conn.execute('''
                            INSERT INTO categorie (nom_categorie, icone, description)
                            VALUES (?, ?, ?)
                        ''', cat)
                
                # Insert sample plats
                plats = [
                    ('Salade César', 'Salade fraîche avec poulet', 8.50, 1, 350, 15),
                    ('Poulet rôti', 'Poulet avec légumes de saison', 12.90, 2, 450, 25),
                    ('Tarte aux pommes', 'Dessert traditionnel', 5.50, 3, 280, 10),
                    ('Jus d\'orange', 'Pressé frais', 3.50, 4, 120, 5)
                ]
                
                for plat in plats:
                    cursor = conn.execute("SELECT COUNT(*) FROM plat WHERE nom_plat = ?", (plat[0],))
                    if cursor.fetchone()[0] == 0:
                        conn.execute('''
                            INSERT INTO plat (nom_plat, description, prix, id_categorie, calories, temps_preparation)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', plat)
                
                # Insert today's menu
                today = datetime.now().strftime('%Y-%m-%d')
                cursor = conn.execute("SELECT COUNT(*) FROM menu WHERE date_menu = ? AND type_service = 'dejeuner'", (today,))
                if cursor.fetchone()[0] == 0:
                    conn.execute('''
                        INSERT INTO menu (nom_menu, date_menu, type_service, description)
                        VALUES (?, ?, ?, ?)
                    ''', (
                        'Menu du jour',
                        today,
                        'dejeuner',
                        'Menu spécial avec des plats frais'
                    ))
                    
                    # Get menu ID
                    cursor = conn.execute("SELECT last_insert_rowid()")
                    menu_id = cursor.fetchone()[0]
                    
                    # Get plat IDs and add to menu
                    cursor = conn.execute("SELECT id_plat FROM plat")
                    plat_ids = [row[0] for row in cursor.fetchall()]
                    
                    for plat_id in plat_ids:
                        cursor = conn.execute("SELECT prix FROM plat WHERE id_plat = ?", (plat_id,))
                        prix = cursor.fetchone()[0]
                        conn.execute('''
                            INSERT INTO menu_plat (id_menu, id_plat, prix_menu)
                            VALUES (?, ?, ?)
                        ''', (menu_id, plat_id, prix))
                
                conn.commit()
                print("✅ Données par défaut insérées")
                
            except Exception as e:
                print(f"❌ Erreur insertion données par défaut: {e}")
                conn.rollback()