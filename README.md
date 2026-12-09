# Threads自動投稿BOT（@vehiclelease0821）

`posts.csv` の予定日時（日本時間）になった「未投稿」の行を、Threads公式APIで投稿します。
投稿後は `状態` を「投稿済」にし、`投稿URL` を書き込んでこのリポジトリにコミットします。

- 実行: GitHub Actions（`.github/workflows/post.yml`）。各予定時刻と、その20分後に取りこぼし回収
- 1回の実行で投稿するのは1件まで。予定から6時間以上遅れた投稿は自動では出しません
- トピック列は Threads のトピックタグとして付けます
- 必要なSecret: `THREADS_ACCESS_TOKEN`（長期トークン、60日有効）
- 投稿内容の変更は `posts.csv` を編集してコミット。止めたい投稿は状態を「保留」などに
- 手動テスト: Actions → 「Threads自動投稿」→ Run workflow（dry_run=1 で投稿せず表示のみ）
