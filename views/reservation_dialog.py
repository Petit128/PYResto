from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFormLayout, QComboBox, QSpinBox,
    QDateEdit, QTimeEdit, QTextEdit, QGroupBox,
    QTableWidget, QTableWidgetItem, QMessageBox
)
from PyQt5.QtCore import Qt, QDate, QTime
from PyQt5.QtGui import QFont
from datetime import datetime, timedelta

class ReservationDialog(QDialog):
    def __init__(self, user_id, plats_selectionnes, controller, menu_id, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.plats_selectionnes = plats_selectionnes
        self.controller = controller
        self.menu_id = menu_id  # IMPORTANT: Ajoutez ce paramètre
        self.setup_ui()
        
        # Empêcher la fermeture accidentelle
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
    
    def setup_ui(self):
        """Configure l'interface de réservation"""
        self.setWindowTitle("Nouvelle réservation")
        self.setFixedSize(600, 500)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Obtenir les infos du menu
        menu_info = self.get_menu_info()
        
        # Titre
        title = QLabel("📅 Nouvelle réservation")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Informations du menu
        if menu_info:
            menu_label = QLabel(f"Menu: {menu_info['nom_menu']} - {menu_info['date_menu']}")
            menu_label.setStyleSheet("color: #3498db; font-weight: bold; margin-bottom: 10px;")
            layout.addWidget(menu_label)
        
        # Formulaire
        form_group = QGroupBox("Informations de réservation")
        form_layout = QFormLayout()
        
        # Heure
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime(12, 30))
        self.time_edit.setDisplayFormat("HH:mm")
        form_layout.addRow("Heure de passage:", self.time_edit)
        
        # Nombre de personnes
        self.nb_personnes = QSpinBox()
        self.nb_personnes.setMinimum(1)
        self.nb_personnes.setMaximum(10)
        self.nb_personnes.setValue(1)
        form_layout.addRow("Nombre de personnes:", self.nb_personnes)
        
        # Mode de consommation
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Sur place", "À emporter"])
        form_layout.addRow("Mode de consommation:", self.mode_combo)
        
        # Commentaire
        self.commentaire = QTextEdit()
        self.commentaire.setMaximumHeight(60)
        self.commentaire.setPlaceholderText("Commentaires, allergies, préférences...")
        form_layout.addRow("Commentaire:", self.commentaire)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Plats commandés
        if self.plats_selectionnes:
            plats_group = QGroupBox("Plats commandés")
            plats_layout = QVBoxLayout()
            
            self.plats_table = QTableWidget()
            self.plats_table.setColumnCount(4)
            self.plats_table.setHorizontalHeaderLabels(["Plat", "Quantité", "Prix unitaire", "Total"])
            self.plats_table.setEditTriggers(QTableWidget.NoEditTriggers)
            
            self.plats_table.setRowCount(len(self.plats_selectionnes))
            total = 0
            
            for i, plat in enumerate(self.plats_selectionnes):
                self.plats_table.setItem(i, 0, QTableWidgetItem(plat.get('nom_plat', 'Plat')))
                self.plats_table.setItem(i, 1, QTableWidgetItem(str(plat.get('quantite', 1))))
                self.plats_table.setItem(i, 2, QTableWidgetItem(f"{plat.get('prix_unitaire', 0):.2f} €"))
                plat_total = plat.get('quantite', 1) * plat.get('prix_unitaire', 0)
                self.plats_table.setItem(i, 3, QTableWidgetItem(f"{plat_total:.2f} €"))
                total += plat_total
            
            self.plats_table.horizontalHeader().setStretchLastSection(True)
            plats_layout.addWidget(self.plats_table)
            
            # Total
            total_label = QLabel(f"💰 Total: {total:.2f} €")
            total_label.setFont(QFont("Arial", 12, QFont.Bold))
            total_label.setStyleSheet("color: #27ae60; padding: 10px;")
            plats_layout.addWidget(total_label)
            
            plats_group.setLayout(plats_layout)
            layout.addWidget(plats_group)
        else:
            # Aucun plat sélectionné
            no_plats_label = QLabel("⚠️ Aucun plat sélectionné")
            no_plats_label.setFont(QFont("Arial", 11))
            no_plats_label.setStyleSheet("color: #e74c3c; padding: 20px;")
            layout.addWidget(no_plats_label)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Annuler")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        buttons_layout.addStretch()
        
        reserve_btn = QPushButton("✅ Confirmer la réservation")
        reserve_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        reserve_btn.clicked.connect(self.confirmer_reservation)
        reserve_btn.setEnabled(bool(self.plats_selectionnes))  # Désactiver si pas de plats
        buttons_layout.addWidget(reserve_btn)
        
        layout.addLayout(buttons_layout)
    
    def get_menu_info(self):
        """Récupère les informations du menu"""
        try:
            from controllers.menu_controller import MenuController
            menu_controller = MenuController(self.controller.db)
            menu = menu_controller.get_menu_by_id(self.menu_id)
            if menu:
                # Formater la date
                try:
                    menu_date = datetime.strptime(menu['date_menu'], '%Y-%m-%d').strftime('%d/%m/%Y')
                except:
                    menu_date = menu['date_menu']
                
                return {
                    'nom_menu': menu.get('nom_menu', 'Menu'),
                    'date_menu': menu_date,
                    'type_service': menu.get('type_service', '').capitalize()
                }
        except Exception as e:
            print(f"Erreur récupération menu: {e}")
        return None
    
    def confirmer_reservation(self):
        """Confirme la réservation"""
        if not self.plats_selectionnes:
            QMessageBox.warning(self, "Erreur", "Aucun plat sélectionné")
            return
        
        # Obtenir les informations du menu
        menu_info = self.get_menu_info()
        if not menu_info:
            QMessageBox.critical(self, "Erreur", "Impossible de récupérer les informations du menu")
            return
        
        # Préparer les données
        reservation_data = {
            'id_utilisateur': self.user_id,
            'id_menu': self.menu_id,
            'date_reservation': menu_info['date_menu'],  # Utiliser la date formatée
            'heure_reservation': self.time_edit.time().toString('HH:mm'),
            'nombre_personnes': self.nb_personnes.value(),
            'mode_consommation': 'sur_place' if self.mode_combo.currentText() == 'Sur place' else 'emporter',
            'commentaire': self.commentaire.toPlainText(),
            'plats': [
                {
                    'id_plat': plat['id_plat'],  # IMPORTANT: Utiliser 'id_plat'
                    'quantite': plat.get('quantite', 1),
                    'prix_unitaire': plat.get('prix_unitaire', 0)
                }
                for plat in self.plats_selectionnes
            ]
        }
        
        try:
            from controllers.reservation_controller import ReservationController
            reservation_controller = ReservationController(self.controller.db)
            
            result = reservation_controller.create_user_reservation(
                self.user_id, reservation_data
            )
            
            if result['success']:
                QMessageBox.information(
                    self, "Succès",
                    f"✅ Réservation confirmée !\n\n"
                    f"Numéro: {result['reservation_id']}\n"
                    f"Date: {menu_info['date_menu']}\n"
                    f"Heure: {self.time_edit.time().toString('HH:mm')}\n"
                    f"Mode: {self.mode_combo.currentText()}\n\n"
                    f"Vous recevrez un email de confirmation."
                )
                self.accept()
            else:
                QMessageBox.critical(self, "Erreur", 
                    f"Erreur lors de la création de la réservation:\n{result['message']}")
                
        except Exception as e:
            import traceback
            print(f"Erreur création réservation: {str(e)}")
            traceback.print_exc()
            QMessageBox.critical(self, "Erreur", 
                f"Une erreur est survenue:\n{str(e)}")