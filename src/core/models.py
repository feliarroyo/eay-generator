from dataclasses import dataclass

from core.constants import EARWAX_FOLDERPATH, EARWAX_RECOMMENDED_AUDIOS, EARWAX_RECOMMENDED_PROMPTS, EARWAXAUDIO_FOLDER, EARWAXPROMPT_FOLDER, EAY_FILLER_SUGGESTIONS, EAY_RECOMMENDED_PROMPTS, EAY_RECOMMENDED_SUGGESTIONS, FIB3_FILE, FIB3_FOLDERPATH, FIB4_FILE
from ui.constants import BLANK_SYMBOL, BLANK_SYMBOL_F4, PLAYER_SYMBOL, PLAYER_SYMBOL_F4

PROGRAM_LANGUAGES = ["en", "es"]
PROGRAM_LANGUAGE_NAMES = ["English", "Español"]
FIB4_LANGUAGES = ["en", "fr", "de", "es", "es-XL", "it"]
FIB4_LANGUAGE_NAMES = ["English", "Français", "Deutsch", "Español (España)", "Español (América Latina)", "Italiano"]

def adjust_formatting(text):
    # Replace <PLAYER> and <BLANK> with {{PLAYER}} and {{BLANK}}, helper function for Fibbage 4
    text = text.replace(PLAYER_SYMBOL, PLAYER_SYMBOL_F4).replace(BLANK_SYMBOL, BLANK_SYMBOL_F4)
    return text

@dataclass(frozen=True)
class GameTarget:
    label: str          # Text shown on the application
    pack_number: int    # 2 (Earwax) | 4 (Fibbage 3) | 9 (Fibbage 4)
    game_id: str | None # Decides what kind of episodes (EarwaxPrompt | EarwaxSound | EAY) it uses
    lang: str | None
    base_folder_structure: str
    file_name: str
    shortieFileType: type
    dataFileType: type

def get_game_targets():
    # Earwax support
    targets = [GameTarget("Earwax (Sounds)", 2, "earwax_sound", None, EARWAX_FOLDERPATH, EARWAXAUDIO_FOLDER, EarwaxAudioTemplate, None)]
    targets.append(GameTarget("Earwax (Prompts)", 2, "earwax_prompt", None, EARWAX_FOLDERPATH, EARWAXPROMPT_FOLDER, EarwaxPromptsTemplate, None))
    
    # Fibbage 3 support
    targets.append(GameTarget("Fibbage 3", 4, "fibbage_eay", None, FIB3_FOLDERPATH, FIB3_FILE, fib3EAYTemplate, fib3EAYTemplate_Data))
    
    # Fibbage 4 support (all languages)
    for lang, name in zip(FIB4_LANGUAGES, FIB4_LANGUAGE_NAMES):
        targets.append(GameTarget(f"Fibbage 4 - {name}", 9, "fibbage_eay", lang, f"games/Fibbage4/content/{lang}/", FIB4_FILE, fib4EAYTemplate, fib4EAYTemplate_Data))
    return targets

class EAYPrompt:
    def __init__(self, personal_question, screen_question, audio, suggestions, x, us):
        self.personal_question = personal_question
        self.screen_question = screen_question
        self.hasAudio = bool(audio)
        self.audio = audio
        self.suggestions = suggestions
        self.x = x
        self.us = us

    def get_prompt_data(self):
        return {
            "personal_question": self.personal_question,
            "screen_question": self.screen_question,
            "hasAudio": self.hasAudio,
            "audio": self.audio if self.hasAudio else "",
            "suggestions": self.suggestions,
            "x": self.x,
            "us": self.us
        }
        
    def has_audio(self):
        return self.hasAudio

    def is_valid_prompt(self):
        if self.personal_question.strip() == "" or self.screen_question.strip() == "":
            return False
        return True
    
    @classmethod
    def from_dict(cls, d):
        return cls(d["personal_question"], d["screen_question"], d.get("audio") or None,
                   d.get("suggestions", []), d.get("x", False), d.get("us", False))
        
    def validated_prompt(self):
        """Return a validated prompt with suggestions padded to avoid softlocks."""
        suggestions = list(self.suggestions)
        for filler in EAY_FILLER_SUGGESTIONS:
            if len(suggestions) >= EAY_RECOMMENDED_SUGGESTIONS: break
            if filler not in suggestions: suggestions.append(filler)
        return EAYPrompt(self.personal_question, self.screen_question, self.audio, suggestions, self.x, self.us)
    
    def get_prompt_folder(self, prompt_index=0):
        """Return the folder name used for prompt-specific data, such as prompt's audio."""
        return str(prompt_index)
    
    def get_audio_name(self, prompt_index=0):
        """Return the name of the audio used for the prompt in builds."""
        return "questionAudio.ogg"

