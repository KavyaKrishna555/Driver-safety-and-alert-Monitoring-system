import json

def load_config(filepath):
    """Load configuration from a JSON file."""
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print(f"Config file not found: {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"Error decoding JSON from: {filepath}")
        return None

def validate_config(config):
    """Validate critical configuration fields."""
    if not config:
        return False
    # Add specific validation logic here if needed
    return True
