import streamlit as st
import json
import pandas as pd
# getchat.py からチャット取得用の関数を呼び出し
from getchat import download_youtube_chat_alt

# ステップ5: ページのデザインやタイトルを整える
st.set_page_config(page_title="YouTubeコメント分析アプリ", layout="wide", page_icon="📊")
st.title("📊 YouTube 配信コメント盛り上がり度グラフ")

# --- ステップ1: サイドバーでのURL入力＆データ取得 ---
st.sidebar.header("🔗 動画の指定")
video_url = st.sidebar.text_input("YouTubeのURLを入力してEnterを押してください", value="")

if video_url:
    with st.spinner("チャットデータを取得中...（数分かかる場合があります）"):
        try:
            download_youtube_chat_alt(video_url)
            st.sidebar.success("データの取得が完了しました！")
        except Exception as e:
            st.sidebar.error(f"エラーが発生しました: {e}")
            st.stop()

# ステップ5: ファイルが無いときのエラー対策
try:
    with open('chat_results.json', 'r', encoding='utf-8') as f:
        chat_list = json.load(f)
    df = pd.DataFrame(chat_list)
except FileNotFoundError:
    st.info("💡 左側のサイドバーにYouTubeのURLを入力すると、分析がスタートします！")
    st.stop()

if df.empty:
    st.warning("チャットデータが空っぽです。")
    st.stop()

# --- ステップ2 & 3: データの集計とグラフ表示 ---
st.sidebar.header("📊 グラフの設定")
interval = st.sidebar.selectbox(
    "集計する時間の単位を選んでください",
    ["1分毎", "5分毎", "10分毎"]
)

st.metric(label="総コメント数", value=f"{len(df)} 件")

if interval == "1分毎":
    df['time_group'] = df['time_in_seconds'] // 60
elif interval == "5分毎":
    df['time_group'] = (df['time_in_seconds'] // 60) // 5 * 5
else:
    df['time_group'] = (df['time_in_seconds'] // 60) // 10 * 10

# ✨【デザイン変更】軸のラベルが日本語で表示されるように、データ自体の名前を書き換えます
chart_data = df.groupby('time_group').size().reset_index(name='コメント件数 （密度）')
chart_data = chart_data.rename(columns={'time_group': '経過時間 （分）'})
chart_data = chart_data.set_index('経過時間 （分）')

st.subheader(f"📈 コメント数の推移 （{interval}）")

# ✨【デザイン変更】グラフのすぐ上に、軸の意味を説明するガイドを追加
st.caption("💡 縦軸：その時間帯に書き込まれたコメントの件数（山が高いほど高密度） ／ 横軸：動画が始まってからの経過時間（分）")

# ✨【デザイン変更】密度の詰まり具合が直感的にわかる「面グラフ（area_chart）」を採用
st.line_chart(chart_data)

# --- ✨ステップ4: 検索機能の追加 ＆ YouTubeリンク生成 ---
st.markdown("---")
st.subheader("🔍 コメント検索 ＆ YouTubeシーンジャンプ")
st.caption("盛り上がった原因の言葉（例：「草」「おめ」「えええ」など）で検索して、その瞬間の動画へ飛べます。")

search_keyword = st.text_input("検索したいキーワードを入力してください")

if search_keyword:
    filtered_df = df[df['message'].str.contains(search_keyword, case=False, na=False)]
    st.write(f"「{search_keyword}」が見つかったコメント: **{len(filtered_df)} 件**")
    
    if not filtered_df.empty:
        base_url = video_url.split('&')[0] if video_url else None
        
        if not base_url:
            st.warning("⚠️ 動画へのジャンプリンクを有効にするには、左側のサイドバーにも同じ動画のURL入力をしてください。")
        
        for idx, row in filtered_df.iterrows():
            col1, col2, col3 = st.columns([1, 4, 2])
            with col1:
                st.write(f"⏱️ `{row['time_text']}`")
            with col2:
                st.write(row['message'])
            with col3:
                if base_url:
                    jump_url = f"{base_url}&t={row['time_in_seconds']}s"
                    st.markdown(f"[🎬 このシーンを見る]({jump_url})")
    else:
        st.info("該当するコメントが見つかりませんでした。")

# 補足：全データ一覧
st.markdown("---")
st.subheader("💬 コメント一覧データ（全件）")
st.dataframe(df[['time_text', 'message']], use_container_width=True)