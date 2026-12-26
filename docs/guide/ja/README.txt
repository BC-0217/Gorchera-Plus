Gorchera Plus 0.6.0  |  Windows x64  |  日本語

https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0
GorcheraPlus.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraPlus.exe
GorcheraProviders.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraProviders.exe
SHA256SUMS.txt  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/SHA256SUMS.txt

GorcheraPlus.exe 単体で動作します。 直接起動すると、インストールメニューと、任意で利用できる管理画面の案内が表示されます。
MCP モードではメニューは表示されません。GorcheraProviders.exe をインストールしたり、起動したままにしたりする必要はありません。

実行前に作業計画を確認し、実行後に検証の根拠と未解決の課題を確認できるローカル CLI・MCP ツールです。

Gorchera (https://github.com/knewstimek/gorchera) と併用できる独立した Python ツールです。API キーやエンジンなしでローカルのサンプルを試せます。オリジナルの Gorchera のフォークや配布版ではありません。

=== Windows クイックインストール（v0.6.0）

1. EXE を今後も使用するフォルダーに保存します。PowerShell で `Get-FileHash .\GorcheraPlus.exe -Algorithm SHA256` の結果を配布時に公開されたハッシュと照合してください。
2. ダブルクリックして、1 = Codex、2 = Claude Code、3 = その他のクライアント用の設定 JSON から選びます。1 と 2 を選ぶ場合は、対応する CLI が PATH に登録されている必要があります。管理者権限、別途インストールした Python、オリジナルの Gorchera は不要です。
   2 番目のメニューでは、Enter = ローカル検証、1 = Codex、2 = Claude Code、3 = Gemini CLI、4 = agy です。AI を利用するには、モデル ID の入力と費用への同意が必要です。
3. 選択した AI クライアントを完全に再起動し、「gorchera-plus の plus_preflight を空の引数で呼び出して、作業順序だけを表示して」と依頼してください。既定ではサンプルファイルを使用します。実際のプロジェクトは自動では読み込まれません。
4. EXE は登録した場所から直接起動されます。移動や名前の変更を行う場合は、以下の登録解除手順を実行してから再登録してください。

=== 管理画面を使わず CLI だけで利用する

基本のセットアップは、以下の「Windows クイックインストール」に従ってください。固定モデルプールには `install json --worker ...` だけで十分です。
管理プロファイルが必要な場合も、メインの EXE だけで作成できます。以下は、外部 AI を呼び出さずに手動で引き継ぐ例です。

.\GorcheraPlus.exe profile init --worker manual:example --slots 2 --enable
.\GorcheraPlus.exe profile show
.\GorcheraPlus.exe install json --managed

`profile init` は既存のプロファイルを上書きしません。`--enable` を省略すると、割り当ての初期設定は OFF になります。
保存された `~/.gorchera-plus/providers/providers.json` でワーカーの設定を変更できます。
出力された JSON の `gorchera-plus-managed` 項目だけをクライアントの設定にマージし、クライアントを再起動してください。
スケジューラーは MCP サーバー内で動作します。 管理画面には、管理プロファイルを使用するサーバーの状態が表示されます。

=== AI プロバイダー管理ツール（オプション）

管理画面を使うには、GorcheraProviders.exe を GorcheraPlus.exe と同じフォルダーに置き、直接起動してください。
画面上部には、使用モデル、実行中、割り当て待ち、手動引き継ぎ、要確認、完了が個別に表示されます。未接続時の「—」は、値が未取得であることを示します。
ソースから実行する場合は、Windows で `ProviderManager.vbs` を開きます（Python 3.11+、tkinter、pythonw が必要）。
既存の MCP 設定やダッシュボードは自動では変更されません。

1. モデルを追加で、プロバイダー、正確なモデル ID、担当業務、優先順位、同時実行数を選択します。
   Web ブリッジには default を指定し、手動 Web アプリには識別用のラベルを指定します。必要に応じて、信頼できるアダプターの JSON 設定を先に接続してください。
2. 割り当てを許可の初期設定は OFF です。設定を一覧に反映し、設定を保存を押します。
   モデルは 1～16 個、全体のスロット数は 1～8 です。ON にした自動経路には、目標と過去に承認された要約が渡されることがあります。
   運用者向けの管理プロファイルはテキスト専用です。ファイル共有には対応していません。
3. MCP 設定をエクスポートを押すと、`~/.gorchera-plus/providers/` に `codex-managed.toml` と
   `mcp.json` が作成されます。Codex では TOML の該当項目だけを、JSON を使うクライアントでは該当するサーバー項目だけをマージします。
   設定全体を上書きしないでください。クライアントを再起動したら、gorchera-plus-managed サーバーの
   `plus_scheduler {}` と管理画面を確認します。同じプロファイルで実行するサーバーは 1 つにしてください。
   保存済みのプロファイルから CLI で JSON だけを出力するには、`GorcheraPlus.exe install json --managed` を使用します。
4. 有効化の状態、優先順位、担当業務、同時実行数は、保存後に約 1 秒間隔で再読み込みされ、割り当て直前にも確認されます。
   実行中のジョブは継続します。同じ優先順位の候補には順番に割り当て、1 が最高順位です。モデルごとの同時実行数と全体のスロット数に加え、
   計画のスロット上限も適用されます。モデル ID、プロバイダー、アダプターを変更すると、既存の管理サーバーは新規の割り当てを保留します。
   既存のジョブとキューを確認し、設定を再エクスポートして接続し直してください。変更前の履歴は別に管理され、引き継がれません。
5. 開始ツールに `task_type` を指定できるのは管理サーバーのみです。`any`（既定）では担当業務を制限しません。
   `code`、`review`、`research`、`writing` を指定すると、該当する業務またはすべての業務を許可したモデルだけが候補になります。
   自然言語から難易度や担当業務を推定することはありません。`plus_start_batch` の引数例を以下に示します。

{"request_id":"managed-01","goals":[{"goal":"Review the proposal","task_type":"review"},{"goal":"Draft the summary","task_type":"writing"}]}

- `policy_wait` は設定の不一致、または該当業務を担当できる候補がないことを示します。`quota_wait` は利用上限による保留を示します。
  CLI が見つからない場合は、該当モデルを候補から外して再確認します。使用設定を OFF にしたり、スロット数を減らしたりしても、実行中のジョブは取り消されません。
- 接続・使用量を確認では、選択したモデルの情報を手動で照会します。Claude Code では /usage、agy では Gemini Models グループの
  usage メタデータ、Gemini Web ではローカルの /health のみを確認します。その他の自動経路では、実行ファイルと設定だけを確認します。
  数値は照会時点での表示値です。実際の割り当ては、有効な設定と、確認済みの拒否応答に基づきます。未確認の値は 0 として扱いません。
- 管理画面が読み取るのは集計スナップショットだけです。割り当て回数には再試行も含まれます。手動引き継ぎの占有状況は、自動スロットとは別に管理されます。
  目標と回答は画面表示用の状態ファイルには含まれませんが、既存のジョブ DB には保存されます。個人用フォルダーへのアクセスを適切に管理してください。

=== CLI と Web アプリの接続

既存のインストールやブラウザーはそのまま使用できます。まず `install json` で新しいサーバー設定を出力してください。
以下の例にある MODEL_ID は、対象の CLI がサポートする実際のモデル名に置き換えてください。
`--worker` で登録したすべての自動実行先に、目標と過去に承認された要約が送信される場合があります。
許可したアカウントとプロバイダーだけを登録してください。機密資料や認証情報は送信しないでください。

# 1. 組み込み CLI 連携 — Gemini CLI と Antigravity（agy）は別々のプログラムです。
.\GorcheraPlus.exe install json --worker gemini:MODEL_ID --worker agy:gemini-4-neon-xhigh

# 2. Gemini Web ブリッジと手動 Web アプリの例（ファイル共有を行わない別個のプール）
.\GorcheraPlus.exe install json --worker gemini-web:default --worker manual:chatgpt --worker manual:claude

- 組み込み CLI 連携は `codex`、`claude`、`gemini`、`agy` です。単一の `--provider` と並列の `--worker` の両方に対応しています。
  組み込みの agy 経路は Gemini モデル用です。Gemini と agy には plan モードでの動作と JSON 形式での応答を要求します。
  stdin を読み取り、response フィールドに提案 JSON を返せる CLI バージョンが必要です。CLI のポリシー、アカウント、料金は別途確認してください。
  この実行モードでは OS レベルの完全な隔離は行われません。モデル ID が報告されない場合、実際に応答したモデルは未確認です。
- `gemini-web:default` は、ユーザーが別途用意したローカル Web ブリッジ `127.0.0.1:8765/gemini` に接続します。
  ブラウザーの起動、ログイン、モデルの指定はユーザーが行います。Web リクエストは経路ごとに同時 1 件までで、シリアライズ後の本文は 32 KiB 以内です。
  失敗やキャンセルが発生した場合も、Web 側ですでに実行されている可能性があります。実際に処理されたか確認してください。
- `manual:LABEL` は、専用連携のないサイト向けの手動方式です。自動ワーカーと併用する場合は、明示的に指定してください。
  手動引き継ぎは自動スロットを消費しません。手動モードでのみツールが 2 個追加されます（合計 27 個）。
  Web 経路と text CLI は `--share` と組み合わせられません。回答は 12,000 文字以内です。

--- 手動 Web アプリの利用手順

1. `gorchera_start_job {"goal":"Question","workers":["manual:chatgpt"]}` を呼び出し、ジョブ ID を取得します。
2. `plus_scheduler {}` で manual_pending または `awaiting_reply` の状態を確認します。
3. `plus_web_request {"job_id":"ID"}` から prompt だけをコピーして Web アプリに渡します。ticket は Web アプリに送信しないでください。
4. `plus_web_reply {"job_id":"ID","ticket":"TICKET","answer":"ANSWER"}` を呼び出します。
   チケットは発行から 30 分間、該当するジョブの試行に限り 1 回だけ使用できます。サーバーの再起動後や有効期限が切れた場合は、再取得してください。
5. 回答の出所とモデルは自動検証されません。`gorchera_artifacts` で内容を確認し、別途承認または却下してください。

--- 追加プログラムと Web ブリッジ

以下は、内容を直接確認済みのローカル JSON 設定の例です。名前、絶対パス、引数は実際に使用するプログラムに合わせてください。
モデル名をそのまま渡す必要がない場合は、固定引数だけを使用します。

{
  "other-cli": {"type":"cli","executable":"D:/AI/worker.exe","args":["--model","{model}"],"output":"text"},
  "other-web": {"type":"web","port":8766,"path":"/ask"}
}

.\GorcheraPlus.exe install json --adapters D:\AI\adapters.json --worker other-cli:MODEL_ID --worker other-web:default

- CLI は信頼できるローカル実行ファイルと固定の引数配列だけを使用します。UTF-8 のリクエストを stdin 経由で渡します。
  出力形式には、プレーンテキストの `text`、提案オブジェクトの `proposal`（summary・changes）、
  提案 JSON を文字列として格納した `response` または `result` が使えます。その他の形式には別途変換ツールが必要です。
  Windows では直接起動できる .exe が必要です。コマンドシェル、キー、プロジェクトから提供された未確認の設定は登録しないでください。
  設定 JSON は登録時にハッシュで固定されます。設定を変更した場合は、再登録してください。実行ファイル自体やブリッジサーバーの認証は行われません。
- Web ブリッジには、対象サイトに実際に対応する別のローカルプログラムが必要です。接続先は 127.0.0.1 に固定され、
  通信形式は POST JSON `{"prompt":"..."}` → HTTP 200 `{"answer":"..."}` です。リダイレクトや一般のインターネット URL は許可されません。
  ポートの使用者、アカウント、ブリッジのセキュリティは運用者が確認してください。エラー応答を受けたリクエストが無条件で再送されることはありません。
- このバージョンでは、ローカルの模擬プロバイダーを使ってリクエストと応答の仕様を検証しました。すべてのサービスの自動化、実アカウントでの動作、利用上限の検知を保証するものではありません。

=== ワーカーへの自動割り当て（オプション）

既存の単一モデル構成では、引き続き 23 個のツールを利用できます。
新しい構成では、目標、共有ファイル、チェーンの前段階で承認された要約が、登録したすべてのプロバイダーに送信される場合があります。
サブスクリプションの利用枠を消費する場合があります。許可したモデルだけを登録してください。以下は設定 JSON を出力する例です。
MODEL_A と MODEL_B を実際に利用できるモデル ID に置き換えてください。既存の登録は上書きされません。

python -I launch.py install json --worker codex:MODEL_A:2 --worker claude:MODEL_B:1

- `--worker PROVIDER:MODEL[:CAPACITY]` は繰り返し指定できます。`--provider/--model` と併用することはできません。
  全体の上限は計画の `policy.slots`（既定値 2）で、モデルごとの上限は既定で 1 です。上の例で 3 件を同時に実行するには、
  slots を 3 以上に設定する必要があります。同じプロバイダーのモデルは、利用上限による保留状態を共有します（同じサーバーの履歴内）。
- このモードでは 25 個のツールを利用できます。`plus_scheduler {}` で実行中のジョブ、モデルごとのスロット占有状況、保留状態を確認できます。
  `plus_start_batch` は 1～32 件の独立した目標を検証したうえで、まとめてキューに登録します。
  同じリクエストを再照会する場合は、同じ request_id と同じ引数を使用してください。
  ジョブごとに workers で候補を絞り込めます。省略すると、登録済みの全モデルが候補になります。

{"request_id":"review-001","goals":[{"goal":"Check edge cases","workers":["codex:MODEL_A"]},{"goal":"Review the requirements"}]}

- 単一ジョブとチェーンでは、既存の開始ツールに `workers` の一覧を任意で渡せます。
  利用可能なモデルに順番に割り当て、応答を受け取るとすぐに空いたスロットを埋めます。チェーンの後続の目標は、前の段階が承認された後にのみ実行します。
- 利用上限による明示的な拒否を検知すると、同じジョブ ID のまま、許可されている別の候補に現在の段階だけを再割り当てします（合計 10 回まで）。
  完了した段階の検証済みファイルと直前の承認済み要約は保持されます。中断された呼び出しから返されなかった結果は復元できません。
  タイムアウト、認証エラー、通常の 429 応答、判定できない出力については、自動再送しません。
- すべての候補が保留になると、状態は `quota_wait` になります。信頼できる絶対時刻で利用上限のリセット時刻が示されている場合（Unix 秒、またはタイムゾーン付きの ISO 形式）は、
  その時刻に再び候補になります。利用枠の残量を確認したり、ジョブの成功を保証したりする機能ではありません。
  時刻が不明（null）の場合は、プロバイダーが利用可能な状態に戻ったことを直接確認してからサーバーを終了し、同じ mcp コマンドに
  `--recheck codex` または `--recheck claude` を 1 回だけ追加して再起動してください。
  既存の interrupted ジョブは、外部で実行されたかどうかを確認してから、明示的に resume してください。このオプションは常設の設定に登録しないでください。
- モデルプール、順序、同時実行数を変更すると、別の履歴と共有ファイルの固定情報が使われます。この機能はネイティブの提案モード用であり、
  元のリポジトリの自動編集や実際のビルドは行いません。実際のエラーメッセージや利用上限のリセットについては、プロバイダーごとに確認が必要です。

=== 独立ジョブエンジン（Gorchera 不要のネイティブジョブ）

23 個の MCP ツールは、オリジナルの Gorchera をインストールせずに利用できます。 5 個の計画・レビュー用ツールと、18 個のジョブ・チェーン制御ツールが Plus 内で動作します。独立した実装であり、オリジナルのすべてのオプションとそのまま互換になるわけではありません。このサーバーが提供するツールスキーマを使ってください。認識できないパラメーターを黙って無視しないでください。

--- 1. ホストとワーカーを個別に選ぶ

- ホストは、サーバーを登録するクライアントです。EXE の起動後に、1（Codex）、2（Claude Code）、3（手動 JSON）から選びます。
- ワーカーは、2 番目の質問で選びます。Enter はローカル検証のみ、1 は Codex、2 は Claude Code、3 は Gemini CLI、4 は agy です。AI を選ぶ場合は、実際に使用できるモデル ID を入力し、費用と送信内容を確認してください。ホストとワーカーには別々のクライアントを選べます。
- ローカルでは、計画の検証や、明示的に共有されたファイルの構文とハッシュの検証を行います。自然言語で指定されたタスクの実装は行いません。ローカルで `done` が返っても、AI が目標を達成したことを意味しません。Windows 版 EXE でのローカル検証には、API キー、Python、AI ワーカーは不要です。
- AI を使うには、別途インストールしてサインイン済みのプロバイダー CLI と、目標を送信する許可が必要です。プロバイダーから料金が請求される場合があります。信頼できるホストを使ってください。このサーバーへのアクセスを許可されたクライアントは、いずれもジョブを送信できます。内容が不明なプロジェクトを確認する際は、ローカルモードを使ってください。単一プロバイダーモードではプロバイダーの切り替えは行いません。プールを構成した場合、利用上限による拒否が確認されると、条件を満たす別の経路で再試行することがあります。既定では、プロジェクトのファイルは共有されません。

--- 2. プロジェクトのファイルを指定する（オプション）

以下は例です。MODEL_ID をお使いのアカウントで利用できるモデルに置き換えてください。登録方法は GUI とコマンドラインのどちらか一方を選んでください。

# ホストは Codex、ワーカーは Claude Code、プロジェクトの共有ファイルなし
.\GorcheraPlus.exe install codex --provider claude --model MODEL_ID

# ホストは Claude Code、ワーカーは Codex。1 件の inspect ジョブでファイルを固定
.\GorcheraPlus.exe install claude --provider codex --model MODEL_ID --plan "C:\work\plan.json" --share source

2 番目のコマンド用の最小構成の計画を以下に示します。承認済みのテキストファイルと同じ場所に保存します。

{"policy":{"slots":2,"engine_allowed":false},"jobs":[{"id":"source","mode":"inspect","inputs":["main.py","config.example.json"]}]}

`engine_allowed` が制御するのは従来の計画の実行指示だけです。ネイティブモードでの AI の利用は、運用者が `--provider` で制御します。共有を有効にする前に、すべてのファイルを確認してください。`--share` を指定すると、対象の UTF-8 ファイルがホストに公開され、AI モードでは選択したプロバイダーにも渡されます。上限は 32 ファイル、シリアライズ後の入力は 128 KiB です。認証情報や本番環境のログは共有しないでください。固定対象のファイル構成や内容を変更する場合は、再登録が必要です。設定、CLI の権限、プロバイダーの認証もセキュリティ上の信頼境界に含まれます。一時作業ディレクトリは、完全な OS サンドボックスではありません。

--- 3. AI エージェント向け手順（18 個の制御ツール）

このサーバーが提供する `gorchera_*` ツールを使ってください。現在のモードは開始ツールの説明で確認します。許可なしに料金が発生するジョブを送信しないでください。返された `id` を控え、完全に同一のリクエストに限って同じ `request_id` を再利用してください。単一ジョブでは `workspace_dir` に `"."` を設定するか、省略してください。シェルコマンド、任意のディレクトリ、モデルの上書き指定、従来のロール用オプションは渡さないでください。

| 目的 | ツールと引数の例 |
|---|---|
| 独立したジョブを開始する | `gorchera_start_job {"goal":"Review error handling. Return a summary.","request_id":"review-001"}` |
| 以前の送信を探す | `gorchera_list_jobs {}` |
| 状態を照会する（最大 30 秒待機） | `gorchera_status {"job_id":"ID","wait":true,"wait_timeout":5,"compact":false}` |
| 試行履歴を確認する | `gorchera_events {"job_id":"ID","last_n":20}` |
| 要約、提案されたファイル、ハッシュを確認する | `gorchera_artifacts {"job_id":"ID"}` |
| 指定したファイルを比較する（全件を比較する場合は pathspec を省略） | `gorchera_diff {"job_id":"ID","pathspec":"main.py"}` |
| 次の段階に進めるため承認する（元ファイルへの書き込みは行わない） | `gorchera_approve {"job_id":"ID"}` |
| 提案を却下する | `gorchera_reject {"job_id":"ID","reason":"Missed an edge case"}` |
| 次の試行に向けて指示を追加する（実行中は追加不可） | `gorchera_steer {"job_id":"ID","message":"Consider empty input"}` |
| 費用を確認してから、失敗または却下されたジョブを再送信する | `gorchera_retry {"job_id":"ID"}` |
| 提供先での実行状況を照合してから、中断されたジョブを再送信する | `gorchera_resume {"job_id":"ID"}` |
| 待機中または実行中のジョブを停止する | `gorchera_cancel {"job_id":"ID","reason":"No longer needed"}` |
| 順番に提案を作成する（承認済みのファイルだけを次の段階に引き継ぐ） | `gorchera_start_chain {"workspace_dir":".","goals":[{"goal":"Propose a fix"},{"goal":"Check the proposed fix"}],"request_id":"chain-001"}` |
| チェーンの順序と現在のジョブを確認する | `gorchera_chain_status {"chain_id":"ID"}` |
| 段階の切れ目で一時停止する（CLI の呼び出し中は停止不可） | `gorchera_pause_chain {"chain_id":"ID"}` |
| 一時停止したチェーンを再開する | `gorchera_resume_chain {"chain_id":"ID"}` |
| 現在の段階が実行中でなければスキップする | `gorchera_skip_chain_goal {"chain_id":"ID"}` |
| 未完了の段階を取り消す | `gorchera_cancel_chain {"chain_id":"ID"}` |

作業の流れ — 独立したジョブは `policy.slots` の上限まで並列に実行されます（インスタンスあたり 1～8、既定値 2）。チェーンは順番に進みます。AI ジョブを承認または却下する前に、成果物と差分から `review` を確認してください。実際の動作は別途検証してください。検証対象は JSON の構造、許可されたファイルの範囲、Python のコンパイル、JSON の解析、ハッシュです。任意のビルドやテストスイートの実行、正しさの検証は対象外です。結果は提案として返され、チェックアウトには適用されません。チェーンの入力に引き継がれるのは直近に承認されたファイルで、チャットの全履歴は含まれません。

復旧 — 状態は `~/.gorchera-plus/runs` 配下のローカル SQLite データベースに保存されます。目標、イベント、提案はプレーンテキストで保存されるため、アクセスを制限してください。履歴は、クライアント、計画のパス、プロバイダー、モデル、固定したファイル情報の組み合わせで決まります。各履歴に書き込めるプロセスは 1 つです。ネットワーク共有は使用できません。上限は履歴ごとに 500 ジョブ、チェーンごとに 32 目標、ジョブごとに 10 試行です。ワーカーの制限時間は 180 秒です。サーバーが終了すると、ジョブが中断状態のまま残る場合があります。再開前にプロバイダー側の状況を確認してください。キャンセルしても、プロバイダー側ですでに発生した料金は取り消せません。送信状況が不明なジョブを自動で再試行しないでください。ダッシュボードと `plus_runs` は従来の計画のスナップショットのみを扱います。ネイティブ実行には `gorchera_list_jobs` を使ってください。

=== AI エージェント向けのインストール・利用ルール

使用する場面 — 信頼できる計画を実行前に確認する、失敗したジョブの記録を要約する、相互レビューに返信があるか確認する、引き継ぎを準備する場合に使います。任意のファイル検索、コードの実行、レビュアーの呼び出し、テストの正しさの証明、AI プロバイダーの代替には使用しないでください。以下の 5 個の plus_* ツールは読み取り専用です。上記のネイティブジョブ制御ツールは状態を変更できます。事前確認に成功しても、実行の許可を得たことにはなりません。

--- ユーザーから依頼された場合にのみインストールする

- 最初に、対象のクライアントと設定範囲を確認してください。他のクライアントを変更したり、既存の項目を上書きしたり、セキュリティ設定を変更したりしないでください。ダウンロードした EXE のチェックサムを検証し、今後も使用するフォルダーから実行します。以下のコマンドから 1 つを選んでください。
  - Codex：`.\GorcheraPlus.exe install codex`
  - Claude Code：`.\GorcheraPlus.exe install claude`
  - その他の stdio クライアントでは、`.\GorcheraPlus.exe install json` で設定を出力します。クライアントが対応する形式で、新しいサーバー項目だけをマージしてください。自動登録は行われません。
- 既存のプロジェクトに接続するには、選択したコマンドに `--plan "C:\work\trusted\plan.json"` を追加します。省略すると、インストーラーは `~/.gorchera-plus/demo` にデモを作成します。デモのハッシュや結果を、実際のプロジェクトの証拠として扱わないでください。登録前に、信頼できる計画、ルール、パスを確認します。plus_runs では同じフォルダー内の他の実行記録も参照できるため、専用のディレクトリを使用してください。
- ソースから実行する場合（Python 3.11+、pip の依存パッケージ不要）は、今後も使用するチェックアウトから `python -I launch.py install codex`、`python -I launch.py install claude`、`python -I launch.py install json` のいずれかを実行します。Python とチェックアウトは、どちらもその場所に保持してください。
- クライアントを再起動し、ツールが構成に応じて 23 個（標準）、25 個（プール）、27 個（手動引き継ぎあり）表示されることを確認してから、`plus_preflight` を `{}` で呼び出します。デモでは `layers: [["inspect","verify"],["review"]]` と `slots: 2` が返ります。ツールが利用できない場合は、`codex mcp get gorchera-plus` または `claude mcp get gorchera-plus` とパスを確認してください。登録の結果とツール呼び出しの成否は個別に報告してください。

--- 目的に応じてツールを選ぶ

| ユーザーの目的 | MCP ツール名と引数 | 結果の見方 |
| --- | --- | --- |
| 「実行前に依存関係とパスを確認したい」 | `plus_preflight {}` | 計画 ID、依存関係の階層、スロット、モデルの実行経路が表示されます。ジョブは開始されません。 |
| 「どこで止まったか知りたい」 | `plus_runs {}` | ローカルのスナップショットが表示されます。空の場合は実行記録がありません。送信状況が不明なリクエストを再送しないでください。 |
| 「失敗理由とトークンの合計を知りたい」 | `plus_audit {"jobs":[{"status":"failed","failure_reason":"timeout","token_usage":{"total_tokens":42}}]}` | サンプルではタイムアウトが 1 件、報告されたトークン数が 42 です。分類結果は原因の推定に使用できます。 |
| 「反論に返信漏れがないか確認したい」 | `plus_review` に `{"packet": ...}` を渡します。値にはファイル名ではなく、レビューの JSON オブジェクト (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json) 全体を指定します。 | サンプルではレビュアー 2 人とやり取り 2 件が返ります。human_review=true の場合は人による確認に回してください。確認対象は構造であり、内容の真偽は判定しません。 |
| 「引き継ぎ用の要約を作りたい」 | `plus_checkpoint_draft {}` | 現在の計画の実行記録が必要です。件数とダイジェストを返します。外部への公開は行いません。 |

承認済みで機密情報を除去した入力だけを使用してください。キーの提供を求めたり、非公開ログをそのまま送信したりしないでください。実行記録がない場合は、計画を実行する前にユーザーに確認してください。別途 Gorchera が必要なのは、従来の run --engine ブリッジを使う場合だけです。MCP の登録時にジョブは実行されません。

登録解除・計画の切り替え — まず既存の登録項目を確認します。承認を得たうえで、該当する `codex mcp remove gorchera-plus` または `claude mcp remove --scope user gorchera-plus` のみを実行してください。手動で登録した JSON では、該当項目だけを削除します。EXE、計画、実行履歴は保持されます。パスを切り替える場合は再登録し、計画を変更した場合は再起動してください。

=== ソースからローカル検証を行う

Python 3.11 以上を使用し、リポジトリのルートに移動します。既定のサンプルには、外部パッケージ、アカウント、モデルは不要です。

python -m gplus plan examples/plan.json

出力されたパスと作業順序を確認し、以下の PLAN_ID を実際の 64 桁の id に置き換えてください。パスや入力が変わると id も変わります。

python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json

サンプル計画 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/plan.json)は、模擬レビュー記録 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json)のファイルのフィンガープリントと期待値を確認したうえで、相互レビューの形式を検査します。正常時は inspect・verify・review がすべて done になります。ファイルの内容が変わると、既存の承認は無効になります。新しい計画を承認しても、期待するハッシュと一致しなければ verify は blocked、review は pending になります。期待値を変更する前に、信頼できる原本と照合してください。

