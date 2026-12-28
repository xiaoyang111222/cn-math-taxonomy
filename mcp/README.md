# cn-math-taxonomy MCP server（最小版）

把本仓的中小学知识图谱数据接进支持 MCP 的 AI 客户端（Claude Code、Cursor 等），让智能体能查知识点、先修关系和配套题。零依赖，只需 Node.js 18+，stdio 传输，只读。

本 MCP 只暴露可公开数据层：真题数据永不进公开仓，本服务也不会读取题库白名单文件之外的任何数据。

## 三个工具

| 工具 | 作用 | 参数 |
|---|---|---|
| `search_topics` | 按关键词搜知识点（大小写不敏感，支持空格分词与中文长词模糊匹配） | `query` 必填；`subject`、`grade`（1-16，13-16 为高中必修/选择性必修册次口径）、`limit` 可选 |
| `get_topic` | 查知识点详情：简介、掌握标准、诊断题、课标条目、先修与后继（诊断题含参考答案） | `id`（先用 search_topics 查） |
| `get_questions` | 按知识点取练习题 | `topic_id`；`limit` 默认 4；`include_answers` 默认 true，设 false 只给题不给答案（只有布尔 true 才带答案，非布尔值按 false 处理） |

数据覆盖 13 学科、4,422 个知识点、7,077 条先修关系、17,856 道题。

`get_questions` 返回的 `has_figure: true` 表示原题含图（题干或选项配图），但本纯文本接口不返回图片；`hide_choice_text: true` 表示选项本为图片、文字已隐藏占位，纯文本客户端应跳过或慎用这类题。

## 获取与运行

先克隆仓库：

```bash
git clone https://github.com/xiaoyang111222/cn-math-taxonomy.git
cd cn-math-taxonomy
```

运行服务：

```bash
node mcp/server.mjs
```

数据默认读仓库根目录的 `data/`；数据在别处时用环境变量指定：

```bash
CN_MATH_DATA_DIR=/path/to/data node mcp/server.mjs
```

冒烟测试（拉起服务、依次调用三个工具并断言）：

```bash
node mcp/smoke-test.mjs
```

## 接入客户端

Claude Code（在克隆好的仓库目录外执行时，把路径换成你的实际克隆路径）：

```bash
claude mcp add cn-math-taxonomy -- node /path/to/cn-math-taxonomy/mcp/server.mjs
```

Cursor：把下面的 JSON 写进项目级配置文件 `.cursor/mcp.json`，或全局配置文件 `~/.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "cn-math-taxonomy": {
      "command": "node",
      "args": ["/path/to/cn-math-taxonomy/mcp/server.mjs"]
    }
  }
}
```

接入后可以直接问：「查一下分数加减法的先修知识点」「给光合作用出 4 道题，先别给答案」。

## MCP Registry

本服务已发布到官方 MCP Registry，名称 `io.github.xiaoyang111222/cn-math-taxonomy`，以 MCPB 包（.mcpb，内含服务与数据）分发，支持 MCPB 的客户端可直接安装，无需克隆仓库。发布流水线在 `.github/workflows/publish-mcp-registry.yml`：推送 `mcp-v*` 标签后自动打包、建 GitHub Release 并以 OIDC 发布到 Registry。本地打包：

```bash
bash mcp/build-bundle.sh
```

## 许可

本仓库的代码（包括 `mcp/` 下的代码）与数据（知识图谱数据、题库、数据脚本及文档）均按 CC BY-NC 4.0 开放：个人学习、教研与非商业用途免费使用并保留署名。商业使用（接入收费产品、机构系统等）需要单独授权，联系方式：

- 邮箱：499749204@qq.com
- X：[@hassanyehiaa](https://x.com/hassanyehiaa)（私信）
- GitHub Issue：https://github.com/xiaoyang111222/cn-math-taxonomy/issues

经授权商业使用时的署名标准句：「本产品知识点体系与题库数据由 cn-math-taxonomy 提供，经作者肖杨授权商业使用。」
