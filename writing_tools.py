import google.generativeai as genai


class WritingTools:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    def _generate(self, prompt: str) -> str:
        response = self.model.generate_content(prompt)
        return response.text

    def generate_note_article(
        self,
        topic: str,
        target_audience: str,
        style: str,
        word_count: int,
        additional_notes: str = "",
    ) -> str:
        prompt = f"""あなたはnoteで多くのフォロワーを持つプロのライターです。
以下の条件で質の高いnote記事を執筆してください。

【テーマ・トピック】
{topic}

【ターゲット読者】
{target_audience}

【文章スタイル】
{style}

【目標文字数】
{word_count}文字程度

【補足・要望】
{additional_notes if additional_notes else "特になし"}

---

以下の構成で記事を書いてください。

# （キャッチーなタイトル）

## はじめに
読者を引き込む導入文。読み続けたくなる書き出し。

## （本文：見出しで構造化）
内容に応じて適切な見出しを設定し、具体例・数字・エピソードを交えて書く。

## まとめ
記事の要点と読者へのメッセージ。

---
【タグの提案】
記事に合ったタグを5〜7個提案してください。

読者に本当に価値のある内容になるよう、具体性と読みやすさを重視してください。"""
        return self._generate(prompt)

    def generate_x_post(
        self,
        content: str,
        tone: str,
        include_hashtags: bool,
        is_thread: bool,
        thread_count: int = 3,
    ) -> str:
        hashtag_instruction = (
            "関連するハッシュタグを2〜4個含めてください。" if include_hashtags else "ハッシュタグは不要です。"
        )

        if is_thread:
            prompt = f"""あなたはXで多くのフォロワーを持つインフルエンサーです。
以下の内容を、エンゲージメントの高いスレッド形式のX投稿にしてください。

【伝えたい内容】
{content}

【トーン・雰囲気】
{tone}

【スレッド数】
{thread_count}ツイート

【ハッシュタグ】
{hashtag_instruction}

---

ルール：
- 各ツイートは日本語で140文字以内に収める
- 1ツイート目は必ず読み続けたくなる冒頭にする（例：「〇〇を知らないと損する」「〜〜の話をします」）
- 番号は「1/{thread_count}」「2/{thread_count}」の形式で先頭に付ける
- 最後のツイートはまとめ＋フォロー・保存を促すCTA

スレッドを生成してください。"""
        else:
            prompt = f"""あなたはXで多くのフォロワーを持つインフルエンサーです。
以下の内容を、エンゲージメントの高いX投稿にしてください。

【伝えたい内容】
{content}

【トーン・雰囲気】
{tone}

【ハッシュタグ】
{hashtag_instruction}

---

ルール：
- 日本語で140文字以内に収める
- 最初の一文でスクロールを止める書き出しにする
- バリエーションを3パターン生成する（パターンA・B・Cの形式で）
- 各パターンに文字数を記載する

3パターンの投稿文を生成してください。"""
        return self._generate(prompt)

    def rewrite_text(self, text: str, direction: str, target_platform: str) -> str:
        prompt = f"""あなたはプロの編集者です。
以下のテキストを指定された方向性でリライトしてください。

【元のテキスト】
{text}

【リライトの方向性】
{direction}

【対象プラットフォーム】
{target_platform}

---

以下の形式で出力してください。

## リライト後のテキスト
（リライクした全文）

## 主な改善ポイント
- 改善点を箇条書きで3〜5つ説明"""
        return self._generate(prompt)

    def generate_titles(self, keywords: str, platform: str, count: int = 10) -> str:
        prompt = f"""あなたはコピーライティングのプロです。
以下のキーワードをもとに、{platform}向けの魅力的なタイトルを{count}個提案してください。

【キーワード・テーマ】
{keywords}

【プラットフォーム】
{platform}

---

ルール：
- クリックしたくなるタイトルにする
- 数字を使ったもの、疑問形、「〜する方法」形式など、バリエーションを持たせる
- 各タイトルに★（おすすめ度：1〜3）と一言コメントを添える

{count}個のタイトル案を提案してください。"""
        return self._generate(prompt)

    def generate_hashtags(self, content: str, platform: str, count: int = 15) -> str:
        prompt = f"""あなたはSNSマーケティングの専門家です。
以下のコンテンツに合った{platform}用のハッシュタグを{count}個提案してください。

【コンテンツ内容】
{content}

【プラットフォーム】
{platform}

---

以下のカテゴリに分けて提案してください：

### 大衆向け（リーチが広い）
（5個）

### ニッチ・専門向け（エンゲージメントが高い）
（5個）

### コンテンツに特化したタグ
（5個）

各カテゴリの後に、選定理由を一言添えてください。"""
        return self._generate(prompt)

    def generate_summary(self, text: str, max_length: int, style: str) -> str:
        prompt = f"""あなたはプロの編集者です。
以下のテキストを{style}で{max_length}文字以内に要約してください。

【テキスト】
{text}

---

要約のルール：
- 重要なポイントを漏れなく含める
- 読みやすく自然な文章にする
- 文字数を要約の末尾に記載する（例：【{max_length}文字以内 / 実際：〇〇文字】）

要約を生成してください。"""
        return self._generate(prompt)