=== 従来の計画ファイルでできることと制約（run --engine）

1. 事前確認 — plan は入力のパスとサイズ、およびエンジンジョブの Git の状態、コマンド、実行ファイルを確認します。doctor は別途インストールしたエンジンと、その接続を確認します。
2. ルール — rules には確認済みの指示だけを書いてください。rules_file と rules_sha256 を指定すると、元の文書が変更された場合に処理を中止します。文書は自動で解釈されません。
3. ジョブ — inspect はファイルのフィンガープリントを記録し、verify は期待するハッシュと照合します。implement・fix・integrate は別途用意した Gorchera エンジンに委ねます。
4. 経路の選択 — 有効にした Codex・Claude の候補のうち、条件を満たす最初の経路を使用します。利用枠の残量はリアルタイムでは照会しません。
5. 実行順序 — needs に指定したジョブがすべて成功してから、次のジョブを開始します。slots は、同時に実行するエンジンジョブ数を 1～8 に制限します。
6. 失敗時の処理 — audit はジョブの JSON 配列からエラーの種類を集計します。submitting のまま停止した場合は、再送を行う前にエンジンの記録を確認してください。
7. 使用量 — 入力のバイト数と指示文の長さを制限します。報告されなかったトークン数は 0 として扱いません。
8. 引き継ぎ — handoff は実行記録から状態別の件数とハッシュを抽出します。RepoPlane の下書きだけを作成し、送信は行いません。
9. 相互レビュー — review は、提出された意見の根拠、反論、返信、およびモデル名の一致を確認します。未解決の論点がある場合は後続のジョブを止めます。モデルの呼び出しは行いません。
10. モニタリング — dashboard は Tk を使用し、1 秒ごとにローカルの状態を読み取ります。MCP の 5 個の計画・レビュー用ツールはジョブを実行しません。ジョブの開始には別の制御ツールを使用できます。

