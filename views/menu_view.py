from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QComboBox, QDateEdit, QFrame,
    QScrollArea, QGridLayout, QProgressBar, QMessageBox,
    QGroupBox, QRadioButton, QButtonGroup, QSpinBox
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QIcon
from datetime import date, timedelta

class MenuView(QWidget):
    reservation_created = pyqtSignal(dict)
    
    def __init__(self, user_id, controller):
        super().__init__()
        self.user_id = user_id
        self.controller = controller
        self.plats_selectionnes = []
        self.init_ui()
        self.load_today_menu()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Barre de contrôle supérieure
        control_layout = QHBoxLayout()
        
        # Date
        control_layout.addWidget(QLabel("Date:"))
        self.date_selector = QDateEdit()
        self.date_selector.setDate(QDate.currentDate())
        self.date_selector.setCalendarPopup(True)
        self.date_selector.setMaximumDate(QDate.currentDate().addDays(7))
        self.date_selector.setMinimumDate(QDate.currentDate())
        self.date_selector.setDisplayFormat("dd/MM/yyyy")
        self.date_selector.dateChanged.connect(self.load_menu)
        control_layout.addWidget(self.date_selector)
        
        # Service
        control_layout.addWidget(QLabel("Service:"))
        self.service_combo = QComboBox()
        self.service_combo.addItems(["Petit-déjeuner", "Déjeuner", "Dîner"])
        self.service_combo.currentIndexChanged.connect(self.load_menu)
        control_layout.addWidget(self.service_combo)
        
        control_layout.addStretch()
        
        # Panier
        self.cart_label = QLabel("🛒 0 article(s)")
        self.cart_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.cart_label.setStyleSheet("color: #e74c3c;")
        control_layout.addWidget(self.cart_label)
        
        layout.addLayout(control_layout)
        
        # Filtres
        filters_group = QGroupBox("Filtres")
        filters_layout = QHBoxLayout()
        
        # Filtre catégorie
        filters_layout.addWidget(QLabel("Catégorie:"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(["Toutes", "Végétarien", "Vegan", "Carnivore"])
        self.category_combo.currentIndexChanged.connect(self.load_menu)
        filters_layout.addWidget(self.category_combo)
        
        # Filtre allergènes
        self.allergen_check = QRadioButton("Sans allergènes")
        self.allergen_check.toggled.connect(self.load_menu)
        filters_layout.addWidget(self.allergen_check)
        
        filters_layout.addStretch()
        
        # Mode consommation
        filters_layout.addWidget(QLabel("Pour:"))
        self.consumption_group = QButtonGroup(self)
        
        on_site_radio = QRadioButton("Sur place")
        on_site_radio.setChecked(True)
        self.consumption_group.addButton(on_site_radio, 1)
        filters_layout.addWidget(on_site_radio)
        
        takeaway_radio = QRadioButton("À emporter")
        self.consumption_group.addButton(takeaway_radio, 2)
        filters_layout.addWidget(takeaway_radio)
        
        filters_group.setLayout(filters_layout)
        layout.addWidget(filters_group)
        
        # Zone des plats
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        self.menu_container = QWidget()
        self.menu_layout = QVBoxLayout(self.menu_container)
        scroll.setWidget(self.menu_container)
        
        layout.addWidget(scroll)
        
        # Barre d'actions
        action_layout = QHBoxLayout()
        
        # Bouton vider panier
        clear_btn = QPushButton("Vider le panier")
        clear_btn.clicked.connect(self.clear_cart)
        action_layout.addWidget(clear_btn)
        
        action_layout.addStretch()
        
        # Bouton réserver
        self.reserve_btn = QPushButton("Réserver la sélection")
        self.reserve_btn.setObjectName("reserveBtn")
        self.reserve_btn.setFont(QFont("Arial", 11, QFont.Bold))
        self.reserve_btn.clicked.connect(self.create_reservation)
        self.reserve_btn.setEnabled(False)
        action_layout.addWidget(self.reserve_btn)
        
        layout.addLayout(action_layout)
    
    def load_today_menu(self):
        """Charge le menu du jour"""
        self.date_selector.setDate(QDate.currentDate())
        self.load_menu()
    
    def load_menu(self):
        """Charge le menu"""
        # Effacer le layout existant
        self.clear_layout(self.menu_layout)
        
        # Afficher un indicateur de chargement
        loading_label = QLabel("Chargement du menu...")
        loading_label.setAlignment(Qt.AlignCenter)
        loading_label.setFont(QFont("Arial", 12))
        self.menu_layout.addWidget(loading_label)
        
        # Simuler un délai de chargement
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(100, self.display_menu)
    
    def display_menu(self):
        """Affiche le menu chargé"""
        self.clear_layout(self.menu_layout)
        
        # Exemple de données
        sample_dishes = self.get_sample_dishes()
        
        if not sample_dishes:
            no_menu_label = QLabel("Aucun menu disponible pour cette date et ce service.")
            no_menu_label.setAlignment(Qt.AlignCenter)
            no_menu_label.setFont(QFont("Arial", 12))
            no_menu_label.setStyleSheet("color: #7f8c8d; padding: 50px;")
            self.menu_layout.addWidget(no_menu_label)
            return
        
        # Grouper par type de plat
        dishes_by_type = {}
        for dish in sample_dishes:
            dish_type = dish['type_plat']
            if dish_type not in dishes_by_type:
                dishes_by_type[dish_type] = []
            dishes_by_type[dish_type].append(dish)
        
        # Afficher chaque section
        type_names = {
            'entree': 'Entrées',
            'plat_principal': 'Plats principaux',
            'dessert': 'Desserts',
            'accompagnement': 'Accompagnements',
            'boisson': 'Boissons'
        }
        
        for dish_type, dishes in dishes_by_type.items():
            # Titre de section
            section_label = QLabel(type_names.get(dish_type, dish_type))
            section_label.setFont(QFont("Arial", 14, QFont.Bold))
            section_label.setStyleSheet("""
                QLabel {
                    color: #2c3e50;
                    padding: 10px;
                    background-color: #ecf0f1;
                    border-radius: 5px;
                    margin-top: 20px;
                }
            """)
            self.menu_layout.addWidget(section_label)
            
            # Grille de plats
            grid = QGridLayout()
            grid.setSpacing(15)
            
            for i, dish in enumerate(dishes):
                self.create_dish_card(dish, grid, i)
            
            grid_widget = QWidget()
            grid_widget.setLayout(grid)
            self.menu_layout.addWidget(grid_widget)
        
        self.menu_layout.addStretch()
    
    def create_dish_card(self, dish, grid, index):
        """Crée une carte pour un plat"""
        card = QFrame()
        card.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        card.setMinimumHeight(180)
        card.setMaximumWidth(400)
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #ddd;
                padding: 15px;
            }
            QFrame:hover {
                border-color: #4CAF50;
                background-color: #f8f9fa;
            }
        """)
        
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(8)
        
        # En-tête avec nom et prix
        header_layout = QHBoxLayout()
        
        name_label = QLabel(dish['nom_plat'])
        name_label.setFont(QFont("Arial", 12, QFont.Bold))
        name_label.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(name_label)
        
        header_layout.addStretch()
        
        price_label = QLabel(f"{dish['prix']:.2f} €")
        price_label.setFont(QFont("Arial", 12, QFont.Bold))
        price_label.setStyleSheet("color: #27ae60;")
        header_layout.addWidget(price_label)
        
        card_layout.addLayout(header_layout)
        
        # Description
        if dish['description']:
            desc_label = QLabel(dish['description'])
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("color: #7f8c8d; font-size: 10pt;")
            card_layout.addWidget(desc_label)
        
        # Allergènes
        if dish['allergenes']:
            allergen_layout = QHBoxLayout()
            allergen_layout.addWidget(QLabel("⚠️ Contient:"))
            
            for allergen in dish['allergenes']:
                allergen_label = QLabel(allergen)
                allergen_label.setStyleSheet("""
                    QLabel {
                        background-color: #fff3cd;
                        border: 1px solid #ffeaa7;
                        border-radius: 3px;
                        padding: 2px 6px;
                        font-size: 9pt;
                    }
                """)
                allergen_layout.addWidget(allergen_label)
            
            allergen_layout.addStretch()
            card_layout.addLayout(allergen_layout)
        
        # Informations nutritionnelles
        info_layout = QHBoxLayout()
        
        if dish.get('calories'):
            calorie_label = QLabel(f"🔥 {dish['calories']} kcal")
            calorie_label.setToolTip("Calories")
            calorie_label.setStyleSheet("font-size: 9pt; color: #e74c3c;")
            info_layout.addWidget(calorie_label)
        
        info_layout.addStretch()
        
        # Disponibilité
        if dish.get('disponible') is not None:
            available_label = QLabel(f"📦 {dish['disponible']} disponibles")
            available_label.setStyleSheet("font-size: 9pt; color: #27ae60;")
            info_layout.addWidget(available_label)
        
        card_layout.addLayout(info_layout)
        
        # Barre de progression de disponibilité
        if dish.get('quantite_max') and dish.get('quantite_reservee'):
            progress = QProgressBar()
            progress.setMaximum(100)
            progress.setValue(int(dish['quantite_reservee'] / dish['quantite_max'] * 100))
            progress.setTextVisible(False)
            progress.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #bdc3c7;
                    border-radius: 3px;
                    height: 6px;
                }
                QProgressBar::chunk {
                    background-color: #27ae60;
                    border-radius: 3px;
                }
            """)
            card_layout.addWidget(progress)
        
        # Contrôles de quantité
        quantity_layout = QHBoxLayout()
        
        quantity_layout.addWidget(QLabel("Quantité:"))
        
        quantity_spin = QSpinBox()
        quantity_spin.setMinimum(1)
        quantity_spin.setMaximum(min(dish.get('disponible', 10), 5))
        quantity_spin.setValue(1)
        quantity_spin.setFixedWidth(60)
        quantity_layout.addWidget(quantity_spin)
        
        quantity_layout.addStretch()
        
        # Bouton ajouter
        add_btn = QPushButton("Ajouter au panier")
        add_btn.setObjectName("addBtn")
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
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        add_btn.setEnabled(dish.get('disponible', 0) > 0)
        add_btn.clicked.connect(lambda: self.add_to_cart(dish, quantity_spin.value()))
        quantity_layout.addWidget(add_btn)
        
        card_layout.addLayout(quantity_layout)
        
        # Ajouter à la grille
        row = index // 2
        col = index % 2
        grid.addWidget(card, row, col)
    
    def get_sample_dishes(self):
        """Retourne des plats d'exemple"""
        return [
            {
                'id': 1,
                'nom_plat': 'Salade César',
                'description': 'Salade fraîche avec poulet grillé et sauce césar',
                'type_plat': 'entree',
                'prix': 4.50,
                'calories': 350,
                'allergenes': ['Gluten', 'Lactose'],
                'disponible': 15,
                'quantite_max': 20,
                'quantite_reservee': 5
            },
            {
                'id': 2,
                'nom_plat': 'Steak Frites',
                'description': 'Steak de bœuf accompagné de frites maison',
                'type_plat': 'plat_principal',
                'prix': 7.50,
                'calories': 750,
                'allergenes': [],
                'disponible': 10,
                'quantite_max': 25,
                'quantite_reservee': 15
            },
            {
                'id': 3,
                'nom_plat': 'Tarte aux Pommes',
                'description': 'Tarte maison avec des pommes fraîches',
                'type_plat': 'dessert',
                'prix': 3.00,
                'calories': 280,
                'allergenes': ['Gluten'],
                'disponible': 20,
                'quantite_max': 30,
                'quantite_reservee': 10
            },
            {
                'id': 4,
                'nom_plat': 'Soupe du Jour',
                'description': 'Soupe préparée avec des légumes de saison',
                'type_plat': 'entree',
                'prix': 3.50,
                'calories': 200,
                'allergenes': [],
                'disponible': 25,
                'quantite_max': 30,
                'quantite_reservee': 5
            }
        ]
    
    def add_to_cart(self, dish, quantity):
        """Ajoute un plat au panier"""
        # Vérifier la disponibilité
        if dish.get('disponible', 0) < quantity:
            QMessageBox.warning(self, "Indisponible", 
                f"Seulement {dish.get('disponible')} unités disponibles de {dish['nom_plat']}")
            return
        
        # Ajouter au panier
        cart_item = {
            **dish,
            'quantite': quantity,
            'total': dish['prix'] * quantity
        }
        
        self.plats_selectionnes.append(cart_item)
        self.update_cart_display()
        
        QMessageBox.information(self, "Ajouté", 
            f"{quantity}x {dish['nom_plat']} ajouté au panier")
    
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
    
    def update_cart_display(self):
        """Met à jour l'affichage du panier"""
        total_items = sum(item['quantite'] for item in self.plats_selectionnes)
        total_price = sum(item['total'] for item in self.plats_selectionnes)
        
        self.cart_label.setText(f"🛒 {total_items} article(s) - {total_price:.2f} €")
        
        # Activer/désactiver le bouton réserver
        reserve_btn = self.findChild(QPushButton, "reserveBtn")
        if reserve_btn:
            reserve_btn.setEnabled(len(self.plats_selectionnes) > 0)
    
    def create_reservation(self):
        """Crée une réservation"""
        if not self.plats_selectionnes:
            QMessageBox.warning(self, "Panier vide", "Votre panier est vide")
            return
        
        # Obtenir les informations de la réservation
        date_selected = self.date_selector.date().toPyDate()
        service = self.service_combo.currentText().lower().replace('-', '_')
        mode = "sur_place" if self.consumption_group.checkedId() == 1 else "emporter"
        
        # Créer la réservation
        reservation_data = {
            'date_reservation': date_selected,
            'type_service': service,
            'mode_consommation': mode,
            'plats': self.plats_selectionnes
        }
        
        # Émettre le signal
        self.reservation_created.emit(reservation_data)
        
        # Vider le panier
        self.plats_selectionnes = []
        self.update_cart_display()
        
        QMessageBox.information(self, "Succès", 
            "Réservation créée avec succès !")
    
    def clear_layout(self, layout):
        """Efface tous les widgets d'un layout"""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
    
    def refresh(self):
        """Rafraîchit la vue"""
        self.load_menu()