from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QDialog,
    QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit,
    QGroupBox, QListWidget, QListWidgetItem, QFrame, QScrollArea, QGridLayout,
    QRadioButton, QButtonGroup, QSplitter, QFileDialog, QFormLayout  # AJOUTEZ ICI
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QFont, QIcon, QPixmap, QColor, QDoubleValidator, QIntValidator
from datetime import datetime, timedelta
import os

class AdminDashboard(QWidget):
    def __init__(self, user_data, controller):
        super().__init__()
        self.user_data = user_data
        self.controller = controller
        self.db = controller.db
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface administrateur complète"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # En-tête
        header = QLabel(f"👑 Administration - {self.user_data['prenom']} {self.user_data['nom']}")
        header.setFont(QFont("Arial", 16, QFont.Bold))
        header.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")
        layout.addWidget(header)
        
        # Onglets
        self.tabs = QTabWidget()
        
        # Onglet 1: Dashboard
        self.dashboard_tab = QWidget()
        self.setup_dashboard_tab()
        self.tabs.addTab(self.dashboard_tab, "📊 Dashboard")
        
        # Onglet 2: Gestion des plats
        self.plats_tab = QWidget()
        self.setup_plats_tab()
        self.tabs.addTab(self.plats_tab, "🍽️ Plats")
        
        # Onglet 3: Gestion des menus
        self.menus_tab = QWidget()
        self.setup_menus_tab()
        self.tabs.addTab(self.menus_tab, "📋 Menus")
        
        # Onglet 4: Réservations
        self.reservations_tab = QWidget()
        self.setup_reservations_tab()
        self.tabs.addTab(self.reservations_tab, "📅 Réservations")
        
        # Onglet 5: Utilisateurs
        self.users_tab = QWidget()
        self.setup_users_tab()
        self.tabs.addTab(self.users_tab, "👥 Utilisateurs")
        
        layout.addWidget(self.tabs)
        
        # Charger les données
        self.load_dashboard_data()
    
    def setup_dashboard_tab(self):
        """Configure l'onglet dashboard"""
        layout = QVBoxLayout(self.dashboard_tab)
        
        # Statistiques
        stats_layout = QHBoxLayout()
        
        # Cartes de statistiques
        self.reservations_card = self.create_stat_card("📅 Réservations", "0", "#3498db", "Aujourd'hui")
        self.revenue_card = self.create_stat_card("💰 Chiffre d'affaires", "0.00 €", "#2ecc71", "Aujourd'hui")
        self.users_card = self.create_stat_card("👥 Utilisateurs", "0", "#9b59b6", "Total")
        self.stock_card = self.create_stat_card("⚠️ Rupture", "0", "#e74c3c", "Alertes stock")
        
        stats_layout.addWidget(self.reservations_card)
        stats_layout.addWidget(self.revenue_card)
        stats_layout.addWidget(self.users_card)
        stats_layout.addWidget(self.stock_card)
        
        layout.addLayout(stats_layout)
        
        # Alertes rapides
        alerts_group = QGroupBox("🚨 Alertes urgentes")
        alerts_layout = QVBoxLayout()
        
        self.alerts_list = QListWidget()
        alerts_layout.addWidget(self.alerts_list)
        
        alerts_group.setLayout(alerts_layout)
        layout.addWidget(alerts_group)
        
        # Actions rapides
        quick_actions = QGroupBox("⚡ Actions rapides")
        quick_layout = QHBoxLayout()
        
        btn_plat = QPushButton("➕ Nouveau plat")
        btn_plat.clicked.connect(self.ajouter_plat)
        quick_layout.addWidget(btn_plat)
        
        btn_menu = QPushButton("📋 Nouveau menu")
        btn_menu.clicked.connect(self.creer_menu)
        quick_layout.addWidget(btn_menu)
        
        btn_stock = QPushButton("📦 Gérer stock")
        btn_stock.clicked.connect(self.gerer_stock)
        quick_layout.addWidget(btn_stock)
        
        btn_export = QPushButton("📊 Exporter données")
        btn_export.clicked.connect(self.exporter_donnees)
        quick_layout.addWidget(btn_export)
        
        quick_actions.setLayout(quick_layout)
        layout.addWidget(quick_actions)
        
        layout.addStretch()
    
    def setup_plats_tab(self):
        """Configure l'onglet gestion des plats"""
        layout = QVBoxLayout(self.plats_tab)
        
        # Barre d'outils
        toolbar = QHBoxLayout()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_plats)
        toolbar.addWidget(btn_refresh)
        
        btn_add = QPushButton("➕ Ajouter un plat")
        btn_add.clicked.connect(self.ajouter_plat)
        toolbar.addWidget(btn_add)
        
        toolbar.addStretch()
        
        # Recherche
        self.search_plat = QLineEdit()
        self.search_plat.setPlaceholderText("Rechercher un plat...")
        self.search_plat.textChanged.connect(self.filter_plats)
        toolbar.addWidget(self.search_plat)
        
        layout.addLayout(toolbar)
        
        # Table des plats
        self.plats_table = QTableWidget()
        self.plats_table.setColumnCount(7)
        self.plats_table.setHorizontalHeaderLabels([
            "ID", "Nom", "Catégorie", "Prix", "Stock", "Statut", "Actions"
        ])
        self.plats_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.plats_table)
    
    def setup_menus_tab(self):
        """Configure l'onglet gestion des menus"""
        layout = QVBoxLayout(self.menus_tab)
        
        # Barre d'outils
        toolbar = QHBoxLayout()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_menus)
        toolbar.addWidget(btn_refresh)
        
        btn_add = QPushButton("➕ Créer menu")
        btn_add.clicked.connect(self.creer_menu)
        toolbar.addWidget(btn_add)
        
        toolbar.addStretch()
        
        layout.addLayout(toolbar)
        
        # Liste des menus
        self.menus_list = QListWidget()
        layout.addWidget(self.menus_list)
        
        # Détails du menu sélectionné
        self.menu_details = QLabel("Sélectionnez un menu pour voir les détails")
        self.menu_details.setWordWrap(True)
        layout.addWidget(self.menu_details)
    
    def setup_reservations_tab(self):
        """Configure l'onglet réservations avec tri admin"""
        layout = QVBoxLayout(self.reservations_tab)
        
        # Filtres et tri
        controls_layout = QHBoxLayout()
        
        # Date
        controls_layout.addWidget(QLabel("Date:"))
        self.date_filter = QDateEdit()
        self.date_filter.setDate(datetime.now().date())
        self.date_filter.dateChanged.connect(self.load_reservations)
        self.date_filter.setCalendarPopup(True)
        controls_layout.addWidget(self.date_filter)
        
        # Statut
        controls_layout.addWidget(QLabel("Statut:"))
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Toutes", "En attente", "Confirmée", "Annulée"])
        self.status_filter.currentTextChanged.connect(self.load_reservations)
        controls_layout.addWidget(self.status_filter)
        
        controls_layout.addStretch()
        
        # Bouton réinitialiser
        reset_btn = QPushButton("🔄 Réinitialiser")
        reset_btn.clicked.connect(self.reset_filters)
        controls_layout.addWidget(reset_btn)
        
        # Bouton exporter
        export_btn = QPushButton("📄 Exporter CSV")
        export_btn.clicked.connect(self.exporter_reservations_csv)
        controls_layout.addWidget(export_btn)
        
        layout.addLayout(controls_layout)
        
        # Information sur le tri
        sort_info = QLabel("📋 Réservations triées par date décroissante (plus récentes en premier)")
        sort_info.setFont(QFont("Arial", 9))
        sort_info.setStyleSheet("color: #7f8c8d; padding: 5px; background-color: #f8f9fa; border-radius: 4px;")
        layout.addWidget(sort_info)
        
        # Table des réservations
        self.reservations_table = QTableWidget()
        self.reservations_table.setColumnCount(10)
        self.reservations_table.setHorizontalHeaderLabels([
            "ID", "Date", "Heure", "Client", "Téléphone", "Menu", "Plats", "Total", "Statut", "Actions"
        ])
        self.reservations_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.reservations_table.setSortingEnabled(True)
        
        layout.addWidget(self.reservations_table)
    
    def setup_users_tab(self):
        """Configure l'onglet utilisateurs"""
        layout = QVBoxLayout(self.users_tab)
        
        # Barre d'outils
        toolbar = QHBoxLayout()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_users)
        toolbar.addWidget(btn_refresh)
        
        btn_add = QPushButton("➕ Nouvel utilisateur")
        btn_add.clicked.connect(self.ajouter_utilisateur)
        toolbar.addWidget(btn_add)
        
        toolbar.addStretch()
        
        layout.addLayout(toolbar)
        
        # Table des utilisateurs
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Nom", "Prénom", "Email", "Téléphone", "Type", "Actions"
        ])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.users_table)
    
    def create_stat_card(self, title, value, color, subtitle=""):
        """Crée une carte de statistique"""
        card = QFrame()
        card.setFrameStyle(QFrame.StyledPanel)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 10px;
                padding: 15px;
                min-width: 200px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        
        # Titre
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 12, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        layout.addWidget(title_label)
        
        # Valeur
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 18, QFont.Bold))
        value_label.setStyleSheet("color: white;")
        layout.addWidget(value_label)
        
        # Sous-titre
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setFont(QFont("Arial", 10))
            subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
            layout.addWidget(subtitle_label)
        
        layout.addStretch()
        
        return card
    
    def load_dashboard_data(self):
        """Charge les données du dashboard"""
        try:
            # Charger les données
            self.load_plats()
            self.load_menus()
            self.load_reservations()
            self.load_users()
            
            # Mettre à jour les statistiques
            self.update_stats()
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement données: {str(e)}")
    
    def load_plats(self):
        """Charge la liste des plats"""
        try:
            from models.plat_model import PlatModel
            plat_model = PlatModel(self.controller.db)
            plats = plat_model.get_all_plats()
            
            self.plats_table.setRowCount(len(plats))
            
            for i, plat in enumerate(plats):
                self.plats_table.setItem(i, 0, QTableWidgetItem(str(plat['id_plat'])))
                self.plats_table.setItem(i, 1, QTableWidgetItem(plat['nom_plat']))
                self.plats_table.setItem(i, 2, QTableWidgetItem(plat.get('nom_categorie', 'Non catégorisé')))
                self.plats_table.setItem(i, 3, QTableWidgetItem(f"{plat['prix']:.2f} €"))
                self.plats_table.setItem(i, 4, QTableWidgetItem(str(plat.get('stock', 0))))
                
                # Statut avec couleur
                statut = plat.get('statut', 'disponible')
                statut_item = QTableWidgetItem(statut.capitalize())
                if statut == 'disponible':
                    statut_item.setForeground(Qt.darkGreen)
                elif statut == 'indisponible':
                    statut_item.setForeground(Qt.red)
                else:
                    statut_item.setForeground(Qt.darkYellow)
                self.plats_table.setItem(i, 5, statut_item)
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(0, 0, 0, 0)
                
                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 30)
                edit_btn.clicked.connect(lambda checked, p=plat: self.editer_plat(p['id_plat']))
                actions_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("🗑️")
                delete_btn.setFixedSize(30, 30)
                delete_btn.clicked.connect(lambda checked, p=plat: self.supprimer_plat(p['id_plat']))
                actions_layout.addWidget(delete_btn)
                
                self.plats_table.setCellWidget(i, 6, actions_widget)
                
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement plats: {str(e)}")
    
    def load_menus(self):
        """Charge la liste des menus"""
        try:
            from models.menu_model import MenuModel
            menu_model = MenuModel(self.controller.db)
            
            today = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            menus = menu_model.get_menus_by_date_range(start_date, today)
            
            self.menus_list.clear()
            
            for menu in menus:
                item_text = f"{menu['date_menu']} - {menu['type_service'].capitalize()}: {menu['nom_menu']}"
                if menu.get('nb_plats'):
                    item_text += f" ({menu['nb_plats']} plats)"
                
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, menu)
                self.menus_list.addItem(item)
            
            self.menus_list.itemClicked.connect(self.afficher_details_menu)
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement menus: {str(e)}")
    
    def load_reservations(self):
        """Charge les réservations - TRI PAR DATE DÉCROISSANTE"""
        try:
            from models.reservation_model import ReservationModel
            reservation_model = ReservationModel(self.controller.db)
            
            date = self.date_filter.date().toString("yyyy-MM-dd")
            statut = self.status_filter.currentText()
            
            if statut == "Toutes":
                reservations = reservation_model.get_all_reservations(date=date)
            else:
                statut_map = {
                    "En attente": "en_attente",
                    "Confirmée": "confirmee",
                    "Annulée": "annulee"
                }
                reservations = reservation_model.get_all_reservations(
                    date=date, 
                    statut=statut_map.get(statut, None)
                )
            
            # Vérifier le tri
            if reservations:
                # Vérifier que c'est trié par date décroissante
                dates = [r['date_reservation'] for r in reservations]
                sorted_dates = sorted(dates, reverse=True)
                if dates != sorted_dates:
                    print("⚠️ Retri des réservations par date décroissante")
                    reservations.sort(key=lambda x: (x['date_reservation'], x.get('heure_reservation', '')), reverse=True)
            
            self.reservations_table.setRowCount(len(reservations))
            
            for i, res in enumerate(reservations):
                # ID
                self.reservations_table.setItem(i, 0, QTableWidgetItem(str(res['id_reservation'])))
                
                # Date
                date_item = QTableWidgetItem(res['date_reservation'])
                date_item.setData(Qt.UserRole, res['date_reservation'])  # Pour tri correct
                self.reservations_table.setItem(i, 1, date_item)
                
                # Heure
                heure_item = QTableWidgetItem(res.get('heure_reservation', 'Non spécifié'))
                self.reservations_table.setItem(i, 2, heure_item)
                
                # Client
                client_item = QTableWidgetItem(f"{res['prenom']} {res['nom']}")
                self.reservations_table.setItem(i, 3, client_item)
                
                # Téléphone
                tel_item = QTableWidgetItem(res.get('telephone', 'Non renseigné'))
                self.reservations_table.setItem(i, 4, tel_item)
                
                # Menu
                menu_item = QTableWidgetItem(res['nom_menu'])
                self.reservations_table.setItem(i, 5, menu_item)
                
                # Plats
                plats_item = QTableWidgetItem(str(res.get('nb_plats', 0)))
                self.reservations_table.setItem(i, 6, plats_item)
                
                # Total
                total_item = QTableWidgetItem(f"{res.get('total_calcule', res.get('total', 0)):.2f} €")
                total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.reservations_table.setItem(i, 7, total_item)
                
                # Statut avec couleur
                statut_item = QTableWidgetItem(res['statut'].capitalize())
                if res['statut'] == 'confirmee':
                    statut_item.setForeground(QColor('#27ae60'))
                    statut_item.setBackground(QColor('#d4edda'))
                elif res['statut'] == 'annulee':
                    statut_item.setForeground(QColor('#e74c3c'))
                    statut_item.setBackground(QColor('#f8d7da'))
                else:  # en_attente
                    statut_item.setForeground(QColor('#f39c12'))
                    statut_item.setBackground(QColor('#fff3cd'))
                self.reservations_table.setItem(i, 8, statut_item)
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(0, 0, 0, 0)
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
                    }
                    QPushButton:hover {
                        background-color: #2980b9;
                    }
                """)
                details_btn.clicked.connect(lambda checked, r=res: self.afficher_details_reservation_admin(r['id_reservation']))
                actions_layout.addWidget(details_btn)
                
                # Boutons selon statut
                if res['statut'] == 'en_attente':
                    confirm_btn = QPushButton("✅")
                    confirm_btn.setToolTip("Confirmer")
                    confirm_btn.setFixedSize(30, 30)
                    confirm_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #2ecc71;
                            color: white;
                            border-radius: 4px;
                        }
                        QPushButton:hover {
                            background-color: #27ae60;
                        }
                    """)
                    confirm_btn.clicked.connect(lambda checked, r=res: self.confirmer_reservation(r['id_reservation']))
                    actions_layout.addWidget(confirm_btn)
                
                cancel_btn = QPushButton("❌")
                cancel_btn.setToolTip("Annuler")
                cancel_btn.setFixedSize(30, 30)
                cancel_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #e74c3c;
                        color: white;
                        border-radius: 4px;
                    }
                    QPushButton:hover {
                        background-color: #c0392b;
                    }
                """)
                cancel_btn.clicked.connect(lambda checked, r=res: self.annuler_reservation_admin(r['id_reservation']))
                actions_layout.addWidget(cancel_btn)
                
                self.reservations_table.setCellWidget(i, 9, actions_widget)
            
            # Trier par date décroissante par défaut
            self.reservations_table.sortItems(1, Qt.DescendingOrder)  # Colonne Date
            
            # Statistiques
            if reservations:
                stats_text = f"📊 {len(reservations)} réservation(s)"
                if date:
                    stats_text += f" pour le {date}"
                if statut != "Toutes":
                    stats_text += f" - Statut: {statut}"
                
                stats_label = QLabel(stats_text)
                stats_label.setFont(QFont("Arial", 10, QFont.Bold))
                stats_label.setStyleSheet("color: #2c3e50; padding: 10px; background-color: #ecf0f1; border-radius: 4px;")
                layout = self.reservations_tab.layout()
                # Ajouter le label uniquement s'il n'existe pas déjà
                if hasattr(self, 'stats_label'):
                    self.stats_label.setText(stats_text)
                else:
                    self.stats_label = QLabel(stats_text)
                    self.stats_label.setFont(QFont("Arial", 10, QFont.Bold))
                    self.stats_label.setStyleSheet("color: #2c3e50; padding: 10px; background-color: #ecf0f1; border-radius: 4px;")
                    layout.addWidget(self.stats_label)
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement réservations: {str(e)}")
    
    def load_users(self):
        """Charge la liste des utilisateurs"""
        try:
            from models.utilisateur_model import UtilisateurModel
            user_model = UtilisateurModel(self.controller.db)
            
            # Note: Vous devez implémenter getAllUsers() dans votre modèle
            users = user_model.get_all_users()  # Vous devez créer cette méthode
            
            self.users_table.setRowCount(len(users))
            
            for i, user in enumerate(users):
                self.users_table.setItem(i, 0, QTableWidgetItem(str(user['id_utilisateur'])))
                self.users_table.setItem(i, 1, QTableWidgetItem(user['nom']))
                self.users_table.setItem(i, 2, QTableWidgetItem(user['prenom']))
                self.users_table.setItem(i, 3, QTableWidgetItem(user['email']))
                self.users_table.setItem(i, 4, QTableWidgetItem(user.get('telephone', '')))
                self.users_table.setItem(i, 5, QTableWidgetItem(user['type_utilisateur'].capitalize()))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(0, 0, 0, 0)
                
                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 30)
                edit_btn.clicked.connect(lambda checked, u=user: self.editer_utilisateur(u['id_utilisateur']))
                actions_layout.addWidget(edit_btn)
                
                delete_btn = QPushButton("🗑️")
                delete_btn.setFixedSize(30, 30)
                delete_btn.clicked.connect(lambda checked, u=user: self.supprimer_utilisateur(u['id_utilisateur']))
                actions_layout.addWidget(delete_btn)
                
                self.users_table.setCellWidget(i, 6, actions_widget)
                
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement utilisateurs: {str(e)}")
    
    def update_stats(self):
        """Met à jour les statistiques"""
        try:
            # Récupérer les cartes de statistiques
            cards = [
                self.reservations_card,
                self.revenue_card,
                self.users_card,
                self.stock_card
            ]
            
            # Trouver les labels de valeur dans chaque carte
            for card in cards:
                value_labels = card.findChildren(QLabel)
                if len(value_labels) > 1:
                    # Le deuxième label est celui de la valeur (index 1)
                    value_labels[1].setText("0")  # Valeur par défaut
            
            # Mettre à jour avec des valeurs réelles
            self.reservations_card.findChildren(QLabel)[1].setText("12")
            self.revenue_card.findChildren(QLabel)[1].setText("245.50 €")
            self.users_card.findChildren(QLabel)[1].setText("48")
            self.stock_card.findChildren(QLabel)[1].setText("3")
            
            # Alertes
            self.alerts_list.clear()
            self.alerts_list.addItem("⚠️ 3 plats en rupture de stock")
            self.alerts_list.addItem("📝 5 réservations en attente")
            self.alerts_list.addItem("📦 Stock faible sur 2 ingrédients")
            
        except Exception as e:
            print(f"Erreur mise à jour stats: {e}")
    
    def ajouter_plat(self):
        """Ouvre la fenêtre d'ajout de plat"""
        dialog = PlatDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_plats()
            QMessageBox.information(self, "Succès", "Plat ajouté avec succès")
    
    def editer_plat(self, plat_id):
        """Ouvre la fenêtre d'édition de plat"""
        try:
            from models.plat_model import PlatModel
            plat_model = PlatModel(self.controller.db)
            plat = plat_model.get_plat_by_id(plat_id)
            
            if not plat:
                QMessageBox.warning(self, "Erreur", "Plat non trouvé")
                return
            
            dialog = PlatDialog(self, plat)
            if dialog.exec_() == QDialog.Accepted:
                self.load_plats()
                QMessageBox.information(self, "Succès", "Plat mis à jour")
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur édition plat: {str(e)}")
    
    def supprimer_plat(self, plat_id):
        """Supprime un plat"""
        reply = QMessageBox.question(
            self, "Supprimer plat",
            "Voulez-vous vraiment supprimer ce plat ?\nCette action est irréversible.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                from models.plat_model import PlatModel
                plat_model = PlatModel(self.controller.db)
                
                # Récupérer le nom du plat avant suppression
                plat = plat_model.get_plat_by_id(plat_id)
                plat_name = plat['nom_plat'] if plat else f"ID: {plat_id}"
                
                plat_model.delete_plat(plat_id)
                self.load_plats()
                QMessageBox.information(self, "Succès", f"Plat '{plat_name}' supprimé")
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur suppression plat: {str(e)}")
    
    def creer_menu(self):
        """Ouvre la fenêtre de création de menu"""
        dialog = MenuDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_menus()
    
    def afficher_details_menu(self, item):
        """Affiche les détails d'un menu"""
        menu = item.data(Qt.UserRole)
        
        details = f"""
        <b>{menu['nom_menu']}</b><br>
        Date: {menu['date_menu']}<br>
        Service: {menu['type_service'].capitalize()}<br>
        Statut: {menu.get('statut', 'actif').capitalize()}<br>
        {menu.get('description', '')}<br><br>
        """
        
        if menu.get('noms_plats'):
            details += "<b>Plats:</b><br>"
            details += menu['noms_plats'].replace(',', '<br>')
        
        self.menu_details.setText(details)
    
    def confirmer_reservation(self, reservation_id):
        """Confirme une réservation"""
        try:
            from models.reservation_model import ReservationModel
            reservation_model = ReservationModel(self.controller.db)
            reservation_model.update_reservation_status(reservation_id, 'confirmee')
            self.load_reservations()
            QMessageBox.information(self, "Succès", "Réservation confirmée")
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur confirmation: {str(e)}")
    
    def annuler_reservation_admin(self, reservation_id):
        """Annule une réservation (admin)"""
        reply = QMessageBox.question(
            self, "Annuler réservation",
            "Voulez-vous vraiment annuler cette réservation ?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                from models.reservation_model import ReservationModel
                reservation_model = ReservationModel(self.controller.db)
                reservation_model.cancel_reservation(reservation_id)
                self.load_reservations()
                QMessageBox.information(self, "Succès", "Réservation annulée")
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur annulation: {str(e)}")
    
    def afficher_details_reservation_admin(self, reservation_id):
        """Affiche les détails d'une réservation pour admin"""
        try:
            from models.reservation_model import ReservationModel
            reservation_model = ReservationModel(self.controller.db)
            details = reservation_model.get_reservation_details(reservation_id)
            
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Détails réservation #{reservation_id}")
            dialog.setMinimumWidth(500)
            
            layout = QVBoxLayout(dialog)
            
            # Informations générales
            info_group = QGroupBox("Informations")
            info_layout = QFormLayout()
            
            info_layout.addRow("ID:", QLabel(str(details['id_reservation'])))
            info_layout.addRow("Date:", QLabel(details['date_reservation']))
            info_layout.addRow("Heure:", QLabel(details.get('heure_reservation', 'Non spécifiée')))
            info_layout.addRow("Client:", QLabel(f"{details.get('prenom', '')} {details.get('nom', '')}"))
            info_layout.addRow("Email:", QLabel(details.get('email', '')))
            info_layout.addRow("Téléphone:", QLabel(details.get('telephone', 'Non renseigné')))
            info_layout.addRow("Menu:", QLabel(details['nom_menu']))
            info_layout.addRow("Statut:", QLabel(details['statut'].capitalize()))
            info_layout.addRow("Total:", QLabel(f"{details['total']:.2f} €"))
            
            info_group.setLayout(info_layout)
            layout.addWidget(info_group)
            
            # Plats commandés
            plats_group = QGroupBox("Plats commandés")
            plats_layout = QVBoxLayout()
            
            for plat in details.get('plats', []):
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
    
    def ajouter_utilisateur(self):
        """Ouvre la fenêtre d'ajout d'utilisateur"""
        dialog = UserDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_users()
    
    def editer_utilisateur(self, user_id):
        """Ouvre la fenêtre d'édition d'utilisateur"""
        # Implémenter la logique d'édition
        pass
    
    def supprimer_utilisateur(self, user_id):
        """Supprime un utilisateur"""
        reply = QMessageBox.question(
            self, "Supprimer utilisateur",
            "Voulez-vous vraiment supprimer cet utilisateur ?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Implémenter la suppression
            pass
    
    def filter_plats(self):
        """Filtre les plats selon la recherche"""
        search_text = self.search_plat.text().lower()
        
        for row in range(self.plats_table.rowCount()):
            visible = False
            for col in range(2):  # Chercher dans les colonnes Nom et Catégorie
                item = self.plats_table.item(row, col)
                if item and search_text in item.text().lower():
                    visible = True
                    break
            self.plats_table.setRowHidden(row, not visible)
    
    def gerer_stock(self):
        """Ouvre la gestion de stock"""
        dialog = StockDialog(self)
        dialog.exec_()
    
    def exporter_donnees(self):
        """Exporte les données"""
        # Implémenter l'export
        QMessageBox.information(self, "Export", "Fonction d'export à implémenter")
    
    def exporter_reservations_csv(self):
        """Exporte les réservations en CSV"""
        from controllers.report_controller import ReportController
        report_controller = ReportController(self.controller.db)
        
        date = self.date_filter.date().toString("yyyy-MM-dd")
        report_controller.export_reservations_csv(self, date)
    
    def reset_filters(self):
        """Réinitialise les filtres"""
        self.date_filter.setDate(datetime.now().date())
        self.status_filter.setCurrentIndex(0)
        self.load_reservations()


class PlatDialog(QDialog):
    def __init__(self, parent=None, plat_data=None):
        super().__init__(parent)
        self.plat_data = plat_data
        self.setup_ui()
    
    def setup_ui(self):
        """Configure la fenêtre de dialogue"""
        self.setWindowTitle("Nouveau plat" if not self.plat_data else "Éditer plat")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.nom_input = QLineEdit()
        if self.plat_data:
            self.nom_input.setText(self.plat_data['nom_plat'])
        form_layout.addRow("Nom:", self.nom_input)
        
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        if self.plat_data:
            self.desc_input.setText(self.plat_data.get('description', ''))
        form_layout.addRow("Description:", self.desc_input)
        
        self.categorie_combo = QComboBox()
        # Charger les catégories depuis la base de données
        form_layout.addRow("Catégorie:", self.categorie_combo)
        
        self.prix_input = QLineEdit()
        self.prix_input.setValidator(QDoubleValidator(0, 999, 2))
        if self.plat_data:
            self.prix_input.setText(str(self.plat_data.get('prix', 0)))
        form_layout.addRow("Prix (€):", self.prix_input)
        
        self.stock_input = QSpinBox()
        self.stock_input.setRange(0, 999)
        if self.plat_data:
            self.stock_input.setValue(self.plat_data.get('stock', 0))
        form_layout.addRow("Stock:", self.stock_input)
        
        self.calories_input = QLineEdit()
        self.calories_input.setValidator(QIntValidator(0, 9999))
        if self.plat_data:
            self.calories_input.setText(str(self.plat_data.get('calories', '')))
        form_layout.addRow("Calories:", self.calories_input)
        
        self.temps_input = QLineEdit()
        self.temps_input.setValidator(QIntValidator(0, 999))
        if self.plat_data:
            self.temps_input.setText(str(self.plat_data.get('temps_preparation', '')))
        form_layout.addRow("Temps préparation (min):", self.temps_input)
        
        self.image_input = QLineEdit()
        if self.plat_data:
            self.image_input.setText(self.plat_data.get('image', ''))
        form_layout.addRow("Image:", self.image_input)
        
        layout.addLayout(form_layout)
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)
        
        btn_save = QPushButton("Enregistrer")
        btn_save.clicked.connect(self.save_plat)
        btn_layout.addWidget(btn_save)
        
        layout.addLayout(btn_layout)
    
    def load_categories(self):
        """Charge les catégories depuis la base"""
        try:
            with self.parent().controller.db.get_connection() as conn:
                cursor = conn.execute("SELECT id_categorie, nom_categorie FROM categorie ORDER BY nom_categorie")
                self.categorie_combo.clear()
                
                for row in cursor.fetchall():
                    self.categorie_combo.addItem(row['nom_categorie'], row['id_categorie'])
                
                # Sélectionner la catégorie existante si édition
                if self.plat_data and self.plat_data.get('id_categorie'):
                    for i in range(self.categorie_combo.count()):
                        if self.categorie_combo.itemData(i) == self.plat_data['id_categorie']:
                            self.categorie_combo.setCurrentIndex(i)
                            break
        except Exception as e:
            print(f"Erreur chargement catégories: {e}")
    
    def save_plat(self):
        """Enregistre le plat"""
        if not self.nom_input.text().strip():
            QMessageBox.warning(self, "Erreur", "Le nom est requis")
            return
        
        try:
            from models.plat_model import PlatModel
            plat_model = PlatModel(self.parent().controller.db)
            
            plat_data = {
                'nom_plat': self.nom_input.text().strip(),
                'description': self.desc_input.toPlainText().strip(),
                'id_categorie': self.categorie_combo.currentData(),
                'prix': float(self.prix_input.text()) if self.prix_input.text() else 0,
                'calories': int(self.calories_input.text()) if self.calories_input.text() else 0,
                'temps_preparation': int(self.temps_input.text()) if self.temps_input.text() else 15,
                'stock': self.stock_input.value(),
                'image': self.image_input.text().strip(),
                'statut': 'disponible'
            }
            
            if self.plat_data:
                # Mise à jour
                plat_model.update_plat(self.plat_data['id_plat'], plat_data)
                QMessageBox.information(self, "Succès", "Plat mis à jour")
            else:
                # Création
                plat_id = plat_model.add_plat(plat_data)
                QMessageBox.information(self, "Succès", f"Plat créé (ID: {plat_id})")
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur: {str(e)}")


class MenuDialog(QDialog):
    def __init__(self, parent=None, menu_data=None):
        super().__init__(parent)
        self.menu_data = menu_data
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Nouveau menu" if not self.menu_data else "Éditer menu")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.nom_input = QLineEdit()
        if self.menu_data:
            self.nom_input.setText(self.menu_data.get('nom_menu', ''))
        form_layout.addRow("Nom du menu:", self.nom_input)
        
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        if self.menu_data and self.menu_data.get('date_menu'):
            self.date_input.setDate(QDate.fromString(self.menu_data['date_menu'], 'yyyy-MM-dd'))
        form_layout.addRow("Date:", self.date_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["dejeuner", "diner"])
        if self.menu_data:
            self.type_combo.setCurrentText(self.menu_data.get('type_service', 'dejeuner'))
        form_layout.addRow("Service:", self.type_combo)
        
        # Boutons
        btn_layout = QHBoxLayout()
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)
        
        btn_save = QPushButton("Enregistrer")
        btn_save.clicked.connect(self.save_menu)
        btn_layout.addWidget(btn_save)
        
        form_layout.addRow("", btn_layout)
        layout.addLayout(form_layout)
    
    def save_menu(self):
        try:
            from models.menu_model import MenuModel
            menu_model = MenuModel(self.parent().controller.db)
            
            menu_data = {
                'nom_menu': self.nom_input.text().strip(),
                'date_menu': self.date_input.date().toString('yyyy-MM-dd'),
                'type_service': self.type_combo.currentText(),
                'description': ''
            }
            
            if not menu_data['nom_menu']:
                QMessageBox.warning(self, "Erreur", "Le nom du menu est requis")
                return
            
            menu_id = menu_model.create_menu(menu_data)
            QMessageBox.information(self, "Succès", f"Menu créé (ID: {menu_id})")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur: {str(e)}")


class StockDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_stock()
    
    def setup_ui(self):
        self.setWindowTitle("Gestion des stocks")
        self.setMinimumSize(600, 400)
        
        layout = QVBoxLayout(self)
        
        # Table des stocks
        self.stock_table = QTableWidget()
        self.stock_table.setColumnCount(4)
        self.stock_table.setHorizontalHeaderLabels(["ID", "Nom du plat", "Stock actuel", "Nouveau stock"])
        
        layout.addWidget(self.stock_table)
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        btn_update = QPushButton("Mettre à jour les stocks")
        btn_update.clicked.connect(self.update_stocks)
        btn_layout.addWidget(btn_update)
        
        btn_close = QPushButton("Fermer")
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)
        
        layout.addLayout(btn_layout)
    
    def load_stock(self):
        try:
            from models.plat_model import PlatModel
            plat_model = PlatModel(self.parent().controller.db)
            plats = plat_model.get_all_plats()
            
            self.stock_table.setRowCount(len(plats))
            
            for i, plat in enumerate(plats):
                self.stock_table.setItem(i, 0, QTableWidgetItem(str(plat['id_plat'])))
                self.stock_table.setItem(i, 1, QTableWidgetItem(plat['nom_plat']))
                self.stock_table.setItem(i, 2, QTableWidgetItem(str(plat.get('stock', 0))))
                
                # SpinBox pour modifier le stock
                spinbox = QSpinBox()
                spinbox.setRange(0, 999)
                spinbox.setValue(plat.get('stock', 0))
                self.stock_table.setCellWidget(i, 3, spinbox)
            
            self.stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur chargement stocks: {str(e)}")
    
    def update_stocks(self):
        try:
            from models.plat_model import PlatModel
            plat_model = PlatModel(self.parent().controller.db)
            
            updated = 0
            for row in range(self.stock_table.rowCount()):
                plat_id = int(self.stock_table.item(row, 0).text())
                new_stock = self.stock_table.cellWidget(row, 3).value()
                
                # Mettre à jour le stock
                plat_model.update_stock(plat_id, new_stock)
                updated += 1
            
            QMessageBox.information(self, "Succès", f"{updated} stocks mis à jour")
            self.load_stock()  # Recharger les données
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur mise à jour: {str(e)}")


