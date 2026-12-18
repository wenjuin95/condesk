import json
from pathlib import Path


class NotesStorage:
    """
    QUICK NOTES STORAGE

    Responsible for:
    1. Saving notes to a JSON file.
    2. Loading previously saved notes.
    3. Creating the storage directory automatically.
    """

    def __init__(self):
        # Store application data in the user's Windows profile.
        self.data_dir = (
            Path.home()
            / "AppData"
            / "Roaming"
            / "WindowsControlCenter"
        )

        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "notes.json"

    def save_notes(self, content: str):
        """Save notes to the JSON file."""

        data = {
            "notes": content
        }

        try:
            with self.file_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)

            return True

        except OSError as error:
            print(f"Failed to save notes: {error}")
            return False

    def load_notes(self):
        """Load previously saved notes."""

        if not self.file_path.exists():
            return ""

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            return data.get("notes", "")

        except (OSError, json.JSONDecodeError) as error:
            print(f"Failed to load notes: {error}")
            return ""
