from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFormLayout, QLineEdit, QTextEdit,
    QSpinBox, QDoubleSpinBox, QComboBox, QFileDialog,
    QMessageBox, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap, QIcon
import os
import shutil
from utils.validators import FormValidator

class EditerPlatDialog(QDialog):
    def __init__(self, plat_data, db_manager, parent=None):
        super().__init__(parent)
        self.plat_data = plat_data
        self.db = db_manager
        self.image_path = plat_data.get('image', '')
        self.validator = FormValidator(self)
        self.setup_ui()
        self.load_plat_data()
    
    def setup_ui(self):
        self.setWindowTitle(f"Éditer: {self.plat_data['nom_plat']}")
        self.setFixedSize(600, 800)  # Augmenté pour les champs plus longs
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Titre
        title = QLabel("✏️ Éditer le plat")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # Information validation
        info_label = QLabel("⚠️ Tous les champs texte doivent contenir au moins 15 caractères")
        info_label.setFont(QFont("Arial", 9))
        info_label.setStyleSheet("color: #f39c12; background-color: #fff3cd; padding: 8px; border-radius: 4px;")
        layout.addWidget(info_label)
        
        # Formulaire
        form_group = QGroupBox("Informations du plat")
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Nom (minimum 15 caractères)
        self.nom_input = QLineEdit()
        form_layout.addRow("Nom* (15+):", self.nom_input)
        
        # Description (minimum 15 caractères)
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(100)
        self.desc_input.setPlaceholderText("Description détaillée du plat (minimum 15 caractères)")
        form_layout.addRow("Description* (15+):", self.desc_input)
        
        # Catégorie
        self.categorie_combo = QComboBox()
        self.load_categories()
        form_layout.addRow("Catégorie:", self.categorie_combo)
        
        # Prix
        self.prix_input = QDoubleSpinBox()
        self.prix_input.setMinimum(0)
        self.prix_input.setMaximum(100)
        self.prix_input.setSuffix(" €")
        form_layout.addRow("Prix:", self.prix_input)
        
        # Calories
        self.calories_input = QSpinBox()
        self.calories_input.setMinimum(0)
        self.calories_input.setMaximum(2000)
        self.calories_input.setSuffix(" kcal")
        form_layout.addRow("Calories:", self.calories_input)
        
        # Ingrédients (minimum 15 caractères)
        self.ingredients_input = QTextEdit()
        self.ingredients_input.setMaximumHeight(80)
        self.ingredients_input.setPlaceholderText("Liste des ingrédients (minimum 15 caractères)")
        form_layout.addRow("Ingrédients* (15+):", self.ingredients_input)
        
        # Temps préparation
        self.temps_input = QSpinBox()
        self.temps_input.setMinimum(1)
        self.temps_input.setMaximum(120)
        self.temps_input.setSuffix(" min")
        form_layout.addRow("Temps préparation:", self.temps_input)
        
        # Stock
        self.stock_input = QSpinBox()
        self.stock_input.setMinimum(0)
        self.stock_input.setMaximum(1000)
        form_layout.addRow("Stock:", self.stock_input)
        
        # Statut
        self.statut_combo = QComboBox()
        self.statut_combo.addItems(["Disponible", "Indisponible", "Rupture"])
        form_layout.addRow("Statut:", self.statut_combo)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        
        delete_btn = QPushButton("🗑️ Supprimer")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        delete_btn.clicked.connect(self.confirm_delete)
        buttons_layout.addWidget(delete_btn)
        
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("Annuler")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("💾 Enregistrer")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 4px;
            }
        """)
        save_btn.clicked.connect(self.save_changes)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def save_changes(self):
        """Enregistre les modifications avec validation"""
        # Validation des champs texte
        if not self.validator.validate_line_edit(self.nom_input, "Nom du plat", min_length=15, max_length=100):
            return
        
        if not self.validator.validate_text_edit(self.desc_input, "Description", min_length=15, max_length=500):
            return
        
        if not self.validator.validate_text_edit(self.ingredients_input, "Ingrédients", min_length=15, max_length=1000):
            return
        
        # Préparer les données
        plat_data = {
            'nom_plat': self.nom_input.text().strip(),
            'description': self.desc_input.toPlainText().strip(),
            'id_categorie': self.categorie_combo.currentData(),
            'prix': self.prix_input.value(),
            'calories': self.calories_input.value(),
            'ingredients': self.ingredients_input.toPlainText().strip(),
            'temps_preparation': self.temps_input.value(),
            'stock': self.stock_input.value(),
            'statut': self.statut_combo.currentText().lower()
        }
        
