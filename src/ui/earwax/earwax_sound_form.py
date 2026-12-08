import os

from core.constants import EARWAX_CATEGORIES
from core.models import EarwaxSound
from ui.prompt_form import PromptFormWidget
from PySide6.QtWidgets import QLabel, QLineEdit, QListWidget, QVBoxLayout

class EarwaxSoundForm(PromptFormWidget):
    def initializeForm(self):
        layout = QVBoxLayout()
        # Audio Name
        self.name_input = self.add_lineedit_field(layout, self.tr("Audio Name"), self.tr("(Required Field)\nThis is the title shown on the web controller."), self.tr("e.g. Huge Explosion"))
        self.short_name_input = self.add_lineedit_field(layout, self.tr("Short Name"), self.tr("This is the shorter name used when the audio is displayed on screen.\n If left empty, the Audio Name will be used instead for builds."), self.tr("e.g. Explosion"))
        self.add_audio_buttons(layout)
        self.categories_list = self.add_multiselect_list(layout, self.tr("Categories"), self.tr("Used for certain achievements. If none are checked, uses household by default on builds."), EARWAX_CATEGORIES)
        self.add_family_unfriendly_checkbox(layout)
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
        
    def select_audio(self):
        """To facilitate the workflow, adding an audio file automatically fills the Audio Name field if it is empty."""
        source_file_path = super().select_audio()
        if self.name_input.text().strip() == "" and source_file_path:
            base_name = os.path.basename(source_file_path)
            name_without_extension = os.path.splitext(base_name)[0]
            self.name_input.setText(name_without_extension)