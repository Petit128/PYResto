from datetime import datetime, timedelta

class MenuModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_today_menu(self, type_service='dejeuner'):
        """Récupère le menu du jour"""
        today = datetime.now().strftime('%Y-%m-%d')
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM menu 
                WHERE date_menu = ? AND type_service = ? AND statut = 'actif'
                LIMIT 1
            """, (today, type_service))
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
    
    def create_menu(self, menu_data):
        """Crée un nouveau menu"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO menu (nom_menu, date_menu, type_service, description, statut)
                VALUES (?, ?, ?, ?, ?)
            """, (
                menu_data['nom_menu'],
                menu_data['date_menu'],
                menu_data['type_service'],
                menu_data.get('description', ''),
                menu_data.get('statut', 'actif')
            ))
            return cursor.lastrowid
    
    def add_plat_to_menu(self, menu_id, plat_id, quantite_max=50):
        """Ajoute un plat à un menu"""
        with self.db.get_connection() as conn:
            # Récupérer le prix du plat
            cursor = conn.execute("SELECT prix FROM plat WHERE id_plat = ?", (plat_id,))
            prix_plat = cursor.fetchone()[0]
            
            cursor = conn.execute("""
                INSERT OR REPLACE INTO menu_plat (id_menu, id_plat, quantite_max, prix_menu)
                VALUES (?, ?, ?, ?)
            """, (menu_id, plat_id, quantite_max, prix_plat))
            return cursor.lastrowid
    
    def remove_plat_from_menu(self, menu_id, plat_id):
        """Retire un plat d'un menu"""
        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM menu_plat WHERE id_menu = ? AND id_plat = ?", (menu_id, plat_id))
            return True