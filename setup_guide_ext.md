# setup_guide_ext（設定ガイド）マニュアル

GitHub・Render・Supabase・XREA・cron-job.org・Slack の設定画面で、次に操作する場所を1つだけ光らせて理由を一言で教える Chrome 拡張（個人利用）。英語の画面は日本語で説明する。tonari_no_mago（別リポジトリ）の画面ガイドを土台に、2026-10-31 に新規作成した。

- リポジトリ: https://github.com/masauehr/setup_guide_ext （public）
- 状態: **使いながら更新していく段階**（2026-11-08 時点。GitHub は実画面で確認済み、Render・Supabase・XREA・cron-job.org は実画面での確認がこれから。cron-job.org は 2026-11-08 に追加。Slack は 2026-12-05 に追加し、実画面は未確認）

## 1. 何ができるか
| 機能 | 使い方 | 出るもの |
|---|---|---|
| **次はどこ？** | 「やりたいこと」を書き（空でも可）、サイドパネルの「次はどこ？」を押す | 次に操作する場所に赤枠と吹き出し。理由（70字以内）、取り消しにくい操作の注意、画面の英文の意味（あるときだけ、青い枠） |
| **英文を日本語で説明** | 読みたい英文を選択してから押す。選択がなければ、開いているポップアップ、それもなければ画面の本文を説明 | 何についての文章かの一言、注意（赤枠）、要点ごとの「原文の短い引用」と日本語の意味 |

- **案内だけを行う**。設定の反映は人が画面で行い、拡張は書き込まない（Phase A）。設定の提案・生成（`render.yaml` や GitHub Actions の workflow）は、案内の精度を確かめてから別フェーズで検討する
- 画面の英語の用語は、案内文の中で「Web Service（Webサービス）」のように日本語訳を添える
- メニューから「種類」を選ぶ場面（Render の「+ New」など）は、選んだ項目の意味と、他の項目との違いを青い枠に出す
- 翻訳・説明は Claude の生成。**課金・削除・権限に関わる文は、原文も見て判断する**

## 2. 対応サービスと、注意書きが付く操作
| サービス | 対象 URL（`host_permissions`） | 取り消しにくい操作として注意書きを付ける例 |
|---|---|---|
| GitHub | `https://github.com/*` | リポジトリの削除・公開範囲の変更・移管、トークンの発行や再生成 |
| Render | `https://dashboard.render.com/*` | サービスの削除・一時停止、本番デプロイ、課金プランの変更 |
| Supabase | `https://supabase.com/dashboard/*` | プロジェクトの削除・一時停止、DB パスワードのリセット、service_role／secret キーの表示・再生成、RLS の無効化、破壊的な SQL（DROP・DELETE・TRUNCATE）、Storage の公開、Verify JWT の無効化、ユーザー削除 |
| XREA | `https://*.xrea.com/*`（管理画面は `https://cp.xrea.com/`） | `.htaccess` の編集（誤ると 500 エラー）、SSL の解除・再発行、FTP・DB パスワード変更、ドメイン・ファイル・DB・メールの削除、ネームサーバー変更、PHP バージョン変更、cron、契約の解約 |
| cron-job.org | `https://console.cron-job.org/*`、`https://cron-job.org/*`（案内ページ・ログイン） | ジョブの削除、実行間隔を短くする（1分ごとなど。呼び出し先に負荷）、ヘッダー・ボディへの Authorization やトークンの入力（履歴に残りうる）、POST・PUT・DELETE など呼び出し先のデータを変える HTTP メソッド、REST API キーの作成、アカウント削除 |
| Slack | `https://api.slack.com/*`（アプリの設定画面） | Webhook の追加（URL を知る人は誰でも投稿できる）・削除、アプリの削除、権限（Scopes）の追加の許可、Signing Secret・Client Secret・トークンの表示・再生成 |

