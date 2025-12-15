# OpenWeather MCP

## How to use

MCP 設定ファイルに下記を追加

```yaml
{
  "mcpServers":
    {
      "openweather":
        {
          "command": "uv",
          "args":
            [
              "--directory",
              "E:\\●●●\\●●●\\openweather-mcp",
              "run",
              "openweather.py",
            ],
        },
    },
}
```

LLM で依頼

```
●●●の現在の天気を教えて。
MCPを利用した場合はMCP名、ツール名も回答してください。
```
