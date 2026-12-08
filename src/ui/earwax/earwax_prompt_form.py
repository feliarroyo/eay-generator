import os

from core.models import EarwaxPrompt
from ui.prompt_form import PromptFormWidget
from PySide6.QtWidgets import QVBoxLayout

class EarwaxPromptForm(PromptFormWidget):       
    def initializeForm(self):
        layout = QVBoxLayout()
        
        self.name_input = self.add_lineedit_field(layout, self.tr("Prompt Name"), self.tr("(Required Field)\nThis is the title shown on the web controller and on screen."), self.tr("e.g. Sounds that you can hear in a bathroom"))
        self.add_audio_buttons(layout)
        self.add_family_unfriendly_checkbox(layout)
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