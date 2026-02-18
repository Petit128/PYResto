# controllers/menu_controller.py

from models.menu_model import MenuModel
from models.plat_model import PlatModel
from datetime import datetime, timedelta

class MenuController:
    def __init__(self, db_manager):
        self.db = db_manager  # Ajoutez cette ligne
        self.menu_model = MenuModel(db_manager)
        self.plat_model = PlatModel(db_manager)
    
    def get_current_menu(self):
        """Récupère le menu actuel avec les plats"""
        menu = self.menu_model.get_today_menu()
        if menu:
            menu['plats'] = self.plat_model.get_plats_by_menu(menu['id_menu'])
        return menu
    
    def get_available_plats(self):
        """Récupère les plats disponibles"""
        return self.plat_model.get_all_plats()
    
    def get_menu_with_availability(self, menu_id):
        """Récupère un menu avec disponibilités"""
        plats = self.plat_model.get_plats_by_menu(menu_id)
        # Ajouter des informations de disponibilité
        for plat in plats:
            plat['pourcentage_reserve'] = (plat['quantite_reservee'] / plat['quantite_max'] * 100) if plat['quantite_max'] > 0 else 0
        return plats

    def get_available_menus(self):
        """Récupère les menus disponibles pour aujourd'hui et le futur"""
        # Utiliser self.menu_model au lieu de créer une nouvelle instance
        # Récupérer les menus à partir d'aujourd'hui
        today = datetime.now().strftime('%Y-%m-%d')
        
        menus = self.menu_model.get_menus_by_date_range(today, (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'))
        
        # Si aucun menu pour aujourd'hui, afficher les prochains menus
        if not menus:
            # Vous pouvez ajouter une méthode get_upcoming_menus dans MenuModel si nécessaire
            # Pour l'instant, on retourne simplement les menus récupérés
            pass
        
        return menus
    
    def get_menu_by_id(self, menu_id):
        """Récupère un menu par son ID"""
        return self.menu_model.get_menu_by_id(menu_id)
    
    # Ajoutez cette méthode si elle n'existe pas
    def get_plat_availability(self, menu_id, plat_id):
        """Récupère la disponibilité d'un plat dans un menu"""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT p.*, mp.quantite_max, mp.quantite_reservee,
                           (mp.quantite_max - mp.quantite_reservee) as disponible
                    FROM menu_plat mp
                    JOIN plat p ON mp.id_plat = p.id_plat
                    WHERE mp.id_menu = ? AND mp.id_plat = ?
                """, (menu_id, plat_id))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            print(f"Erreur récupération disponibilité: {e}")
            return None

    def get_menu_by_id(self, menu_id):
        """Récupère un menu par son ID"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT m.*, 
                       COUNT(mp.id_plat) as nb_plats,
                       GROUP_CONCAT(p.nom_plat) as noms_plats
                FROM menu m
                LEFT JOIN menu_plat mp ON m.id_menu = mp.id_menu
                LEFT JOIN plat p ON mp.id_plat = p.id_plat
                WHERE m.id_menu = ?
                GROUP BY m.id_menu
            """, (menu_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_menus_by_date_range(self, start_date, end_date):
        """Récupère les menus sur une période"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT m.*, 
                       COUNT(mp.id_plat) as nb_plats,
                       GROUP_CONCAT(p.nom_plat) as noms_plats
                FROM menu m
                LEFT JOIN menu_plat mp ON m.id_menu = mp.id_menu
                LEFT JOIN plat p ON mp.id_plat = p.id_plat
                WHERE m.date_menu BETWEEN ? AND ?
                GROUP BY m.id_menu
                ORDER BY m.date_menu DESC, m.type_service
            """, (start_date, end_date))
            return [dict(row) for row in cursor.fetchall()]