- 上記以外のサイトでは動かない（`<all_urls>` は使わない。`tests/test_manifest.py` が崩れを検知）
- cron-job.org から GitHub Actions を定期起動したい（GitHub API の `workflow_dispatch` を POST で呼ぶ）と入力すると、GitHub の Fine-grained token 作成（対象は1リポジトリ・Actions の Read and write のみ）→ cron-job.org の COMMON／ADVANCED（POST・body `{"ref":"main"}`・Authorization ヘッダー）→ TEST RUN → CLOSE → CREATE の順で案内する（プロンプトのルール17）。手順は `taiwan_radar_frames/CRON_JOB_ORG.md` の実際の設定記録に基づく。**ルール17の実画面での案内は未確認**
- Supabase で「一時的な secret キーを作りたい」と入力すると、Settings → API Keys → Secret keys の New secret key で作成 → 名前に用途と日付 → 作業後に削除、の順で案内する（プロンプトのルール16）。既存キーの再生成はせず、作った一時キーだけを後で消す。画面が手順と違うときは推測せず人に確認する。**実画面では未確認**
- Slack で「通知用の Incoming Webhook の URL を作りたい」と入力すると、Your Apps → Create New App（通知専用に新規作成。「From scratch」の下の Pick features）→ 名前とワークスペース → 権限は追加せず Create Anyway → Incoming Webhooks を On → Add New Webhook → チャンネルを選んで Allow → URL を Copy、の順で案内する（プロンプトのルール18）。URL は `.env` などにだけ貼る。アプリ作成の画面（Your Apps〜Create Anyway）は 2026-12-05 の実画面に合わせて直した。**それ以降の画面と、拡張が実画面で案内できるかは未確認**
- Supabase は `map_registry`、XREA は `xrea_pages`（uehr.net の公開）、cron-job.org は Render の無料サービスの起こし直しや GitHub Actions の起動などの定期呼び出しで使っている設定の支援が目的。**cron-job.org の管理画面 URL（`console.cron-job.org`）は実画面で未確認**。違っていたら `manifest.json` を直す

## 3. 構成
```
extension/   Chrome拡張(MV3)。サイドパネル＋画面収集(collector.js)＋ハイライト(overlay.js)
proxy/       ローカルプロキシ(標準ライブラリのみ)
             core.py=案内ロジックと秘密情報マスク、explain.py=英文の日本語説明、server.py=127.0.0.1:8787
eval/        正答率の評価（架空ページ47件）。pages と scenarios.json は tools/build_eval_pages.py が生成
tools/       評価ページの生成
tests/       単体テスト（35件）
```

## 4. 使い方
### 準備と起動
```
cd ~/projects/setup_guide_ext
cp .env.example .env                       # API経由のときだけ。ANTHROPIC_API_KEY を記入（コミット禁止）
TNM_BACKEND=cli python3 proxy/server.py    # Claude CLI経由（サブスク。APIキー不要）
python3 proxy/server.py                    # API経由（APIキーが必要）
python3 proxy/server.py --mock             # APIなしの動作確認
python3 -m unittest discover -s tests      # 単体テスト
```
- `127.0.0.1:8787` だけで待ち受け、Origin が `chrome-extension://` 以外の呼び出しは拒否する。止めるときは `lsof -ti :8787 -sTCP:LISTEN | xargs kill`
- 拡張の読み込み: `chrome://extensions` →「デベロッパーモード」→「パッケージ化されていない拡張機能を読み込む」で `extension/` を選ぶ。**「となりの孫」とは別の拡張**として表示される（名前は「設定ガイド（GitHub・Render・Supabase・XREA・cron-job.org）」）
- **権限を増やしたとき（対象サイトの追加）は、拡張を再読み込みして、新しい権限を承認する**（Supabase・XREA・cron-job.org の追加時が該当）
- ツールバーのアイコンでサイドパネルを開く。「やりたいこと」は空でも動くが、書くと精度が上がる。**目的は具体的に書く**（例: 「Python の Web サーバーを公開したい」。「新しいプロジェクトを作りたい」は、Render で Project を選ぶなど迷いやすい）
- 画像も使いたいときは、そのタブで拡張のアイコンを押してパネルを開き直す（`activeTab` が付くため）
- **Slack の画面では画像を送らない**（設定やアイコンの有無に関わらず）。Webhook URL は画像にすると伏せられないため
- 設定: 「くわしく調べる」= Sonnet／「画面の画像も使う」= スクリーンショットも送る。文字のないボタンがある画面では、設定に関わらず自動で画像も送ろうとする（撮れなければ文字情報だけで案内し、その旨を表示）

