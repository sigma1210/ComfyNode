import json
import math
import os
import tempfile
import time


STATE_FILENAME = ".json_auto_iterator_state.json"


class JsonPromptFilepathIterator:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "json_path": ("STRING", {"default": ""}),
                "prompt_key": ("STRING", {"default": "prompt"}),
                "filepath_key": ("STRING", {"default": "filepath"}),
                "wrap": ("BOOLEAN", {"default": True}),
                "reset": ("BOOLEAN", {"default": False}),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "INT", "INT")
    RETURN_NAMES = ("prompt", "filepath", "index", "count")
    FUNCTION = "next_entry"
    CATEGORY = "ComfyNode/JSON"

    @classmethod
    def IS_CHANGED(cls, *args, **kwargs):
        return time.time()

    def next_entry(
        self,
        json_path,
        prompt_key="prompt",
        filepath_key="filepath",
        wrap=True,
        reset=False,
        unique_id=None,
    ):
        path = os.path.abspath(os.path.expanduser(json_path.strip()))
        if not path:
            raise ValueError("json_path is required.")
        if not os.path.isfile(path):
            raise FileNotFoundError(f"JSON file does not exist: {path}")

        entries = self._load_entries(path)
        count = len(entries)
        state = self._load_state()
        key = self._state_key(path, unique_id)

        index = 0 if reset else int(state.get(key, 0))
        if index >= count:
            if not wrap:
                raise IndexError(
                    f"JSON iterator reached the end of {path}. Enable wrap or reset the node."
                )
            index = 0

        entry = entries[index]
        if not isinstance(entry, dict):
            raise TypeError(f"Entry at index {index} must be an object.")

        prompt = self._required_string(entry, prompt_key, index)
        filepath = self._required_string(entry, filepath_key, index)

        state[key] = index + 1
        self._save_state(state)

        return (prompt, filepath, index, count)

    def _load_entries(self, path):
        with open(path, "r", encoding="utf-8") as json_file:
            data = json.load(json_file)

        if not isinstance(data, list):
            raise TypeError("JSON root must be a list of objects.")
        if not data:
            raise ValueError("JSON list is empty.")

        return data

    def _required_string(self, entry, key, index):
        if key not in entry:
            raise KeyError(f"Entry at index {index} is missing key: {key}")
        value = entry[key]
        if value is None:
            return ""
        return str(value)

    def _state_key(self, path, unique_id):
        node_id = unique_id if unique_id is not None else "shared"
        return f"{path}::{node_id}"

    def _state_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), STATE_FILENAME)

    def _load_state(self):
        state_path = self._state_path()
        if not os.path.isfile(state_path):
            return {}

        try:
            with open(state_path, "r", encoding="utf-8") as state_file:
                data = json.load(state_file)
        except json.JSONDecodeError:
            return {}

        return data if isinstance(data, dict) else {}

    def _save_state(self, state):
        state_path = self._state_path()
        state_dir = os.path.dirname(state_path)
        fd, temp_path = tempfile.mkstemp(
            prefix=".json_auto_iterator_state.",
            suffix=".tmp",
            dir=state_dir,
            text=True,
        )

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
                json.dump(state, temp_file, indent=2, sort_keys=True)
                temp_file.write("\n")
            os.replace(temp_path, state_path)
        except Exception:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise


NODE_CLASS_MAPPINGS = {
    "JsonPromptFilepathIterator": JsonPromptFilepathIterator,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "JsonPromptFilepathIterator": "JSON Prompt/Filepath Iterator",
}
