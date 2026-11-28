Solution Lab 0.4.2 — 安定化版

1. 既存の0.4.1の5ファイルを手元に保存してください。
2. GitHub Settings > Pages > Source を GitHub Actions に変更します。
   これを先に行わないと旧方式でテスト前に公開される可能性があります。
3. リポジトリのルートに5つのアプリファイルと tests/browser_test.py を配置します。
   .github/workflows/solutionlab.yml も同じパスで配置します。
   Finderでは .github は隠しフォルダです（Command+Shift+.で表示）。
   Web UIでフォルダを追加できない場合は Add file > Create new file から
   tests/browser_test.py と .github/workflows/solutionlab.yml をそれぞれ作り、内容を貼り付けます。
4. Actions > Test and deploy Solution Lab で test と deploy が成功したか確認します。
   必要なら Run workflow で main を指定して実行します。
   test が失敗したら deploy は実行されません。公開中のサイトを確認し、失敗内容を共有してください。
5. iPhoneでオンライン状態でアプリを起動し、0.4.2が表示されるか確認。
   画面下の「最新版を確認」で更新を確認できます。更新が見つかった場合は更新ボタンを押します。
   旧版から最初に更新する際は旧版の更新挙動が適用されます。

検証: ChromiumのHTML直接読み込みで4テスト合格。URLアクセス制限によりPWA更新・オフラインの2テストは未実行。GitHub Actions未実行、iPhone未検証。
内部計算は丸め前の値。体積加成性、溶質損失なしを仮定。入力データを外部に送る機能は追加していません。