=== 従来の計画の状態確認と MCP 接続

python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

2 つのコマンドは別々のプロセスで動作します。画面表示には Tk が必要です。MCP ホストでは、作業フォルダーにこのリポジトリ、コマンドに `python`、引数に `["-m","gplus","mcp","examples/plan.json"]` を指定します。stdio サーバーは入力を待機します。計画ファイルを変更した場合は再起動してください。

| ツール | 結果 |
| --- | --- |
| plus_audit | 渡されたジョブ配列の失敗の種類と、報告されたトークンの合計 |
| plus_review | 渡された相互レビュー記録の形式と、未解決の論点の有無 |
| plus_preflight | 現在の計画 ID、依存関係の階層、同時実行数の上限、選択された経路 |
| plus_runs | 計画フォルダー内の .gplus 実行記録すべて。共有範囲ごとにフォルダーを分けてください。 |
| plus_checkpoint_draft | 現在の計画を実行した後の状態別集計とハッシュ。自動保存は行いません。 |

`python -m gplus audit jobs.json` はエクスポートされたジョブ配列を読み取ります。エラーの分類はメッセージに基づく推定です。`python -m gplus handoff examples/.gplus/PLAN_ID.json` は個別の実行記録を要約します。記録はローカルに保管し、公開リポジトリにはアップロードしないでください。

