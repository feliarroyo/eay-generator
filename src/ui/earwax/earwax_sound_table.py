from ui.prompt_table import PromptTable
from PySide6.QtWidgets import QTableWidgetItem
from PySide6 import QtCore
from PySide6.QtGui import QIcon
from core.constants import ASSET_WARNING
from core.assetsManager import get_internal_assets_path

class EarwaxSoundTable(PromptTable):
    def __init__(self, parent_window=None):
        headers = [self.tr("Audio Name"), self.tr("Short Name"), self.tr("Categories"), self.tr("Family-Unfriendly?"), self.tr("Edit"), self.tr("Remove")]
        super().__init__(headers, parent_window)

    def update_prompt_in_table(self, row_position, prompt):
        item = QTableWidgetItem(prompt.name)
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 0, item)
        item = QTableWidgetItem(prompt.short)
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 1, item)
        item = QTableWidgetItem(
                    ", ".join(prompt.categories)
                )
        warning_icon = QIcon(str(get_internal_assets_path() / ASSET_WARNING))
        if len(prompt.categories) == 0:
            item.setIcon(warning_icon)
            item.setToolTip(
                self.tr(
                    "No category assigned. Will use household category on build."
                )
            )
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 2, item)
        item = QTableWidgetItem(self.tr("Yes") if prompt.x else self.tr("No"))
        item.setFlags(item.flags() & ~QtCore.Qt.ItemIsEditable)
        self.setItem(row_position, 3, item)