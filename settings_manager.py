import json
import os

class SettingsManager:
    def __init__(self, settings_file="settings.json"):
        self.settings_file = settings_file
        self.settings = self._load_settings()

    def _load_settings(self):
        if os.path.exists(self.settings_file):
            with open(self.settings_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return self._get_default_settings()

    def _get_default_settings(self):
        return {
            "output_directory": os.path.join(os.path.expanduser("~"), "Videos", "AI_Dubbing_Output"),
            "translator_api": "DeepL",
            "target_language": "日本語",
            "voicevox_character": "四国めたん (ノーマル)",
            "voicevox_api_url": "http://127.0.0.1:50021",
            "deepl_api_key": "",
            "gemini_api_key": "",
            "openai_api_key": "",
            "groq_api_key": "",
            "voice_speed": 1.5,
            "voice_pitch": 0.0,
            "whisper_model": "base",
            "auto_adjust_speed": False
        }

    def save_settings(self):
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=4, ensure_ascii=False)

    def get_setting(self, key):
        return self.settings.get(key)

    def set_setting(self, key, value):
        self.settings[key] = value
        self.save_settings()