=== 従来の計画向けの外部エンジン接続（オプション・実験的機能）

`python -m gplus doctor ENGINE_PATH` の ENGINE_PATH には、別途インストールした信頼できる Gorchera 実行ファイルのパスを指定します。接続に成功しても、モデルの認証やジョブの成功は保証されません。

以下は形式の例です。専用の作業フォルダーに plan.json を置き、その配下の project に、変更がすべてコミットされたクリーンな Git リポジトリを用意してください。実際に使用するツールとモデル ID を確認し、利用権限と費用を確認した場合にのみ、enabled を true に変更してください。

{
  "policy": {
    "rules": ["Only change the declared file."],
    "engine_allowed": true, "slots": 1,
    "commands": ["go build ./...", "go test ./..."]
  },
  "profiles": {
    "local": {"provider":"codex","model":"REPLACE_ME","enabled":false,"metered":true}
  },
  "jobs": [{
    "id":"fix", "mode":"fix", "workspace":"project",
    "goal":"Correct empty input handling", "acceptance":"Empty input returns an error",
    "writes":["parse.go"], "routes":["local"], "allow_metered":true,
    "build":"go build ./...", "test":"go test ./..."
  }]
}

内容を確認してから `python -m gplus run PATH_TO_PLAN --approve PLAN_ID --engine ENGINE_PATH` で実行します。ジョブごとの Git ルートは、互いに重複しないようにしてください。needs が制御するのは実行順序だけです。結果は自動ではマージされません。effort や via の指定を強制できない候補は除外されます。ロールごとのモデルはリクエスト時の指定値であり、実際に使われたモデルを証明するものではありません。

