from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTabWidget, QFrame, QScrollArea,
    QGridLayout, QMessageBox, QGroupBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QLineEdit,
    QSpinBox, QComboBox, QFormLayout, QDateEdit, QTimeEdit,
    QListWidget, QListWidgetItem, QSplitter, QTextEdit
)
from PyQt5.QtGui import QFont, QPixmap, QIcon, QColor
from PyQt5.QtCore import Qt, QDate, QTime, pyqtSignal
from datetime import datetime, timedelta
from controllers.reservation_controller import ReservationController
from controllers.menu_controller import MenuController
from models.reservation_model import ReservationModel
from views.reservation_dialog import ReservationDialog
from models.plat_model import PlatModel

class UserDashboard(QWidget):
    reservation_made = pyqtSignal()
    
    def __init__(self, user_data, controller):
        super().__init__()
        self.user_data = user_data
        self.controller = controller
        self.plats_selectionnes = []
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # En-tête
        header = QLabel(f"👤 Bienvenue {self.user_data['prenom']} !")
        header.setFont(QFont("Arial", 16, QFont.Bold))
        header.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")
        layout.addWidget(header)
        
        # Onglets
        self.tabs = QTabWidget()
        
        # Onglet 1: Menu du jour
        self.menu_tab = QWidget()
        self.setup_menu_tab()
        self.tabs.addTab(self.menu_tab, "🍽️ Menu du jour")
        
        # Onglet 2: Mes réservations
        self.reservations_tab = QWidget()
        self.setup_reservations_tab()
        self.tabs.addTab(self.reservations_tab, "📅 Mes réservations")
        
        # Onglet 3: Profil
        self.profile_tab = QWidget()
        self.setup_profile_tab()
        self.tabs.addTab(self.profile_tab, "👤 Mon profil")
        
        layout.addWidget(self.tabs)
    
    def setup_menu_tab(self):
        """Configure l'onglet menu du jour"""
        self.menu_tab_layout = QVBoxLayout(self.menu_tab)
        
        # Titre
        title = QLabel("🍽️ Menu du jour")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 15px;")
        self.menu_tab_layout.addWidget(title)
        
        # Date du jour
        today = datetime.now().strftime("%A %d %B %Y")
        date_label = QLabel(f"📅 {today}")
        date_label.setFont(QFont("Arial", 11))
        date_label.setStyleSheet("color: #7f8c8d; margin-bottom: 20px;")
        self.menu_tab_layout.addWidget(date_label)
        
        # Sélecteur de menu
        menu_selector_layout = QHBoxLayout()
        menu_selector_layout.addWidget(QLabel("Sélectionner un menu:"))
        
        self.menu_combo = QComboBox()
        self.menu_combo.setMinimumWidth(200)
        self.menu_combo.currentIndexChanged.connect(self.display_selected_menu)
        menu_selector_layout.addWidget(self.menu_combo)
        
        menu_selector_layout.addStretch()
        self.menu_tab_layout.addLayout(menu_selector_layout)
        
        # Zone de contenu du menu (ScrollArea)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        
        self.menu_content_widget = QWidget()
        self.menu_layout = QVBoxLayout(self.menu_content_widget)  # Initialiser menu_layout ici
        scroll_area.setWidget(self.menu_content_widget)
        
        self.menu_tab_layout.addWidget(scroll_area)
        
        # Bouton de réservation
        self.reserve_btn = QPushButton("📅 Faire une réservation")
        self.reserve_btn.setFont(QFont("Arial", 11, QFont.Bold))
        self.reserve_btn.setMinimumHeight(40)
        self.reserve_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.reserve_btn.clicked.connect(self.show_complete_reservation_dialog)
        self.reserve_btn.setEnabled(False)
        self.menu_tab_layout.addWidget(self.reserve_btn)
        
        # Panier
        cart_layout = QHBoxLayout()
        cart_layout.addWidget(QLabel("🛒 Panier:"))
        self.cart_label = QLabel("0 article(s) - 0.00 €")
        self.cart_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.cart_label.setStyleSheet("color: #e74c3c;")
        cart_layout.addWidget(self.cart_label)
        
        cart_layout.addStretch()
        
        clear_cart_btn = QPushButton("Vider le panier")
        clear_cart_btn.clicked.connect(self.clear_cart)
        cart_layout.addWidget(clear_cart_btn)
        
        self.menu_tab_layout.addLayout(cart_layout)
        
        # Initialiser les menus après que l'interface soit configurée
        self.load_menus()
    
    def load_menus(self):
        """Charge les menus disponibles"""
        try:
            menu_controller = MenuController(self.controller.db)
            menus = menu_controller.get_available_menus()
            
            self.menu_combo.clear()
            
            if menus:
                for menu in menus:
                    menu_date = datetime.strptime(menu['date_menu'], '%Y-%m-%d').strftime('%d/%m/%Y')
                    display_text = f"{menu_date} - {menu['nom_menu']} ({menu['type_service']})"
                    self.menu_combo.addItem(display_text, menu['id_menu'])
                
                # Afficher le premier menu
                self.display_selected_menu()
            else:
                # Menu_layout est maintenant initialisé
                no_menu_label = QLabel("Aucun menu disponible")
                no_menu_label.setStyleSheet("color: #e74c3c; font-style: italic;")
                self.menu_layout.addWidget(no_menu_label)
                
        except Exception as e:
            print(f"Erreur chargement menus: {e}")
            # Menu_layout est maintenant initialisé
            error_label = QLabel(f"Erreur de chargement: {str(e)}")
            error_label.setStyleSheet("color: #e74c3c;")
            self.menu_layout.addWidget(error_label)
    
    def display_selected_menu(self):
        """Affiche le menu sélectionné"""
        # Effacer le layout existant
        while self.menu_layout.count():
            child = self.menu_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        menu_id = self.menu_combo.currentData()
        if not menu_id:
            no_menu_label = QLabel("Veuillez sélectionner un menu")
            no_menu_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
            self.menu_layout.addWidget(no_menu_label)
            return
        
        try:
            menu_controller = MenuController(self.controller.db)
            menu = menu_controller.get_menu_by_id(menu_id)
            
            if menu:
                # Afficher le menu
                menu_name = QLabel(f"📋 {menu.get('nom_menu', 'Menu')} - {menu.get('type_service', '').capitalize()}")
                menu_name.setFont(QFont("Arial", 12, QFont.Bold))
                self.menu_layout.addWidget(menu_name)
                
                # Description
                if menu.get('description'):
                    desc = QLabel(menu['description'])
                    desc.setWordWrap(True)
                    desc.setStyleSheet("color: #7f8c8d; margin-bottom: 20px;")
                    self.menu_layout.addWidget(desc)
                
                # Plats disponibles
                plats = menu_controller.get_menu_with_availability(menu_id)
                if plats:
                    for plat in plats:
                        plat_widget = self.create_selectable_plat_widget(plat, menu_id)
                        self.menu_layout.addWidget(plat_widget)
                else:
                    no_plats = QLabel("Aucun plat disponible pour ce menu.")
                    no_plats.setStyleSheet("color: #e74c3c; font-style: italic;")
                    self.menu_layout.addWidget(no_plats)
            else:
                no_menu = QLabel("Menu non trouvé")
                no_menu.setStyleSheet("color: #e74c3c; font-style: italic;")
                self.menu_layout.addWidget(no_menu)
                
        except Exception as e:
            error_label = QLabel(f"Erreur de chargement du menu: {str(e)}")
            error_label.setStyleSheet("color: #e74c3c;")
            self.menu_layout.addWidget(error_label)
        
        self.menu_layout.addStretch()
    
    def create_selectable_plat_widget(self, plat, menu_id):
        """Crée un widget pour afficher un plat avec sélection"""
        widget = QFrame()
        widget.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        widget.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #ddd;
                padding: 15px;
                margin-bottom: 10px;
            }
            QFrame:hover {
                border-color: #3498db;
                background-color: #f8f9fa;
            }
        """)
        
        layout = QVBoxLayout(widget)
        
        # Nom et prix
        header_layout = QHBoxLayout()
        name_label = QLabel(plat['nom_plat'])
        name_label.setFont(QFont("Arial", 12, QFont.Bold))
        name_label.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(name_label)
        
        header_layout.addStretch()
        
        price_label = QLabel(f"{plat.get('prix_menu', plat.get('prix', 0)):.2f} €")
        price_label.setFont(QFont("Arial", 12, QFont.Bold))
        price_label.setStyleSheet("color: #27ae60;")
        header_layout.addWidget(price_label)
        
        layout.addLayout(header_layout)
        
        # Description
        if plat.get('description'):
            desc_label = QLabel(plat['description'])
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("color: #7f8c8d; font-size: 10pt; margin-top: 5px;")
            layout.addWidget(desc_label)
        
        # Informations nutritionnelles
        info_layout = QHBoxLayout()
        
        if plat.get('calories'):
            calorie_label = QLabel(f"🔥 {plat['calories']} kcal")
            calorie_label.setStyleSheet("font-size: 9pt; color: #e74c3c;")
            info_layout.addWidget(calorie_label)
        
        if plat.get('temps_preparation'):
            time_label = QLabel(f"⏱️ {plat['temps_preparation']} min")
            time_label.setStyleSheet("font-size: 9pt; color: #3498db;")
            info_layout.addWidget(time_label)
        
        info_layout.addStretch()
        
        # Disponibilité
        disponible = plat.get('disponible', 0)
        if disponible > 0:
            availability = QLabel(f"✅ {disponible} disponible(s)")
            availability.setStyleSheet("font-size: 9pt; color: #27ae60;")
        else:
            availability = QLabel("❌ Indisponible")
            availability.setStyleSheet("font-size: 9pt; color: #e74c3c;")
        info_layout.addWidget(availability)
        
        layout.addLayout(info_layout)
        
        # Contrôles de quantité
        if disponible > 0:
            quantity_layout = QHBoxLayout()
            
            quantity_layout.addWidget(QLabel("Quantité:"))
            
            quantity_spin = QSpinBox()
            quantity_spin.setMinimum(1)
            quantity_spin.setMaximum(min(disponible, 10))
            quantity_spin.setValue(1)
            quantity_spin.setFixedWidth(60)
            quantity_layout.addWidget(quantity_spin)
            
            quantity_layout.addStretch()
            
            # Bouton ajouter au panier
            add_btn = QPushButton("➕ Ajouter au panier")
            add_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    padding: 6px 12px;
                    border-radius: 4px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            add_btn.clicked.connect(lambda: self.add_to_cart(plat, quantity_spin.value(), menu_id))
            quantity_layout.addWidget(add_btn)
            
            layout.addLayout(quantity_layout)
        
        return widget
    
    def add_to_cart(self, plat, quantity, menu_id):
        """Ajoute un plat au panier"""
        # Vérifier la disponibilité
        if plat.get('disponible', 0) < quantity:
            QMessageBox.warning(self, "Indisponible", 
                f"Seulement {plat.get('disponible')} unités disponibles de {plat['nom_plat']}")
            return
        
        # Vérifier si le plat est déjà dans le panier
        for item in self.plats_selectionnes:
            if item['id_plat'] == plat['id_plat']:
                item['quantite'] += quantity
                break
        else:
            # Ajouter au panier
            cart_item = {
                'id_plat': plat['id_plat'],
                'id_menu': menu_id,
                'nom_plat': plat['nom_plat'],
                'quantite': quantity,
                'prix_unitaire': plat.get('prix_menu', plat.get('prix', 0)),
                'total': plat.get('prix_menu', plat.get('prix', 0)) * quantity
            }
            self.plats_selectionnes.append(cart_item)
        
        self.update_cart_display()
        
        QMessageBox.information(self, "Ajouté", 
            f"{quantity}x {plat['nom_plat']} ajouté au panier")
    
    def clear_cart(self):
        """Vide le panier"""
        if not self.plats_selectionnes:
            return
        
        reply = QMessageBox.question(
            self, 'Vider le panier',
            'Voulez-vous vraiment vider votre panier ?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.plats_selectionnes = []
            self.update_cart_display()
            QMessageBox.information(self, "Panier vidé", "Votre panier a été vidé.")
    
    def update_cart_display(self):
        """Met à jour l'affichage du panier"""
        total_items = sum(item['quantite'] for item in self.plats_selectionnes)
        total_price = sum(item['total'] for item in self.plats_selectionnes)
        
        self.cart_label.setText(f"{total_items} article(s) - {total_price:.2f} €")
        
        # Activer/désactiver le bouton réserver
        self.reserve_btn.setEnabled(total_items > 0)
    
    def show_complete_reservation_dialog(self):  # CORRECTION : Cette méthode doit être au même niveau que les autres méthodes
        """Affiche le dialogue complet de réservation"""
        if not self.plats_selectionnes:
            QMessageBox.warning(self, "Panier vide", "Votre panier est vide")
            return
        
        # Vérifier que tous les plats viennent du même menu
        menu_ids = set(item['id_menu'] for item in self.plats_selectionnes)
        if len(menu_ids) > 1:
            QMessageBox.warning(self, "Erreur", 
                "Tous les plats doivent être du même menu. Veuillez vider votre panier et recommencer.")
            return
        
        menu_id = next(iter(menu_ids))
        
        # Créer le dialogue de réservation
        dialog = ReservationDialog(
            self.user_data['id_utilisateur'],
            self.plats_selectionnes,
            self.controller,
            menu_id,  # Passer l'ID du menu
            self
        )
        
        if dialog.exec_() == QDialog.Accepted:
            # La réservation a été créée
            self.reservation_made.emit()
            self.plats_selectionnes = []  # Vider le panier
            self.update_cart_display()
            self.load_reservations()  # Recharger les réservations
        
    def setup_reservations_tab(self):
        """Configure l'onglet réservations avec tri"""
        layout = QVBoxLayout(self.reservations_tab)
        
        # En-tête avec informations sur le tri
        header_layout = QHBoxLayout()
        
        sort_label = QLabel("📋 Réservations triées par date (plus récentes en premier)")
        sort_label.setFont(QFont("Arial", 10))
        sort_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        header_layout.addWidget(sort_label)
        
        header_layout.addStretch()
        
        # Bouton rafraîchir
        refresh_btn = QPushButton("🔄 Actualiser")
        refresh_btn.clicked.connect(self.load_reservations)
        refresh_btn.setMaximumWidth(100)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Table des réservations
        self.reservations_table = QTableWidget()
        self.reservations_table.setColumnCount(7)
        self.reservations_table.setHorizontalHeaderLabels([
            "ID", "Date", "Heure", "Menu", "Statut", "Total", "Actions"
        ])
        self.reservations_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.reservations_table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.reservations_table)
        
        # Charger les réservations
        self.load_reservations()
    
    def load_reservations(self):
        """Charge les réservations de l'utilisateur"""
        try:
            reservation_controller = ReservationController(self.controller.db)
            reservations = reservation_controller.get_user_reservations(self.user_data['id_utilisateur'])
            
            self.reservations_table.setRowCount(len(reservations))
            
            for i, res in enumerate(reservations):
                # ID
                self.reservations_table.setItem(i, 0, QTableWidgetItem(str(res['id_reservation'])))
                
                # Date
                date_item = QTableWidgetItem(res['date_reservation'])
                date_item.setTextAlignment(Qt.AlignCenter)
                self.reservations_table.setItem(i, 1, date_item)
                
                # Heure
                heure_item = QTableWidgetItem(res.get('heure_reservation', '12:00'))
                heure_item.setTextAlignment(Qt.AlignCenter)
                self.reservations_table.setItem(i, 2, heure_item)
                
                # Menu
                menu_item = QTableWidgetItem(res.get('nom_menu', 'Menu du jour'))
                self.reservations_table.setItem(i, 3, menu_item)
                
                # Statut avec couleur
                statut = res['statut'].capitalize()
                statut_item = QTableWidgetItem(statut)
                statut_item.setTextAlignment(Qt.AlignCenter)
                
                # Appliquer les couleurs selon le statut
                if res['statut'] == 'confirmee':
                    statut_item.setForeground(QColor('#27ae60'))  # Vert
                    statut_item.setBackground(QColor('#d4edda'))
                elif res['statut'] == 'annulee':
                    statut_item.setForeground(QColor('#e74c3c'))  # Rouge
                    statut_item.setBackground(QColor('#f8d7da'))
                elif res['statut'] == 'en_attente':
                    statut_item.setForeground(QColor('#f39c12'))  # Orange
                    statut_item.setBackground(QColor('#fff3cd'))
                
                self.reservations_table.setItem(i, 4, statut_item)
                
                # Total
                total = res.get('total_calcule', res.get('total', 0))
                total_item = QTableWidgetItem(f"{total:.2f} €")
                total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.reservations_table.setItem(i, 5, total_item)
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 5, 5, 5)
                actions_layout.setSpacing(5)
                
                # Bouton détails
                details_btn = QPushButton("🔍")
                details_btn.setToolTip("Voir les détails")
                details_btn.setFixedSize(30, 30)
                details_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #3498db;
                        color: white;
                        border-radius: 4px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #2980b9;
                    }
                """)
                details_btn.clicked.connect(lambda checked, r=res: self.afficher_details_reservation(r['id_reservation']))
                actions_layout.addWidget(details_btn)
                
                # Bouton annuler (seulement si en attente)
                if res['statut'] == 'en_attente':
                    cancel_btn = QPushButton("❌")
                    cancel_btn.setToolTip("Annuler la réservation")
                    cancel_btn.setFixedSize(30, 30)
                    cancel_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #e74c3c;
                            color: white;
                            border-radius: 4px;
                            font-weight: bold;
                        }
                        QPushButton:hover {
                            background-color: #c0392b;
                        }
                    """)
                    cancel_btn.clicked.connect(lambda checked, r=res: self.annuler_reservation(r['id_reservation']))
                    actions_layout.addWidget(cancel_btn)
                
                actions_layout.addStretch()
                self.reservations_table.setCellWidget(i, 6, actions_widget)
            
            # Ajouter des informations sur le tri
            if reservations:
                self.reservations_table.setSortingEnabled(True)
                self.reservations_table.sortItems(1, Qt.DescendingOrder)
                
                # Afficher le nombre de réservations
                count_label = QLabel(f"📊 {len(reservations)} réservation(s)")
                count_label.setFont(QFont("Arial", 9))
                count_label.setStyleSheet("color: #7f8c8d; padding: 5px;")
                if not hasattr(self, 'count_label'):
                    self.count_label = count_label
                    layout.addWidget(self.count_label)
                else:
                    self.count_label.setText(f"📊 {len(reservations)} réservation(s)")
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement réservations: {str(e)}")
    
    def setup_profile_tab(self):
        """Configure l'onglet profil"""
        layout = QVBoxLayout(self.profile_tab)
        
        # Titre
        title = QLabel("👤 Mon profil")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")
        layout.addWidget(title)
        
        # Formulaire de profil
        form_group = QGroupBox("Informations personnelles")
        form_layout = QFormLayout()
        
        # Nom
        self.nom_label = QLabel(self.user_data['nom'])
        form_layout.addRow("Nom:", self.nom_label)
        
        # Prénom
        self.prenom_label = QLabel(self.user_data['prenom'])
        form_layout.addRow("Prénom:", self.prenom_label)
        
        # Email
        self.email_label = QLabel(self.user_data['email'])
        form_layout.addRow("Email:", self.email_label)
        
        # Téléphone
        telephone = self.user_data.get('telephone', 'Non renseigné')
        self.telephone_label = QLabel(telephone)
        form_layout.addRow("Téléphone:", self.telephone_label)
        
        # Formation
        formation = self.user_data.get('formation', 'Non renseignée')
        self.formation_label = QLabel(formation)
        form_layout.addRow("Formation:", self.formation_label)
        
        # Matricule
        matricule = self.user_data.get('matricule', 'Non renseigné')
        self.matricule_label = QLabel(matricule)
        form_layout.addRow("Matricule:", self.matricule_label)
        
        # Type d'utilisateur
        type_user = self.user_data.get('type_utilisateur', 'Étudiant').capitalize()
        self.type_label = QLabel(type_user)
        form_layout.addRow("Type:", self.type_label)
        
        # Date d'inscription
        date_inscription = self.user_data.get('date_inscription', 'Non disponible')
        self.date_label = QLabel(str(date_inscription))
        form_layout.addRow("Inscrit depuis:", self.date_label)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Bouton modifier profil
        edit_btn = QPushButton("✏️ Modifier mon profil")
        edit_btn.setFont(QFont("Arial", 11))
        edit_btn.setMinimumHeight(40)
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        edit_btn.clicked.connect(self.edit_profile)
        layout.addWidget(edit_btn)
        
        layout.addStretch()
    
    def load_data(self):
        """Charge les données initiales"""
        self.load_reservations()
    
    def afficher_details_reservation(self, reservation_id):
        """Affiche les détails d'une réservation"""
        try:
            reservation_model = ReservationModel(self.controller.db)
            details = reservation_model.get_reservation_details(reservation_id)
            
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Détails réservation #{reservation_id}")
            dialog.setMinimumWidth(500)
            
            layout = QVBoxLayout(dialog)
            
            # Informations
            info_group = QGroupBox("Informations")
            info_layout = QFormLayout()
            
            info_layout.addRow("ID:", QLabel(str(details['id_reservation'])))
            info_layout.addRow("Date:", QLabel(details['date_reservation']))
            info_layout.addRow("Heure:", QLabel(details.get('heure_reservation', 'Non spécifié')))
            info_layout.addRow("Menu:", QLabel(details.get('nom_menu', 'Menu du jour')))
            info_layout.addRow("Statut:", QLabel(details['statut'].capitalize()))
            info_layout.addRow("Total:", QLabel(f"{details['total']:.2f} €"))
            
            info_group.setLayout(info_layout)
            layout.addWidget(info_group)
            
            # Plats
            if details.get('plats'):
                plats_group = QGroupBox("Plats commandés")
                plats_layout = QVBoxLayout()
                
                for plat in details['plats']:
                    plat_text = f"{plat['quantite']}x {plat['nom_plat']} - {plat['prix_unitaire']:.2f} €"
                    plat_label = QLabel(plat_text)
                    plats_layout.addWidget(plat_label)
                
                plats_group.setLayout(plats_layout)
                layout.addWidget(plats_group)
            
            # Bouton fermer
            close_btn = QPushButton("Fermer")
            close_btn.clicked.connect(dialog.accept)
            layout.addWidget(close_btn)
            
            dialog.exec_()
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement détails: {str(e)}")
    
    def annuler_reservation(self, reservation_id):
        """Annule une réservation"""
        reply = QMessageBox.question(
            self, 'Confirmation',
            'Voulez-vous vraiment annuler cette réservation ?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                reservation_controller = ReservationController(self.controller.db)
                
                result = reservation_controller.cancel_user_reservation(
                    self.user_data['id_utilisateur'], 
                    reservation_id
                )
                
                if result['success']:
                    QMessageBox.information(self, "Succès", result['message'])
                    self.load_reservations()
                else:
                    QMessageBox.warning(self, "Erreur", result['message'])
                    
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur annulation: {str(e)}")
    
    def edit_profile(self):
        """Ouvre le dialogue d'édition de profil"""
        QMessageBox.information(self, "Information", 
            "La modification du profil sera disponible prochainement.")