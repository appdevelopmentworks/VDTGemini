import whisper
import os

class Transcriber:
    def __init__(self, model_name="base", progress_callback=None):
        self.model = whisper.load_model(model_name)
        self.progress_callback = progress_callback

    def transcribe(self, audio_path):
        if not os.path.exists(audio_path):
            print(f"Error: Audio file not found at {audio_path}")
            if self.progress_callback:
                self.progress_callback(status="error", message=f"音声ファイルが見つかりません: {audio_path}")
            return None

        try:
            # Whisperのtranscribeメソッドにはprogress_callbackを直接渡せないため、
            # ここではダミーの進捗を報告するか、より詳細な進捗が必要な場合は
            # Whisperの内部実装をフックするか、別の方法を検討する必要があります。
            # 現時点では、開始と終了のみを報告します。
            if self.progress_callback:
                self.progress_callback(status="transcribing", progress=0.0, message="文字起こしを開始します...")

            result = self.model.transcribe(audio_path)

            if self.progress_callback:
                self.progress_callback(status="finished", progress=1.0, message="文字起こしが完了しました。")
            return result["text"]
        except Exception as e:
            print(f"Error during transcription: {e}")
            if self.progress_callback:
                self.progress_callback(status="error", message=str(e))
            return None