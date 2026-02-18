from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFormLayout, QLineEdit, QTextEdit,
    QSpinBox, QDoubleSpinBox, QComboBox, QFileDialog,
    QMessageBox, QCheckBox, QGroupBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap, QIcon
import os
import shutil

class EditerPlatDialog(QDialog):
    def __init__(self, plat_data, db_manager, parent=None):
        super().__init__(parent)
        self.plat_data = plat_data
        self.db = db_manager
        self.image_path = plat_data.get('image', '')
        self.setup_ui()
        self.load_plat_data()
    
    def setup_ui(self):
        self.setWindowTitle(f"Éditer: {self.plat_data['nom_plat']}")
        self.setFixedSize(600, 700)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Titre
        title = QLabel("✏️ Éditer le plat")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # Image preview
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(200, 150)
        self.image_preview.setAlignment(Qt.AlignCenter)
        self.image_preview.setStyleSheet("""
            QLabel {
                border: 2px dashed #bdc3c7;
                border-radius: 8px;
                background-color: #f8f9fa;
            }
        """)
        layout.addWidget(self.image_preview, alignment=Qt.AlignCenter)
        
        # Formulaire
        form_group = QGroupBox("Informations du plat")
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Nom
        self.nom_input = QLineEdit()
        form_layout.addRow("Nom:", self.nom_input)
        
        # Description
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        form_layout.addRow("Description:", self.desc_input)
        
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
        
        # Ingrédients
        self.ingredients_input = QTextEdit()
        self.ingredients_input.setMaximumHeight(60)
        form_layout.addRow("Ingrédients:", self.ingredients_input)
        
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
        
        # Gestion image
        image_layout = QHBoxLayout()
        self.image_label = QLabel("")
        browse_btn = QPushButton("Parcourir...")
        browse_btn.clicked.connect(self.select_image)
        clear_btn = QPushButton("Supprimer")
        clear_btn.clicked.connect(self.clear_image)
        clear_btn.setStyleSheet("color: #e74c3c;")
        
        image_layout.addWidget(self.image_label)
        image_layout.addWidget(browse_btn)
        image_layout.addWidget(clear_btn)
        form_layout.addRow("Image:", image_layout)
        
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
    
    def load_categories(self):
        """Charge les catégories"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("SELECT id_categorie, nom_categorie FROM categorie ORDER BY nom_categorie")
            for cat_id, cat_nom in cursor.fetchall():
                self.categorie_combo.addItem(cat_nom, cat_id)
    
    def load_plat_data(self):
        """Charge les données du plat"""
        self.nom_input.setText(self.plat_data['nom_plat'])
        self.desc_input.setText(self.plat_data.get('description', ''))
        self.prix_input.setValue(self.plat_data['prix'])
        self.calories_input.setValue(self.plat_data.get('calories', 0))
        self.ingredients_input.setText(self.plat_data.get('ingredients', ''))
        self.temps_input.setValue(self.plat_data.get('temps_preparation', 15))
        self.stock_input.setValue(self.plat_data['stock'])
        
        # Catégorie
        index = self.categorie_combo.findData(self.plat_data.get('id_categorie'))
        if index >= 0:
            self.categorie_combo.setCurrentIndex(index)
        
        # Statut
        statut_map = {'disponible': 0, 'indisponible': 1, 'rupture': 2}
        self.statut_combo.setCurrentIndex(statut_map.get(self.plat_data['statut'], 0))
        
        # Image
        if self.image_path and os.path.exists(self.image_path):
            self.update_image_preview(self.image_path)
            filename = os.path.basename(self.image_path)
            self.image_label.setText(filename[:30] + "..." if len(filename) > 30 else filename)
    
    def update_image_preview(self, image_path):
        """Met à jour l'aperçu de l'image"""
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(190, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_preview.setPixmap(pixmap)
    
    def select_image(self):
        """Sélectionne une nouvelle image"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Sélectionner une image", "", 
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            self.image_path = file_path
            self.update_image_preview(file_path)
            filename = os.path.basename(file_path)
            self.image_label.setText(filename[:30] + "..." if len(filename) > 30 else filename)
    
    def clear_image(self):
        """Supprime l'image"""
        self.image_path = ''
        self.image_preview.clear()
        self.image_preview.setText("Aucune image")
        self.image_label.setText("")
    
def save_changes(self):
    """Enregistre les modifications avec validation"""
    # Validation des champs texte
    if not self.validator.validate_line_edit(self.nom_input, "Nom du plat", min_length=15, max_length=100):
        return
    
    if not self.validator.validate_text_edit(self.desc_input, "Description", min_length=15, max_length=500):
        return
    
    if not self.validator.validate_text_edit(self.ingredients_input, "Ingrédients", min_length=15, max_length=1000):
        return
    
    try:
        from models.plat_model import PlatModel
        plat_model = PlatModel(self.db)
        plat_model.update_plat(self.plat_data['id_plat'], plat_data)
        
        QMessageBox.information(self, "Succès", "Plat mis à jour avec succès")
        self.accept()
        
    except Exception as e:
        QMessageBox.critical(self, "Erreur", f"Erreur: {str(e)}")
        
    def confirm_delete(self):
        """Confirme la suppression"""
        reply = QMessageBox.question(
            self, "Confirmation",
            f"Voulez-vous vraiment supprimer le plat '{self.plat_data['nom_plat']}' ?\n"
            "Cette action est irréversible.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                from models.plat_model import PlatModel
                plat_model = PlatModel(self.db)
                plat_model.delete_plat(self.plat_data['id_plat'])
                
                # Supprimer l'image si elle existe
                if self.image_path and os.path.exists(self.image_path):
                    try:
                        os.remove(self.image_path)
                    except:
                        pass
                
                QMessageBox.information(self, "Succès", "Plat supprimé")
                self.accept()
                
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur: {str(e)}")