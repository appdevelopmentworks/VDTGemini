import deepl
import os
import google.generativeai as genai
import openai
from groq import Groq

class Translator:
    def __init__(self, api_type="DeepL", deepl_api_key=None, gemini_api_key=None, openai_api_key=None, groq_api_key=None, progress_callback=None):
        self.api_type = api_type
        self.progress_callback = progress_callback
        self.gemini_model = None
        self.openai_client = None
        self.groq_client = None

        if self.api_type == "DeepL":
            if deepl_api_key:
                self.translator = deepl.Translator(deepl_api_key)
            else:
                print("Warning: DeepL API key not provided.")
                self.translator = None
        elif self.api_type == "Gemini":
            if gemini_api_key:
                genai.configure(api_key=gemini_api_key)
                try:
                    self.gemini_model = genai.GenerativeModel('gemini-pro')
                except Exception as e:
                    print(f"Error initializing Gemini model: {e}")
            else:
                print("Warning: Gemini API key not provided.")
        elif self.api_type == "OpenAI":
            if openai_api_key:
                self.openai_client = openai.OpenAI(api_key=openai_api_key)
            else:
                print("Warning: OpenAI API key not provided.")
        elif self.api_type == "Groq":
            if groq_api_key:
                self.groq_client = Groq(api_key=groq_api_key)
            else:
                print("Warning: Groq API key not provided.")
        else:
            raise ValueError(f"Unsupported translator API type: {self.api_type}")

    def translate(self, text, target_language):
        if self.progress_callback:
            self.progress_callback(status="translating", progress=0.0, message="翻訳を開始します...")

        try:
            translated_text = None
            if self.api_type == "DeepL":
                if not self.translator: raise ValueError("DeepL translator not initialized.")
                lang_code = self._get_deepl_lang_code(target_language)
                if not lang_code: raise ValueError(f"Unsupported language: {target_language}")
                result = self.translator.translate_text(text, target_lang=lang_code)
                translated_text = result.text

            elif self.api_type == "Gemini":
                if not self.gemini_model: raise ValueError("Gemini translator not initialized.")
                lang_name = self._get_lang_name(target_language)
                if not lang_name: raise ValueError(f"Unsupported language: {target_language}")
                prompt = f"Translate the following text to {lang_name}:\n\n{text}"
                response = self.gemini_model.generate_content(prompt)
                translated_text = response.text

            elif self.api_type == "OpenAI":
                if not self.openai_client: raise ValueError("OpenAI client not initialized.")
                lang_name = self._get_lang_name(target_language)
                if not lang_name: raise ValueError(f"Unsupported language: {target_language}")
                prompt = f"Translate the following text to {lang_name}:\n\n{text}"
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "user", "content": prompt}]
                )
                translated_text = response.choices[0].message.content.strip()

            elif self.api_type == "Groq":
                if not self.groq_client: raise ValueError("Groq client not initialized.")
                lang_name = self._get_lang_name(target_language)
                if not lang_name: raise ValueError(f"Unsupported language: {target_language}")
                prompt = f"Translate the following text to {lang_name}:\n\n{text}"
                response = self.groq_client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[{"role": "user", "content": prompt}]
                )
                translated_text = response.choices[0].message.content.strip()

            if self.progress_callback:
                self.progress_callback(status="finished", progress=1.0, message="翻訳が完了しました。")
            return translated_text

        except Exception as e:
            error_message = f"{self.api_type}での翻訳中にエラー: {e}"
            print(error_message)
            if self.progress_callback:
                self.progress_callback(status="error", message=error_message)
            return None

    def _get_deepl_lang_code(self, lang_name):
        return {"日本語": "JA", "English": "EN-US"}.get(lang_name)

    def _get_lang_name(self, lang_name):
        return {"日本語": "Japanese", "English": "English"}.get(lang_name)