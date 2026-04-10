# Weather MCP（nekomcp_weather）設計

## 目的

ユーザーが指定した地名に対し、**Nominatim** で緯度・経度を解決し、**Open-Meteo** の 1 時間ごとの予報（気温・相対湿度・降水確率）を取得してテキストで返す MCP サーバーです。リポジトリ直下の `weather.py` は本仕様の対象外です。

## 構成

| モジュール | 役割 |
|------------|------|
| `validation` | 地名の前後空白除去、空文字・長さ上限（200 文字） |
| `protocols` | `Geocoder` / `HourlyForecastProvider`（外部依存の差し替え用） |
| `nominatim` | `NominatimGeocoder` — `GET https://nominatim.openstreetmap.org/search` |
| `open_meteo` | `OpenMeteoClient` — `GET https://api.open-meteo.com/v1/forecast`（hourly 変数は仕様どおり） |
| `service` | `WeatherReportService` — ジオコーディング失敗時メッセージと整形のオーケストレーション |
| `formatting` | 先頭 24 時間分の表形式テキスト |
| `weather` | FastMCP エントリ、`fetch_weather_for_place` で HTTP クライアント組み立て |

## HTTP とポリシー

- **User-Agent**: `constants.USER_AGENT` を Nominatim リクエストに付与（公開サービス利用ポリシーに沿った識別子）。
- **タイムアウト**: `httpx.AsyncClient(timeout=30.0)`。
- **エラー**: `httpx.HTTPError` はユーザー向け日本語メッセージに集約。

## テスト

- ユニット・結合とも **respx** で HTTP をモックし、ネットワークなしで実行。
- カバレッジ HTML: リポジトリルートで  
  `uv run --package nekomcp_weather pytest mcp_servers/weather/tests --cov=nekomcp_weather --cov-report=html:docs/coverage --cov-fail-under=90`

## ローカル手動確認

実 API を使ったコマンド例は [manual_testing.md](manual_testing.md) を参照。