class EarwaxPrompt:
    def __init__(self, name, audio, x):
        self.name = name
        self.audio = audio
        self.x = x

    def get_prompt_data(self):
        return {
            "x": self.x,
            "PromptAudio": self.audio if self.audio else "",
            "name": self.name
        }
        
    def has_audio(self):
        return bool(self.audio)

    def is_valid_prompt(self):
        if self.name.strip() == "":
            return False
        return True
    
    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], d.get("PromptAudio") or None, d.get("x", False))
    
    def validated_prompt(self):
        """These kind of prompts don't have any special validation, so the method returns a copy of the prompt."""
        return EarwaxPrompt(self.name, self.audio, self.x)
    
    def get_prompt_folder(self, prompt_index=0):
        """Return the folder name used for prompt-specific data, such as prompt's audio."""
        return ""
    
    def get_audio_name(self, prompt_index=0):
        """Return the name of the audio used for the prompt in builds."""
        return f"{prompt_index}.ogg"
    
# EarwaxPrompts.jet:
class EarwaxPromptsTemplate:
    MIN_PROMPTS = EARWAX_RECOMMENDED_PROMPTS
    def __init__(self, prompts):
        self.content = [
            {
                "id": index,
                "x": prompt.x,
                "PromptAudio": str(index) if prompt.audio else "",
                "name": prompt.name
            }
            for index, prompt in enumerate(prompts)
        ]
    
    def to_dict(self):
        return {
            "content": self.content
        }

class EarwaxSound:
    def __init__(self, name, short, x, audio, category):
        self.name = name
        self.short = short
        self.audio = audio
        self.x = x
        self.category = category
    
    def get_prompt_data(self):
        return {
            "name": self.name,
            "short": self.short,
            "audio": self.audio,
            "x": self.x,
            "category": self.category
        }
    
    def has_audio(self):
        return bool(self.audio)
    
    def is_valid_prompt(self):
        if self.name.strip() == "":
            return False
        return bool(self.audio)
    
    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], d.get("short", ""), d.get("x", False),
                   d.get("audio") or None, d.get("category", []))
        
    def validated_prompt(self):
        """Return a validated prompt with at least a category and short name."""
        short = self.short
        if short.strip() == "":
            short = self.name
        category = self.category
        if not category:
            category = ["household"]
        return EarwaxSound(self.name, short, self.x, self.audio, category)
    
    def get_prompt_folder(self, prompt_index=0):
        """Return the folder name used for prompt-specific data, such as prompt's audio."""
        return "Audio"
    
    def get_audio_name(self, prompt_index=0):
        """Return the name of the audio used for the prompt in builds."""
        return f"{prompt_index}.ogg"

# EarwaxAudio.jet:
class EarwaxAudioTemplate:
    MIN_PROMPTS = EARWAX_RECOMMENDED_AUDIOS
    def __init__(self, prompts):
        self.episodeid = 1234
        self.content = [
            {
                "x": prompt.x,
                "name": prompt.name,
                "short": prompt.short,
                "id": index,
                "categories": prompt.category
            }
            for index, prompt in enumerate(prompts)
        ]
    
    def to_dict(self):
        return {
            "episodeid": self.episodeid,
            "content": self.content
        }

# Custom Episode template:
class CustomEpisode:
    def __init__(self, episode_name, prompts):
        self.episode_name = episode_name
        self.prompts = prompts

    def to_dict(self):
        return {
            "episodeName": self.episode_name,
            "prompts": [p.get_prompt_data() for p in self.prompts]
        }

# Fibbage 3 tmishortie.jet:
class fib3EAYTemplate:
    MIN_PROMPTS = EAY_RECOMMENDED_PROMPTS
    def __init__(self, prompts):
        self.episodeid = 1309
        self.content = [
            {
                "x": prompt.x,
                "personal": prompt.personal_question,
                "id": index,
                "portrait": False,
                "category": "",
                "bumper": "",
                "us": prompt.us,
            }
            for index, prompt in enumerate(prompts)
        ]
    
    def to_dict(self):
        return {
            "episodeid": self.episodeid,
            "content": self.content
        }


