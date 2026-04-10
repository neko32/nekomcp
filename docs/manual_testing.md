# Weather MCP ローカル手動テスト

リポジトリルート（`nekomcp`）を前提にする。事前に `uv sync` を実行して依存関係を揃える。

## MCP サーバー起動（stdio）

Windows（PowerShell）:

```powershell
.\scripts_local\run_weather_mcp.ps1
```

Linux / macOS:

```bash
./scripts_local/run_weather_mcp.sh
```

起動後は MCP クライアントからツール `get_weather` / `get_weather_now` を呼び出す。

## クライアントなしで関数を直接叩く（実通信）

MCP を介さず、`nekomcp_weather.weather` の関数を Python から呼ぶ。Nominatim と Open-Meteo に実際にアクセスする。

### 24 時間予報（`get_weather` 相当）

PowerShell:

```powershell
Set-Location C:\dev\cursor\nekomcp
uv sync

uv run --package nekomcp_weather python -c "import asyncio; from nekomcp_weather.weather import fetch_weather_for_place; print(asyncio.run(fetch_weather_for_place('栃木県佐野市')))"

uv run --package nekomcp_weather python -c "import asyncio; from nekomcp_weather.weather import fetch_weather_for_place; print(asyncio.run(fetch_weather_for_place('NYC')))"
```

### 現在時刻ベース（`get_weather_now` 相当）

PC のローカル時刻を使う。補間ルールは `docs/api.md` の `get_weather_now` を参照。

```powershell
Set-Location C:\dev\cursor\nekomcp
uv sync

uv run --package nekomcp_weather python -c "import asyncio; from nekomcp_weather.weather import fetch_weather_now_for_place; print(asyncio.run(fetch_weather_now_for_place('栃木県佐野市')))"

uv run --package nekomcp_weather python -c "import asyncio; from nekomcp_weather.weather import fetch_weather_now_for_place; print(asyncio.run(fetch_weather_now_for_place('NYC')))"
```

### Bash 例（パスは環境に合わせる）

```bash
cd /path/to/nekomcp
uv sync

uv run --package nekomcp_weather python -c "import asyncio; from nekomcp_weather.weather import fetch_weather_for_place; print(asyncio.run(fetch_weather_for_place('栃木県佐野市')))"

uv run --package nekomcp_weather python -c "import asyncio; from nekomcp_weather.weather import fetch_weather_now_for_place; print(asyncio.run(fetch_weather_now_for_place('NYC')))"
```

## 注意

- **Nominatim** は公開 API のため、短時間に大量リクエストを送らない（公式の利用ポリシーに従う）。
- 取得失敗時は日本語のエラーメッセージ文字列が返ることがある。
