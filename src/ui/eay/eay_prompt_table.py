from ui.prompt_table import PromptTable
from PySide6.QtWidgets import QTableWidgetItem
from PySide6 import QtCore
from PySide6.QtGui import QIcon
from core.constants import ASSET_WARNING, EAY_RECOMMENDED_SUGGESTIONS
from core.assetsManager import get_internal_assets_path

class EAYPromptTable(PromptTable):
    def __init__(self, parent_window=None):
        headers = [
            self.tr("Personal Prompt"),
            self.tr("Screen Prompt"),
            self.tr("Audio?"),
            self.tr("Suggestions"),
            self.tr("Family-Unfriendly?"),
            self.tr("U.S.-Centric?"),
            self.tr("Edit"),
            self.tr("Remove"),
        ]
        super().__init__(headers, parent_window)

    def update_prompt_in_table(self, row_position, prompt):
        item = QTableWidgetItem(prompt.personal_question)
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 0, item)
        item = QTableWidgetItem(prompt.screen_question)
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 1, item)
        item = QTableWidgetItem(self.tr("Yes") if prompt.has_audio() else self.tr("No"))
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 2, item)
        item = QTableWidgetItem(
            ", ".join(prompt.suggestions)
        )
        warning_icon = QIcon(str(get_internal_assets_path() / ASSET_WARNING))
        if len(prompt.suggestions) < EAY_RECOMMENDED_SUGGESTIONS:
            item.setIcon(warning_icon)
            item.setToolTip(
                self.tr(
                    "Less suggestions than recommended. Will use filler suggestions on build."
                )
            )
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 3, item)
        item = QTableWidgetItem(self.tr("Yes") if prompt.x else self.tr("No"))
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 4, item)
        item = QTableWidgetItem(self.tr("Yes") if prompt.us else self.tr("No"))
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 5, item)
