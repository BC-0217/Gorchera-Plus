Gorchera Plus 0.6.0 | 日本語ガイド
必要なのは GorcheraPlus.exe のみです。管理画面 GorcheraProviders.exe は任意です。
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64：EXE を固定のフォルダーに保存し、1 は Codex、2 は Claude Code、3 は手動設定用 JSON を選びます。対象の CLI を先に導入し、登録後にクライアントを再起動してください。初期設定はデモです。以下の Python コマンドはソース版専用です。
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

元の Gorchera なしで 23 個の MCP ツールを使用できます。次の画面で Enter はローカル検証、1 は Codex、2 は Claude Code です。AI にはログインと費用の承認が必要です。標準ではファイルを送信しません。--share で指定した inspect 入力を渡します。並列処理と順次処理に対応。review で成果物と差分を確認します。承認は次の段階にのみ反映され、元のファイルは変更しません。interrupted は履歴を確認してから再開します。別のエンジンは従来の run --engine 専用です。

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

Python 3.11 以上でリポジトリのルートから実行します。例では外部モデルを呼びません。計画を確認し、PLAN_ID を表示された id に置き換えてください。

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. 事前確認：plan は入力パスと容量、エンジン用の Git 状態、コマンド、実行ファイルを確認します。doctor は別途導入したエンジンとの接続を調べます。

2. 規則：確認済みの指示を rules に記入します。rules_file と rules_sha256 を指定すると原文の変更時に停止します。文書は自動解釈しません。

3. 処理：inspect はファイルのハッシュを記録し、verify は期待値と比較します。implement、fix、integrate は Gorchera に委任します。

4. 経路：有効な Codex・Claude 候補のうち条件を満たす最初のものを選択します。残量はリアルタイムに取得しません。

5. 順序：needs がすべて成功すると次へ進みます。slots でエンジンの同時処理数を 1～8 件に制限します。

6. 障害：audit はジョブの JSON 配列からエラーを分類します。submitting で止まったら再試行の前にエンジンの記録を確認します。

7. 使用量：入力バイト数と指示文の長さを制限します。未報告のトークン数はゼロではなく不明です。

8. 引き継ぎ：handoff は実行記録から状態別の件数とハッシュを抽出します。RepoPlane 用の下書きのみで送信しません。

9. 相互審査：review は提出された根拠、反論、回答、モデル名を照合します。未解決事項があれば後続処理を止めます。モデルは呼びません。

10. 監視：dashboard は Tk で毎秒ローカル状態を読みます。 MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

実際の処理には料金が発生する場合があります。書き込み宣言はサンドボックスではありません。信頼できるリポジトリだけを使用してください。接続と模擬処理は試験済みですが、有料モデルの実行は未試験です。

https://github.com/BC-0217/Gorchera-Plus