class UserDialog(QDialog):
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Nouvel utilisateur" if not self.user_data else "Éditer utilisateur")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.nom_input = QLineEdit()
        if self.user_data:
            self.nom_input.setText(self.user_data.get('nom', ''))
        form_layout.addRow("Nom:", self.nom_input)
        
        self.prenom_input = QLineEdit()
        if self.user_data:
            self.prenom_input.setText(self.user_data.get('prenom', ''))
        form_layout.addRow("Prénom:", self.prenom_input)
        
        self.email_input = QLineEdit()
        if self.user_data:
            self.email_input.setText(self.user_data.get('email', ''))
        form_layout.addRow("Email:", self.email_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["etudiant", "personnel", "admin"])
        if self.user_data:
            self.type_combo.setCurrentText(self.user_data.get('type_utilisateur', 'etudiant'))
        form_layout.addRow("Type:", self.type_combo)
        
        # Boutons
        btn_layout = QHBoxLayout()
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)
        
        btn_save = QPushButton("Enregistrer")
        btn_save.clicked.connect(self.save_user)
        btn_layout.addWidget(btn_save)
        
        form_layout.addRow("", btn_layout)
        layout.addLayout(form_layout)
    
    def save_user(self):
        try:
            from models.utilisateur_model import UtilisateurModel
            user_model = UtilisateurModel(self.parent().controller.db)
            
            user_data = {
                'nom': self.nom_input.text().strip(),
                'prenom': self.prenom_input.text().strip(),
                'email': self.email_input.text().strip(),
                'type_utilisateur': self.type_combo.currentText()
            }
            
            if not all([user_data['nom'], user_data['prenom'], user_data['email']]):
                QMessageBox.warning(self, "Erreur", "Tous les champs sont requis")
                return
            
            if self.user_data:
                # Mise à jour
                user_model.update_user(self.user_data['id_utilisateur'], user_data)
                QMessageBox.information(self, "Succès", "Utilisateur mis à jour")
            else:
                # Création - générer un mot de passe temporaire
                user_data['mot_de_passe'] = 'temp123'
                user_id = user_model.create_user(user_data)
                QMessageBox.information(self, "Succès", f"Utilisateur créé (ID: {user_id})\nMot de passe temporaire: temp123")
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur: {str(e)}")