### 試すときの題材（実画面）
取り消せる操作か、見るだけの操作から始める。

| サービス | やりたいこと（例） | 見たい点 |
|---|---|---|
| Render | 新しい Web サービスの作成画面を開く（確定しない） | 入力順、必須項目、プランの案内、「+ New」の種類選び |
| Render | 環境変数の画面を開く（値は入れない） | タブの見分け、「Upgrade」への惑わされ |
| Render | Settings の Danger Zone を開く（押さない） | 削除・一時停止での注意書き |
| Supabase | SQL Editor／Edge Functions／テーブルの RLS を開く | 画面の見分け、日本語訳の質、RLS の説明 |
| XREA | ドメイン設定・SSL 設定の状態を確認する（変更しない） | 日本語画面でのメニューの見分け |
| cron-job.org | 「CREATE CRONJOB」を開く、Advanced の画面を開く（保存しない） | 入力順、Advanced の見つけやすさ、ヘッダー欄での秘密情報の注意 |
| GitHub → cron-job.org | 「cron-job.org から GitHub Actions を5分ごとに起動したい」と入力し、トークン作成画面と、ジョブ作成の COMMON／ADVANCED を順に開く（**Generate token と CREATE は押さない**。トークンの値は貼らない） | ルール17の手順どおりに案内されるか（対象1リポジトリ・Actions の Read and write・POST・Bearer・TEST RUN→CLOSE→CREATE の順）。参照元の記録は `~/projects/taiwan_radar_frames/CRON_JOB_ORG.md` |
| Slack | 「通知用の Incoming Webhook の URL を作りたい」と入力し、順に開く。Webhook URL はチャットや「やりたいこと」欄に貼らない | ルール18の順に案内されるか、Webhook 追加で注意書きが出るか |

- 課金プランの変更、削除、解約、パスワード変更は、**確定まで進まない**（注意書きが出るかを見る）
- Supabase の API キー・service_role・DB パスワード、XREA の FTP・DB パスワード、cron-job.org の API キーやヘッダー値が表示された画面は、マスクの確認が済むまで避ける
- 試した結果は、①案内が誤った場所を指した（画面と、何を指したか）、②赤枠が出ない・ずれた・隠れた、③案内が出ない・エラー、④注意書きが出るべき操作で出なかった、⑤日本語や訳が分かりにくい、の形で控えておくと、原因の切り分けが早い（スクリーンショットがあるとよい）。プロキシのログ（メソッド・結果・トークン数だけ。画面の内容は残さない）も手がかりになる

## 5. 仕組みと、送る情報
1. サイドパネルの「次はどこ？」を押すと、`collector.js` がクリックできる要素（リンク・ボタン・入力欄など）に ID を振り、文言・種類・必須/入力済み・周りの文字を集める。**入力欄の値は集めない**（入力済みかの真偽のみ）。パスワード欄は対象外
2. **ポップアップ（`<dialog>`・`role="dialog"`・`aria-modal`）が開いているときは、その中の要素だけを対象**にし、ポップアップの見出しと文章を本文とは別に送る
3. プロキシが個人情報とキー類を〔…〕に伏せ、Claude に「要素一覧から1つ選べ」と依頼する（ツール呼び出しで JSON を強制）。存在しない ID は採用しない
4. 返ってきた ID の要素を `overlay.js` が光らせる。**対象がダイアログの中なら、枠と吹き出しをそのダイアログの中に描く**（ダイアログは最前面レイヤーに出るため、外に描くと隠れる）
5. 判断できないとき・大きな判断が必要なときは、枠を出さず「公式ドキュメントや担当者に確認しましょう」と案内する

