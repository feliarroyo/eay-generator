import os
from core.models import EAYPrompt
from ui.eay.eay_prompt_form import EAYPromptForm
from ui.prompt_form_editor import PromptFormWidget_ForEditor

UPDATE_AUDIOFILE = "update.ogg"

class EAYPromptEditForm(PromptFormWidget_ForEditor, EAYPromptForm):
    def get_current_prompt(self):
        return EAYPrompt(
            self.personal_prompt_input.text(),
            self.screen_prompt_input.text(),
            self.get_current_audio(),
            self.get_suggestions(),
            self.x_checkbox.isChecked(),
            self.us_checkbox.isChecked()
        )
    
    def set_fields(self, prompt):
        """Initialize fields and attributes with the data from the given prompt."""
        self.personal_prompt_input.setText(prompt.personal_question)
        self.screen_prompt_input.setText(prompt.screen_question)
        self.audio_label.setText(prompt.audio if prompt.has_audio() else self.tr("(No audio)"))
        self.current_audio_path = prompt.audio if prompt.has_audio() else None
        self.original_audio_path = self.current_audio_path
        self.suggestions_list.clear()
        for suggestion in prompt.suggestions:
            self.suggestions_list.addItem(suggestion)
        self.update_suggestion_count()
        self.us_checkbox.setChecked(prompt.us)
        self.x_checkbox.setChecked(prompt.x)