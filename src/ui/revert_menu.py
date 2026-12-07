from core.fileManager import get_linked_game_pack_path, restore_earwax, restore_fibbage_3, restore_fibbage_4
from core.models import get_game_targets
from PySide6.QtWidgets import QComboBox, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget
class RevertMenuWidget(QWidget):
    def __init__(self, parent_window):
        super().__init__()
        self.parent_window = parent_window
        self.setWindowTitle(self.tr("EAY Generator - Revert Changes"))
        layout = QVBoxLayout()
        revert_label = QLabel(self.tr("Choose the game pack you want to revert to its original state:"))
        layout.addWidget(revert_label)
        self.choose_revert_game_combobox = QComboBox()
        for target in get_game_targets():
            self.choose_revert_game_combobox.addItem(target.label, target)
        layout.addWidget(self.choose_revert_game_combobox)
        revert_changes_button = QPushButton(self.tr("Revert Changes"))
        revert_changes_button.setToolTip(self.tr("Reverts all changes made to the game pack by restoring the original files obtained from the backup."))
        revert_changes_button.clicked.connect(self.revert_changes)
        layout.addWidget(revert_changes_button)

        self.setLayout(layout)
    
    def revert_changes(self):
        build_target = self.choose_revert_game_combobox.currentData()
        game_path = get_linked_game_pack_path(build_target.pack_number)
        if game_path is not None:
            if build_target.pack_number == 2:
                success = restore_earwax()
            elif build_target.pack_number == 4:
                success = restore_fibbage_3()
            elif build_target.pack_number == 9:
                success = restore_fibbage_4(build_target.lang)
            else:
                QMessageBox.critical(self, self.tr("Error"), self.tr("Unsupported game pack number."))
                return
            if success:
                QMessageBox.information(self, self.tr("Success"), self.tr("Changes reverted successfully!"))
            else:
                QMessageBox.critical(self, self.tr("Error"), self.tr("The current game (language) has not been linked, so there is no backup to restore changes."))
        else:
            QMessageBox.critical(self, self.tr("Error"), self.tr("The current game (language) has not been linked, so there is no backup to restore changes."))