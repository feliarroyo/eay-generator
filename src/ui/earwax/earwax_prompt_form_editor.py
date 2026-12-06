import os

from core.models import EarwaxPrompt
from ui.earwax.earwax_prompt_form import EarwaxPromptForm
from ui.prompt_form_editor import PromptFormWidget_ForEditor

class EarwaxPromptEditForm(PromptFormWidget_ForEditor, EarwaxPromptForm):       
    def get_current_prompt(self):
        if self.current_audio_path is not None:
            # If updated audio replaces original audio
            if self.original_audio_path is not None:
                audio_value = os.path.basename(self.original_audio_path)
            # implement a new name for the update file in the moment.
            else:
                audio_value = self.new_name
        else:
            audio_value = None
        return EarwaxPrompt(
            self.name_input.text(),
            audio_value,
            self.x_checkbox.isChecked()
        )
    
    def set_fields(self, prompt):
        """Initialize fields and attributes with the data from the given prompt."""
        self.name_input.setText(prompt.name)
        self.x_checkbox.setChecked(prompt.x)
        self.audio_label.setText(prompt.audio if prompt.has_audio() else self.tr("(No audio)"))
        self.current_audio_path = prompt.audio if prompt.has_audio() else None
        self.original_audio_path = self.current_audio_path