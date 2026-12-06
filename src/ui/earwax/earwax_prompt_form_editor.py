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
        self.set_current_audio(prompt.audio, prompt.has_audio())