# 安装 A9 只读 MCP 服务器

官方 MCP Registry 条目：`io.github.quziheng9527-bot/a9-mcp-readonly` v1.0.0（active）。Registry 地址（匿名可读）：https://registry.modelcontextprotocol.io/v0.1/servers/io.github.quziheng9527-bot%2Fa9-mcp-readonly/versions/latest

## 安装（MCPB）

下载：https://github.com/quziheng9527-bot/SHAOHAO/releases/download/v1.1.4/a9-mcp-readonly-1.0.0.mcpb
SHA-256：`155779604598d90c999602a350e0ba3c90c2c3c85fcf8a5e2491b6ead44dbe70`

用支持 MCPB 的客户端安装该 bundle，或手动下载校验后配置。

## 通用 stdio 配置

先下载并解压 MCPB 到本地目录：

```json
{
  "mcpServers": {
    "a9": {
      "command": "python",
      "args": ["<解压目录>/server/server.py"],
      "env": { "A9_ENDPOINT": "http://127.0.0.1:18081" }
    }
  }
}
```

`A9_ENDPOINT` 必须指向一个正在运行的 A9 只读 HTTP 端点；没有该端点时工具返回 `isError: true`。

## 工具

`a9_health`、`a9_computation_objects`、`a9_structured_latest`、`a9_events_tail`。全部为 GET 只读请求；无写入、无 POST、不触碰母系统或原生动力学。

## 边界

本服务器只暴露只读观察面。它不安装、不启动 A9，也不提供任何写入或控制能力。