- 費用と権限 — 外部ジョブは、コードや指示文をプロバイダーに送信したり、プロジェクトのスクリプトを実行したりすることがあります。writes は書き込みに関する指示であり、アクセス制御には使えません。信頼できるリポジトリとツールだけを使用してください。
- 検証 — エンジンの状態が done かどうかと、engine_verification_recorded イベントの有無を確認します。個別のテスト結果や変更ファイルの妥当性は、別途確認してください。
- 復旧 — --seconds は監視時間の上限です（既定値 120 秒）。終了後にジョブが継続するか、取り消されるかは保証されません。同じ承認で再実行すると、running のジョブは状態を照会し、submitting のジョブは再送しません。異常終了後に scheduler.lock が残っている場合は、まず他のプロセスと元のジョブの状態を確認してください。

=== 検証

Windows ビルドは、Python 3.11 と PyInstaller 6.22.3 を使用し、リポジトリのルートから実行します。

python -m PyInstaller --onefile --noupx --name GorcheraPlus --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" launch.py
python -m PyInstaller --onefile --windowed --noupx --name GorcheraProviders --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" manager.pyw

python -m unittest discover -s tests -v

0.3.0 では、独立エンジンから Codex と Claude Code をそれぞれ呼び出し、実際にテキスト形式の助言が返ることを確認しました。並列動作は 2 つの試験用 CLI で検証しました。実際のプロジェクトの自動ビルドや元のリポジトリへの変更適用は、検証の対象外です。オリジナルのエンジンのソースや実行ファイルは含まれません。

v0.6.0 では、自動テスト 66 件に加え、Windows の単体 EXE でのプロファイル作成と上書き防止、MCP の 23/25/27 個のツール構成、スロットの変更、手動承認を確認しました。GUI の表示と、実アカウントで利用上限に達した際の切り替えは未検証です。

https://github.com/BC-0217/Gorchera-Plus
