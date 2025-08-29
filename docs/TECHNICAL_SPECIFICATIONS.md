# 技術仕様書: AI Dubbing Video Creator

## 1. 概要
本ドキュメントは、「AI Dubbing Video Creator」の技術的な仕様、アーキテクチャ、および実装方針を定義する。

## 2. システムアーキテクチャ
本アプリケーションは、Pythonを主軸としたクライアントサイドのデスクトップアプリケーションとして設計する。アーキテクチャは以下の3層で構成される。

- **UI層 (Presentation Layer)**: ユーザーインターフェースを担当。`CustomTkinter`を用いて構築する。ユーザーからの入力を受け付け、ビジネスロジック層に進捗表示を要求する。
- **ビジネスロジック層 (Business Logic Layer)**: アプリケーションの中核ロジックを担当。UIからの指示に基づき、各処理モジュールを適切な順序で呼び出し、全体のワークフローを管理する。
- **サービス連携層 (Service Integration Layer)**: 各種外部ツールやAPIとの通信を担当する独立したモジュール群。



## 3. 技術スタック
- **プログラミング言語**: Python 3.10+
- **GUIフレームワーク**: CustomTkinter
- **動画ダウンロード**: yt-dlp
- **動画・音声処理**: MoviePy (内部でFFmpegを利用)
- **文字起こし**: openai-whisper (ローカルモデル)
- **翻訳**:
  - Google翻訳: `googletrans` (非公式ライブラリ)
  - DeepL: `deepl` (公式ライブラリ)
- **音声合成**: VOICEVOX CORE (ローカルHTTPサーバー経由)
- **HTTPクライアント**: `requests`
- **パッケージング**: PyInstaller

## 4. 処理フロー詳細
1.  **[Init]**: UIから入力値（URL, 各種設定）を受け取る。入力値のバリデーションチェックを行う。
2.  **[Download]**: `yt-dlp`モジュールを呼び出し、映像(video-only)と音声(audio-only)を一時作業ディレクトリにダウンロードする。
3.  **[Transcribe]**: `whisper`モジュールを呼び出し、ダウンロードした音声をテキストに変換する。結果を`.md`ファイルとして出力する。
4.  **[Translate]**: `translator`モジュールを呼び出し、ユーザーが選択したAPI（Google or DeepL）で文字起こしテキストを翻訳する。結果を`.md`ファイルとして出力する。
5.  **[Synthesize]**: `voicevox`モジュールを呼び出し、翻訳テキストをVOICEVOX COREのAPI (`/audio_query`, `/synthesis`) に送信して音声ファイル（.wav）を生成する。生成した音声ファイルを`.mp3`に変換し、成果物として出力する。
6.  **[Merge]**: `moviepy`モジュールを呼び出し、ダウンロードした映像ファイルと生成した吹き替え音声ファイル（.mp3）を結合し、最終的な`.mp4`動画を生成・出力する。
7.  **[Cleanup]**: 一時作業ディレクトリを削除し、処理を終了する。

## 5. モジュール設計
プロジェクトの保守性を高めるため、機能ごとにPythonファイルを分割する。

/project-root
│
├── main.py             # アプリケーションのエントリーポイント
├── app_ui.py           # GUIのレイアウトとイベント処理
├── core_logic.py       # 全体の処理フローを管理するメインロジック
├── settings_manager.py # 設定の読み書き
│
├── /modules
│   ├── downloader.py       # yt-dlpのラッパー
│   ├── transcriber.py      # Whisperのラッパー
│   ├── translator.py       # 翻訳APIのラッパー
│   ├── synthesizer.py      # VOICEVOX CORE APIクライアント
│   └── video_processor.py  # MoviePyのラッパー
│
└── /docs
├── REQUIREMENTS.md
└── TECHNICAL_SPECIFICATIONS.md


## 6. 外部インターフェース仕様

### 6.1. VOICEVOX CORE API
- **前提条件**: ユーザーが事前にVOICEVOX COREを起動していること。
- **接続先**: `http://127.0.0.1:50021` (デフォルト)
- **利用エンドポイント**:
  - `GET /speakers`: 利用可能な話者IDと名前のリストを取得。
  - `POST /audio_query`: テキストから音声合成用のクエリを生成。
    - `speaker`: 話者ID
    - `text`: 読み上げるテキスト
  - `POST /synthesis`: 生成したクエリから音声データ(.wav)を生成。

## 7. エラーハンドリング
- **URL不正**: `yt-dlp`の例外を捕捉し、「無効なURLです」とUIに通知。
- **VOICEVOX未起動**: APIへの接続時に`requests.exceptions.ConnectionError`を捕捉し、「VOICEVOXが起動していません」とUIに通知。
- **FFmpeg未インストール**: `moviepy`の初期化時または実行時の例外を捕捉し、「FFmpegがインストールされていないか、パスが通っていません」とUIに通知。
- **その他**: すべての処理は`try-except`ブロックで囲み、予期せぬエラーが発生した場合はエラー内容をログファイルに出力し、UIには汎用的なエラーメッセージを表示する。
