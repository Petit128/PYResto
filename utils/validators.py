import re
from datetime import datetime
from PyQt5.QtWidgets import QMessageBox

class Validators:
    @staticmethod
    def validate_text_field(text, field_name, min_length=15, max_length=100, required=True):
        """Valide un champ texte avec minimum 15 caractères par défaut"""
        errors = []
        
        if required and not text:
            errors.append(f"Le champ '{field_name}' est obligatoire")
        elif len(text.strip()) < min_length:
            errors.append(f"Le champ '{field_name}' doit contenir au moins {min_length} caractères")
        elif len(text.strip()) > max_length:
            errors.append(f"Le champ '{field_name}' ne peut pas dépasser {max_length} caractères")
        
        return errors

    @staticmethod
    def validate_phone(phone):
        """Valide un numéro de téléphone - 10 chiffres"""
        if not phone:
            return True  # Optionnel, donc retourne True si vide
        
        # Nettoyer le numéro - garder seulement les chiffres
        phone_clean = re.sub(r'[^\d]', '', phone)
        
        # Vérifier si c'est exactement 10 chiffres
        if len(phone_clean) != 10:
            return False
        
        # Vérifier que ça commence par 0
        if not phone_clean.startswith('0'):
            return False
        
        # Le deuxième chiffre doit être entre 1 et 9 (pas 00)
        if phone_clean[1] == '0':
            return False
        
        return True
    
    @staticmethod
    def validate_email(email):
        """Valide une adresse email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password(password):
        """Valide la force d'un mot de passe"""
        errors = []
        
        if len(password) < 8:
            errors.append("Le mot de passe doit contenir au moins 8 caractères")
        
        if not re.search(r'[A-Z]', password):
            errors.append("Le mot de passe doit contenir au moins une majuscule")
        
        if not re.search(r'[a-z]', password):
            errors.append("Le mot de passe doit contenir au moins une minuscule")
        
        if not re.search(r'\d', password):
            errors.append("Le mot de passe doit contenir au moins un chiffre")
        
        return errors

class FormValidator:
    """Classe pour valider les formulaires en temps réel"""
    
    def __init__(self, parent_widget):
        self.parent = parent_widget
    
    def validate_line_edit(self, line_edit, field_name, min_length=15, max_length=100, required=True):
        """Valide un QLineEdit avec longueur minimum paramétrable"""
        text = line_edit.text().strip()
        
        # Validation de base
        if required and not text:
            self.show_error(f"Le champ '{field_name}' est obligatoire")
            line_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        # Validation longueur minimum
        if len(text) < min_length:
            self.show_error(f"Le champ '{field_name}' doit contenir au moins {min_length} caractères")
            line_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        # Validation longueur maximum
        if max_length and len(text) > max_length:
            self.show_error(f"Le champ '{field_name}' ne peut pas dépasser {max_length} caractères")
            line_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        # Si tout est valide
        line_edit.setStyleSheet("border: 1px solid #bdc3c7;")
        return True
    
    def validate_phone_field(self, line_edit, field_name, required=True):
        """Valide un champ téléphone - exactement 10 chiffres"""
        text = line_edit.text().strip()
        
        if required and not text:
            self.show_error(f"Le champ '{field_name}' est obligatoire")
            line_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        if text and not Validators.validate_phone(text):
            self.show_error(f"Le champ '{field_name}' doit être un numéro de téléphone valide (10 chiffres)")
            line_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        line_edit.setStyleSheet("border: 1px solid #bdc3c7;")
        return True
    
    def validate_text_edit(self, text_edit, field_name, min_length=15, max_length=500, required=True):
        """Valide un QTextEdit avec longueur minimum paramétrable"""
        text = text_edit.toPlainText().strip()
        
        if required and not text:
            self.show_error(f"Le champ '{field_name}' est obligatoire")
            text_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        if len(text) < min_length:
            self.show_error(f"Le champ '{field_name}' doit contenir au moins {min_length} caractères")
            text_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        if max_length and len(text) > max_length:
            self.show_error(f"Le champ '{field_name}' ne peut pas dépasser {max_length} caractères")
            text_edit.setStyleSheet("border: 2px solid #e74c3c;")
            return False
        
        text_edit.setStyleSheet("border: 1px solid #bdc3c7;")
        return True
    
    def show_error(self, message):
        """Affiche un message d'erreur"""
        QMessageBox.warning(self.parent, "Erreur de validation", message)