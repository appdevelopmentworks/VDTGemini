import customtkinter
from app_ui import AppUI
from settings_manager import SettingsManager
from core_logic import CoreLogic

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Dubbing Video Creator")
        self.geometry("800x600")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.settings_manager = SettingsManager()
        self.core_logic = CoreLogic(self.settings_manager)
        self.ui = AppUI(self, self.settings_manager, self.core_logic)
        self.ui.create_translation_widgets()
        self.ui.create_voice_widgets()
        self.ui.create_output_widgets()

        # サイドバーの作成
        self.sidebar_frame = customtkinter.CTkFrame(self, width=140, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=13, sticky="nsew") # rowspanを調整
        self.sidebar_frame.grid_rowconfigure(10, weight=1) # weightのrowを調整
        self.logo_label = customtkinter.CTkLabel(self.sidebar_frame, text="設定", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # APIキーウィジェットをサイドバーに作成
        self.ui.create_api_key_widgets(self.sidebar_frame, "DeepL", "deepl_api_key", 1)
        self.ui.create_api_key_widgets(self.sidebar_frame, "Gemini", "gemini_api_key", 3)
        self.ui.create_api_key_widgets(self.sidebar_frame, "OpenAI", "openai_api_key", 5)
        self.ui.create_api_key_widgets(self.sidebar_frame, "Groq", "groq_api_key", 7)

        self.appearance_mode_label = customtkinter.CTkLabel(self.sidebar_frame, text="テーマ変更:", anchor="w")
        self.appearance_mode_label.grid(row=11, column=0, padx=20, pady=(10, 0), sticky="w")
        self.appearance_mode_optionemenu = customtkinter.CTkOptionMenu(self.sidebar_frame, values=["Light", "Dark", "System"],
                                                                       command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=12, column=0, padx=20, pady=(10, 10))

        # アプリケーション終了時の設定保存
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # すべてのウィジェットが揃った後で、表示状態を更新
        self.ui._update_api_key_widget_visibility()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        customtkinter.set_appearance_mode(new_appearance_mode)

    def on_closing(self):
        self.settings_manager.save_settings()
        self.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()