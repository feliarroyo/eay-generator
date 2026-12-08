import os
from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QLabel, QLineEdit, QListWidget, QPushButton,  QVBoxLayout, QWidget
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
        return source_file_path
        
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
        
    def add_lineedit_field(self, layout, label_text, label_tooltip=None, placeholder_text=None):
        label = QLabel(label_text)
        if (label_tooltip):
            label.setToolTip(label_tooltip)
        input = QLineEdit()
        if placeholder_text:
            input.setPlaceholderText(placeholder_text)
        layout.addWidget(label)
        layout.addWidget(input)
        return input
    
    def add_family_unfriendly_checkbox(self, layout):
        self.x_checkbox = QCheckBox(self.tr("Mark as Not Family-Friendly Prompt"))
        self.x_checkbox.setToolTip(
            self.tr(
                "Check this box if the prompt is not family-friendly, and should be removed when playing using the Family-Friendly Filter in compatible games."
            )
        )
        layout.addWidget(self.x_checkbox)
        
    def add_us_prompts_checkbox(self, layout):
        self.us_checkbox = QCheckBox(self.tr("Mark as U.S.-Centric Prompt"))
        self.us_checkbox.setToolTip(
            self.tr(
                "Check this box if the prompt is specific to U.S. culture, and should be removed when playing using the U.S. filter in compatible games."
            )
        )
        layout.addWidget(self.us_checkbox)

    def add_multiselect_list(self, layout, label_text, label_tooltip=None, items=None):
        label = QLabel(label_text)
        if (label_tooltip):
            label.setToolTip(label_tooltip)
        multiselect_list = QListWidget()
        multiselect_list.setFixedHeight(100)
        multiselect_list.setSelectionMode(QListWidget.MultiSelection)
        if items:
            multiselect_list.addItems(items)
        layout.addWidget(label)
        layout.addWidget(multiselect_list)
        return multiselect_list
    
    def add_audio_buttons(self, layout):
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
        layout.addWidget(self.audio_label)
        layout.addWidget(self.add_audio_button)
        layout.addWidget(self.remove_audio_button)
    
    def __init__(self, parent_window):
        super().__init__()
        self.parent_window = parent_window
        layout = self.initializeForm()
        # Add Prompt Button
        self.add_prompt_button = QPushButton(self.tr("Add Entry"))
        self.add_prompt_button.clicked.connect(lambda: self.add_prompt_if_valid())
        layout.addWidget(self.add_prompt_button)
        self.setLayout(layout)