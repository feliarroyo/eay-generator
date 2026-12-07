import os

from PySide6.QtWidgets import QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

from core.models import CustomEpisode
from core.fileManager import copy_temp_files_on_episode_folder, remove_audio, remove_unused_audio, update_temp_episode_file, delete_temp_folder
from core.episode_types import EPISODE_TYPES
from ui.episode_type_ui import EPISODE_TYPES_UI

class EpisodeEditWidget(QWidget):

    def save_episode(self):
        """Generate the episode file, place its contents on the episode folder, and return to the main menu."""
        episode_file = CustomEpisode(self.episode_name, self.prompts)
        update_temp_episode_file(self.episode_name, episode_file)
        used_audios = {p.audio for p in self.prompts if p.has_audio()}
        if self.prompt_form.current_audio_path: # Added to prevent deleting an audio that might be used
            used_audios.add(os.path.basename(self.prompt_form.current_audio_path))
        remove_unused_audio(used_audios)
        copy_temp_files_on_episode_folder(self.episode_name, self.episode_type)
        self.unsaved_changes = False
        self.save_episode_button.setEnabled(False)
        self.check_and_warn_low_prompt_count()
        
    def check_and_warn_low_prompt_count(self):
        """Verifies how many prompts were added, and gives a warning if the number is below the recommended amount for the episode type."""
        if (len(self.prompts) < self.recommended_items):
            QMessageBox.warning(
                self,
                self.tr("Warning: Low Prompt Count"),
                self.tr("This episode has less entries than recommended for proper play.\nUnless you use base files, it can only be used in multi-episode builds that contain {0} or more total entries to prevent softlocks.").format(self.recommended_items),
                QMessageBox.Ok,
            )
        
    def return_to_menu(self):
        if self.unsaved_changes:
            reply = QMessageBox.question(
                self,
                self.tr("Unsaved Changes"),
                self.tr("You have unsaved changes.\nDo you want to save them before returning to the main menu?"),
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            )
            if reply == QMessageBox.Yes:
                self.save_episode()
            elif reply == QMessageBox.Cancel:
                return  # Do not return to the main menu if the user cancels
        self.clear_editor()
        self.parent_window.switch_to_menu()

    def load_episode(self, episode_name, prompts=None):
        self.episode_name = episode_name
        self.episode_label.setText(self.tr("Episode: ") + episode_name)
        self.prompt_table.set_prompts_on_table(prompts)
        self.prompts = prompts if prompts is not None else []

    def add_prompt_at_the_end(self):
        prompt = self.prompt_form.get_current_prompt()
        self.prompt_table.add_prompt_to_table(prompt)
        self.prompt_form.clear_inputs()  # Clear the input fields after adding the prompt
        self.prompts.append(prompt)
        self.unsaved_changes = True
        self.save_episode_button.setEnabled(True)
        
    def edit_prompt_in_index(self, index, prompt):
        self.prompts[index] = prompt
        self.prompt_table.update_prompt_in_table(index, prompt)
        self.unsaved_changes = True
        self.save_episode_button.setEnabled(True)

    def remove_prompt(self):
        """Remove the selected prompt from the table, as well as its audio if it exists."""
        currentRow = self.prompt_table.remove_prompt_from_table()
        if self.prompts[currentRow].has_audio():
            remove_audio(self.prompts[currentRow].audio)
        self.prompts.pop(currentRow)
        self.unsaved_changes = True
        self.save_episode_button.setEnabled(True)

    def clear_editor(self):
        self.prompt_form.clear_inputs()
        self.prompt_table.clear_table()
        print("Clearing editor and deleting temporary files.")
        delete_temp_folder()
        self.prompts = []
        self.unsaved_changes = False

    def __init__(self, parent_window, episode_type="fibbage_eay"):
        super().__init__()
        self.parent_window = parent_window
        self.prompts = []
        self.episode_type = episode_type
        ui = EPISODE_TYPES_UI[episode_type]
        self.recommended_items = EPISODE_TYPES[episode_type].recommended_items
        self.editor_cls = ui.editor_cls
        
        # Save Button
        self.episode_label = QLabel(self.tr("Episode: "))
        self.save_episode_button = QPushButton(
            self.tr("Save Episode")
        )
        self.save_episode_button.clicked.connect(lambda: self.save_episode())
        self.unsaved_changes = False
        self.save_episode_button.setEnabled(False)
        
        # Discard Button
        self.main_menu_button = QPushButton(self.tr("Return to Main Menu"))
        self.main_menu_button.clicked.connect(lambda: self.return_to_menu())
        
        # Prompt Form
        self.prompt_form = ui.form_cls(self)

        # Table widget
        self.prompt_table = ui.table_cls(self)

        layout = QVBoxLayout()
        button_layout = QHBoxLayout()
        mainLayout = QHBoxLayout()
        layout.addWidget(self.episode_label)
        button_layout.addWidget(self.main_menu_button)
        button_layout.addWidget(self.save_episode_button)
        layout.addLayout(button_layout)
        mainLayout.addWidget(self.prompt_form, 1)
        mainLayout.addWidget(self.prompt_table, 3)
        layout.addLayout(mainLayout)
        self.setLayout(layout)