# Fibbage 3 tmishortie/<id>/data.jet:
class fib3EAYTemplate_Data:
    def __init__(self, prompt):
        self.fields = [
            {"t": "B", "v": "false", "n": "HasBumperAudio"},
            {"t": "B", "v": "false", "n": "HasKeywordAudio"},
            {"t": "B", "v": "false", "n": "HasBumperType"},
            {"t": "B", "v": "false", "n": "HasCorrectAudio"},
            {"t": "B", "v": "true", "n": "HasQuestionAudio"},
            {
                "t": "S",
                "v": ", ".join(prompt.suggestions[i] for i in range(len(prompt.suggestions))),
                "n": "Suggestions",
            },
            {
                "t": "S",
                "v": prompt.personal_question,
                "n": "PersonalQuestionText",
            },
            {"t": "S", "v": "", "n": "Category"},
            {"t": "S", "v": "", "n": "CorrectText"},
            {"t": "S", "v": "", "n": "BumperType"},
            {
                "t": "S",
                "v": prompt.screen_question,
                "n": "QuestionText",
            },
            {"t": "", "v": "", "n": "SocialMediaDate"},
            {"t": "", "v": "", "n": "KeywordResponse"},
            {"t": "", "v": "", "n": "SocialMediaName"},
            {"t": "", "v": "", "n": "AlternateSpellings"},
            {"s": "", "t": "A", "n": "KeywordResponseAudio"},
            {"s": "[category=host]", "t": "A", "n": "BumperAudio"},
            {"t": "G", "n": "Pic"},
            {"s": "[category=host]", "t": "A", "n": "CorrectAudio"},
            {
                "s": prompt.screen_question,
                "t": "A",
                "v": "questionAudio",
                "n": "QuestionAudio",
            },
        ]

    def to_dict(self):
        return {
            "fields": self.fields
        }


# Fibbage 4 eayblankie.jet:
class fib4EAYTemplate:
    MIN_PROMPTS = EAY_RECOMMENDED_PROMPTS
    def __init__(self, prompts):
        self.content = [
            {
                "alternateSpellings": [],
                "bumper": "None",
                "category": "",
                "correctText": "",
                "extraCategories": [],
                "id": str(index),
                "isValid": "",
                "personal": adjust_formatting(prompt.personal_question),
                "portrait": False,
                "questionText": adjust_formatting(prompt.screen_question),
                "suggestions": prompt.suggestions,
                "us": prompt.us,
                "x": prompt.x,
            }
            for index, prompt in enumerate(prompts)
        ]
    def to_dict(self):
        return {
            "content": self.content
        }


# Fibbage 4 eayblankie/<id>/data.jet:
class fib4EAYTemplate_Data:
    
    def __init__(self, prompt):
        self.fields = [
            {"t": "B", "v": "false", "n": "HasBumperAudio"},
            {"t": "B", "v": "false", "n": "HasKeywordAudio"},
            {"t": "B", "v": "false", "n": "HasCorrectAudio"},
            {"t": "B", "v": "true", "n": "HasQuestionAudio"},
            {"t": "A", "v": "bumperAudio", "n": "BumperAudio"},
            {"t": "A", "v": "correctAnswer", "n": "CorrectAudio"},
            {
                "t": "A",
                "v": "questionAudio",
                "n": "QuestionAudio",
                "s": adjust_formatting(prompt.screen_question),
            },
            {"t": "B", "v": "false", "n": "HasPic"},
            {"t": "G", "v": "picture", "n": "Pic"},
            {"t": "B", "v": "false", "n": "HasSetupVideo"},
            {"t": "", "v": "setupVideo", "n": "SetupVideo"},
            {"t": "B", "v": "false", "n": "HasSetupAudio"},
            {"t": "A", "v": "setupAudio", "n": "SetupAudio"},
            {"t": "B", "v": "false", "n": "HasFeaturedStill"},
            {"t": "G", "v": "featuredStill", "n": "FeaturedStill"},
            {"t": "B", "v": "false", "n": "HasTransitionStill"},
            {"t": "G", "v": "transitionStill", "n": "TransitionStill"},
            {"t": "B", "v": "false", "n": "HasSetupSubtitles"},
            {"t": "", "v": "setupSubtitles", "n": "SetupSubtitles"},
            {"t": "B", "v": "false", "n": "HasRevealVideo"},
            {"t": "", "v": "revealVideo", "n": "RevealVideo"},
            {"t": "B", "v": "false", "n": "HasRevealAudio"},
            {"t": "A", "v": "revealAudio", "n": "RevealAudio"},
            {"t": "B", "v": "false", "n": "HasRevealSubtitles"},
            {"t": "", "v": "revealSubtitles", "n": "RevealSubtitles"},
        ]

    def to_dict(self):
        return {
            "fields": self.fields
        }