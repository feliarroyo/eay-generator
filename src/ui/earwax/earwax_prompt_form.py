import os

from core.models import EarwaxPrompt
from ui.prompt_form import PromptFormWidget
from PySide6.QtWidgets import QCheckBox, QLabel, QLineEdit, QPushButton, QVBoxLayout

class EarwaxPromptForm(PromptFormWidget):       
    def initializeForm(self):
        layout = QVBoxLayout()
        # Audio Name
        self.name_label = QLabel(self.tr("Prompt Name"))
        self.name_label.setToolTip(
            self.tr(
                "(Required Field)\nThis is the title shown on the web controller and on screen."
            )
        )
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(
            self.tr("e.g. Sounds that you can hear in a bathroom")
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

        self.x_checkbox = QCheckBox(self.tr("Mark as Not Family-Friendly Prompt"))
        self.x_checkbox.setToolTip(
            self.tr(
                "Check this box if the prompt is not family-friendly, and should be removed when playing using the Family-Friendly Filter in compatible games."
            )
        )
        
        # Add elements to layout
        layout.addWidget(self.name_label)
        layout.addWidget(self.name_input)
        layout.addWidget(self.audio_label)
        layout.addWidget(self.add_audio_button)
        layout.addWidget(self.remove_audio_button)
        layout.addWidget(self.x_checkbox)
        return layout
        
    def get_current_prompt(self):
        audio_value = os.path.basename(self.current_audio_path) if self.current_audio_path else None
        # Get the values from the input fields
        return EarwaxPrompt(
            self.name_input.text(),
            audio_value,
            self.x_checkbox.isChecked()
        )

    def clear_inputs(self):
        self.name_input.clear()
        self.audio_label.setText(self.tr("(No audio)"))
        self.current_audio_path = None
        self.x_checkbox.setChecked(False)