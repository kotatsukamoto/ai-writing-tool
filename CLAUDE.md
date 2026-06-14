# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 起動コマンド

```bash
# 初回セットアップ
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# アプリ起動
source .venv/bin/activate
streamlit run app.py
```

APIキーは `.env` ファイルに `GEMINI_API_KEY=AIza...` として設定するか、アプリのサイドバーから直接入力する。

## アーキテクチャ

2ファイル構成。ロジックとUIが完全に分離されている。

### `writing_tools.py` — AI ロジック層

`WritingTools` クラスが Gemini API をラップする。`__init__` で `genai.configure` と `GenerativeModel("gemini-2.5-flash")` を初期化し、すべてのメソッドは `_generate(prompt)` を経由して API を呼ぶ。

| メソッド | 用途 |
|---|---|
| `generate_note_article` | Note記事（タイトル〜まとめ＋タグ提案） |
| `generate_x_post` | Xツイート3パターン or スレッド形式 |
| `rewrite_text` | リライト＋改善ポイント説明 |
| `generate_titles` | タイトル案（★おすすめ度付き） |
| `generate_hashtags` | 大衆向け・ニッチ・特化の3カテゴリ分類 |
| `generate_summary` | 指定文字数・スタイルで要約 |

### `app.py` — Streamlit UI 層

- サイドバーで APIキー入力と `page` の切り替えを行い、`page` の値に応じて `if/elif` で各機能のUIを描画する
- `WritingTools` インスタンスは `@st.cache_resource` でキャッシュ（APIキーが変わると再生成）
- 生成結果は `st.session_state` に機能ごとのキー（`note_result`, `x_result` 等）で保存
- 全機能共通の `download_and_clear(key, filename)` ヘルパーでダウンロード＋クリアボタンを描画
- UI は左カラム（入力フォーム）／右カラム（生成結果）の2カラム構成

## 機能追加の手順

1. `writing_tools.py` に新しいメソッドを追加（`_generate` を呼ぶだけ）
2. `app.py` のサイドバー `page` のリストに新しいエントリを追加
3. `app.py` 末尾に `elif page == "..."` ブロックを追加し、左右カラムで入力／出力を実装
