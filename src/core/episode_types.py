from dataclasses import dataclass

from core.constants import EAY_RECOMMENDED_PROMPTS, EARWAX_RECOMMENDED_PROMPTS, EARWAX_RECOMMENDED_AUDIOS
from core.models import EAYPrompt, EarwaxPrompt, EarwaxSound

@dataclass(frozen=True)
class EpisodeType:
    id: str
    label: str
    prompt_cls: type
    recommended_items: int

EPISODE_TYPES = {
    "fibbage_eay":    EpisodeType("fibbage_eay", "Fibbage: Enough About You", EAYPrompt, EAY_RECOMMENDED_PROMPTS),
    "earwax_prompt": EpisodeType("earwax_prompt", "Earwax (Prompts)", EarwaxPrompt, EARWAX_RECOMMENDED_PROMPTS),
    "earwax_sound":  EpisodeType("earwax_sound", "Earwax (Sounds)", EarwaxSound, EARWAX_RECOMMENDED_AUDIOS)
}