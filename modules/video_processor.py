import ffmpeg
import os

class VideoProcessor:
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback

    def _run_ffmpeg(self, ffmpeg_stream, operation_name):
        try:
            ffmpeg_stream.run(capture_stdout=True, capture_stderr=True)
        except ffmpeg.Error as e:
            error_message = e.stderr.decode()
            print(f"Error during {operation_name}: {error_message}")
            if self.progress_callback:
                self.progress_callback(status="error", message=f"{operation_name}中にエラー: {error_message}")
            return False
        return True

    def extract_audio(self, video_path, output_audio_path):
        if not os.path.exists(video_path):
            print(f"Error: Video file not found at {video_path}")
            if self.progress_callback:
                self.progress_callback(status="error", message=f"動画ファイルが見つかりません: {video_path}")
            return None
        
        if self.progress_callback:
            self.progress_callback(status="extracting_audio", progress=0.0, message="音声抽出を開始します...")

        stream = ffmpeg.input(video_path).output(output_audio_path, acodec='mp3', vn=None).overwrite_output()
        
        if self._run_ffmpeg(stream, "音声抽出"):
            if self.progress_callback:
                self.progress_callback(status="finished_extracting_audio", progress=1.0, message=f"音声抽出が完了しました: {output_audio_path}")
            return output_audio_path
        return None

    def combine_video_audio(self, video_path, audio_path, output_video_path):
        if not os.path.exists(video_path) or not os.path.exists(audio_path):
            # エラーメッセージは各ファイルが見つからない場合に特化させる
            missing_file = video_path if not os.path.exists(video_path) else audio_path
            print(f"Error: File not found at {missing_file}")
            if self.progress_callback:
                self.progress_callback(status="error", message=f"ファイルが見つかりません: {missing_file}")
            return None

        if self.progress_callback:
            self.progress_callback(status="combining_video_audio", progress=0.0, message="動画と音声の結合を開始します...")

        input_video = ffmpeg.input(video_path)
        input_audio = ffmpeg.input(audio_path)
        
        stream = ffmpeg.output(input_video['v'], input_audio['a'], output_video_path, vcodec='copy', acodec='aac').overwrite_output()

        if self._run_ffmpeg(stream, "動画と音声の結合"):
            if self.progress_callback:
                self.progress_callback(status="finished_combining_video_audio", progress=1.0, message=f"動画と音声の結合が完了しました: {output_video_path}")
            return output_video_path
        return None

    def convert_wav_to_mp3(self, wav_path, output_mp3_path):
        if not os.path.exists(wav_path):
            print(f"Error: WAV file not found at {wav_path}")
            return None

        stream = ffmpeg.input(wav_path).output(output_mp3_path, acodec='libmp3lame', q='-2').overwrite_output()

        if self._run_ffmpeg(stream, "WAVからMP3への変換"):
            return output_mp3_path
        return None

    def get_duration(self, file_path):
        """指定されたメディアファイルの長さを秒単位で返す"""
        if not os.path.exists(file_path):
            print(f"Error: File not found at {file_path}")
            return None
        try:
            probe = ffmpeg.probe(file_path)
            duration = float(probe['format']['duration'])
            return duration
        except (ffmpeg.Error, KeyError, IndexError) as e:
            print(f"Error getting duration for {file_path}: {e}")
            return None
