import yt_dlp
import os
import logging
import traceback

# yt-dlpの内部ログを捕捉するためのカスタムロガークラス
class YtdlpLogger:
    def debug(self, msg):
        # デバッグメッセージは非常に多いため、ここでは無視します
        pass

    def info(self, msg):
        print(f"[yt-dlp info] {msg}")

    def warning(self, msg):
        print(f"[yt-dlp warning] {msg}")

    def error(self, msg):
        print(f"[yt-dlp error] {msg}")

class Downloader:
    def __init__(self, output_path=".", progress_callback=None):
        self.output_path = output_path
        self.progress_callback = progress_callback

    def download(self, url):
        print("--- downloader.py: download function started ---")
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4',
            'outtmpl': os.path.join(self.output_path, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'noplaylist': True,
            'progress_hooks': [self._download_progress_hook],
            'logger': YtdlpLogger(),  # カスタムロガーを設定
            'verbose': True,         # 詳細ログを有効化
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print("--- Calling ydl.extract_info() ---")
                info_dict = ydl.extract_info(url, download=True)
                
                # extract_infoがNoneを返した場合のチェック
                if info_dict is None:
                    print("[downloader error] ydl.extract_info() returned None. Download may have been blocked or failed.")
                    if self.progress_callback:
                        self.progress_callback(status="error", message="ダウンロード情報の取得に失敗しました。URLが正しいか、動画が利用可能か確認してください。")
                    return None, None

                filepath = ydl.prepare_filename(info_dict)
                video_title = info_dict.get('title', 'untitled')
                
                print(f"--- Download process finished. Expected file at: {filepath} ---")

                if os.path.exists(filepath):
                    print(f"--- File confirmed to exist. ---")
                    return filepath, video_title
                else:
                    # ファイルが存在しない場合のエラーハンドリング
                    print(f"[downloader error] File not found at the expected path after download.")
                    if self.progress_callback:
                        self.progress_callback(status="error", message="ダウンロードは完了しましたが、ファイルの保存に失敗しました。")
                    return None, None

        except Exception as e:
            print(f"[downloader error] An exception occurred: {e}")
            print(traceback.format_exc()) # スタックトレースを詳細に出力
            if self.progress_callback:
                self.progress_callback(status="error", message=f"予期せぬエラーが発生しました: {e}")
            return None, None
        finally:
            print("--- downloader.py: download function finished ---")

    def _download_progress_hook(self, d):
        if self.progress_callback:
            if d['status'] == 'downloading':
                total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded_bytes = d.get('downloaded_bytes', 0)
                if total_bytes > 0:
                    progress = downloaded_bytes / total_bytes
                    self.progress_callback(status="downloading", progress=progress, message=f"ダウンロード中: {d['_percent_str']}")
            elif d['status'] == 'finished':
                self.progress_callback(status="finished", progress=1.0, message=f"ダウンロード完了: {d['filename']}")
