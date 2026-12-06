import os

from core.constants import EARWAX_CATEGORIES
from core.models import EarwaxSound
from ui.prompt_form import PromptFormWidget
from PySide6.QtWidgets import QCheckBox, QLabel, QLineEdit, QListWidget, QPushButton,  QVBoxLayout

class EarwaxSoundForm(PromptFormWidget):
    def initializeForm(self):
        layout = QVBoxLayout()
        # Audio Name
        self.name_label = QLabel(self.tr("Audio Name"))
        self.name_label.setToolTip(
            self.tr(
                "(Required Field)\nThis is the title shown on the web controller."
            )
        )
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(
            self.tr("e.g. Huge Explosion")
        )

        # Short Name
        self.short_name_label = QLabel(self.tr("Short Name"))
        self.short_name_label.setToolTip(
            self.tr(
                "This is the shorter name used when the audio is displayed on screen.\n If left empty, the Audio Name will be used instead for builds."
            )
        )
        self.short_name_input = QLineEdit()
        self.short_name_input.setPlaceholderText(
            self.tr("e.g. Explosion")
        )

        # Audio
        self.audio_label = QLabel(self.tr("(No audio)"))
        self.current_audio_path = None
        self.add_audio_button = QPushButton(
            self.tr("Set audio for current prompt (.ogg only)")
        )
        self.add_audio_button.clicked.connect(lambda: self.select_audio())
        self.remove_audio_button = QPushButton(
            self.tr("Remove audio for current prompt")
        )
        self.remove_audio_button.clicked.connect(lambda: self.remove_audio())

        # Categories
        self.categories_label = QLabel(self.tr("Categories"))
        self.categories_label.setToolTip(
            self.tr(
                "Used for certain achievements. If none are checked, uses household by default on builds."
            )
        )
        self.categories_list = QListWidget()
        self.categories_list.setFixedHeight(100)
        self.categories_list.setSelectionMode(QListWidget.MultiSelection)
        self.categories_list.addItems(EARWAX_CATEGORIES)
        
        # Family-Friendly Checkbox
        self.x_checkbox = QCheckBox(self.tr("Mark as Not Family-Friendly Prompt"))
        self.x_checkbox.setToolTip(
            self.tr(
                "Check this box if the prompt is not family-friendly, and should be removed when playing using the Family-Friendly Filter in compatible games."
            )
        )
        
        # Add elements to layout
        layout.addWidget(self.name_label)
        layout.addWidget(self.name_input)
        layout.addWidget(self.short_name_label)
        layout.addWidget(self.short_name_input)
        layout.addWidget(self.audio_label)
        layout.addWidget(self.add_audio_button)
        layout.addWidget(self.remove_audio_button)
        layout.addWidget(self.categories_label)
        layout.addWidget(self.categories_list)
        layout.addWidget(self.x_checkbox)
        return layout

    def get_current_prompt(self):
        audio_value = (
            os.path.basename(self.current_audio_path)
            if self.current_audio_path
            else None
        )
        # Get the values from the input fields
        return EarwaxSound(
            self.name_input.text(),
            self.short_name_input.text(),
            self.x_checkbox.isChecked(),
            audio_value,
            [item.text() for item in self.categories_list.selectedItems()],
        )

    def clear_inputs(self):
        self.name_input.clear()
        self.short_name_input.clear()
        self.audio_label.setText(self.tr("(No audio)"))
        self.current_audio_path = None
        self.categories_list.clearSelection()
        self.x_checkbox.setChecked(False)