from pathlib import Path
import yaml

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_prompt(prompt_name: str) -> dict:
    prompt_path = PROMPTS_DIR / f"{prompt_name}.yaml"

    with open(prompt_path, "r", encoding ="utf-8") as file:
        return yaml.safe_load(file)