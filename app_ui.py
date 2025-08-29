import customtkinter
import threading
from modules.synthesizer import Synthesizer

class AppUI:
    def __init__(self, master, settings_manager, core_logic):
        self.master = master
        self.settings_manager = settings_manager
        self.core_logic = core_logic

        # URL入力フレーム
        self.url_frame = customtkinter.CTkFrame(self.master)
        self.url_frame.grid(row=0, column=1, padx=(20, 20), pady=(20, 0), sticky="nsew")
        self.url_label = customtkinter.CTkLabel(self.url_frame, text="YouTube URL:")
        self.url_label.grid(row=0, column=0, padx=10, pady=10)
        self.url_entry = customtkinter.CTkEntry(self.url_frame, placeholder_text="https://www.youtube.com/watch?v=...")
        self.url_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.url_frame.grid_columnconfigure(1, weight=1)

        # メインのタブビュー
        self.tab_view = customtkinter.CTkTabview(self.master, width=250)
        self.tab_view.grid(row=1, column=1, padx=(20, 20), pady=(20, 0), sticky="nsew")
        self.tab_view.add("翻訳と音声")
        self.tab_view.add("出力")

        # 「翻訳と音声」タブ
        self.tab_view.tab("翻訳と音声").grid_columnconfigure(1, weight=1)

        # 「出力」タブ
        self.tab_view.tab("出力").grid_columnconfigure(1, weight=1)

        # ボタン用フレーム
        self.button_frame = customtkinter.CTkFrame(self.master, fg_color="transparent")
        self.button_frame.grid(row=3, column=1, padx=(20, 20), pady=(20, 20), sticky="ew")
        self.button_frame.grid_columnconfigure(0, weight=1)
        self.button_frame.grid_columnconfigure(1, weight=1)

        # 実行ボタンとキャンセルボタン
        self.generate_button = customtkinter.CTkButton(self.button_frame, text="生成開始", command=self._on_generate_button_click)
        self.generate_button.grid(row=0, column=0, padx=(0, 5), sticky="ew")
        self.cancel_button = customtkinter.CTkButton(self.button_frame, text="キャンセル", command=self._on_cancel_button_click, state="disabled")
        self.cancel_button.grid(row=0, column=1, padx=(5, 0), sticky="ew")

        self.progressbar = customtkinter.CTkProgressBar(self.master)
        self.progressbar.grid(row=4, column=1, padx=(20, 20), pady=(0, 20), sticky="ew")
        self.progressbar.set(0)

        self.status_label = customtkinter.CTkLabel(self.master, text="待機中", anchor="w")
        self.status_label.grid(row=5, column=1, padx=20, pady=0, sticky="ew")

        # CoreLogicにUI更新用のコールバックを登録
        self.core_logic.ui_callbacks["update_status"] = self.update_status_label
        self.core_logic.ui_callbacks["update_progress"] = self.update_progressbar
        self.core_logic.ui_callbacks["finalize_ui"] = self.finalize_ui

        # APIキーウィジェット用の変数を初期化
        self.api_key_widgets = {} # Dictionary to hold labels and entries for different APIs

    def create_api_key_widgets(self, parent_frame, api_name, setting_key, row_offset):
        label = customtkinter.CTkLabel(parent_frame, text=f"{api_name} API Key:")
        label.grid(row=row_offset, column=0, padx=20, pady=(10, 0), sticky="w")
        api_key = self.settings_manager.get_setting(setting_key)
        entry = customtkinter.CTkEntry(parent_frame, placeholder_text=f"Enter your {api_name} API Key", show="*")
        entry.insert(0, api_key if api_key else "")
        entry.grid(row=row_offset + 1, column=0, padx=20, pady=(0, 10), sticky="ew")
        entry.bind("<KeyRelease>", lambda event, sk=setting_key: self._on_api_key_change(event, sk))
        
        self.api_key_widgets[api_name] = {
            "label": label,
            "entry": entry,
            "setting_key": setting_key,
            "label_grid_info": {"row": row_offset, "column": 0, "padx": 20, "pady": (10, 0), "sticky": "w"},
            "entry_grid_info": {"row": row_offset + 1, "column": 0, "padx": 20, "pady": (0, 10), "sticky": "ew"}
        }

    def _update_api_key_widget_visibility(self):
        current_translator_api = self.settings_manager.get_setting("translator_api")
        for api_name, widgets in self.api_key_widgets.items():
            try:
                if current_translator_api == api_name:
                    widgets["label"].grid(**widgets["label_grid_info"])
                    widgets["entry"].grid(**widgets["entry_grid_info"])
                else:
                    widgets["label"].grid_forget()
                    widgets["entry"].grid_forget()
            except Exception as e:
                print(f"Error updating visibility for {api_name}: {e}")

    def create_translation_widgets(self):
        self.translator_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text="翻訳API:")
        self.translator_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.translator_optionmenu = customtkinter.CTkOptionMenu(self.tab_view.tab("翻訳と音声"), values=["DeepL", "Gemini", "OpenAI", "Groq"], command=self._on_translator_api_change)
        self.translator_optionmenu.set(self.settings_manager.get_setting("translator_api"))
        self.translator_optionmenu.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.language_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text="翻訳先言語:")
        self.language_label.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.language_optionmenu = customtkinter.CTkOptionMenu(self.tab_view.tab("翻訳と音声"), values=["日本語", "English"], command=self._on_target_language_change)
        self.language_optionmenu.set(self.settings_manager.get_setting("target_language"))
        self.language_optionmenu.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

    def create_voice_widgets(self):
        self.character_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text="キャラクター:")
        self.character_label.grid(row=2, column=0, padx=10, pady=10, sticky="w")
        voicevox_api_url = self.settings_manager.get_setting("voicevox_api_url")
        synthesizer = Synthesizer(api_url=voicevox_api_url)
        speakers_data, error_message = synthesizer.get_speakers()
        speaker_names = []
        self.speaker_id_map = {}
        if error_message:
            self.update_status_label(error_message)
            speaker_names = ["接続エラー"]
            self.speaker_id_map["接続エラー"] = None
        elif speakers_data:
            for speaker_info in speakers_data:
                for style in speaker_info["styles"]:
                    name = f"{speaker_info['name']} ({style['name']})"
                    speaker_names.append(name)
                    self.speaker_id_map[name] = style['id']
        if not speaker_names:
            speaker_names = ["利用可能なキャラクターなし"]
            self.speaker_id_map["利用可能なキャラクターなし"] = None
        self.character_optionmenu = customtkinter.CTkOptionMenu(self.tab_view.tab("翻訳と音声"), values=speaker_names, command=self._on_voicevox_character_change)
        if error_message:
            self.character_optionmenu.set(speaker_names[0])
            self.character_optionmenu.configure(state="disabled")
        else:
            current_character = self.settings_manager.get_setting("voicevox_character")
            if current_character in speaker_names:
                self.character_optionmenu.set(current_character)
            else:
                self.character_optionmenu.set(speaker_names[0])
        self.character_optionmenu.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # Whisperモデル選択
        self.whisper_model_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text="文字起こしモデル:")
        self.whisper_model_label.grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.whisper_model_optionmenu = customtkinter.CTkOptionMenu(self.tab_view.tab("翻訳と音声"),
                                                                    values=["tiny", "base", "small", "medium"],
                                                                    command=self._on_whisper_model_change)
        self.whisper_model_optionmenu.set(self.settings_manager.get_setting("whisper_model"))
        self.whisper_model_optionmenu.grid(row=3, column=1, padx=10, pady=10, sticky="ew")

        self.auto_adjust_checkbox = customtkinter.CTkCheckBox(self.tab_view.tab("翻訳と音声"), text="話速を自動調整する", command=self._on_auto_adjust_speed_toggle)
        self.auto_adjust_checkbox.grid(row=4, column=0, columnspan=2, padx=20, pady=(10, 5), sticky="w")

        self.speed_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text="話速:")
        self.speed_label.grid(row=5, column=0, padx=10, pady=10, sticky="w")
        self.speed_slider = customtkinter.CTkSlider(self.tab_view.tab("翻訳と音声"), from_=0.5, to=4.0, command=self._on_voice_speed_change)
        self.speed_slider.set(self.settings_manager.get_setting("voice_speed"))
        self.speed_slider.grid(row=5, column=1, padx=10, pady=10, sticky="ew")
        self.speed_value_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text=f"{self.speed_slider.get():.2f}")
        self.speed_value_label.grid(row=5, column=2, padx=10, pady=10, sticky="w")

        self.pitch_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text="ピッチ:")
        self.pitch_label.grid(row=6, column=0, padx=10, pady=10, sticky="w")
        self.pitch_slider = customtkinter.CTkSlider(self.tab_view.tab("翻訳と音声"), from_=-0.15, to=0.15, command=self._on_voice_pitch_change)
        self.pitch_slider.set(self.settings_manager.get_setting("voice_pitch"))
        self.pitch_slider.grid(row=6, column=1, padx=10, pady=10, sticky="ew")
        self.pitch_value_label = customtkinter.CTkLabel(self.tab_view.tab("翻訳と音声"), text=f"{self.pitch_slider.get():.2f}")
        self.pitch_value_label.grid(row=6, column=2, padx=10, pady=10, sticky="w")

        # 初期状態の反映
        if self.settings_manager.get_setting("auto_adjust_speed"):
            self.auto_adjust_checkbox.select()
        self._on_auto_adjust_speed_toggle()

    def create_output_widgets(self):
        self.output_path_label = customtkinter.CTkLabel(self.tab_view.tab("出力"), text="保存先:")
        self.output_path_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.output_path_entry = customtkinter.CTkEntry(self.tab_view.tab("出力"), placeholder_text="出力フォルダを選択...")
        self.output_path_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.output_path_entry.insert(0, self.settings_manager.get_setting("output_directory"))
        self.output_path_button = customtkinter.CTkButton(self.tab_view.tab("出力"), text="選択", command=self._on_output_path_select)
        self.output_path_button.grid(row=0, column=2, padx=10, pady=10)

    def _on_translator_api_change(self, choice):
        self.settings_manager.set_setting("translator_api", choice)
        self._update_api_key_widget_visibility()

    def _on_api_key_change(self, event, setting_key):
        # Find the entry widget associated with the setting_key
        for api_name, widgets in self.api_key_widgets.items():
            if widgets["setting_key"] == setting_key:
                new_api_key = widgets["entry"].get()
                self.settings_manager.set_setting(setting_key, new_api_key)
                break

    def _on_target_language_change(self, choice):
        self.settings_manager.set_setting("target_language", choice)

    def _on_voicevox_character_change(self, choice):
        self.settings_manager.set_setting("voicevox_character", choice)
        selected_speaker_id = self.speaker_id_map.get(choice)
        if selected_speaker_id is not None:
            self.core_logic.set_speaker_id(selected_speaker_id)

    def _on_auto_adjust_speed_toggle(self):
        is_checked = self.auto_adjust_checkbox.get() == 1
        self.settings_manager.set_setting("auto_adjust_speed", is_checked)
        
        new_state = "disabled" if is_checked else "normal"
        
        self.speed_slider.configure(state=new_state)
        self.speed_value_label.configure(state=new_state)
        self.pitch_slider.configure(state=new_state)
        self.pitch_value_label.configure(state=new_state)

    def _on_voice_speed_change(self, value):
        self.speed_value_label.configure(text=f"{value:.2f}")
        self.settings_manager.set_setting("voice_speed", value)

    def _on_voice_pitch_change(self, value):
        self.pitch_value_label.configure(text=f"{value:.2f}")
        self.settings_manager.set_setting("voice_pitch", value)

    def _on_whisper_model_change(self, choice):
        self.settings_manager.set_setting("whisper_model", choice)

    def _on_output_path_select(self):
        selected_path = customtkinter.filedialog.askdirectory()
        if selected_path:
            self.output_path_entry.delete(0, customtkinter.END)
            self.output_path_entry.insert(0, selected_path)
            self.settings_manager.set_setting("output_directory", selected_path)

    def _on_generate_button_click(self):
        youtube_url = self.url_entry.get()
        if not youtube_url:
            self.update_status_label("YouTube URLを入力してください。")
            return
        
        translator_api = self.settings_manager.get_setting("translator_api")
        
        # Check API keys based on selected translator
        if translator_api == "DeepL":
            api_key = self.settings_manager.get_setting("deepl_api_key")
            if not api_key:
                self.update_status_label("DeepL APIキーをサイドバーで設定してください。")
                return
        elif translator_api == "Gemini":
            api_key = self.settings_manager.get_setting("gemini_api_key")
            if not api_key:
                self.update_status_label("Gemini APIキーをサイドバーで設定してください。")
                return
        elif translator_api == "OpenAI":
            api_key = self.settings_manager.get_setting("openai_api_key")
            if not api_key:
                self.update_status_label("OpenAI APIキーをサイドバーで設定してください。")
                return
        elif translator_api == "Groq":
            api_key = self.settings_manager.get_setting("groq_api_key")
            if not api_key:
                self.update_status_label("Groq APIキーをサイドバーで設定してください。")
                return
        
        self.generate_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")
        
        process_thread = threading.Thread(target=self.core_logic.start_dubbing_process, args=(youtube_url,))
        process_thread.start()

    def _on_cancel_button_click(self):
        self.core_logic.cancel_process()
        self.cancel_button.configure(state="disabled")
        self.update_status_label("キャンセル処理中...")

    def finalize_ui(self):
        self.generate_button.configure(state="normal")
        self.cancel_button.configure(state="disabled")
        self.progressbar.set(0)

    def update_status_label(self, message):
        self.status_label.configure(text=message)

    def update_progressbar(self, value):
        self.progressbar.set(value)