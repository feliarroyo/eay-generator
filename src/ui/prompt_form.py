import os
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QPushButton,  QVBoxLayout, QWidget
from core.fileManager import choose_audio_file, save_temp_audio

class CustomDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(self.tr("Error: Invalid Prompt"))

        QBtn = QDialogButtonBox.Ok

        self.buttonBox = QDialogButtonBox(QBtn)
        self.buttonBox.accepted.connect(self.accept)

        layout = QVBoxLayout()
        message = QLabel(self.tr("The entry is missing required fields."))
        layout.addWidget(message)
        layout.addWidget(self.buttonBox)
        self.setLayout(layout)

class PromptFormWidget(QWidget):
    def get_current_prompt(self):
        raise NotImplementedError("Subclasses must implement get_current_prompt() method.")

    def select_audio(self):
        source_file_path = choose_audio_file(self)
        print("Selected audio file: " + str(source_file_path))
        if not source_file_path:
            return
        previous_audio_path = None
        if self.current_audio_path:
            previous_audio_path = os.path.basename(self.current_audio_path)
        self.current_audio_path = save_temp_audio(source_file_path, previous_audio_path)
        self.audio_label.setText(self.tr("Audio loaded"))
        
    def remove_audio(self):
        if self.current_audio_path is not None and os.path.exists(self.current_audio_path):
            os.remove(self.current_audio_path)
        self.current_audio_path = None
        self.audio_label.setText(self.tr("(No audio)"))
        
    def add_prompt_if_valid(self):
        prompt = self.get_current_prompt()
        if not prompt.is_valid_prompt():
            dlg = CustomDialog()
            dlg.exec()
            return
        self.parent_window.add_prompt_at_the_end()

    def clear_inputs(self):
        raise NotImplementedError("Subclasses must implement clear_inputs() method.")
    
    def initializeForm(self):
        raise NotImplementedError("Subclasses must implement initializeForm() method.")
        
    
    def __init__(self, parent_window):
        super().__init__()
        self.parent_window = parent_window
        layout = self.initializeForm()
        # Add Prompt Button
        self.add_prompt_button = QPushButton(self.tr("Add Entry"))
        self.add_prompt_button.clicked.connect(lambda: self.add_prompt_if_valid())
        layout.addWidget(self.add_prompt_button)
        self.setLayout(layout)