from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QMessageBox
from PyQt5.QtGui import QIcon, QColor
from PyQt5.QtCore import QTimer, QDateTime, pyqtSignal
import os

class NotificationSystem:
    def __init__(self, parent=None):
        self.parent = parent
        self.tray_icon = None
        self.notification_timer = QTimer()
        self.notification_timer.timeout.connect(self.check_notifications)
        
        # Créer l'icône de la barre système
        self.setup_tray_icon()
        
        # Démarrer la vérification des notifications
        self.notification_timer.start(60000)  # Vérifier toutes les minutes
    
    def setup_tray_icon(self):
        """Configure l'icône de la barre système"""
        if not self.tray_icon:
            self.tray_icon = QSystemTrayIcon(self.parent)
            
            # Créer un menu contextuel
            tray_menu = QMenu()
            
            show_action = QAction("Afficher", self.parent)
            show_action.triggered.connect(self.parent.showNormal)
            tray_menu.addAction(show_action)
            
            quit_action = QAction("Quitter", self.parent)
            quit_action.triggered.connect(self.parent.close)
            tray_menu.addAction(quit_action)
            
            self.tray_icon.setContextMenu(tray_menu)
            
            # Définir l'icône
            icon_path = "icons/app_icon.png"
            if os.path.exists(icon_path):
                self.tray_icon.setIcon(QIcon(icon_path))
            else:
                # Icône par défaut - CORRECTED: Use QColor instead of string
                from PyQt5.QtGui import QPixmap
                pixmap = QPixmap(32, 32)
                pixmap.fill(QColor('#3498db'))  # Wrap the color string in QColor()
                self.tray_icon.setIcon(QIcon(pixmap))
            
            self.tray_icon.show()
    
    def check_notifications(self):
        """Vérifie les notifications à afficher"""
        # Vérifier les réservations en attente (admin)
        if hasattr(self.parent, 'user_data') and self.parent.user_data['type_utilisateur'] == 'admin':
            self.check_pending_reservations()
        
        # Vérifier les alertes stock
        self.check_stock_alerts()
    
    def check_pending_reservations(self):
        """Vérifie les réservations en attente"""
        try:
            from models.reservation_model import ReservationModel
            from database.database import DatabaseManager
            
            db = DatabaseManager()
            reservation_model = ReservationModel(db)
            
            pending_count = len(reservation_model.get_all_reservations(statut='en_attente'))
            
            if pending_count > 0:
                self.show_notification(
                    "Réservations en attente",
                    f"{pending_count} réservation(s) nécessitent votre attention"
                )
                
        except Exception as e:
            print(f"Erreur vérification réservations: {e}")
    
    def check_stock_alerts(self):
        """Vérifie les alertes de stock"""
        try:
            from models.plat_model import PlatModel
            from database.database import DatabaseManager
            
            db = DatabaseManager()
            plat_model = PlatModel(db)
            
            low_stock = plat_model.get_stock_alert(seuil=5)
            
            if low_stock:
                plat_names = ', '.join([p['nom_plat'] for p in low_stock[:3]])
                if len(low_stock) > 3:
                    plat_names += f" et {len(low_stock) - 3} autres"
                
                self.show_notification(
                    "⚠️ Stock faible",
                    f"Plats avec stock faible: {plat_names}"
                )
                
        except Exception as e:
            print(f"Erreur vérification stock: {e}")
    
    def show_notification(self, title, message):
        """Affiche une notification système"""
        if self.tray_icon:
            self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 5000)
    
    def show_reservation_confirmation(self, reservation_id, client_name):
        """Affiche une notification de confirmation de réservation"""
        self.show_notification(
            "✅ Réservation confirmée",
            f"Réservation #{reservation_id} pour {client_name}"
        )
    
    def show_stock_update(self, plat_name, new_stock):
        """Affiche une notification de mise à jour de stock"""
        self.show_notification(
            "📦 Stock mis à jour",
            f"{plat_name}: {new_stock} unités disponibles"
        )