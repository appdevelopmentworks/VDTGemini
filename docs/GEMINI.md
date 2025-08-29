# GEMINI.md: 開発者向けガイド

## 1. プロジェクト概要

本プロジェクト「AI Dubbing Video Creator」は、YouTube動画のURLから自動で多言語の吹き替え動画を生成するデスクトップアプリケーションです。動画のダウンロード、文字起こし、翻訳、音声合成、動画結合までの一連の処理を自動化します。

## 2. アーキテクチャ

アプリケーションは以下の3層アーキテクチャで構成されています。

- **UI層 (Presentation Layer)**: `CustomTkinter` を使用したユーザーインターフェース。
- **ビジネスロジック層 (Business Logic Layer)**: `core_logic.py` を中心とした、アプリケーションのワークフロー管理。
- **サービス連携層 (Service Integration Layer)**: 外部APIやツール（yt-dlp, Whisper, VOICEVOXなど）との連携モジュール群。

## 3. 技術スタック

- **言語**: Python 3.10+
- **GUI**: CustomTkinter
- **動画/音声**: yt-dlp, MoviePy, FFmpeg
- **文字起こし**: openai-whisper
- **翻訳**: googletrans, deepl
- **音声合成**: VOICEVOX CORE
- **HTTPクライアント**: requests
- **パッケージング**: PyInstaller

## 4. プロジェクト構造

```
/project-root
│
├── main.py             # エントリーポイント
├── app_ui.py           # GUIレイアウト
├── core_logic.py       # メインロジック
├── settings_manager.py # 設定管理
│
└── /modules
    ├── downloader.py       # 動画ダウンロード
    ├── transcriber.py      # 文字起こし
    ├── translator.py       # 翻訳
    ├── synthesizer.py      # 音声合成
    └── video_processor.py  # 動画処理
```

## 5. 開発環境のセットアップ

開発を開始するには、以下の手順に従ってください。

### 5.1. 前提条件

以下のツールがインストールされ、PATHが通っていることを確認してください。

- **Python 3.10以上**
- **FFmpeg**: 動画・音声処理に必要です。
- **VOICEVOX CORE**: 音声合成のために、事前に起動しておく必要があります。

### 5.2. Python環境の構築

1.  **リポジトリのクローン**:
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **仮想環境の作成と有効化**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windowsの場合は `venv\Scripts\activate`
    ```

3.  **依存関係のインストール**:
    プロジェクトルートに `requirements.txt` を作成し、以下の内容を記述します。

    ```txt
    customtkinter
    yt-dlp
    moviepy
    openai-whisper
    googletrans==4.0.0-rc1
    deepl
    requests
    pyinstaller
    ```

    その後、以下のコマンドでインストールします。
    ```bash
    pip install -r requirements.txt
    ```

## 6. アプリケーションの実行

1.  **VOICEVOX COREの起動**:
    VOICEVOX COREを起動し、APIサーバーが `http://127.0.0.1:50021` で待機している状態にしてください。

2.  **メインスクリプトの実行**:
    ```bash
    python main.py
    ```

## 7. 開発ガイドライン

- **モジュール性**: 機能は `modules` ディレクトリ内に適切に分割してください。
- **エラーハンドリング**: 外部APIやファイルのI/Oでは、必ず例外処理を実装してください。
- **設定管理**: ユーザー設定（APIキーなど）は `settings_manager.py` を介して管理し、直接コードに記述しないでください。
- **コードフォーマット**: `black` や `flake8` などのリンター/フォーマッターを使用して、コードの一貫性を保つことを推奨します。
