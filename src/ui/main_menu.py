import os
from core.fileManager import create_base_folder, get_user_data_path, update_temp_episode_file, list_episode_folders, load_episode_to_temp_folder, read_episode_prompts, get_episode_path, delete_path
from PySide6.QtWidgets import QComboBox, QLabel, QLineEdit, QListWidget, QMessageBox, QPushButton, QVBoxLayout, QWidget
from PySide6.QtCore import QCoreApplication, QEvent, QSettings
from core.assetsManager import change_app_language
from core.models import PROGRAM_LANGUAGE_NAMES, PROGRAM_LANGUAGES
from core.episode_types import EPISODE_TYPES
from ui.constants import INVALID_CHARS, RESERVED_NAMES

create_base_folder()  # Ensure the base folder exists

class MainMenuWidget(QWidget):
    def __init__(self, parent_window, parent=None):
        super().__init__(parent)
        self.parent_window = parent_window
        self.parent_window.setWindowTitle(self.tr("EAY Generator"))

        layout = QVBoxLayout()
        self.language_label = QLabel(self.tr("Select Language"))
        layout.addWidget(self.language_label)
        self.language_combobox = QComboBox()
        for index, lang in enumerate(PROGRAM_LANGUAGES):
            text = PROGRAM_LANGUAGE_NAMES[index]
            self.language_combobox.addItem(text, lang)
        settings = QSettings("EAYModding", "EAYGenerator")
        self.language_combobox.setCurrentIndex(PROGRAM_LANGUAGES.index(settings.value("language", "en")))
        self.language_combobox.currentIndexChanged.connect(lambda index: self.change_language(self.language_combobox.itemData(index)))
        
        layout.addWidget(self.language_combobox)
        self.episode_label = QLabel(self.tr("Episode Name"))
        layout.addWidget(self.episode_label)
        self.episode_input = QLineEdit()
        self.episode_input.setPlaceholderText(self.tr("e.g. Inside Jokes"))
        self.episode_input.textChanged.connect(lambda name: self.new_episode_button.setEnabled(self.validate_episode_name(name)))
        layout.addWidget(self.episode_input)
        self.new_episode_button = QPushButton(self.tr("Create New Episode"))
        self.new_episode_button.clicked.connect(lambda: self.create_episode(self.episode_input.text()))
        self.new_episode_button.setEnabled(False)  # Disable the button by default
        layout.addWidget(self.new_episode_button)
        
        self.game_label = QLabel(self.tr("Select Game"))
        layout.addWidget(self.game_label)
        self.game_combobox = QComboBox()
        for game_id, episode_type in EPISODE_TYPES.items():
            self.game_combobox.addItem(episode_type.label, game_id)
        index = self.game_combobox.findData(settings.value("game", "fibbage_eay"))
        self.game_combobox.setCurrentIndex(max(index, 0))
        self.game_combobox.currentIndexChanged.connect(lambda index: self.change_game(self.game_combobox.itemData(index)))
        layout.addWidget(self.game_combobox)

        self.edit_episode_button = QPushButton(self.tr("Edit Selected Episode"))
        self.edit_episode_button.clicked.connect(lambda: self.load_episode(self.folder_display.currentItem().text()))
        self.edit_episode_button.setEnabled(False)  # Disable the button by default
        layout.addWidget(self.edit_episode_button)
        self.delete_episode_button = QPushButton(self.tr("Delete Selected Episode"))
        self.delete_episode_button.clicked.connect(lambda: self.delete_episode(self.folder_display.currentItem().text()))
        self.delete_episode_button.setEnabled(False)  # Disable the button by default
        layout.addWidget(self.delete_episode_button)
        self.refresh_folders_button = QPushButton(self.tr("Refresh Episode List"))
        self.refresh_folders_button.clicked.connect(self.update_folder_display)
        layout.addWidget(self.refresh_folders_button)
        self.folder_display = QListWidget()
        self.folder_display.setFixedHeight(100)
        self.update_folder_display()
        self.folder_display.currentItemChanged.connect(self.update_buttons)
        layout.addWidget(self.folder_display)
        self.language = "en"
        self.open_folder_button = QPushButton(self.tr("Open Episode Folder"))
        episode_path = get_user_data_path() / "episodes"
        self.open_folder_button.clicked.connect(lambda: os.startfile(episode_path))
        layout.addWidget(self.open_folder_button)
        self.apply_episodes_button = QPushButton(self.tr("Apply Custom Episodes"))
        layout.addWidget(self.apply_episodes_button)
        self.apply_episodes_button.clicked.connect(lambda: self.parent_window.switch_to_build_menu())
        self.setLayout(layout)
        parent_window.setFixedSize(layout.sizeHint().width(), layout.sizeHint().height())

    def change_language(self, lang_code):
        app = QCoreApplication.instance()
        change_app_language(app, lang_code)
        self.retranslate_ui()
        
    def validate_episode_name(self, name):
        """Checks if the episode name is valid to begin a new episode."""
        episode_name = name.strip()
        if not episode_name or episode_name.endswith("."):
            return False
        if any(c in INVALID_CHARS for c in episode_name):
            return False
        return episode_name.split(".")[0].upper() not in RESERVED_NAMES and (episode_name.lower() not in [e.lower() for e in list_episode_folders(self.game_combobox.currentData())])

    def create_episode(self, episode_name):
        game_id = self.game_combobox.currentData()
        episode_name = episode_name.strip()
        update_temp_episode_file(episode_name)
        self.episode_input.clear()
        self.parent_window.switch_to_editor(episode_name, [], game_id)

    def load_episode(self, episode_name):
        game_id = self.game_combobox.currentData()
        load_episode_to_temp_folder(episode_name, game_id)
        self.parent_window.switch_to_editor(episode_name, read_episode_prompts(episode_name, game_id), game_id)
        
    def delete_episode(self, episode_name):
        
        episode_path = get_episode_path(episode_name, self.game_combobox.currentData())
        if os.path.exists(episode_path):
            reply = QMessageBox.question(
                self,
                self.tr("Confirm Deletion"),
                self.tr("Are you sure you want to delete this episode?"),
                QMessageBox.Yes | QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                delete_path(episode_path)
                self.update_folder_display()
            else:
                return  # Do not return to the main menu if the user cancels
    
    def update_folder_display(self):
        self.folder_display.clear()
        self.folder_display.addItems(list_episode_folders(self.game_combobox.currentData()))
    
    def update_buttons(self, current):
        value = current is not None        
        self.delete_episode_button.setEnabled(value)
        self.edit_episode_button.setEnabled(value)

    def retranslate_ui(self):
        """Retranslate UI from main window to impose translation."""
        self.language_label.setText(self.tr("Select Language"))
        self.episode_label.setText(self.tr("Episode Name"))
        self.episode_input.setPlaceholderText(self.tr("e.g. Inside Jokes"))
        self.new_episode_button.setText(self.tr("Create New Episode"))
        self.edit_episode_button.setText(self.tr("Edit Selected Episode"))
        self.delete_episode_button.setText(self.tr("Delete Selected Episode"))
        self.refresh_folders_button.setText(self.tr("Refresh Episode List"))
        self.open_folder_button.setText(self.tr("Open Episode Folder"))
        self.apply_episodes_button.setText(self.tr("Apply Custom Episodes"))
        self.window().setWindowTitle(self.tr("EAY Generator"))

    def changeEvent(self, event):
        """Qt automatically calls this when a global event happens."""
        # Catch the language change broadcast
        if event.type() == QEvent.LanguageChange:
            self.retranslate_ui()
            
        # Always call the parent class's changeEvent so PySide doesn't break!
        super().changeEvent(event)

    def change_game(self, game_id):
        """Change the selected game in the main menu."""
        settings = QSettings("EAYModding", "EAYGenerator")
        settings.setValue("game", game_id)
        self.update_folder_display()