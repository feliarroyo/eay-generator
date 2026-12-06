from ui.prompt_table import PromptTable

from PySide6.QtWidgets import QTableWidgetItem
from PySide6 import QtCore

class EarwaxPromptTable(PromptTable):
    def __init__(self, parent_window=None):
        headers = [self.tr("Prompt Name"), self.tr("Audio?"), self.tr("Family-Unfriendly?"), self.tr("Edit"), self.tr("Remove")]
        super().__init__(headers, parent_window)

    def update_prompt_in_table(self, row_position, prompt):
        item = QTableWidgetItem(prompt.name)
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 0, item)
        item = QTableWidgetItem(self.tr("Yes") if prompt.has_audio() else self.tr("No"))
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 1, item)
        item = QTableWidgetItem(self.tr("Yes") if prompt.x else self.tr("No"))
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 2, item)
