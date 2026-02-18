from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QMessageBox, QFormLayout,
    QFrame, QComboBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
from utils.validators import FormValidator, Validators
import re

class RegisterDialog(QDialog):
    registration_successful = pyqtSignal(str)
    
    def __init__(self, auth_controller, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.validator = FormValidator(self)
        self.setup_ui()
        
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        self.setWindowTitle("Créer un compte")
        self.setFixedSize(550, 700)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Titre
        title = QLabel("Créer un nouveau compte")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50;")
        main_layout.addWidget(title)
        
        # Information validation
        info_label = QLabel("⚠️ Formation et matricule: 15+ caractères | Téléphone: 10 chiffres | Mot de passe: 8+ caractères")
        info_label.setFont(QFont("Arial", 9))
        info_label.setStyleSheet("color: #f39c12; background-color: #fff3cd; padding: 8px; border-radius: 4px;")
        main_layout.addWidget(info_label)
        
        # Formulaire d'inscription
        form_frame = QFrame()
        form_frame.setFrameStyle(QFrame.StyledPanel)
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #ddd;
            }
        """)
        
        form_layout = QFormLayout(form_frame)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(15)
        
        # Nom (minimum 2 caractères)
        self.nom_input = QLineEdit()
        self.nom_input.setPlaceholderText("Votre nom")
        self.setup_line_edit(self.nom_input)
        form_layout.addRow("Nom*:", self.nom_input)
        
        # Prénom (minimum 2 caractères)
        self.prenom_input = QLineEdit()
        self.prenom_input.setPlaceholderText("Votre prénom")
        self.setup_line_edit(self.prenom_input)
        form_layout.addRow("Prénom*:", self.prenom_input)
        
        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("exemple@universite.fr")
        self.setup_line_edit(self.email_input)
        form_layout.addRow("Email*:", self.email_input)
        
        # Téléphone (exactement 10 chiffres)
        self.telephone_input = QLineEdit()
        self.telephone_input.setPlaceholderText("0612345678 (10 chiffres)")
        self.setup_line_edit(self.telephone_input)
        form_layout.addRow("Téléphone (10 chiffres):", self.telephone_input)
        
        # Formation (minimum 15 caractères)
        self.formation_input = QLineEdit()
        self.formation_input.setPlaceholderText("Licence en Informatique et Technologies...")
        self.setup_line_edit(self.formation_input)
        form_layout.addRow("Formation* (15+):", self.formation_input)
        
        # Matricule (minimum 15 caractères)
        self.matricule_input = QLineEdit()
        self.matricule_input.setPlaceholderText("2023-INFO-001-2023-2024")
        self.setup_line_edit(self.matricule_input)
        form_layout.addRow("Matricule* (15+):", self.matricule_input)
        
        # Type d'utilisateur
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Étudiant", "Personnel"])
        self.type_combo.setFont(QFont("Arial", 10))
        self.type_combo.setMinimumHeight(35)
        form_layout.addRow("Type d'utilisateur:", self.type_combo)
        
        # Mot de passe (minimum 8 caractères)
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Minimum 8 caractères (maj, min, chiffre)")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.setup_line_edit(self.password_input)
        form_layout.addRow("Mot de passe* (8+):", self.password_input)
        
        # Confirmation mot de passe
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Retapez votre mot de passe")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.setup_line_edit(self.confirm_password_input)
        form_layout.addRow("Confirmation*:", self.confirm_password_input)
        
        main_layout.addWidget(form_frame)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        
        # Bouton créer
        create_btn = QPushButton("Créer le compte")
        create_btn.setFont(QFont("Arial", 11, QFont.Bold))
        create_btn.setMinimumHeight(40)
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        create_btn.clicked.connect(self.creer_compte)
        buttons_layout.addWidget(create_btn, stretch=2)
        
        # Bouton annuler
        cancel_btn = QPushButton("Annuler")
        cancel_btn.setFont(QFont("Arial", 11))
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn, stretch=1)
        
        main_layout.addLayout(buttons_layout)
        
        self.setLayout(main_layout)
    
    def setup_line_edit(self, line_edit):
        """Configure un QLineEdit avec le style standard"""
        line_edit.setMinimumHeight(35)
        line_edit.setFont(QFont("Arial", 10))
        line_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
    
    def validate_form(self):
        """Valide le formulaire d'inscription avec règles spécifiques"""
        errors = []
        
        # Validation nom (minimum 2 caractères, maximum 50)
        nom = self.nom_input.text().strip()
        if not nom:
            errors.append("Le nom est obligatoire")
        elif len(nom) < 2:
            errors.append("Le nom doit contenir au moins 2 caractères")
        elif len(nom) > 50:
            errors.append("Le nom ne peut pas dépasser 50 caractères")
        
        # Validation prénom (minimum 2 caractères, maximum 50)
        prenom = self.prenom_input.text().strip()
        if not prenom:
            errors.append("Le prénom est obligatoire")
        elif len(prenom) < 2:
            errors.append("Le prénom doit contenir au moins 2 caractères")
        elif len(prenom) > 50:
            errors.append("Le prénom ne peut pas dépasser 50 caractères")
        
        # Validation formation (minimum 15 caractères, maximum 100)
        formation = self.formation_input.text().strip()
        if not formation:
            errors.append("La formation est obligatoire")
        elif len(formation) < 15:
            errors.append("La formation doit contenir au moins 15 caractères")
        elif len(formation) > 100:
            errors.append("La formation ne peut pas dépasser 100 caractères")
        
        # Validation matricule (minimum 15 caractères, maximum 50)
        matricule = self.matricule_input.text().strip()
        if not matricule:
            errors.append("Le matricule est obligatoire")
        elif len(matricule) < 15:
            errors.append("Le matricule doit contenir au moins 15 caractères")
        elif len(matricule) > 50:
            errors.append("Le matricule ne peut pas dépasser 50 caractères")
        
        # Validation email
        email = self.email_input.text().strip()
        if not email:
            errors.append("L'email est obligatoire")
        elif not Validators.validate_email(email):
            errors.append("L'email n'est pas valide (format: exemple@domaine.com)")
        
        # Validation téléphone (optionnel, mais si fourni doit être valide)
        telephone = self.telephone_input.text().strip()
        if telephone and not Validators.validate_phone(telephone):
            errors.append("Le téléphone doit contenir exactement 10 chiffres (ex: 0612345678)")
        
        # Validation mot de passe (minimum 8 caractères)
        password = self.password_input.text()
        if not password:
            errors.append("Le mot de passe est obligatoire")
        elif len(password) < 8:
            errors.append("Le mot de passe doit contenir au moins 8 caractères")
        else:
            # Vérification des règles du mot de passe
            if not re.search(r'[A-Z]', password):
                errors.append("Le mot de passe doit contenir au moins une majuscule")
            if not re.search(r'[a-z]', password):
                errors.append("Le mot de passe doit contenir au moins une minuscule")
            if not re.search(r'\d', password):
                errors.append("Le mot de passe doit contenir au moins un chiffre")
        
        # Confirmation mot de passe
        if password != self.confirm_password_input.text():
            errors.append("Les mots de passe ne correspondent pas")
        
        return errors
    
    def creer_compte(self):
        """Crée un nouveau compte utilisateur"""
        # Valider le formulaire
        errors = self.validate_form()
        if errors:
            QMessageBox.warning(self, "Erreur de validation", "\n".join(errors))
            return
        
        # Nettoyer le téléphone (garder seulement les chiffres)
        telephone = self.telephone_input.text().strip()
        if telephone:
            telephone = re.sub(r'[^\d]', '', telephone)
        
        # Préparer les données
        user_data = {
            'nom': self.nom_input.text().strip(),
            'prenom': self.prenom_input.text().strip(),
            'email': self.email_input.text().strip(),
            'telephone': telephone,
            'formation': self.formation_input.text().strip(),
            'matricule': self.matricule_input.text().strip(),
            'mot_de_passe': self.password_input.text(),
            'type_utilisateur': 'etudiant' if self.type_combo.currentText() == 'Étudiant' else 'personnel'
        }
        
        # Créer l'utilisateur
        try:
            result = self.auth_controller.creer_utilisateur(user_data)
            
            if result.get('success'):
                QMessageBox.information(self, "Succès", 
                    f"✅ Compte créé avec succès !\n\n"
                    f"👤 Bienvenue {user_data['prenom']} {user_data['nom']}\n"
                    f"📧 {user_data['email']}\n"
                    f"🎓 {user_data['formation']}\n\n"
                    f"Vous pouvez maintenant vous connecter.")
                
                self.registration_successful.emit(user_data['email'])
                self.accept()
            else:
                QMessageBox.critical(self, "Erreur", 
                    f"❌ Erreur lors de la création du compte:\n{result.get('message', 'Erreur inconnue')}")
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", 
                f"❌ Erreur inattendue:\n{str(e)}")
    
    def get_email(self):
        """Retourne l'email saisi (pour pré-remplissage après inscription)"""
        return self.email_input.text()