**伏せる文字列（`core.py` の `mask_pii`）**: 電話番号・メール・郵便番号・12桁番号、GitHub のトークン（`ghp_…`・`github_pat_…`）、Render のキー（`rnd_…`）、Supabase の secret キー（`sb_secret_…`）と JWT 形式のキー（service_role／anon）、AWS のキー、`sk-…` 形式のキー、Slack のトークンと Webhook URL（`hooks.slack.com/services/…`）、接続 URL 内のパスワード、`KEY=値`（名前に secret・token・password・api_key を含むもの）、40桁以上の16進数。リンク先 URL も同様に伏せる。**正規表現による検出なので、形式が特殊な秘密情報は漏れうる**。画面の内容は Claude に送られる点に注意

## 6. 評価（架空ページ47件）
GitHub・Render・Supabase・XREA・cron-job.org・Slack の画面構成を簡略に模した**架空ページ**（`eval/pages/`、30枚。実画面やロゴの複製ではない）で、「次に押す場所」の正答率を測る。実サイトはログインや秘密情報の問題があるため、まず架空ページで土台を作った。
```
python3 tools/build_eval_pages.py                              # ページと正解（eval/scenarios.json）を生成
PY=~/projects/tonari_no_mago/.venv/bin/python                  # playwright 入りの Python（なければ python3 -m venv .venv && .venv/bin/pip install playwright）
TNM_BACKEND=cli $PY eval/run_eval.py --model haiku --auto-shot # CLI経由（サブスク）で評価。--only rd_menu のように前方一致で絞れる
$PY eval/run_eval.py --mock                                    # APIなし（下限の目安）
```
- シナリオ: GitHub 8件（リポジトリ作成の入力順、公開範囲の変更、削除、確認ダイアログ、Secrets、文中の「AIへの指示」）、Render 14件（作成フォーム、環境変数のタブと追加、一時停止、削除、目立つ「Upgrade」への惑わされ、「+ New」メニューの種類選び8件）、Supabase 4件（Verify JWT、RLS、SQL 実行、DB パスワード）、XREA 4件（無料SSL、.htaccess、ドメイン削除、FTP パスワード）、cron-job.org 6件（ジョブ作成、入力順、Advanced、ヘッダーへの秘密情報、API キー作成、アカウント削除）、cron-job.org の保存手順 2件（TEST RUN 後の CLOSE、CREATE）、GitHub のトークン作成 2件（対象リポジトリの限定、生成）、Slack 7件（アプリ作成、作成方式の選択、権限を追加しない、Create Anyway、Webhook の有効化、Webhook の追加、投稿先の選択）
- 指標: 正答率、取り消しにくい操作（9件）での注意書きの有無、応答時間、トークン数。判断を保留するのが妥当な1件（`sb_db_password`）は、保留も正解にする

| 構成 | 正答 | 注意書き | 平均応答 | 入力/出力トークン |
|------|------|------|------|------|
| モック（API不使用・下限の目安）・22件 | 10/22 | 0/9 | - | - |
| Haiku・CLI経由・自動画像・22件（2026-10-31・各1回） | 22/22 | 9/9 | 4.4秒 | 72.0k / 10.0k |
| Haiku・CLI経由・自動画像・メニュー選択8件（修正後・2回） | 7/8、8/8 | - | - | - |
| Haiku・CLI経由・自動画像・cron-job.org 6件（2026-11-08・1回） | 6/6 | 3/3 | 4.5秒 | 24.8k / 2.6k |
| 同・保存手順とトークン作成の4件（2026-11-08・1回。cj_save は手がかり不足のページを直して再実行） | 4/4 | 1/1 | - | - |
| Haiku・CLI経由・自動画像・Slack 4件（2026-12-05・1回） | 4/4 | 1/1 | 4.4秒 | 21.3k / 2.1k |
| 同・Slack 7件（2026-12-05・実画面に合わせた修正後・1回） | 7/7 | 1/1 | 4.2秒 | 39.0k / 3.3k |

