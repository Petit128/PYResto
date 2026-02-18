from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QMessageBox, QStatusBar,
    QStackedWidget
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

class MainWindow(QMainWindow):
    user_logged_out = pyqtSignal(dict)
    
    def __init__(self, user_data, controller):
        super().__init__()
        self.user_data = user_data
        self.controller = controller
        self.setup_ui()
    
    def setup_ui(self):
        """Configure la fenêtre principale"""
        self.setWindowTitle(f"RU Réservation - {self.user_data['prenom']} {self.user_data['nom']}")
        self.setGeometry(100, 100, 1200, 800)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Barre d'en-tête
        self.setup_header(layout)
        
        # Zone de contenu
        self.content_stack = QStackedWidget()
        layout.addWidget(self.content_stack)
        
        # Charger l'interface appropriée
        if self.user_data['type_utilisateur'] == 'admin':
            self.load_admin_interface()
        else:
            self.load_user_interface()
        
        # Barre de statut
        self.statusBar().showMessage(
            f"Connecté en tant que {self.user_data['email']} "
            f"({self.user_data['type_utilisateur'].capitalize()})"
        )
    
    def setup_header(self, parent_layout):
        """Configure la barre d'en-tête"""
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                padding: 10px;
            }
        """)
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        # Logo/Titre
        title = QLabel("🍽️ Restaurant Universitaire")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Informations utilisateur
        user_info = QLabel(
            f"👤 {self.user_data['prenom']} {self.user_data['nom']} "
            f"({self.user_data['type_utilisateur'].capitalize()})"
        )
        user_info.setFont(QFont("Arial", 10))
        user_info.setStyleSheet("color: #ecf0f1;")
        header_layout.addWidget(user_info)
        
        # Bouton déconnexion
        logout_btn = QPushButton("Déconnexion")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(logout_btn)
        
        parent_layout.addWidget(header)
    
    def load_user_interface(self):
        """Charge l'interface utilisateur"""
        from views.user_dashboard import UserDashboard
        user_dashboard = UserDashboard(self.user_data, self.controller)
        self.content_stack.addWidget(user_dashboard)
        
        # Connecter les signaux
        user_dashboard.reservation_made.connect(self.on_reservation_made)
    
    def load_admin_interface(self):
        """Charge l'interface administrateur"""
        try:
            from views.admin_dashboard import AdminDashboard
            admin_dashboard = AdminDashboard(self.user_data, self.controller)
            self.content_stack.addWidget(admin_dashboard)
        except ImportError:
            # Fallback to user interface if admin dashboard not available
            from views.user_dashboard import UserDashboard
            user_dashboard = UserDashboard(self.user_data, self.controller)
            self.content_stack.addWidget(user_dashboard)
            self.statusBar().showMessage("Mode administrateur non disponible - Mode utilisateur activé")
    
    def on_reservation_made(self):
        """Appelé quand une réservation est créée"""
        self.statusBar().showMessage("✅ Réservation créée avec succès !", 3000)
    
    def logout(self):
        """Déconnexion"""
        reply = QMessageBox.question(
            self, 'Confirmation',
            'Voulez-vous vraiment vous déconnecter ?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.user_logged_out.emit(self.user_data)
            self.close()