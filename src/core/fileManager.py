import json
import os
import shutil
from PySide6.QtWidgets import QFileDialog
import uuid
import sys
from pathlib import Path

from core.models import FIB4_LANGUAGES, CustomEpisode, EarwaxAudioTemplate, EarwaxPromptsTemplate, fib3EAYTemplate, fib3EAYTemplate_Data, fib4EAYTemplate, fib4EAYTemplate_Data
from core.constants import EARWAXAUDIO_FILE, EARWAX_FOLDERPATH, EARWAXAUDIO_FOLDER, EARWAXPROMPT_FILE, EARWAXPROMPT_FOLDER, FIB3_FILE, FIB3_FILE_WITH_EXTENSION, FIB3_FOLDERPATH, FIB4_FILE, FIB4_FILE_WITH_EXTENSION, FIB4_FOLDERPATH
from core.exceptions import BaseBackupNotFoundError, NotEnoughPromptsError
from core.episode_types import EPISODE_TYPES

def get_user_data_path():
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent
    else:
        return Path(__file__).resolve().parent.parent.parent

root_project_dir = get_user_data_path()
print(f"DEBUG: App is using this root directory: {root_project_dir}")
episodes_path = root_project_dir / "episodes"
backup_path = root_project_dir / "backup"
app_build_path = root_project_dir / "build"
temp_path = root_project_dir / ".temp_session"

def create_base_folder():
    """Creates the base folder for episodes if it doesn't exist."""
    if not os.path.exists(episodes_path):
        os.makedirs(episodes_path)
    for game_id in EPISODE_TYPES.keys():
        game_path = episodes_path / game_id
        if not os.path.exists(game_path):
            os.makedirs(game_path)

def update_temp_episode_file(episode_name, content=None):
    """Creates a new folder for the episode with the given name and base file."""
    os.makedirs(temp_path, exist_ok=True)
    
    if content is None:
        content = CustomEpisode(episode_name, [])
    with open(temp_path / "episode.json", 'w', encoding='utf-8') as f:
        json.dump(content.to_dict(), f, ensure_ascii=False, indent=4)
    
def copy_temp_files_on_episode_folder(episode_name, game_id="fibbage_eay"):
    """Copy the contents of the temporary session folder to the episode directory."""
    original_path = get_episode_path(episode_name, game_id)
    os.makedirs(original_path, exist_ok=True)
    backup_path = original_path.parent / (original_path.name + ".bak")
    
    if os.path.exists(original_path):
        os.rename(original_path, backup_path)
        shutil.copytree(temp_path, original_path)
        if os.path.exists(backup_path):
            shutil.rmtree(backup_path)

def list_episode_folders(game_id="fibbage_eay"):
    game_episode_path = episodes_path / game_id
    folderList = [f for f in os.listdir(game_episode_path) if Path(game_episode_path / f).is_dir()]
    return folderList

def choose_audio_file(self):
    source_file_path = QFileDialog.getOpenFileName(self, self.tr("Select Audio File"), "", self.tr("Audio Files (*.ogg)"))
    return source_file_path[0]

def delete_temp_folder():
    if os.path.exists(temp_path):
        shutil.rmtree(temp_path)
        print(f"Temporary folder '{temp_path}' deleted.")

def exists_audio(audio_name):
    audio_path = Path(temp_path / audio_name)
    return audio_path.is_file()

def remove_audio(audio_name):
    audio_path = Path(temp_path / audio_name)
    if audio_path.is_file():
        os.remove(audio_path)
        print(f"Audio file '{audio_name}' removed from temporary session folder.")

def get_unique_filename():
    return f"{uuid.uuid4().hex[:8]}.ogg"

def save_temp_audio(audio_name, previous_audio_name=None):
    """Save the audio file to the temp session folder, either with a unique name or replacing the previous file"""
    os.makedirs(temp_path, exist_ok=True)
    # Generate a unique name for the copy to avoid same-name conflicts
    if previous_audio_name:
        unique_filename = previous_audio_name
    else:
        unique_filename = get_unique_filename()
    audio_path = temp_path / audio_name
    temp_file_path = temp_path / unique_filename
    # Copy the file into the staging area
    print(f"Copying audio file '{audio_name}' to temporary session folder as '{temp_file_path}'.")
    shutil.copy2(audio_path, temp_file_path)
    return temp_file_path


def load_episode_to_temp_folder(episode_name, game_id="fibbage_eay"):
    episode_path = get_episode_path(episode_name, game_id)
    # Copy folder to .temp_session
    if not os.path.exists(episode_path):
        print(f"No episode folder found for '{episode_name}'.")
        return
    
    shutil.copytree(episode_path, temp_path, dirs_exist_ok=True)

