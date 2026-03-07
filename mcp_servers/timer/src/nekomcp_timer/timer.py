from mcp.server.fastmcp import FastMCP
from datetime import datetime

# "Timer"という名前のMCPサーバを作成
mcp = FastMCP("Timer")

@mcp.tool()
def get_time() -> str:
    """現在の時刻を HH:MM:SS 形式で返します。"""
    return datetime.now().strftime("%H:%M:%S")

@mcp.tool()
def get_date() -> str:
    """現在の日付を YYYY-MM-DD 形式で返します。"""
    return datetime.now().strftime("%Y-%m-%d")

def main():
    mcp.run()

if __name__ == "__main__":
    main()
    
    