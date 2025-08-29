# AI Dubbing Video Creator

AI Dubbing Video Creatorは、YouTube動画のURLを入力するだけで、自動で多言語の吹き替え動画を生成するデスクトップアプリケーションです。

## 主な機能

- **動画のダウンロード**: 指定したYouTubeのURLから動画をダウンロードします。
- **文字起こし**: [Whisper](https://github.com/openai/whisper) を利用して、動画の音声を高精度に文字起こしします。
- **多言語翻訳**: DeepL, Gemini, OpenAI, Groq といった複数の翻訳APIをサポートし、文字起こしされたテキストを指定した言語に自動で翻訳します。
- **AI音声合成**: [VOICEVOX CORE](https://voicevox.hiroshiba.jp/) を使って、翻訳されたテキストから自然なナレーション音声を生成します。
- **話速の自動調整**: 元の動画の長さに合わせて、ナレーションの再生速度を自動で調整し、自然な尺の吹き替え動画を作成します。
- **動画の結合**: 元の動画の映像と、生成されたナレーション音声を結合し、吹き替え版の動画ファイルを作成します。

## 必要なもの

本アプリケーションを実行するには、以下のツールが事前にインストールされている必要があります。

- **Python**: 3.10+ (**Python 3.11** を推奨)
- **FFmpeg**: 動画・音声の処理に使用します。システムにインストールし、環境変数にパスを通してください。
- **VOICEVOX CORE**: 音声合成エンジンです。事前に起動し、APIサーバーが待機している状態にしてください。

## インストールとセットアップ

1.  **リポジトリをクローンします。**
    ```bash
    git clone <repository-url>
    cd VDTGemini
    ```

2.  **Pythonの仮想環境を作成し、有効化します。**
    安定動作のため、Python 3.11の使用を推奨します。
    ```bash
    # Python 3.11を指定して仮想環境を作成 (Windowsの場合)
    py -3.11 -m venv venv
    
    # 仮想環境を有効化 (Windowsの場合)
    venv\Scripts\activate
    ```

3.  **必要なライブラリをインストールします。**
    ```bash
    pip install -r requirements.txt
    ```

## 使い方

1.  **VOICEVOX COREを起動します。**
    エンジンが `http://127.0.0.1:50021` でリクエストを待機している状態にしてください。

2.  **アプリケーションを起動します。**
    ```bash
    python main.py
    ```

3.  **GUI画面で操作します。**
    - **YouTube URL**: 吹き替えたい動画のURLを入力します。
    - **翻訳と音声 (タブ)**:
        - **翻訳API**: 使用する翻訳API（DeepL, Gemini, OpenAI, Groq）を選択します。選択したAPIに応じて、左サイドバーに対応するAPIキーの入力欄が表示されます。
        - **キャラクター**: ナレーションに使用するVOICEVOXのキャラクターを選択します。
        - **文字起こしモデル**: Whisperのモデルサイズを選択します（`medium`が高精度ですが、処理に時間がかかります）。
        - **話速を自動調整する**: チェックを入れると、元の動画の長さに合わせてナレーションの速度が自動で調整されます。チェックを外すと、下のスライダーで手動設定できます。
    - **出力 (タブ)**:
        - **保存先**: 生成された動画ファイルの保存場所を指定します。
    - **生成開始**: ボタンをクリックすると、処理が開始されます。

## 技術スタック

- **言語**: Python 3.11
- **GUI**: CustomTkinter
- **動画/音声**: yt-dlp, ffmpeg-python, FFmpeg
- **文字起こし**: openai-whisper
- **翻訳**: deepl, openai, groq, google-generativeai
- **音声合成**: VOICEVOX CORE
- **HTTPクライアント**: requests

## ライセンス

このプロジェクトは [MIT License](LICENSE) のもとで公開されています。