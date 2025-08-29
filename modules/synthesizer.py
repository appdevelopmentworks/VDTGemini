import requests
import json
import os

class Synthesizer:
    def __init__(self, api_url="http://127.0.0.1:50021"):
        self.api_url = api_url

    def synthesize(self, text, speaker_id, output_audio_path, speed=1.0, pitch=0.0):
        # テキストを音声クエリに変換
        params = {'text': text, 'speaker': speaker_id}
        try:
            response = requests.post(f'{self.api_url}/audio_query', params=params)
            response.raise_for_status()
            audio_query = response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting audio query from VOICEVOX CORE: {e}")
            return None

        # パラメータを上書き
        audio_query['speedScale'] = speed
        audio_query['pitchScale'] = pitch

        # 音声クエリから音声を合成
        try:
            response = requests.post(f'{self.api_url}/synthesis', params={'speaker': speaker_id}, json=audio_query)
            response.raise_for_status()
            with open(output_audio_path, 'wb') as f:
                f.write(response.content)
            return output_audio_path
        except requests.exceptions.RequestException as e:
            print(f"Error synthesizing audio with VOICEVOX CORE: {e}")
            return None

    def calculate_audio_length(self, text, speaker_id):
        """
        指定されたテキストと話者IDで音声合成した場合の音声長を計算する。
        話速は1.0倍速として計算する。
        """
        params = {
            "text": text,
            "speaker": speaker_id,
        }
        try:
            res_query = requests.post(f"{self.api_url}/audio_query", params=params, timeout=20)
            res_query.raise_for_status()
            audio_query_data = res_query.json()

            # speedScaleを1.0に設定して長さを計算
            audio_query_data["speedScale"] = 1.0
            
            total_duration = 0.0
            for phrase in audio_query_data.get("accent_phrases", []):
                for mora in phrase.get("moras", []):
                    total_duration += mora.get("vowel_length", 0.0)
                    if mora.get("consonant_length") is not None:
                        total_duration += mora.get("consonant_length", 0.0)
            
            # 無音区間を考慮
            total_duration += audio_query_data.get("prePhonemeLength", 0.0)
            total_duration += audio_query_data.get("postPhonemeLength", 0.0)

            return total_duration

        except requests.exceptions.RequestException as e:
            print(f"Error calculating audio length: {e}")
            return None
        except Exception as e:
            print(f"An unexpected error occurred during audio length calculation: {e}")
            return None

    def get_speakers(self):
        """利用可能な話者情報を取得する。成功時は(speakers, None)、失敗時は(None, error_message)を返す。"""
        try:
            response = requests.get(f'{self.api_url}/speakers')
            response.raise_for_status()
            return response.json(), None
        except requests.exceptions.ConnectionError:
            return None, "VOICEVOX COREが起動していないか、URLが正しくありません。"
        except requests.exceptions.RequestException as e:
            return None, f"VOICEVOXからの話者リスト取得中にエラーが発生しました: {e}"