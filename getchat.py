import subprocess
import json
import os

def download_youtube_chat_alt(video_url):
    print("画面表示時間を解析してチャットデータを取得中...")
    
    output_json = "temp_chat"
    command = [
        "yt-dlp",
        "--skip-download",
        "--write-sub",
        "--sub-langs", "live_chat",
        "-o", output_json,
        video_url
    ]
    
    try:
        subprocess.run(command, check=True)
        expected_file = "temp_chat.live_chat.json"
        
        if os.path.exists(expected_file):
            chat_list = []
            
            with open(expected_file, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        replay_actions = data.get("replayChatItemAction", {}).get("actions", [])
                        for action in replay_actions:
                            item = action.get("addChatItemAction", {}).get("item", {})
                            msg_render = item.get("liveChatTextMessageRenderer")
                            
                            if msg_render:
                                # 【超重要】画面に表示されている時間テキスト（例: "0:48", "1:23:45"）を最優先で取得
                                time_str = msg_render.get("timestampText", {}).get("simpleText")
                                
                                seconds = 0
                                time_text = "00:00:00"
                                
                                if time_str:
                                    # "0:48" や "1:05:20" をバラバラにして秒数を計算する
                                    parts = time_str.split(":")
                                    if len(parts) == 2:  # 分:秒 の場合 (例 "0:48")
                                        minutes = int(parts[0])
                                        secs = int(parts[1])
                                        seconds = minutes * 60 + secs
                                        hours = minutes // 60
                                        time_text = f"{hours:02d}:{minutes%60:02d}:{secs:02d}"
                                    elif len(parts) == 3:  # 時:分:秒 の場合 (例 "1:05:20")
                                        hours = int(parts[0])
                                        minutes = int(parts[1])
                                        secs = int(parts[2])
                                        seconds = hours * 3600 + minutes * 60 + secs
                                        time_text = f"{hours:02d}:{minutes:02d}:{secs:02d}"
                                else:
                                    # 万が一テキストが無かった場合のバックアップ（従来の計算）
                                    offset_msec = data.get("videoOffsetTimeMsec", 0)
                                    seconds = int(offset_msec) // 1000
                                    minutes = seconds // 60
                                    hours = minutes // 60
                                    time_text = f"{hours:02d}:{minutes%60:02d}:{seconds%60:02d}"
                                
                                runs = msg_render.get("message", {}).get("runs", [])
                                message_text = "".join([run.get("text", "") for run in runs])
                                
                                chat_list.append({
                                    "time_in_seconds": seconds,
                                    "time_text": time_text,
                                    "message": message_text
                                })
                                print(f"[{time_text}] {message_text}")
                    except Exception as e:
                        continue
            
            with open("chat_results.json", "w", encoding="utf-8") as f:
                json.dump(chat_list, f, ensure_ascii=False, indent=4)
                
            if os.path.exists(expected_file):
                os.remove(expected_file)
                
            print("\n【成功】保存が完了しました！ 'chat_results.json' を確認してください。")
        else:
            print("チャットデータが見つかりませんでした。")
            
    except subprocess.CalledProcessError as e:
        print(f"エラーが発生しました（yt-dlpの実行失敗）: {e}")

if __name__ == "__main__":
    video_url = input("YouTubeのアーカイブURLを入力してください: ")
    download_youtube_chat_alt(video_url)

# 既存のコードの一番最後、download_youtube_chat_alt(video_url) のすぐ下に追加
import os
os.system(f'explorer {os.getcwd()}') # Windowsのフォルダ（エクスプローラー）を自動で開く魔法のコード