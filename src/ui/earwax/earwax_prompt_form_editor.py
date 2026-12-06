import os

from core.models import EarwaxPrompt
from ui.earwax.earwax_prompt_form import EarwaxPromptForm
from ui.prompt_form_editor import PromptFormWidget_ForEditor

class EarwaxPromptEditForm(PromptFormWidget_ForEditor, EarwaxPromptForm):       
    def get_current_prompt(self):
        return EarwaxPrompt(
            self.name_input.text(),
            self.get_current_audio(),
            self.x_checkbox.isChecked()
        )
    
    def set_fields(self, prompt):
        """Initialize fields and attributes with the data from the given prompt."""
        self.name_input.setText(prompt.name)
        self.x_checkbox.setChecked(prompt.x)
        self.audio_label.setText(prompt.audio if prompt.has_audio() else self.tr("(No audio)"))
        self.current_audio_path = prompt.audio if prompt.has_audio() else None
        self.original_audio_path = self.current_audio_path