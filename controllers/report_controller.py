import csv
import json
from datetime import datetime
from PyQt5.QtWidgets import QFileDialog, QMessageBox
import os

class ReportController:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def export_reservations_csv(self, parent_widget, date=None):
        """Exporte les réservations en CSV avec tri par date décroissante"""
        from models.reservation_model import ReservationModel
        reservation_model = ReservationModel(self.db)
        
        if date:
            reservations = reservation_model.get_all_reservations(date=date)
        else:
            reservations = reservation_model.get_all_reservations()
        
        if not reservations:
            QMessageBox.warning(parent_widget, "Aucune donnée", "Aucune réservation à exporter")
            return
        
        # Trier par date décroissante (au cas où)
        reservations.sort(key=lambda x: x['date_reservation'], reverse=True)
        
        # Proposer un nom de fichier
        filename = f"reservations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        if date:
            filename = f"reservations_{date.replace('-', '')}.csv"
        
        file_path, _ = QFileDialog.getSaveFileName(
            parent_widget, "Exporter les réservations", 
            filename, 
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                # Définir les champs à exporter
                fieldnames = [
                    'id_reservation', 'date_reservation', 'heure_reservation',
                    'client_nom', 'client_prenom', 'client_email', 'client_telephone',
                    'menu_nom', 'nb_plats', 'total', 'statut', 'mode_consommation'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
                writer.writeheader()
                
                for res in reservations:
                    writer.writerow({
                        'id_reservation': res['id_reservation'],
                        'date_reservation': res['date_reservation'],
                        'heure_reservation': res.get('heure_reservation', ''),
                        'client_nom': res['nom'],
                        'client_prenom': res['prenom'],
                        'client_email': res['email'],
                        'client_telephone': res.get('telephone', ''),
                        'menu_nom': res['nom_menu'],
                        'nb_plats': res.get('nb_plats', 0),
                        'total': res.get('total_calcule', res.get('total', 0)),
                        'statut': res['statut'],
                        'mode_consommation': res.get('mode_consommation', 'sur_place')
                    })
            
            QMessageBox.information(parent_widget, "Export réussi", 
                f"Les réservations ont été exportées avec succès.\n"
                f"Fichier: {os.path.basename(file_path)}\n"
                f"Nombre d'enregistrements: {len(reservations)}\n"
                f"Tri: Date décroissante")
            
            return True
            
        except Exception as e:
            QMessageBox.critical(parent_widget, "Erreur d'export", 
                f"Erreur lors de l'export:\n{str(e)}")
            return False
    
    def generate_reservations_report(self, start_date, end_date):
        """Génère un rapport des réservations sur une période"""
        from models.reservation_model import ReservationModel
        reservation_model = ReservationModel(self.db)
        
        # Récupérer toutes les réservations de la période
        all_reservations = []
        current_date = datetime.strptime(start_date, '%Y-%m-%d')
        end_date_dt = datetime.strptime(end_date, '%Y-%m-%d')
        
        while current_date <= end_date_dt:
            date_str = current_date.strftime('%Y-%m-%d')
            reservations = reservation_model.get_all_reservations(date=date_str)
            all_reservations.extend(reservations)
            current_date += timedelta(days=1)
        
        # Trier par date décroissante
        all_reservations.sort(key=lambda x: (x['date_reservation'], x.get('heure_reservation', '')), reverse=True)
        
        # Statistiques
        stats = {
            'total_reservations': len(all_reservations),
            'total_revenue': sum(r.get('total_calcule', r.get('total', 0)) for r in all_reservations),
            'by_status': {},
            'by_day': {}
        }
        
        for res in all_reservations:
            # Par statut
            status = res['statut']
            stats['by_status'][status] = stats['by_status'].get(status, 0) + 1
            
            # Par jour
            date = res['date_reservation']
            stats['by_day'][date] = stats['by_day'].get(date, 0) + 1
        
        return {
            'period': f"{start_date} à {end_date}",
            'reservations': all_reservations,
            'statistics': stats,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }