from datetime import datetime, timedelta
import json

class StockController:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def check_stock_alerts(self):
        """Vérifie les alertes de stock"""
        alerts = {
            'low_stock': [],
            'out_of_stock': [],
            'expiring_soon': []
        }
        
        with self.db.get_connection() as conn:
            # Stock faible (< 10 unités)
            cursor = conn.execute("""
                SELECT p.*, c.nom_categorie 
                FROM plat p
                LEFT JOIN categorie c ON p.id_categorie = c.id_categorie
                WHERE p.stock > 0 AND p.stock < 10 AND p.statut = 'disponible'
                ORDER BY p.stock ASC
            """)
            alerts['low_stock'] = [dict(row) for row in cursor.fetchall()]
            
            # Rupture de stock
            cursor = conn.execute("""
                SELECT p.*, c.nom_categorie 
                FROM plat p
                LEFT JOIN categorie c ON p.id_categorie = c.id_categorie
                WHERE p.stock = 0 AND p.statut = 'disponible'
                ORDER BY p.nom_plat
            """)
            alerts['out_of_stock'] = [dict(row) for row in cursor.fetchall()]
            
            # Commandes récentes nécessitant réapprovisionnement
            cursor = conn.execute("""
                SELECT p.id_plat, p.nom_plat, p.stock,
                       SUM(rd.quantite) as commandes_7j
                FROM plat p
                LEFT JOIN reservation_detail rd ON p.id_plat = rd.id_plat
                LEFT JOIN reservation r ON rd.id_reservation = r.id_reservation
                WHERE r.date_reservation >= date('now', '-7 days')
                GROUP BY p.id_plat
                HAVING commandes_7j > p.stock * 2  # Si commandes > 2x stock
                ORDER BY (commandes_7j - p.stock) DESC
            """)
            alerts['high_demand'] = [dict(row) for row in cursor.fetchall()]
        
        return alerts
    
    def generate_reorder_suggestions(self):
        """Génère des suggestions de réapprovisionnement"""
        suggestions = []
        
        with self.db.get_connection() as conn:
            # Analyse des ventes des 30 derniers jours
            cursor = conn.execute("""
                SELECT 
                    p.id_plat,
                    p.nom_plat,
                    p.stock as stock_actuel,
                    COALESCE(SUM(rd.quantite), 0) as ventes_30j,
                    COALESCE(AVG(rd.quantite), 0) as moyenne_quotidienne,
                    p.temps_preparation
                FROM plat p
                LEFT JOIN reservation_detail rd ON p.id_plat = rd.id_plat
                LEFT JOIN reservation r ON rd.id_reservation = r.id_reservation
                WHERE r.date_reservation >= date('now', '-30 days')
                GROUP BY p.id_plat
                ORDER BY ventes_30j DESC
            """)
            
            for row in cursor.fetchall():
                plat = dict(row)
                ventes_30j = plat['ventes_30j']
                moyenne_quotidienne = plat['moyenne_quotidienne']
                stock_actuel = plat['stock_actuel']
                
                # Calculer le stock de sécurité (7 jours de vente moyenne)
                stock_securite = moyenne_quotidienne * 7
                
                # Calculer la quantité à commander
                if stock_actuel < stock_securite:
                    quantite_a_commander = max(stock_securite * 2 - stock_actuel, 10)
                    
                    suggestion = {
                        'plat_id': plat['id_plat'],
                        'plat_nom': plat['nom_plat'],
                        'stock_actuel': stock_actuel,
                        'ventes_30j': ventes_30j,
                        'moyenne_quotidienne': round(moyenne_quotidienne, 1),
                        'stock_securite': round(stock_securite),
                        'quantite_a_commander': int(quantite_a_commander),
                        'urgence': 'Haute' if stock_actuel < stock_securite / 2 else 'Moyenne'
                    }
                    suggestions.append(suggestion)
        
        return suggestions
    
    def update_stock_batch(self, updates):
        """Met à jour plusieurs stocks en une seule opération"""
        with self.db.get_connection() as conn:
            try:
                conn.execute("BEGIN TRANSACTION")
                
                for update in updates:
                    plat_id = update['plat_id']
                    quantite = update['quantite']
                    operation = update['operation']
                    commentaire = update.get('commentaire', 'Mise à jour batch')
                    
                    # Récupérer l'ancien stock
                    cursor = conn.execute("SELECT stock FROM plat WHERE id_plat = ?", (plat_id,))
                    ancien_stock = cursor.fetchone()[0]
                    
                    # Calculer nouveau stock
                    if operation == 'retrait':
                        nouveau_stock = max(0, ancien_stock - quantite)
                    else:  # ajout
                        nouveau_stock = ancien_stock + quantite
                    
                    # Mettre à jour le plat
                    conn.execute("UPDATE plat SET stock = ? WHERE id_plat = ?", 
                               (nouveau_stock, plat_id))
                    
                    # Historique
                    conn.execute("""
                        INSERT INTO stock_historique (id_plat, ancien_stock, nouveau_stock, 
                                                      type_operation, quantite, commentaire)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (plat_id, ancien_stock, nouveau_stock, operation, quantite, commentaire))
                
                conn.execute("COMMIT")
                return True
                
            except Exception as e:
                conn.execute("ROLLBACK")
                raise e