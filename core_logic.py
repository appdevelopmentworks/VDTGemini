import json
import os
import re
from modules.downloader import Downloader
from modules.transcriber import Transcriber
from modules.video_processor import VideoProcessor
from modules.translator import Translator
from modules.synthesizer import Synthesizer

class CoreLogic:
    def __init__(self, settings_manager, ui_callbacks=None):
        self.settings_manager = settings_manager
        self.ui_callbacks = ui_callbacks if ui_callbacks else {}
        self.current_speaker_id = 3  # デフォルトの話者ID
        self.is_cancelled = False
        self._initialize_speaker_id()

    def _initialize_speaker_id(self):
        """設定から話者IDを初期化する"""
        try:
            # Synthesizerを初期化して話者リストを取得
            synthesizer = Synthesizer(api_url=self.settings_manager.get_setting("voicevox_api_url"))
            speakers_data, error_message = synthesizer.get_speakers()

            if error_message or not speakers_data:
                print(f"話者リストの取得に失敗: {error_message}")
                return

            # キャラクター名とIDのマッピングを作成
            speaker_id_map = {}
            for speaker_info in speakers_data:
                for style in speaker_info["styles"]:
                    name = f"{speaker_info['name']} ({style['name']})"
                    speaker_id_map[name] = style['id']

            # 設定から現在のキャラクター名を取得
            current_character_name = self.settings_manager.get_setting("voicevox_character")
            
            # マッピングにキャラクター名が存在すればIDを更新
            if current_character_name in speaker_id_map:
                self.current_speaker_id = speaker_id_map[current_character_name]
            else:
                print(f"設定されたキャラクター '{current_character_name}' が見つかりません。デフォルト値を使用します。")

        except Exception as e:
            print(f"話者IDの初期化中にエラーが発生しました: {e}")

    def cancel_process(self):
        """処理のキャンセルを要求する"""
        self.is_cancelled = True

    def set_speaker_id(self, speaker_id):
        """UIから選択された話者IDを設定する"""
        self.current_speaker_id = speaker_id

    def _sanitize_filename(self, filename):
        """ファイル名として使用できない文字を置換または削除する"""
        return re.sub(r'[\\/*?:"<>|]', '_', filename)

    def start_dubbing_process(self, youtube_url):
        self.is_cancelled = False
        self._update_status("動画処理を開始します...")
        self._update_progress(0.0)

        # --- 設定の読み込み ---
        output_dir = self.settings_manager.get_setting("output_directory")
        auto_adjust_speed = self.settings_manager.get_setting("auto_adjust_speed")
        target_language_name = self.settings_manager.get_setting("target_language")
        model_name = self.settings_manager.get_setting("whisper_model")

        # --- 1. 動画のダウンロード ---
        if self.is_cancelled: self._finalize_process(cancelled=True); return
        self._update_status("動画をダウンロード中...")
        downloader = Downloader(output_path=output_dir)
        video_path, video_title = downloader.download(youtube_url)
        if not video_path:
            self._update_status("動画のダウンロードに失敗しました。")
            self._finalize_process(); return

        # --- ファイルパスと言語コードの準備 ---
        sanitized_title = self._sanitize_filename(video_title)
        lang_map = {"日本語": "ja", "English": "en"}
        lang_code = lang_map.get(target_language_name, "unknown")
        transcript_path = os.path.join(output_dir, f"{sanitized_title}_transcript_original.md")
        translated_text_path = os.path.join(output_dir, f"{sanitized_title}_translated_{lang_code}.md")
        synthesized_wav_path = os.path.join(output_dir, f"{sanitized_title}_dubbed_{lang_code}.wav")
        synthesized_mp3_path = os.path.join(output_dir, f"{sanitized_title}_dubbed_{lang_code}.mp3")
        final_output_video_path = os.path.join(output_dir, f"{sanitized_title}_dubbed_{lang_code}.mp4")
        temp_files = []

        # --- 2. 音声の抽出と長さの取得 ---
        if self.is_cancelled: self._finalize_process(temp_files, cancelled=True); return
        self._update_status("音声ファイルを抽出中...")
        self._update_progress(0.2)
        video_processor = VideoProcessor()
        extracted_audio_path = os.path.join(output_dir, f"{sanitized_title}_original_audio.mp3")
        temp_files.append(extracted_audio_path)
        extracted_audio_path = video_processor.extract_audio(video_path, extracted_audio_path)
        if not extracted_audio_path:
            self._update_status("音声ファイルの抽出に失敗しました。"); self._finalize_process(temp_files); return
        
        original_duration = video_processor.get_duration(extracted_audio_path)
        if not original_duration:
            self._update_status("音声ファイルの長さ取得に失敗しました。"); self._finalize_process(temp_files); return
        self._update_status(f"音声ファイルを抽出しました (長さ: {original_duration:.2f}秒)")

        # --- 3. 文字起こし ---
        if self.is_cancelled: self._finalize_process(temp_files, cancelled=True); return
        self._update_status("文字起こし中...")
        self._update_progress(0.3)
        transcriber = Transcriber(model_name=model_name)
        transcript = transcriber.transcribe(extracted_audio_path)
        if not transcript:
            self._update_status("文字起こしに失敗しました。"); self._finalize_process(temp_files); return
        with open(transcript_path, "w", encoding="utf-8") as f: f.write(transcript)
        self._update_status("文字起こし完了")

        # --- 4. 翻訳 ---
        if self.is_cancelled: self._finalize_process(temp_files, cancelled=True); return
        self._update_status("テキストを翻訳中...")
        self._update_progress(0.5)
        translator = Translator(
            api_type=self.settings_manager.get_setting("translator_api"),
            deepl_api_key=self.settings_manager.get_setting("deepl_api_key"),
            gemini_api_key=self.settings_manager.get_setting("gemini_api_key"),
            openai_api_key=self.settings_manager.get_setting("openai_api_key"),
            groq_api_key=self.settings_manager.get_setting("groq_api_key")
        )
        translated_text = translator.translate(transcript, target_language_name)
        if not translated_text:
            self._update_status("テキストの翻訳に失敗しました。"); self._finalize_process(temp_files); return
        with open(translated_text_path, "w", encoding="utf-8") as f: f.write(translated_text)
        self._update_status("翻訳完了")

        # --- 5. 話速の決定と音声合成 ---
        if self.is_cancelled: self._finalize_process(temp_files, cancelled=True); return
        self._update_status("音声合成の準備中...")
        self._update_progress(0.7)
        synthesizer = Synthesizer(api_url=self.settings_manager.get_setting("voicevox_api_url"))
        speed_to_use = self.settings_manager.get_setting("voice_speed")

        if auto_adjust_speed:
            self._update_status("ナレーションの長さを計算中...")
            narration_duration_base = synthesizer.calculate_audio_length(translated_text, self.current_speaker_id)
            if narration_duration_base:
                new_speed = narration_duration_base / original_duration
                # VOICEVOXの許容範囲 (0.5 ~ 4.0) に収める
                speed_to_use = max(0.5, min(new_speed, 4.0))
                self._update_status(f"話速を自動調整しました: {speed_to_use:.2f}倍")
            else:
                self._update_status("警告: ナレーション長の計算に失敗。手動設定値を使用します。")
        
        self._update_status("音声を合成中...")
        temp_files.append(synthesized_wav_path)
        generated_audio_path = synthesizer.synthesize(
            translated_text, self.current_speaker_id, synthesized_wav_path,
            speed=speed_to_use,
            pitch=self.settings_manager.get_setting("voice_pitch")
        )
        if not generated_audio_path:
            self._update_status("音声合成に失敗しました。"); self._finalize_process(temp_files); return
        self._update_status("音声合成完了")

        # --- 6. MP3への変換と動画結合 ---
        if self.is_cancelled: self._finalize_process(temp_files, cancelled=True); return
        self._update_status("MP3へ変換中...")
        mp3_path = video_processor.convert_wav_to_mp3(generated_audio_path, synthesized_mp3_path)
        if not mp3_path:
            self._update_status("MP3への変換に失敗しました。"); self._finalize_process(temp_files); return
        
        self._update_status("動画と音声を結合中...")
        self._update_progress(0.9)
        combined_video_path = video_processor.combine_video_audio(video_path, mp3_path, final_output_video_path)
        if not combined_video_path:
            self._update_status("動画と音声の結合に失敗しました。"); self._finalize_process(temp_files); return

        self._update_status(f"処理が完了しました！")
        self._finalize_process(temp_files)

    def _finalize_process(self, temp_files=None, cancelled=False):
        """処理の終了またはキャンセル時に呼び出される"""
        if temp_files:
            for file_path in temp_files:
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except OSError as e:
                    self._update_status(f"一時ファイルのクリーンアップに失敗: {e}")
        
        if cancelled:
            self._update_status("処理がキャンセルされました。")
        
        if "finalize_ui" in self.ui_callbacks:
            self.ui_callbacks["finalize_ui"]()

    def _update_status(self, message):
        if "update_status" in self.ui_callbacks:
            self.ui_callbacks["update_status"](message)

    def _update_progress(self, value):
        if "update_progress" in self.ui_callbacks:
            self.ui_callbacks["update_progress"](value)
