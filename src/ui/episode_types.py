from dataclasses import dataclass

from ui.earwax.earwax_prompt_form_editor import EarwaxPromptEditForm
from ui.earwax.earwax_sound_form_editor import EarwaxSoundEditForm
from ui.eay.eay_prompt_form_editor import EAYPromptEditForm
from ui.eay.eay_prompt_form import EAYPromptForm
from ui.earwax.earwax_prompt_form import EarwaxPromptForm
from ui.earwax.earwax_sound_form import EarwaxSoundForm
from ui.eay.eay_prompt_table import EAYPromptTable
from ui.earwax.earwax_sound_table import EarwaxSoundTable
from ui.earwax.earwax_prompt_table import EarwaxPromptTable
from core.constants import EAY_RECOMMENDED_PROMPTS, EARWAX_RECOMMENDED_PROMPTS, EARWAX_RECOMMENDED_AUDIOS

@dataclass(frozen=True)
class EpisodeTypeUI:
    form_cls: type          # prompt form class
    table_cls: type         # prompt table class
    editor_cls: type        # prompt form editor class
    recommended_items: int

EPISODE_TYPES_UI = {
    "fibbage_eay":    EpisodeTypeUI(EAYPromptForm, EAYPromptTable, EAYPromptEditForm, EAY_RECOMMENDED_PROMPTS),
    "earwax_prompt": EpisodeTypeUI(EarwaxPromptForm, EarwaxPromptTable, EarwaxPromptEditForm, EARWAX_RECOMMENDED_PROMPTS),
    "earwax_sound":  EpisodeTypeUI(EarwaxSoundForm, EarwaxSoundTable, EarwaxSoundEditForm, EARWAX_RECOMMENDED_AUDIOS),
}