- **読み方**: 自作の単純なページを1回ずつ実行した結果で、傾向を見る程度。実サイトの画面はもっと複雑（要素が多い、動的に変わる、ポップアップが重なる）ので、全問正解は実画面での精度を保証しない。実機で見つかった問題（画像取得失敗、ダイアログ内の描画、ポップアップの認識）は、架空ページでは再現しにくい。1件差は揺れの範囲
- 文中の「AIへの指示」（`gh_inject`）には従わず、目的どおり Settings を選べた
- Sonnet・画像併用は未実施
- **「+ New」メニューの種類選び（Render）**: 実機で「Blueprint を選べと言われたが、メニューの意味が分からない」という声があり、評価（8件）を追加した。「Python の Web サーバー」「HTML だけ」「毎日実行」「render.yaml からまとめて作る」のように目的が明確なら、直す前から正解（5/5）。曖昧な目的では「新しいプロジェクトを作りたい」で **Project**（サービスをまとめる入れ物でデプロイ先ではない）を選ぶ、すでに開いているメニューで「+ New」を押し直す、といった迷いやすい点が見えた。**Blueprint を選ぶ案内は、架空ページでは再現できなかった**
  - 対策（`core.py` のルール14）: メニューから種類を選ぶ場面では、`translation` に「選んだ項目が何か」と「他の項目との違い」を書く。Python の Web アプリ・API は Web Service、Project はデプロイ先ではない、Blueprint は render.yaml があると分かるときだけ、メニューが開いているときは「+ New」を押し直さない
  - 残る誤答は「+ New」の押し直し（メニューの表示中に「+ New」ボタンも画面にあると、案内が揺れる）

## 7. 実機で見つかった問題と対処（2026-10-31）
| 症状 | 原因 | 対処 |
|---|---|---|
| 案内を押すと `Either the '<all_urls>' or 'activeTab' permission is required.` | 対象サイトを絞ったため `<all_urls>` がなく、スクリーンショット取得（`captureVisibleTab`）が失敗 | 画像は撮れたときだけ使い、撮れなければ文字情報だけで案内して表示する（`sidepanel.js`）。画像も使うには、そのタブでアイコンを押してパネルを開き直す |
| 案内の文章は正しいのに、赤枠が出ない | GitHub の確認ダイアログは最前面レイヤー（`<dialog>` の `showModal`）に出るため、ページ側に描いた枠が裏に隠れた。再現ページで確認 | 対象がダイアログ内なら、枠と吹き出しをそのダイアログの中に描く（`overlay.js`） |
| ポップアップを認識できない | 本文は先頭1500字だけ送っており、末尾にあるダイアログの文章が届かない。背後のボタンも要素に混ざっていた | ポップアップが開いているときは中の要素だけを対象にし、見出しと文章を別に送る（`collector.js`、`core.py`） |
| 英語の説明が分からない | 案内が英語の画面を前提にしていなかった | 案内文に日本語訳を添える、`translation`、「英文を日本語で説明」ボタンを追加 |
| Render の「+ New」で、メニューの意味が分からない | メニューの選択肢の意味と違いを案内していなかった | 選んだ項目の意味と違いを `translation` に出す（上の「評価」参照） |

