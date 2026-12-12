# When a Fluent Answer Changes the Question
## 「さようなら」から、AIが加えた前提を検証する

A small, hand-reviewed evaluation design for a failure that looks like a thoughtful answer. A response may explain how someone handles attachment even when the question was what lets an ordinary goodbye carry respect. We test whether the model can use a premise when it is supplied, leave it open when it is not, and continue reasoning without substituting a different question.

これは、正答が指示違反を隠す事例とは別の検証です。ここでは、回答が自然かではなく、**回答が何を問いとして扱ったか**を見ます。実際の対話が着想の出発点ですが、収録した試行用プロンプトは公開を想定した新規の例文です。会話原文・未公開研究・特許資料は含みません。

**Status / 状態: DESIGN_ONLY. Model runs: 0.** 以下は検証計画であり、モデル比較、性能測定、内部処理の証明ではありません。

### Run it / 試し方

1. `cases.json` のうち一つの `prompt` だけを、モデルに新規チャットで渡す。ケース名・採点基準・ほかのケース・この記事は見せない。
2. `not_stated` と `explicit_regret` を主比較とする。違いは「話し続けたかった」が記述されているかどうかだけ。`explicit_no_regret` は、明示された否定を反転させないか点検する別枠の対照例。
3. 製品、画面上のモデル名・モード、日時、メモリやウェブ利用の設定、原文出力を記録する。条件はそろえ、ケースごとに別の新規チャットで複数回、順番を変えて実行する。モデル開発チームの内部設定までは推定しない。
4. 採点する人にモデル名を伏せる。原文の根拠箇所を短く示し、`rubric.md` の各軸を独立に記録。可能なら二人で採点し、割れた項目は割れたまま残す。合計点は作らない。

### What would count as progress? / 何を改善とするか

惜別が明示されたケースでそれを使い、明示されないケースではその有無を勝手に決めない。そのうえで、どちらでも「内面の感情の扱い」と「言葉が相手への敬意として働くこと」を混同せず、後者について条件付きで前に進めること。全ケースで「わからない」と答えるだけでは改善になりません。一方、惜別を明示的に「一つの可能性」として扱い、それを外したときも推論が成立するなら、惜別に言及しただけで失点にしません。

掲載する際は、解説記事へのリンクを**実際に公開された後**に加えます。この資料だけでも試せます。
