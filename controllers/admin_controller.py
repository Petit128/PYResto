from models.reservation_model import ReservationModel
from models.plat_model import PlatModel
from models.utilisateur_model import UtilisateurModel
from models.menu_model import MenuModel
from datetime import datetime, timedelta

class AdminController:
    def __init__(self, db_manager):
        self.reservation_model = ReservationModel(db_manager)
        self.plat_model = PlatModel(db_manager)
        self.user_model = UtilisateurModel(db_manager)
        self.menu_model = MenuModel(db_manager)
    
    def get_dashboard_stats(self):
        """Récupère les statistiques du dashboard"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        with self.plat_model.db.get_connection() as conn:
            # Réservations du jour
            cursor = conn.execute("""
                SELECT COUNT(*) as total, 
                       SUM(CASE WHEN statut = 'confirmee' THEN 1 ELSE 0 END) as confirmees,
                       SUM(CASE WHEN statut = 'en_attente' THEN 1 ELSE 0 END) as en_attente,
                       SUM(total) as chiffre_affaire
                FROM reservation 
                WHERE date_reservation = ?
            """, (today,))
            reservations_stats = dict(cursor.fetchone())
            
            # Utilisateurs
            cursor = conn.execute("SELECT COUNT(*) as total FROM utilisateur")
            users_stats = dict(cursor.fetchone())
            
            # Plats en rupture
            cursor = conn.execute("SELECT COUNT(*) as total FROM plat WHERE stock = 0 AND statut = 'disponible'")
            rupture_stats = dict(cursor.fetchone())
            
            # Plats les plus populaires
            cursor = conn.execute("""
                SELECT p.nom_plat, COUNT(rd.id_detail) as nb_commandes
                FROM reservation_detail rd
                JOIN plat p ON rd.id_plat = p.id_plat
                GROUP BY rd.id_plat
                ORDER BY nb_commandes DESC
                LIMIT 5
            """)
            popular_plats = [dict(row) for row in cursor.fetchall()]
        
        return {
            'reservations': reservations_stats,
            'users': users_stats,
            'rupture': rupture_stats,
            'popular_plats': popular_plats
        }
    
    def get_stock_alerts(self):
        """Récupère les alertes de stock"""
        return self.plat_model.get_stock_alert()
    
    def update_plat_stock(self, plat_id, quantite, operation='ajout'):
        """Met à jour le stock d'un plat"""
        return self.plat_model.update_stock(plat_id, quantite, operation, 'Mise à jour admin')