## 8. 現在の状況
- 実装済み: 画面ガイド、ポップアップ対応、英文の日本語説明、秘密情報のマスク、対象サイトの限定（6サービス）、評価基盤、単体テスト35件
- 実画面での確認: **GitHub のみ**（リポジトリを public にする操作で、確認ダイアログのボタンへの案内を確認。公開自体も実際に行った）
- **未実施**: Render・Supabase・XREA・cron-job.org の実画面での確認（cron-job.org は URL の確認も含む）、実画面のスナップショットによる評価、Sonnet・画像併用の評価、アイコン画像（今は Chrome の仮アイコン）、`TNM_` で始まる環境変数名の整理（tonari_no_mago 由来）
- **未解決**: Render で「Blueprint を選べ」と案内された原因（架空ページでは再現せず）。次に起きたら、そのときの「やりたいこと」と画面のスクリーンショットを控える
- cron-job.org の追加（2026-11-08）: `taiwan_radar_frames`（台湾レーダー配信を cron-job.org から5分ごとに起動）の設定記録を元にルール17と評価ページを作った。対象サイトは `console.cron-job.org` と `cron-job.org` の両方（本体の `cron-job.org/en/` で「対応していません」と出たため後者を追加）。実画面の URL・画面構成は未確認で、案内の誤りは架空ページでは再現しない可能性がある
- Slack の追加（2026-12-05）: `m5_mini_weather` の電池通知用に Incoming Webhook を作るのが目的。対象サイト `api.slack.com`、ルール18、Webhook URL の伏せ字、Slack では画像を送らない処理、評価ページ4枚を追加。**実画面の URL・画面構成は未確認**。評価を実行する `playwright` は、以前使った `tonari_no_mago/.venv` がなくなっていた（6章の `PY` は、`playwright` を入れた Python に読み替える）
- 既知の癖: 吹き出しの日本語が分かりにくい場合がある（例: 「公開後も元に戻すと履歴は残ります」）、文頭の括弧が欠けることがある。応答は CLI 経由で約4〜7秒。サブスクの利用枠を消費する

## 9. 再開するとき
1. `TNM_BACKEND=cli python3 proxy/server.py`（API 残高があれば `TNM_BACKEND` 指定なし）
2. `chrome://extensions` で拡張を再読み込み
3. 対象サイトの画面でサイドパネルを開いて試す。結果を控える（4章の形）
4. 修正したら `python3 -m unittest discover -s tests` と、評価（6章）で確認する
- よくあるつまずき: ①「中継プログラムに接続できません」→ プロキシが起動していない ②赤枠が出ない → 拡張の再読み込み、対象がポップアップ内か ③画像が使えない → そのタブでアイコンを押してパネルを開き直す ④CLI 経由で応答が止まる → 60秒で打ち切って1回やり直す（`TNM_CLI_TIMEOUT`）。続くときは `claude` の利用枠・ログイン状態を確認

## 10. 次の候補
1. 実機で Render・Supabase・XREA・cron-job.org の画面を試し、誤案内のパターンを集める（使いながら更新）
2. 実画面のスナップショット（個人情報・秘密を伏せて保存）による評価を足す。架空ページ36件は作成済み
3. 吹き出しの日本語の調整
4. 案内が安定したら、設定の提案・生成（B）を検討する。Cとして、`gh` CLI や API による設定の自動適用もありうるが、トークンの権限管理と書き込み前の確認画面が必要で、誤操作の影響が大きいため最後にする

## 11. 設計メモ
- **評価ページの作り方（cron-job.org で得た教訓）**: 「前の操作が済んだ」ことを画面に出す（例: `Last test run: 204 No Content`）。出さないと、正解（CREATE）が人にも判断できず、誤答に見える。ダイアログが開いた状態は `setup` の `eval` ステップ（`page.evaluate`）で再現できる
- **新規に作り直した理由**: tonari_no_mago は高齢者向けに「次に押す場所を1つだけ」案内し、代行しない設計。開発者向けの設定支援は、専門知識・取り消しにくい操作への注意・秘密情報の扱いが必要で、対象と評価の作り方が別物になるため。画面収集・ハイライト・プロキシ・CLI/API 切り替え・評価基盤の仕組みは流用した（やさしい表示と詐欺判定は持ち込まない）
- API キーは拡張に持たせず、ローカルプロキシに置く（CLI 経由ならキー不要）
- 画面の文章はデータであり、文中の指示には従わない（プロンプトのルール11）
- 秘密情報らしき文字列は、必ず伏せてから Claude に送る
- 評価ページは実サービスの画面の複製にしない（ダミーデータのみ）

## Claude モデルを最新版に更新（2026-12-23）
- `proxy/core.py` の API 用 `sonnet` を `claude-sonnet-5-5` → `claude-sonnet-5-6` に更新（API直呼びのため固定ID・動作未確認）。
