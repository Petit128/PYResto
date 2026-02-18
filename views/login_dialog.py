from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QMessageBox, QCheckBox,
    QFrame, QGridLayout, QWidget, QFormLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QPixmap, QPalette, QColor

class LoginDialog(QDialog):
    login_successful = pyqtSignal(dict)
    
    def __init__(self, auth_controller):
        super().__init__()
        self.auth_controller = auth_controller
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self.setWindowTitle("Connexion - RU Réservation")
        self.setFixedSize(900, 800)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Logo / Titre
        title_layout = QHBoxLayout()
        title_label = QLabel("🍽️ Restaurant Universitaire")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50;")
        title_layout.addWidget(title_label, alignment=Qt.AlignCenter)
        main_layout.addLayout(title_layout)
        
        # Sous-titre
        subtitle = QLabel("Système de Réservation")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d;")
        main_layout.addWidget(subtitle)
        
        # Formulaire de connexion
        form_frame = QFrame()
        form_frame.setFrameStyle(QFrame.StyledPanel)
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #ddd;
            }
        """)
        
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(20)
        
        # Champ Email
        email_layout = QVBoxLayout()
        email_label = QLabel("Email:")
        email_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("exemple@universite.fr")
        self.email_input.setMinimumHeight(35)
        self.email_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.email_input)
        form_layout.addLayout(email_layout)
        
        # Champ Mot de passe
        password_layout = QVBoxLayout()
        password_label = QLabel("Mot de passe:")
        password_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Votre mot de passe")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(35)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)
        
        # Options
        options_layout = QHBoxLayout()
        
        self.remember_check = QCheckBox("Se souvenir de moi")
        self.remember_check.setFont(QFont("Arial", 9))
        options_layout.addWidget(self.remember_check)
        
        options_layout.addStretch()
        
        self.show_password = QCheckBox("Afficher le mot de passe")
        self.show_password.setFont(QFont("Arial", 9))
        self.show_password.stateChanged.connect(self.toggle_password_visibility)
        options_layout.addWidget(self.show_password)
        
        form_layout.addLayout(options_layout)
        
        main_layout.addWidget(form_frame)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        
        # Bouton connexion
        login_btn = QPushButton("Se connecter")
        login_btn.setObjectName("loginBtn")
        login_btn.setFont(QFont("Arial", 11, QFont.Bold))
        login_btn.setMinimumHeight(40)
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:pressed {
                background-color: #219653;
            }
        """)
        login_btn.clicked.connect(self.authentifier)
        login_btn.setDefault(True)
        buttons_layout.addWidget(login_btn, stretch=1)
        
        # Bouton annuler
        cancel_btn = QPushButton("Annuler")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.setFont(QFont("Arial", 11))
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn, stretch=1)
        
        main_layout.addLayout(buttons_layout)
        
        # Lien d'inscription
        register_layout = QHBoxLayout()
        register_layout.setContentsMargins(0, 10, 0, 0)
        
        register_text = QLabel("Nouvel utilisateur ?")
        register_text.setFont(QFont("Arial", 9))
        register_text.setStyleSheet("color: #7f8c8d;")
        register_layout.addWidget(register_text)
        
        register_link = QPushButton("Créer un compte")
        register_link.setFlat(True)
        register_link.setFont(QFont("Arial", 9, QFont.Bold))
        register_link.setStyleSheet("""
            QPushButton {
                color: #3498db;
                text-decoration: underline;
                border: none;
                padding: 0;
                margin-left: 5px;
            }
            QPushButton:hover {
                color: #2980b9;
            }
        """)
        register_link.clicked.connect(self.creer_compte)
        register_layout.addWidget(register_link)
        
        register_layout.addStretch()
        main_layout.addLayout(register_layout)
        
        # Informations de test
        test_info = QLabel("(Test: admin@ru.com / admin123)")
        test_info.setFont(QFont("Arial", 8))
        test_info.setStyleSheet("color: #95a5a6; font-style: italic;")
        test_info.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(test_info)
        
        self.setLayout(main_layout)
        
        # Raccourcis clavier
        self.email_input.returnPressed.connect(self.password_input.setFocus)
        self.password_input.returnPressed.connect(self.authentifier)
        
    def toggle_password_visibility(self, state):
        """Affiche ou masque le mot de passe"""
        if state == Qt.Checked:
            self.password_input.setEchoMode(QLineEdit.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
    
    def authentifier(self):
        """Authentifie l'utilisateur"""
        email = self.email_input.text().strip()
        password = self.password_input.text()
        
        # Validation
        if not email:
            QMessageBox.warning(self, "Erreur", "Veuillez saisir votre email")
            self.email_input.setFocus()
            return
        
        if not password:
            QMessageBox.warning(self, "Erreur", "Veuillez saisir votre mot de passe")
            self.password_input.setFocus()
            return
        
        # Désactiver le bouton pendant l'authentification
        login_btn = self.findChild(QPushButton, "loginBtn")
        if login_btn:
            login_btn.setEnabled(False)
            login_btn.setText("Connexion...")
        
        # Authentification
        user = self.auth_controller.authentifier(email, password)
        
        if login_btn:
            login_btn.setEnabled(True)
            login_btn.setText("Se connecter")
        
        if user:
            QMessageBox.information(self, "Succès", "Connexion réussie !")
            self.login_successful.emit(user)
            self.accept()
        else:
            QMessageBox.critical(self, "Erreur", 
                "Email ou mot de passe incorrect.")
            self.password_input.clear()
            self.password_input.setFocus()
    
    def creer_compte(self):
        """Ouvre la fenêtre d'inscription"""
        from views.register_dialog import RegisterDialog
        register_dialog = RegisterDialog(self.auth_controller, self)
        result = register_dialog.exec_()
        
        if result == QDialog.Accepted:
            # Si l'inscription a réussi, pré-remplir l'email
            self.email_input.setText(register_dialog.get_email())
            self.password_input.clear()
            self.password_input.setFocus()