def read_episode_prompts(episode_name, game_id="fibbage_eay"):
    """Reads the prompts from the episode.json file in the specified episode folder."""
    episode_path = get_episode_path(episode_name, game_id)
    episode_file_path = episode_path / "episode.json"
    
    if not os.path.exists(episode_file_path):
        print(f"No episode file found for '{episode_name}'.")
        return []
    
    with open(episode_file_path, 'r', encoding='utf-8') as f:
        episode_data = json.load(f)
    
    prompts_data = episode_data.get("prompts", [])
    prompts = [EPISODE_TYPES[game_id].prompt_cls.from_dict(p) for p in prompts_data]
    return prompts

def checkPackDirectory(path):
    """Checks if the provided path is a valid game pack directory for either Pack 2, Pack 4 or Pack 9."""
    # PACK 2
    jpp2_path = Path(path) / "./games/Earwax/content"
    # PACK 4
    jpp4_path = Path(path) / "./games/Fibbage3/content"
    # PACK 9
    jpp9_path = Path(path) / "./games/Fibbage4/content"
    
    if jpp2_path.is_dir():
        return 2
    if jpp4_path.is_dir():
        return 4
    if jpp9_path.is_dir():
        return 9
    return False

def registerPack(path):
    """Save a backup of the game pack directory."""
    pack_number = checkPackDirectory(path)
    if not pack_number:
        print(f"Invalid game pack directory: {path}")
        return None
    
    # Save the game path on a text file for later use
    with open(root_project_dir / f"game_pack_{pack_number}.txt", 'w') as f:
        f.write(path)
    
    # Create a backup of the game contents.
    if pack_number == 2:
        backupEarwax(path)
    if pack_number == 4:
        backupFibbage3(path)
    if pack_number == 9:
        backupFibbage4(path)
    print(f"Game Pack {pack_number} registered successfully.")
    return pack_number

def get_linked_game_pack_path(pack_number):
        """Return the path of the previously linked game pack."""
        path_file = root_project_dir / f"game_pack_{pack_number}.txt"
        if not os.path.exists(path_file):
            return None

        with open(path_file, 'r') as f:
            return f.read().strip()
        
def is_pack_linked(pack_number):
    """Check if any game packs are linked and return a boolean."""
    pack_path = get_linked_game_pack_path(pack_number)
    return pack_path is not None

def backupJetFiles(path, folder_path, file_with_extension):
    """"Backups the contents of the path passed to the function."""
    jet = Path(path) / folder_path / file_with_extension
    game_backup_path = Path(backup_path) / folder_path
    backup_file = game_backup_path / file_with_extension
    if backup_file.exists():
        return # Keep the original backup if it exists
    os.makedirs(game_backup_path, exist_ok=True)
    shutil.copy2(jet, backup_file)

def backupEarwax(path):
    """Backups the contents of the path passed to the function, which should be the Earwax game pack directory."""
    backupJetFiles(path, EARWAX_FOLDERPATH, EARWAXAUDIO_FILE)
    backupJetFiles(path, EARWAX_FOLDERPATH, EARWAXPROMPT_FILE)

def backupFibbage3(path):
    """Backups the contents of the path passed to the function, which should be the Fibbage 3 game pack directory."""
    backupJetFiles(path, FIB3_FOLDERPATH, FIB3_FILE_WITH_EXTENSION)

def backupFibbage4(path):
    """Backups the contents of the path passed to the function, which should be the Fibbage 4 game pack directory."""
    for lang in FIB4_LANGUAGES:
        backupJetFiles(path, Path(FIB4_FOLDERPATH) / lang, FIB4_FILE_WITH_EXTENSION)

def get_episode_prompts(selected_episodes, game_id):
    """Read episode prompts from the selected episodes and create a shortie element."""
    # Returns (episode_name, prompt) pair, as the episode name can be needed to locate audio files
    episode_prompts = []
        
    for episode in selected_episodes:
        prompts = read_episode_prompts(episode.text(), game_id)
        for prompt in prompts:
            episode_prompts.append((episode.text(), prompt.validated_prompt()))
    return episode_prompts
    
def generate_jet_file(episode_prompts, include_base_prompts, shortieFileType):
    """Validates that there are enough prompts included to prevent softlocks if base prompts are not being used."""
    prompts = [prompt for _, prompt in episode_prompts]
    if not include_base_prompts and not shortieFileType.MIN_PROMPTS <= len(prompts):
        raise NotEnoughPromptsError()
    return shortieFileType(prompts).to_dict()

def clear_build_directory(build_path=app_build_path):
    """Empties the build directory in case anything is left from a previous build."""
    if os.path.exists(build_path) and build_path == app_build_path:
        shutil.rmtree(build_path)

def prepare_build_directory(base_folder_structure, build_path):
    """Creates the root directory for the new build."""
    target_path = Path(build_path) / base_folder_structure
    os.makedirs(target_path, exist_ok=True)
    return target_path

