import os

from core.constants import ASSET_WARNING, EAY_RECOMMENDED_SUGGESTIONS
from core.models import EAYPrompt
from ui.prompt_form import PromptFormWidget
import os
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton, QVBoxLayout
from PySide6.QtGui import QIcon, Qt
from core.assetsManager import get_internal_assets_path
from ui.constants import BLANK_SYMBOL, PLAYER_SYMBOL


class EAYPromptForm(PromptFormWidget):
    def initializeForm(self):
        layout = QVBoxLayout()
        # Personal Prompt
        self.personal_prompt_input = self.add_lineedit_field(layout, self.tr("Personal Prompt"), self.tr("(Required Field)\nThis is the question that will be asked to the player in question on their device at the start."), self.tr("e.g. What is your favorite color?"))
        self.screen_prompt_input = self.add_lineedit_field(layout, self.tr("Screen Prompt"), self.tr("(Required Field)\nThis is the question that will be shown to other players when coming up with lies, and will also be shown on screen alongside everyone's answers."), self.tr("e.g. <PLAYER>'s favorite color is <BLANK>."))
        self.add_player_button = QPushButton(
            self.tr("Insert Player Name into the Prompt")
        )
        self.add_player_button.setToolTip(
            self.tr(
                "Inserts the <PLAYER> placeholder into the prompt, which will be replaced with the player's name when the prompt is displayed."
            )
        )
        self.add_player_button.clicked.connect(
            lambda: self.screen_prompt_input.insert(PLAYER_SYMBOL)
        )
        self.add_player_button.setFocusPolicy(Qt.NoFocus)
        self.add_blank_button = QPushButton(self.tr("Insert Blank into the Prompt"))
        self.add_blank_button.setToolTip(
            self.tr(
                "Inserts the <BLANK> placeholder into the prompt, which will be replaced with a blank when the prompt is displayed."
            )
        )
        self.add_blank_button.clicked.connect(
            lambda: self.screen_prompt_input.insert(BLANK_SYMBOL)
        )
        self.add_blank_button.setFocusPolicy(Qt.NoFocus)
        
        # Add elements to layout
        layout.addWidget(self.add_player_button)
        layout.addWidget(self.add_blank_button)
        self.add_audio_buttons(layout)
        self.add_suggestions_to_layout(layout)
        self.add_us_prompts_checkbox(layout)
        self.add_family_unfriendly_checkbox(layout)
        return layout

    def get_current_prompt(self):
        audio_value = (
            os.path.basename(self.current_audio_path)
            if self.current_audio_path
            else None
        )
        # Get the values from the input fields
        return EAYPrompt(
            self.personal_prompt_input.text(),
            self.screen_prompt_input.text(),
            audio_value,
            self.get_suggestions(),
            self.x_checkbox.isChecked(),
            self.us_checkbox.isChecked(),
        )

    def clear_inputs(self):
        self.personal_prompt_input.clear()
        self.screen_prompt_input.clear()
        self.audio_label.setText(self.tr("(No audio)"))
        self.current_audio_path = None
        self.suggestions_list.clear()
        self.us_checkbox.setChecked(False)
        self.x_checkbox.setChecked(False)
        self.update_suggestion_count()

    def add_suggestion_to_list(self):
        suggestion = self.suggestions_input.text().strip()
        if len(suggestion) > 0 and (suggestion not in self.get_suggestions()):
            self.suggestions_list.addItem(suggestion)
        self.suggestions_input.clear()
        self.update_suggestion_count()

    def get_suggestions(self):
        return [
            self.suggestions_list.item(i).text()
            for i in range(self.suggestions_list.count())
        ]

    def remove_suggestion(self):
        self.suggestions_list.takeItem(self.suggestions_list.currentRow())
        self.update_suggestion_count()
        self.remove_suggestion_button.setEnabled(self.suggestions_list.count() != 0)

    def update_suggestion_count(self):
        count = self.suggestions_list.count()
        self.warning_icon.setVisible(count < EAY_RECOMMENDED_SUGGESTIONS)
        self.suggestions_label.setText(self.tr("Suggestions ({0})").format(count))

    def add_suggestions_to_layout(self, layout):
        self.suggestions_input = QLineEdit()
        self.suggestions_input.setPlaceholderText(self.tr("e.g. chocolate"))
        ASSET_KEY = "assets/keyboard-enter.png"
        key_icon = QIcon(str(get_internal_assets_path() / ASSET_KEY))
        browse_action = self.suggestions_input.addAction(
            key_icon, QLineEdit.TrailingPosition
        )
        browse_action.triggered.connect(lambda: self.add_suggestion_to_list())
        self.suggestions_input.returnPressed.connect(
            lambda: self.add_suggestion_to_list()
        )
        self.remove_suggestion_button = QPushButton(self.tr("Remove Suggestion"))
        self.remove_suggestion_button.setEnabled(False)
        self.remove_suggestion_button.clicked.connect(lambda: self.remove_suggestion())
        self.suggestions_list = QListWidget()
        self.suggestions_list.currentItemChanged.connect(
            lambda: self.remove_suggestion_button.setEnabled(True)
        )
        self.suggestions_label_header = QHBoxLayout()
        self.suggestions_label = QLabel()
        self.suggestions_label.setToolTip(
            self.tr(
                "Dummy answers, used for Audience Lies in both games, as well as Jackbox Lies and Lie For Me button on Fibbage 4 only."
            )
        )
        self.warning_icon = QLabel()
        icon = QIcon(str(get_internal_assets_path() / ASSET_WARNING))
        self.warning_icon.setPixmap(icon.pixmap(16, 16))
        self.warning_icon.setToolTip(
            self.tr(
                "The recommended number of suggestions is {0},\nas having fewer can cause softlocks in certain scenarios.\nBecause of this, placeholder suggestions will be added\nwhen building with fewer than the recommended amount."
            ).format(EAY_RECOMMENDED_SUGGESTIONS)
        )
        self.suggestions_label_header.addWidget(self.suggestions_label)
        self.suggestions_label_header.addWidget(self.warning_icon)
        self.suggestions_label_header.addStretch(1)
        self.update_suggestion_count()
        layout.addLayout(self.suggestions_label_header)
        layout.addWidget(self.suggestions_input)
        layout.addWidget(self.remove_suggestion_button)
        layout.addWidget(self.suggestions_list)