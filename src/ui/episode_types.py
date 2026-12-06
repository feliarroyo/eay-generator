from dataclasses import dataclass

from ui.eay.eay_prompt_form import EAYPromptForm
from ui.earwax.earwax_prompt_form import EarwaxPromptForm
from ui.earwax.earwax_sound_form import EarwaxSoundForm
from ui.eay.eay_prompt_table import EAYPromptTable
from ui.earwax.earwax_sound_table import EarwaxSoundTable
from ui.earwax.earwax_prompt_table import EarwaxPromptTable
from core.constants import EAY_RECOMMENDED_PROMPTS, EARWAX_RECOMMENDED_PROMPTS, EARWAX_RECOMMENDED_AUDIOS

@dataclass(frozen=True)
class EpisodeTypeUI:
    form_cls: type          # formulario para crear ítems
    table_cls: type         # tabla
    recommended_items: int

EPISODE_TYPES_UI = {
    "fibbage_eay":    EpisodeTypeUI(EAYPromptForm, EAYPromptTable, EAY_RECOMMENDED_PROMPTS),
    "earwax_prompt": EpisodeTypeUI(EarwaxPromptForm, EarwaxPromptTable, EARWAX_RECOMMENDED_PROMPTS),
    "earwax_sound":  EpisodeTypeUI(EarwaxSoundForm, EarwaxSoundTable, EARWAX_RECOMMENDED_AUDIOS),
}