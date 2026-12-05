from core.constants import EAY_RECOMMENDED_PROMPTS, EAY_RECOMMENDED_SUGGESTIONS

def pad_suggestions(suggestions, filler_suggestions):
    """Ensure there are enough suggestions adding filler suggestions."""
    result = list(suggestions)
    # Fill until there's enough suggestions, without adding duplicates
    for filler in filler_suggestions:
        if len(result) >= EAY_RECOMMENDED_SUGGESTIONS: break
        if filler not in result: result.append(filler)
    return result
    
def validate_prompt_count(prompts):
    """Validate that there are enough prompts to prevent softlocks."""
    return len(prompts) >= EAY_RECOMMENDED_PROMPTS