import os

import streamlit as st
from dotenv import load_dotenv

from writing_tools import WritingTools

load_dotenv()

st.set_page_config(
    page_title="AI Writing Tool",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    [data-testid="stSidebar"] { min-width: 220px; max-width: 260px; }
    .stTextArea textarea { font-size: 14px; }
    .result-area textarea { background-color: #fafafa; }
</style>
""",
    unsafe_allow_html=True,
)

# ── サイドバー ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✍️ AI Writing Tool")
    st.caption("執筆をAIがまるごとサポート")
    st.divider()

    api_key = st.text_input(
        "🔑 Gemini API Key",
        value=os.getenv("GEMINI_API_KEY", ""),
        type="password",
        placeholder="AIza...",
        help=".env ファイルに GEMINI_API_KEY=... を設定しておくこともできます",
    )
    if api_key:
        st.success("APIキー設定済み", icon="✅")
    else:
        st.warning("APIキーを入力してください", icon="⚠️")

    st.divider()

    page = st.radio(
        "機能を選択",
        [
            "📝 Note記事作成",
            "𝕏 X投稿作成",
            "✨ 文章リライト",
            "💡 タイトル生成",
            "#️⃣ ハッシュタグ生成",
            "📋 文章要約",
        ],
    )

    st.divider()
    st.caption("Powered by Google Gemini")

# ── APIキー未入力 ────────────────────────────────────────────────────────────
if not api_key:
    st.info("👈 サイドバーに Gemini API キーを入力して開始してください")
    st.markdown(
        """
### はじめかた
1. [Google AI Studio](https://aistudio.google.com/) で無料の API キーを取得
2. サイドバーにキーを貼り付け
3. 使いたい機能をサイドバーから選択

### 機能一覧
| 機能 | 概要 |
|---|---|
| 📝 Note記事作成 | テーマを入力するだけで構成から本文まで一括生成 |
| 𝕏 X投稿作成 | 通常ツイート3パターン or スレッド形式を生成 |
| ✨ 文章リライト | 既存の文章を指定方向に改善・書き直し |
| 💡 タイトル生成 | キーワードからクリックしたくなるタイトルを複数案 |
| #️⃣ ハッシュタグ生成 | コンテンツに合ったハッシュタグを大衆・ニッチ別に提案 |
| 📋 文章要約 | 長文を指定文字数・スタイルで要約 |
"""
    )
    st.stop()

# ── WritingTools 初期化 ──────────────────────────────────────────────────────
@st.cache_resource
def get_tools(key: str) -> WritingTools:
    return WritingTools(key)

try:
    tools = get_tools(api_key)
except Exception as e:
    st.error(f"API キーの設定に失敗しました: {e}")
    st.stop()


def download_and_clear(key: str, filename: str):
    col_dl, col_clr = st.columns(2)
    with col_dl:
        st.download_button(
            "📥 テキストをダウンロード",
            data=st.session_state[key],
            file_name=filename,
            mime="text/plain",
            use_container_width=True,
        )
    with col_clr:
        if st.button("🗑️ クリア", key=f"clear_{key}", use_container_width=True):
            del st.session_state[key]
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════
# 📝  Note 記事作成
# ════════════════════════════════════════════════════════════════════════════
if page == "📝 Note記事作成":
    st.title("📝 Note記事作成")
    st.caption("テーマを入力するだけで、構成から本文・タグまで一括生成します")

    left, right = st.columns([1, 1], gap="large")

    with left:
        topic = st.text_area(
            "テーマ・トピック *",
            placeholder="例：副業でフリーランスエンジニアを始める方法",
            height=100,
        )
        target_audience = st.text_input(
            "ターゲット読者",
            placeholder="例：副業を始めたい20〜30代の会社員",
            value="一般的な読者",
        )
        c1, c2 = st.columns(2)
        with c1:
            style = st.selectbox(
                "文章スタイル",
                ["解説・ハウツー系", "体験談・エッセイ系", "まとめ・リスト系", "考察・意見系", "インタビュー風"],
            )
        with c2:
            word_count = st.selectbox(
                "目標文字数",
                [1000, 2000, 3000, 5000],
                index=1,
                format_func=lambda x: f"{x:,}文字",
            )
        additional_notes = st.text_area(
            "補足・要望（任意）",
            placeholder="例：具体的な数字を入れてほしい、SEOを意識してほしい など",
            height=80,
        )
        if st.button("🚀 記事を生成する", type="primary", use_container_width=True):
            if not topic.strip():
                st.warning("テーマを入力してください")
            else:
                with st.spinner("記事を生成中...（30秒ほどかかる場合があります）"):
                    try:
                        st.session_state.note_result = tools.generate_note_article(
                            topic, target_audience, style, word_count, additional_notes
                        )
                    except Exception as e:
                        st.error(f"エラーが発生しました: {e}")

    with right:
        st.markdown("#### 生成結果")
        if "note_result" in st.session_state:
            st.text_area(
                "生成結果",
                value=st.session_state.note_result,
                height=520,
                label_visibility="collapsed",
            )
            download_and_clear("note_result", "note_article.txt")
        else:
            st.info("左側の設定を入力して「記事を生成する」をクリックしてください")


# ════════════════════════════════════════════════════════════════════════════
# 𝕏  X 投稿作成
# ════════════════════════════════════════════════════════════════════════════
elif page == "𝕏 X投稿作成":
    st.title("𝕏 X投稿作成")
    st.caption("バリエーション3パターン、またはスレッド形式で投稿文を生成します")

    left, right = st.columns([1, 1], gap="large")

    with left:
        content = st.text_area(
            "伝えたい内容・ネタ *",
            placeholder="例：朝活を3ヶ月続けた結果、生産性が2倍になった体験を共有したい",
            height=150,
        )
        tone = st.selectbox(
            "トーン・雰囲気",
            [
                "カジュアル・親しみやすい",
                "プロフェッショナル・信頼感",
                "ユーモラス・面白い",
                "感情的・共感型",
                "教育的・情報提供型",
            ],
        )
        c1, c2 = st.columns(2)
        with c1:
            include_hashtags = st.toggle("ハッシュタグを含める", value=True)
        with c2:
            is_thread = st.toggle("スレッド形式", value=False)

        thread_count = 3
        if is_thread:
            thread_count = st.slider("スレッド数", min_value=2, max_value=10, value=3)

        if st.button("🚀 投稿文を生成する", type="primary", use_container_width=True):
            if not content.strip():
                st.warning("伝えたい内容を入力してください")
            else:
                with st.spinner("投稿文を生成中..."):
                    try:
                        st.session_state.x_result = tools.generate_x_post(
                            content, tone, include_hashtags, is_thread, thread_count
                        )
                    except Exception as e:
                        st.error(f"エラーが発生しました: {e}")

    with right:
        st.markdown("#### 生成結果")
        if "x_result" in st.session_state:
            st.text_area(
                "生成結果",
                value=st.session_state.x_result,
                height=440,
                label_visibility="collapsed",
            )
            download_and_clear("x_result", "x_post.txt")
        else:
            st.info("左側の設定を入力して「投稿文を生成する」をクリックしてください")


# ════════════════════════════════════════════════════════════════════════════
# ✨  文章リライト
# ════════════════════════════════════════════════════════════════════════════
elif page == "✨ 文章リライト":
    st.title("✨ 文章リライト")
    st.caption("既存の文章を指定した方向性で改善・書き直しします")

    left, right = st.columns([1, 1], gap="large")

    with left:
        original_text = st.text_area(
            "元のテキスト *",
            placeholder="リライトしたい文章をここに貼り付けてください",
            height=250,
        )
        c1, c2 = st.columns(2)
        with c1:
            direction = st.selectbox(
                "リライトの方向性",
                [
                    "読みやすく・わかりやすく",
                    "よりフォーマルに",
                    "よりカジュアルに",
                    "より簡潔に（文字数削減）",
                    "より詳しく（内容を肉付け）",
                    "SEOを意識した構成に",
                    "感情に訴えかける文体に",
                ],
            )
        with c2:
            target_platform = st.selectbox(
                "対象プラットフォーム",
                ["note", "X（Twitter）", "ブログ", "LinkedIn", "メルマガ・メール"],
            )

        if st.button("✨ リライトする", type="primary", use_container_width=True):
            if not original_text.strip():
                st.warning("リライトしたいテキストを入力してください")
            else:
                with st.spinner("リライト中..."):
                    try:
                        st.session_state.rewrite_result = tools.rewrite_text(
                            original_text, direction, target_platform
                        )
                    except Exception as e:
                        st.error(f"エラーが発生しました: {e}")

    with right:
        st.markdown("#### 生成結果")
        if "rewrite_result" in st.session_state:
            st.text_area(
                "生成結果",
                value=st.session_state.rewrite_result,
                height=440,
                label_visibility="collapsed",
            )
            download_and_clear("rewrite_result", "rewritten_text.txt")
        else:
            st.info("左側にテキストを入力して「リライトする」をクリックしてください")


# ════════════════════════════════════════════════════════════════════════════
# 💡  タイトル生成
# ════════════════════════════════════════════════════════════════════════════
elif page == "💡 タイトル生成":
    st.title("💡 タイトル生成")
    st.caption("キーワードからクリックしたくなるタイトル案を複数生成します")

    left, right = st.columns([1, 1], gap="large")

    with left:
        keywords = st.text_area(
            "キーワード・テーマ *",
            placeholder="例：Python 自動化 業務効率化 初心者",
            height=120,
        )
        c1, c2 = st.columns(2)
        with c1:
            platform = st.selectbox(
                "プラットフォーム",
                ["note", "X（Twitter）", "ブログ（SEO重視）", "YouTube", "LinkedIn"],
            )
        with c2:
            count = st.slider("提案数", min_value=5, max_value=20, value=10)

        if st.button("💡 タイトルを生成する", type="primary", use_container_width=True):
            if not keywords.strip():
                st.warning("キーワードを入力してください")
            else:
                with st.spinner("タイトルを生成中..."):
                    try:
                        st.session_state.title_result = tools.generate_titles(
                            keywords, platform, count
                        )
                    except Exception as e:
                        st.error(f"エラーが発生しました: {e}")

    with right:
        st.markdown("#### 生成結果")
        if "title_result" in st.session_state:
            st.text_area(
                "生成結果",
                value=st.session_state.title_result,
                height=440,
                label_visibility="collapsed",
            )
            download_and_clear("title_result", "titles.txt")
        else:
            st.info("左側にキーワードを入力して「タイトルを生成する」をクリックしてください")


# ════════════════════════════════════════════════════════════════════════════
# #️⃣  ハッシュタグ生成
# ════════════════════════════════════════════════════════════════════════════
elif page == "#️⃣ ハッシュタグ生成":
    st.title("#️⃣ ハッシュタグ生成")
    st.caption("コンテンツに合ったハッシュタグを大衆向け・ニッチ向けに分けて提案します")

    left, right = st.columns([1, 1], gap="large")

    with left:
        content = st.text_area(
            "コンテンツの内容 *",
            placeholder="例：Pythonを使って業務を自動化した体験記。RPAとの比較も含む。",
            height=200,
        )
        c1, c2 = st.columns(2)
        with c1:
            platform = st.selectbox(
                "プラットフォーム",
                ["X（Twitter）", "Instagram", "note", "LinkedIn"],
            )
        with c2:
            count = st.slider("提案数", min_value=10, max_value=30, value=15)

        if st.button("#️⃣ ハッシュタグを生成する", type="primary", use_container_width=True):
            if not content.strip():
                st.warning("コンテンツの内容を入力してください")
            else:
                with st.spinner("ハッシュタグを生成中..."):
                    try:
                        st.session_state.hashtag_result = tools.generate_hashtags(
                            content, platform, count
                        )
                    except Exception as e:
                        st.error(f"エラーが発生しました: {e}")

    with right:
        st.markdown("#### 生成結果")
        if "hashtag_result" in st.session_state:
            st.text_area(
                "生成結果",
                value=st.session_state.hashtag_result,
                height=440,
                label_visibility="collapsed",
            )
            download_and_clear("hashtag_result", "hashtags.txt")
        else:
            st.info("左側にコンテンツ内容を入力して「ハッシュタグを生成する」をクリックしてください")


# ════════════════════════════════════════════════════════════════════════════
# 📋  文章要約
# ════════════════════════════════════════════════════════════════════════════
elif page == "📋 文章要約":
    st.title("📋 文章要約")
    st.caption("長い文章を指定した文字数・スタイルでコンパクトに要約します")

    left, right = st.columns([1, 1], gap="large")

    with left:
        text_to_summarize = st.text_area(
            "要約したいテキスト *",
            placeholder="要約したい長文をここに貼り付けてください",
            height=280,
        )
        c1, c2 = st.columns(2)
        with c1:
            max_length = st.selectbox(
                "目標文字数",
                [100, 200, 300, 500],
                index=1,
                format_func=lambda x: f"{x}文字以内",
            )
        with c2:
            summary_style = st.selectbox(
                "要約スタイル",
                [
                    "箇条書き（ポイント整理）",
                    "流れるような文章",
                    "一文要約",
                    "ビジネス向け簡潔な文体",
                ],
            )

        if st.button("📋 要約する", type="primary", use_container_width=True):
            if not text_to_summarize.strip():
                st.warning("要約したいテキストを入力してください")
            else:
                with st.spinner("要約中..."):
                    try:
                        st.session_state.summary_result = tools.generate_summary(
                            text_to_summarize, max_length, summary_style
                        )
                    except Exception as e:
                        st.error(f"エラーが発生しました: {e}")

    with right:
        st.markdown("#### 生成結果")
        if "summary_result" in st.session_state:
            st.text_area(
                "生成結果",
                value=st.session_state.summary_result,
                height=440,
                label_visibility="collapsed",
            )
            download_and_clear("summary_result", "summary.txt")
        else:
            st.info("左側にテキストを入力して「要約する」をクリックしてください")
