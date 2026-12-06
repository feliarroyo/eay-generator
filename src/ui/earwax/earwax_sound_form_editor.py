import os

from core.models import EarwaxSound
from ui.earwax.earwax_sound_form import EarwaxSoundForm
from ui.prompt_form_editor import PromptFormWidget_ForEditor

class EarwaxSoundEditForm(PromptFormWidget_ForEditor, EarwaxSoundForm):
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
        return EarwaxSound(
            self.name_input.text(),
            self.short_name_input.text(),
            self.x_checkbox.isChecked(),
            audio_value,
            [item.text() for item in self.categories_list.selectedItems()],
        )
    
    def set_fields(self, prompt):
        """Initialize fields and attributes with the data from the given prompt."""
        self.name_input.setText(prompt.name)
        self.short_name_input.setText(prompt.short)
        self.x_checkbox.setChecked(prompt.x)
        self.audio_label.setText(prompt.audio if prompt.has_audio() else self.tr("(No audio)"))
        self.current_audio_path = prompt.audio if prompt.has_audio() else None
        self.original_audio_path = self.current_audio_path
        for i in range(self.categories_list.count()): 
            category = self.categories_list.item(i)
            if category.text() in prompt.category:
                category.setSelected(True)