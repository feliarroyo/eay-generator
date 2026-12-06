from PySide6.QtWidgets import QVBoxLayout, QWidget

class PromptEditor(QWidget):
    def __init__(self, parent_window, editor_cls):
        super().__init__()
        self.parent_window = parent_window
        layout = QVBoxLayout()
        self.editor = editor_cls(self)
        layout.addWidget(self.editor)
        self.setLayout(layout)
        
    def set_fields(self, prompt, id):
        self.currentPromptId = id
        self.editor.set_fields(prompt)
        
    def edit_prompt_in_index(self):
        self.parent_window.edit_prompt_in_index(self.currentPromptId, self.editor.get_current_prompt())
        self.close()