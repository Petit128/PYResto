-- Table des utilisateurs
CREATE TABLE IF NOT EXISTS utilisateur (
    id_utilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
    matricule TEXT UNIQUE NOT NULL,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    telephone TEXT,
    mot_de_passe TEXT NOT NULL,
    formation TEXT,
    type_utilisateur TEXT CHECK(type_utilisateur IN ('etudiant', 'personnel', 'admin')) DEFAULT 'etudiant',
    statut TEXT CHECK(statut IN ('actif', 'inactif', 'suspendu')) DEFAULT 'actif',
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des catégories
CREATE TABLE IF NOT EXISTS categorie (
    id_categorie INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_categorie TEXT UNIQUE NOT NULL,
    description TEXT,
    icone TEXT,
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des plats
CREATE TABLE IF NOT EXISTS plat (
    id_plat INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_plat TEXT NOT NULL,
    description TEXT,
    id_categorie INTEGER,
    prix REAL NOT NULL DEFAULT 0.00,
    calories INTEGER,
    ingredients TEXT,
    temps_preparation INTEGER,
    statut TEXT CHECK(statut IN ('disponible', 'indisponible', 'rupture')) DEFAULT 'disponible',
    stock INTEGER DEFAULT 0,
    image TEXT,
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    date_modification TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_categorie) REFERENCES categorie(id_categorie)
);

-- Table des menus
CREATE TABLE IF NOT EXISTS menu (
    id_menu INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_menu TEXT NOT NULL,
    date_menu DATE NOT NULL,
    type_service TEXT CHECK(type_service IN ('petit_dejeuner', 'dejeuner', 'diner')) NOT NULL,
    description TEXT,
    statut TEXT CHECK(statut IN ('actif', 'inactif')) DEFAULT 'actif',
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table menu_plat
CREATE TABLE IF NOT EXISTS menu_plat (
    id_menu_plat INTEGER PRIMARY KEY AUTOINCREMENT,
    id_menu INTEGER NOT NULL,
    id_plat INTEGER NOT NULL,
    quantite_max INTEGER DEFAULT 50,
    quantite_reservee INTEGER DEFAULT 0,
    prix_menu REAL,
    FOREIGN KEY (id_menu) REFERENCES menu(id_menu) ON DELETE CASCADE,
    FOREIGN KEY (id_plat) REFERENCES plat(id_plat) ON DELETE CASCADE,
    UNIQUE(id_menu, id_plat)
);

-- Table des réservations
CREATE TABLE IF NOT EXISTS reservation (
    id_reservation INTEGER PRIMARY KEY AUTOINCREMENT,
    id_utilisateur INTEGER NOT NULL,
    id_menu INTEGER NOT NULL,
    date_reservation DATE NOT NULL,
    heure_reservation TIME,
    nombre_personnes INTEGER DEFAULT 1,
    statut TEXT CHECK(statut IN ('en_attente', 'confirmee', 'annulee', 'terminee')) DEFAULT 'en_attente',
    mode_consommation TEXT CHECK(mode_consommation IN ('sur_place', 'emporter')) DEFAULT 'sur_place',
    commentaire TEXT,
    total REAL DEFAULT 0.00,
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur),
    FOREIGN KEY (id_menu) REFERENCES menu(id_menu)
);

-- Table des détails de réservation
CREATE TABLE IF NOT EXISTS reservation_detail (
    id_detail INTEGER PRIMARY KEY AUTOINCREMENT,
    id_reservation INTEGER NOT NULL,
    id_plat INTEGER NOT NULL,
    quantite INTEGER NOT NULL DEFAULT 1,
    prix_unitaire REAL NOT NULL,
    total_ligne REAL GENERATED ALWAYS AS (quantite * prix_unitaire) STORED,
    FOREIGN KEY (id_reservation) REFERENCES reservation(id_reservation) ON DELETE CASCADE,
    FOREIGN KEY (id_plat) REFERENCES plat(id_plat)
);

-- Table historique des stocks
CREATE TABLE IF NOT EXISTS stock_historique (
    id_historique INTEGER PRIMARY KEY AUTOINCREMENT,
    id_plat INTEGER NOT NULL,
    ancien_stock INTEGER,
    nouveau_stock INTEGER,
    type_operation TEXT CHECK(type_operation IN ('ajout', 'retrait', 'modification', 'commande')),
    quantite INTEGER,
    date_operation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    commentaire TEXT,
    FOREIGN KEY (id_plat) REFERENCES plat(id_plat)
);