from models.reservation_model import ReservationModel
from models.menu_model import MenuModel
from models.plat_model import PlatModel
from datetime import datetime

class ReservationController:
    def __init__(self, db_manager):
        self.reservation_model = ReservationModel(db_manager)
        self.menu_model = MenuModel(db_manager)
        self.plat_model = PlatModel(db_manager)
    
    def create_user_reservation(self, user_id, reservation_data):
        """Crée une réservation pour un utilisateur"""
        # Vérifier si le menu existe
        menu = self.menu_model.get_today_menu()
        if not menu:
            return {"success": False, "message": "Aucun menu disponible aujourd'hui"}
        
        reservation_data['id_menu'] = menu['id_menu']
        reservation_data['id_utilisateur'] = user_id
        
        # Vérifier les disponibilités
        for plat in reservation_data['plats']:
            plat_info = self.plat_model.get_plat_by_id(plat['id_plat'])
            if not plat_info or plat_info['stock'] < plat['quantite']:
                return {"success": False, "message": f"Plat {plat['id_plat']} non disponible"}
        
        try:
            reservation_id = self.reservation_model.create_reservation(reservation_data)
            return {"success": True, "reservation_id": reservation_id, "message": "Réservation créée"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def get_user_reservations(self, user_id):
        """Récupère les réservations d'un utilisateur"""
        return self.reservation_model.get_user_reservations(user_id)
    
    def cancel_user_reservation(self, user_id, reservation_id):
        """Annule une réservation d'un utilisateur"""
        # Vérifier que la réservation appartient bien à l'utilisateur
        reservations = self.reservation_model.get_user_reservations(user_id)
        reservation_ids = [r['id_reservation'] for r in reservations]
        
        if reservation_id not in reservation_ids:
            return {"success": False, "message": "Réservation non trouvée"}
        
        try:
            self.reservation_model.cancel_reservation(reservation_id)
            return {"success": True, "message": "Réservation annulée"}
        except Exception as e:
            return {"success": False, "message": str(e)}