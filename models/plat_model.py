import os
from datetime import datetime

class PlatModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_all_plats(self):
        """Récupère tous les plats"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, c.nom_categorie, c.icone 
                FROM plat p
                LEFT JOIN categorie c ON p.id_categorie = c.id_categorie
                ORDER BY p.nom_plat
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_plats_by_menu(self, menu_id):
        """Récupère les plats d'un menu"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, mp.quantite_max, mp.quantite_reservee, mp.prix_menu,
                       c.nom_categorie, c.icone,
                       (mp.quantite_max - mp.quantite_reservee) as disponible
                FROM menu_plat mp
                JOIN plat p ON mp.id_plat = p.id_plat
                LEFT JOIN categorie c ON p.id_categorie = c.id_categorie
                WHERE mp.id_menu = ? AND p.statut = 'disponible'
            """, (menu_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_plat_by_id(self, plat_id):
        """Récupère un plat par son ID"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, c.nom_categorie, c.icone 
                FROM plat p
                LEFT JOIN categorie c ON p.id_categorie = c.id_categorie
                WHERE p.id_plat = ?
            """, (plat_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def add_plat(self, plat_data):
        """Ajoute un nouveau plat"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO plat (nom_plat, description, id_categorie, prix, calories, 
                                 temps_preparation, stock, image, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                plat_data['nom_plat'],
                plat_data.get('description', ''),
                plat_data.get('id_categorie'),
                plat_data.get('prix', 0),
                plat_data.get('calories'),
                plat_data.get('temps_preparation'),
                plat_data.get('stock', 0),
                plat_data.get('image', ''),
                plat_data.get('statut', 'disponible')
            ))
            plat_id = cursor.lastrowid
            
            # Historique du stock
            if plat_data.get('stock', 0) > 0:
                conn.execute("""
                    INSERT INTO stock_historique (id_plat, ancien_stock, nouveau_stock, 
                                                  type_operation, quantite, commentaire)
                    VALUES (?, 0, ?, 'ajout', ?, 'Ajout initial')
                """, (plat_id, plat_data['stock'], plat_data['stock']))
            
            return plat_id
    
    def update_plat(self, plat_id, plat_data):
        """Met à jour un plat"""
        with self.db.get_connection() as conn:
            # Récupérer l'ancien stock
            cursor = conn.execute("SELECT stock FROM plat WHERE id_plat = ?", (plat_id,))
            ancien_stock = cursor.fetchone()[0]
            nouveau_stock = plat_data.get('stock', ancien_stock)
            
            # Mettre à jour le plat
            conn.execute("""
                UPDATE plat 
                SET nom_plat = ?, description = ?, id_categorie = ?, prix = ?, 
                    calories = ?, temps_preparation = ?, 
                    stock = ?, statut = ?, image = ?
                WHERE id_plat = ?
            """, (
                plat_data['nom_plat'],
                plat_data.get('description', ''),
                plat_data.get('id_categorie'),
                plat_data.get('prix', 0),
                plat_data.get('calories'),
                plat_data.get('temps_preparation'),
                nouveau_stock,
                plat_data.get('statut', 'disponible'),
                plat_data.get('image', ''),
                plat_id
            ))
            
            # Historique du stock si changement
            if nouveau_stock != ancien_stock:
                quantite = nouveau_stock - ancien_stock
                type_op = 'ajout' if quantite > 0 else 'retrait'
                conn.execute("""
                    INSERT INTO stock_historique (id_plat, ancien_stock, nouveau_stock, 
                                                  type_operation, quantite, commentaire)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (plat_id, ancien_stock, nouveau_stock, type_op, abs(quantite), 'Modification stock'))
            
            return True
    
    def delete_plat(self, plat_id):
        """Supprime un plat"""
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM plat WHERE id_plat = ?", (plat_id,))
            return True
    
    def update_stock(self, plat_id, quantite, operation='retrait', commentaire=''):
        """Met à jour le stock d'un plat"""
        with self.db.get_connection() as conn:
            # Récupérer le stock actuel
            cursor = conn.execute("SELECT stock FROM plat WHERE id_plat = ?", (plat_id,))
            ancien_stock = cursor.fetchone()[0]
            
            # Calculer nouveau stock
            if operation == 'retrait':
                nouveau_stock = max(0, ancien_stock - quantite)
            else:  # ajout
                nouveau_stock = ancien_stock + quantite
            
            # Mettre à jour le plat
            conn.execute("UPDATE plat SET stock = ? WHERE id_plat = ?", (nouveau_stock, plat_id))
            
            # Historique
            conn.execute("""
                INSERT INTO stock_historique (id_plat, ancien_stock, nouveau_stock, 
                                              type_operation, quantite, commentaire)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (plat_id, ancien_stock, nouveau_stock, operation, quantite, commentaire))
            
            return nouveau_stock
    
    def get_stock_alert(self, seuil=10):
        """Récupère les plats avec stock faible"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT p.*, c.nom_categorie 
                FROM plat p
                LEFT JOIN categorie c ON p.id_categorie = c.id_categorie
                WHERE p.stock <= ? AND p.statut = 'disponible'
                ORDER BY p.stock ASC
            """, (seuil,))
            return [dict(row) for row in cursor.fetchall()]