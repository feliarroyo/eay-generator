from PySide6.QtWidgets import QCheckBox, QComboBox, QFileDialog, QLabel, QListWidget, QMessageBox, QPushButton, QVBoxLayout, QWidget

from core.fileManager import generateEarwaxFiles, generateFibbage3Files, generateFibbage4Files, get_linked_game_pack_path, is_pack_linked, list_episode_folders, registerPack, app_build_path
from core.models import get_game_targets
from core.exceptions import BaseBackupNotFoundError, NotEnoughPromptsError
from core.constants import EAY_RECOMMENDED_PROMPTS
from ui.revert_menu import RevertMenuWidget

class BuildMenuWidget(QWidget):
    
    def __init__(self, parent_window):
        super().__init__()
        self.parent_window = parent_window
        layout = QVBoxLayout()
        
        # Checkboxes for episode
        episode_label = QLabel(self.tr("Select episodes to include:"))
        layout.addWidget(episode_label)
        self.episode_display = QListWidget()
        self.episode_display.setFixedHeight(100)
        self.episode_display.setSelectionMode(QListWidget.MultiSelection)
        self.choose_modding_game_combobox = QComboBox()
        for target in get_game_targets():
            self.choose_modding_game_combobox.addItem(target.label, target)
        self.choose_modding_game_combobox.currentIndexChanged.connect(lambda: self.update_episode_display())
        layout.addWidget(self.episode_display)
        base_prompt_checkbox = QCheckBox(self.tr("Include base game prompts"))
        layout.addWidget(base_prompt_checkbox)
        
        link_game_label = QLabel(self.tr("You need to choose a game pack to:\n - Include base prompts\n - Apply episodes directly into the game\n - Revert changes"))
        layout.addWidget(link_game_label)
        link_game_button = QPushButton(self.tr("Select Party Pack Folder"))
        pack2_linked = self.tr("Linked") if is_pack_linked(2) else self.tr("Not Linked")
        pack4_linked = self.tr("Linked") if is_pack_linked(4) else self.tr("Not Linked")
        pack9_linked = self.tr("Linked") if is_pack_linked(9) else self.tr("Not Linked")
        self.link_game_list = QLabel(self.tr(f"Pack 2 (Earwax): {pack2_linked}\nPack 4 (Fibbage 3): {pack4_linked}\nPack 9 (Fibbage 4): {pack9_linked}"))
        self.link_game_list.setStyleSheet("QLabel { font-weight: bold; }")
        layout.addWidget(self.link_game_list)
        link_game_button.clicked.connect(lambda: self.link_game_pack())
        layout.addWidget(link_game_button)
        choose_modding_game_label = QLabel(self.tr("Choose game to set prompts on:"))
        layout.addWidget(choose_modding_game_label)
        layout.addWidget(self.choose_modding_game_combobox)

        # Apply episode button
        self.generate_build_button = QPushButton(self.tr("Generate Files On Build Folder"))
        self.generate_build_button.setEnabled(False)
        self.generate_build_button.setToolTip(self.tr("Generates the necessary files for the selected game in the build folder. You can then manually copy them to the game pack."))
        self.generate_build_button.clicked.connect(lambda: self.build_episode(base_prompt_checkbox.isChecked(), self.episode_display.selectedItems()))
        self.generate_and_install_button = QPushButton(self.tr("Generate And Install On Game Pack"))
        self.generate_and_install_button.setEnabled(False)
        self.generate_and_install_button.setToolTip(self.tr("Generates the necessary files for the selected game and installs them directly into the linked game pack."))
        self.generate_and_install_button.clicked.connect(lambda: self.build_and_apply_episode(base_prompt_checkbox.isChecked(), self.episode_display.selectedItems()))
        self.episode_display.itemSelectionChanged.connect(lambda: self.update_build_buttons())
        
        
        layout.addWidget(self.generate_build_button)
        layout.addWidget(self.generate_and_install_button)
        revert_changes_button = QPushButton(self.tr("Revert Changes"))
        revert_changes_button.setToolTip(self.tr("Reverts all changes made to the game pack by restoring the original files obtained from the backup."))
        revert_changes_button.clicked.connect(self.open_revert_menu)
        self.revert_menu = None
        layout.addWidget(revert_changes_button)

        return_to_main_menu_button = QPushButton(self.tr("Return to Main Menu"))
        return_to_main_menu_button.setToolTip(self.tr("Returns to the main menu of the application."))
        return_to_main_menu_button.clicked.connect(lambda: self.parent_window.close())
        layout.addWidget(return_to_main_menu_button)
        self.setLayout(layout)
        self.update_episode_display()
        
    def link_game_pack(self):
        """Save the relevant game pack path in a text file for future use."""
        pack_path = QFileDialog.getExistingDirectory(self, self.tr("Select the game pack directory"))
        if pack_path:
            pack_number = registerPack(pack_path)
            if pack_number:
                QMessageBox.information(self, self.tr("Success"), self.tr("Pack {0} has been successfully detected.").format(pack_number))
                self.evaluate_link_status()
            else:
                QMessageBox.critical(self, self.tr("Error"), self.tr("Invalid game pack directory selected."))
                
    def evaluate_link_status(self):
        pack4_linked = self.tr("Linked") if is_pack_linked(4) else self.tr("Not Linked")
        pack9_linked = self.tr("Linked") if is_pack_linked(9) else self.tr("Not Linked")
        self.link_game_list.setText(self.tr(f"Pack 4 (Fibbage 3): {0}\nPack 9 (Fibbage 4): {1}".format(pack4_linked, pack9_linked)))
        self.update_build_buttons()

    def build_and_apply_episode(self, include_base_prompts, selected_episodes):
        if not selected_episodes:
            QMessageBox.warning(self, self.tr("Warning"), self.tr("No episodes selected!"))
            return
        build_target = self.choose_modding_game_combobox.currentData()
        game_path = get_linked_game_pack_path(build_target.pack_number)
        if game_path is not None:
            self.build_episode(include_base_prompts, selected_episodes, game_path)
        else:
            QMessageBox.critical(self, self.tr("Error"), self.tr("No game pack linked for the selected game. Please link a game pack first."))
    
    def build_episode(self, include_base_prompts, selected_episodes, build_path=app_build_path):
        if not selected_episodes:
            QMessageBox.warning(self, self.tr("Warning"), self.tr("No episodes selected!"))
            return
        # Generate the necessary files for the selected game.
        build_target = self.choose_modding_game_combobox.currentData()
        try:
            if build_target.pack_number == 2:
                generateEarwaxFiles()
            elif build_target.pack_number == 4:
                generateFibbage3Files(selected_episodes, include_base_prompts, build_path)
            else:
                generateFibbage4Files(selected_episodes, include_base_prompts, build_target.lang, build_path)
        except BaseBackupNotFoundError:
            QMessageBox.critical(self, self.tr("Error"), self.tr("Error: Base game backup not found! Link the game pack to use base prompts."))
            return
        except NotEnoughPromptsError:
            QMessageBox.critical(self, self.tr("Error"), self.tr("Error: Not enough prompts to generate files. Ensure that the selected episodes have at least {0} prompts in total to prevent softlocks, or include base prompts.").format(EAY_RECOMMENDED_PROMPTS))
            return
        QMessageBox.information(self, self.tr("Success"), self.tr("Files generated successfully for {0}.").format(build_target.label))
    
    def open_revert_menu(self):
        self.revert_menu = RevertMenuWidget(self.parent_window)
        self.revert_menu.show()
        self.setEnabled(False)
        self.revert_menu.closeEvent = lambda event: self.setEnabled(True)
        
    def is_selected_pack_linked(self):
        """Returns true if the currently selected game path has been linked."""
        return is_pack_linked(self.choose_modding_game_combobox.currentData().pack_number)
    
    def update_build_buttons(self):
        has_episodes = len(self.episode_display.selectedItems()) > 0
        self.generate_build_button.setEnabled(has_episodes)
        self.generate_and_install_button.setEnabled(has_episodes and self.is_selected_pack_linked())
        
    def update_episode_display(self):
        game_id = self.choose_modding_game_combobox.currentData().game_id
        self.episode_display.clear()
        self.episode_display.addItems(list_episode_folders(game_id))
        self.update_build_buttons()
