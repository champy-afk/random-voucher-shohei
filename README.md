# しょうへいくん改 Render版
## デプロイ
1. ZIPを展開し、中身を新しい非公開GitHubリポジトリの直下に配置します。render.yaml と package.json が直下にあることを確認してください。
2. Render の New → Blueprint からそのリポジトリを選択します。
3. 有料の Starter Web Service 1台と永続ディスク1 GBの料金を確認してから作成します。Static Site には対応していません。
4. 発行されたURLを開き、手動禁止リストと一括割り当て後の「基準coin帯で並べ替え」を確認します。

## 既存のNode Web Serviceで手動設定する場合
Node 22.14以上の22系、Build Command は npm run build && npm test、Start Command は npm start、Health Check は /healthz です。
永続ディスクのマウント先と環境変数 DATA_DIR は両方 /var/data としてください。ディスクがない場合は起動を停止します。
同じディスクとサービスを維持してください。ディスクを削除すると保存内容も失われます。

## データ
初回のみ seed.json から移行します。初期設定と合わせて手動禁止は作成時点の17件です。
以後は /var/data/shohei.sqlite を利用し、更新デプロイ時も既存の登録と解除を維持します。
元のSitesとは別のデータベースです。移行後は利用者全員に同じRenderのURLを共有してください。
URLを知る人は誰でも閲覧、禁止登録、解除ができます。
自動禁止は引き継ぎ時点の98件です。旧サイトの自動更新は含みません。更新する場合は client/trade-rules.json を差し替えて再デプロイします。
在庫と対象者のCSVはブラウザ内で処理します。