def get_base_prompts(base_folder_structure, fileName):
    # Check backup is valid
    main_jet_path = Path(backup_path / base_folder_structure / fileName).with_suffix(".jet")
    if not main_jet_path.exists():
        raise BaseBackupNotFoundError(main_jet_path)
    # Read base game main file from backup
    with open(main_jet_path, 'r', encoding='utf-8') as f:
        base_data = json.load(f)
    return base_data["content"]

def create_jet_file(target_path, fileName, tmi_shortie):
    main_output_path = Path(target_path / fileName).with_suffix(".jet")
    with open(main_output_path, 'w', encoding='utf-8') as f:
        json.dump(tmi_shortie, f, ensure_ascii=False, indent=4)
        
def place_audio_for_prompt(prompt_path, episode_name, prompt, game_id, audio_name="questionAudio.ogg"):
    """Place the audio file for the prompt in the proper location."""
    audio_path = get_episode_path(episode_name, game_id) / prompt.audio
    if os.path.exists(audio_path):
        shutil.copy2(audio_path, prompt_path / audio_name)

def create_folder_for_prompt(prompt_path, prompt, dataFileType):
    """Create a folder for the prompt and generate its data.jet file."""
    # Create a folder for each prompt
    prompt_data = dataFileType(prompt)
    # Create data.jet file
    data_jet_path = prompt_path / "data.jet"
    with open(data_jet_path, 'w', encoding='utf-8') as f:
        json.dump(prompt_data.to_dict(), f, ensure_ascii=False, indent=4)

def generateBuildFiles(selected_episodes, build_target, build_path=app_build_path, include_base_prompts=False):
    """Generates the proper files for the build target specified."""
    episode_prompts = get_episode_prompts(selected_episodes, build_target.game_id)
    tmi_shortie = generate_jet_file(episode_prompts, include_base_prompts, build_target.shortieFileType)
    target_path = prepare_build_directory(build_target.base_folder_structure, build_path)
    
    if include_base_prompts: # Include base prompts files and data if requested
        tmi_shortie["content"].extend(get_base_prompts(build_target.base_folder_structure, build_target.file_name))
    
    # Create tmi_shortie.jet file in the proper directory
    create_jet_file(target_path, build_target.file_name, tmi_shortie)
    
    # Create folders for each prompt, with their data.jet file and audio file if applicable
    for prompt_index, (episode_name, prompt) in enumerate(episode_prompts):
        prompt_path = target_path / build_target.file_name / prompt.get_prompt_folder(prompt_index)
        os.makedirs(prompt_path, exist_ok=True)
        if prompt.has_audio():
            place_audio_for_prompt(prompt_path, episode_name, prompt, build_target.game_id, prompt.get_audio_name(prompt_index))
        if build_target.dataFileType is not None:
            create_folder_for_prompt(prompt_path, prompt, build_target.dataFileType)

def restore_base_game(game_content_path: Path, backup_path: Path, internal_name):
    """Restores the game to its original state using the backup_path provided."""
    # GET GAME PATH
    target_file = Path(game_content_path / internal_name).with_suffix(".jet")
    backup_file = Path(backup_path / internal_name).with_suffix(".jet")

    # Check backup exists before deleting
    if not backup_file.exists():
        return False

    if target_file.exists():
        target_file.unlink()

    # Copy the backup files into the newly cleaned space
    shutil.copy2(backup_file, target_file)
    return True

def restore_earwax():
    game_content_path = Path(get_linked_game_pack_path(2)) / "games/Earwax/content"
    backup_game_path = backup_path / "games/Earwax/content"
    return (restore_base_game(game_content_path, backup_game_path, EARWAXPROMPT_FILE)) and (restore_base_game(game_content_path, backup_game_path, EARWAXAUDIO_FILE))
    
def restore_fibbage_3():
    game_content_path = Path(get_linked_game_pack_path(4)) / "games/Fibbage3/content"
    backup_game_path = backup_path / "games/Fibbage3/content"
    internal_name = FIB3_FILE
    return restore_base_game(game_content_path, backup_game_path, internal_name)

def restore_fibbage_4(lang):
    game_content_path = Path(get_linked_game_pack_path(9)) / f"games/Fibbage4/content/{lang}"
    backup_game_path = backup_path / f"games/Fibbage4/content/{lang}"
    internal_name = FIB4_FILE
    return restore_base_game(game_content_path, backup_game_path, internal_name)

def get_episode_path(episode_name, game_id="fibbage_eay"):
    return episodes_path / game_id / episode_name

def delete_path(episode_path):
    shutil.rmtree(episode_path)

def remove_unused_audio(used_audio_names):
    """Delete audio files in the temp folder not referenced by any prompt."""
    for file in temp_path.glob("*.ogg"):
        if file.name not in used_audio_names:
            file.unlink()