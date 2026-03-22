# A2UI MVP - Agent-to-UI 最小可行实现

> 基于 Google A2UI 开源规范的 MVP 实现，让 AI Agent 能够生成动态、交互式的用户界面。

## 📖 项目简介

A2UI（Agent-to-UI）是一种**声明式 UI 协议**，允许 AI Agent 通过 JSON 消息流式生成用户界面，而不是返回纯文本。本 MVP 实现了 A2UI v0.8 规范的核心功能。

### 核心特性

- ✅ **声明式组件**：通过 JSON 描述 UI，不执行代码
- ✅ **数据绑定**：UI 与数据模型分离，支持响应式更新
- ✅ **流式渲染**：支持渐进式 UI 构建
- ✅ **跨平台**：Agent 生成的 JSON 可被任意前端框架渲染
- ✅ **安全**：组件来自预定义目录，Agent 无法注入恶意代码

### 技术架构

```
┌─────────────────┐      JSONL      ┌─────────────────┐
│   AI Agent      │ ───────────────>│   A2UI Client   │
│  (Python/LLM)   │                 │   (React/Web)   │
└─────────────────┘                 └─────────────────┘
        │                                    │
        │ 1. 生成 A2UI JSON                  │
        │ 2. 通过 SSE/WebSocket 发送         │
        │                                    │ 3. 解析消息
        │                                    │ 4. 渲染组件
        │                                    │ 5. 用户交互
        └────────────────────────────────────┘
```

## 🚀 快速开始

### 前置要求

- Node.js 18+
- Python 3.10+（后端 Agent）
- OpenAI API Key 或其他兼容的 LLM API

### 1. 克隆项目

```bash
git clone https://github.com/CatComi/a2ui-mvp.git
cd a2ui-mvp
```

### 2. 配置环境变量

复制环境变量模板：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填写你的 LLM 配置：

```env
# LLM 配置（必填）
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1  # 或其他兼容 API
LLM_MODEL=gpt-4o-mini

# 服务器配置（可选）
PORT=3000
```

### 3. 安装依赖

**前端：**
```bash
cd frontend
npm install
```

**后端 Agent：**
```bash
cd agent
pip install -r requirements.txt
```

### 4. 启动服务

**启动后端 Agent（终端 1）：**
```bash
cd agent
python server.py
```

**启动前端（终端 2）：**
```bash
cd frontend
npm run dev
```

访问 http://localhost:5173 开始使用！

## 📁 项目结构

```
a2ui-mvp/
├── README.md                 # 本文档
├── .env.example              # 环境变量模板
├── agent/                    # Python Agent 后端
│   ├── server.py            # FastAPI 服务器
│   ├── a2ui_agent.py        # A2UI Agent 实现
│   ├── a2ui_schema.py       # A2UI 消息构建器
│   └── requirements.txt     # Python 依赖
├── frontend/                 # React 前端
│   ├── src/
│   │   ├── App.tsx          # 主应用
│   │   ├── A2UIRenderer.tsx # A2UI 渲染器
│   │   ├── components/      # UI 组件目录
│   │   └── types.ts         # TypeScript 类型
│   ├── package.json
│   └── vite.config.ts
└── examples/                 # 示例 A2UI 消息
    ├── restaurant_booking.json
    ├── form_generator.json
    └── dashboard.json
```

## 🎯 核心概念

### 1. 消息类型（v0.8）

A2UI 使用 JSONL（每行一个 JSON）格式传输消息：

```jsonl
{"surfaceUpdate": {"surfaceId": "main", "components": [...]}}
{"dataModelUpdate": {"surfaceId": "main", "contents": [...]}}
{"beginRendering": {"surfaceId": "main", "root": "root-component"}}
```

**消息类型：**
- `surfaceUpdate` — 定义/更新组件
- `dataModelUpdate` — 更新数据模型
- `beginRendering` — 通知客户端开始渲染
- `deleteSurface` — 删除 UI 表面

### 2. 组件系统

A2UI 提供**预定义组件目录**，Agent 只能使用这些组件：

**布局组件：**
- `Column` — 垂直布局
- `Row` — 水平布局
- `Card` — 卡片容器
- `List` — 列表容器

**显示组件：**
- `Text` — 文本
- `Image` — 图片
- `Icon` — 图标
- `Divider` — 分隔线

**交互组件：**
- `Button` — 按钮
- `TextField` — 文本输入
- `CheckBox` — 复选框
- `Slider` — 滑块
- `DateTimeInput` — 日期时间选择
- `MultipleChoice` — 多选/单选

### 3. 数据绑定

组件通过 JSON Pointer 绑定到数据模型：

```json
{
  "id": "email-input",
  "component": {
    "TextField": {
      "label": {"literalString": "Email"},
      "text": {"path": "/user/email"}
    }
  }
}
```

当数据模型更新时，UI 自动响应。

### 4. 流式更新

Agent 可以**渐进式**发送 UI 更新：

```jsonl
{"surfaceUpdate": {"surfaceId": "main", "components": [{"id": "header", ...}]}}
{"surfaceUpdate": {"surfaceId": "main", "components": [{"id": "body", ...}]}}
{"dataModelUpdate": {"surfaceId": "main", "contents": [...]}}
{"beginRendering": {"surfaceId": "main", "root": "header"}}
{"surfaceUpdate": {"surfaceId": "main", "components": [{"id": "footer", ...}]}}
```

## 🔧 开发指南

### 创建自定义 Agent

```python
from a2ui_agent import A2UIAgent

agent = A2UIAgent(
    api_key="your_key",
    model="gpt-4o-mini"
)

# 定义 Agent 系统提示
system_prompt = """
你是一个餐厅预订助手。使用 A2UI 组件生成预订表单：
- 日期选择（DateTimeInput）
- 人数选择（Slider）
- 联系方式（TextField）
- 提交按钮（Button）
"""

# 处理用户消息
async def handle_message(user_input: str):
    async for message in agent.chat(user_input, system_prompt):
        # message 是 A2UI JSON
        yield message
```

### 添加自定义组件

1. 在 `frontend/src/components/` 创建组件：

```tsx
// CustomChart.tsx
export function CustomChart({ data, config }) {
  return <div className="custom-chart">...</div>;
}
```

2. 在 `A2UIRenderer.tsx` 注册：

```tsx
const COMPONENT_MAP = {
  // ...标准组件
  CustomChart: CustomChart,
};
```

3. Agent 可以使用：

```json
{
  "id": "chart",
  "component": {
    "CustomChart": {
      "data": {"path": "/chartData"}
    }
  }
}
```

## 📚 示例场景

### 1. 餐厅预订表单

```
用户：帮我预订明晚 7 点的餐厅，2 人
Agent：生成包含日期、时间、人数的表单 UI
```

### 2. 数据可视化仪表盘

```
用户：显示本月销售数据
Agent：生成图表 + 数据表格的仪表盘 UI
```

### 3. 多步骤向导

```
用户：我想注册一个新账户
Agent：生成多步骤表单（基本信息 → 偏好设置 → 确认）
```

## 🌐 API 参考

### 后端 API

**POST /api/chat**

发送用户消息，接收 A2UI 流式响应。

```typescript
// 请求
{
  "message": "帮我预订餐厅",
  "sessionId": "optional-session-id"
}

// 响应（SSE 流）
data: {"surfaceUpdate": {...}}
data: {"dataModelUpdate": {...}}
data: {"beginRendering": {...}}
```

### 前端 API

**A2UIRenderer.render(messages, container)**

```tsx
import { A2UIRenderer } from './A2UIRenderer';

const renderer = new A2UIRenderer();
renderer.render(a2uiMessages, document.getElementById('app'));
```

## 🔒 安全性

A2UI 的安全设计：

1. **声明式，非可执行**：Agent 发送的是数据，不是代码
2. **组件白名单**：只能使用预定义的组件
3. **沙箱渲染**：前端完全控制渲染逻辑
4. **无 DOM 操作**：Agent 无法直接操作 DOM

## 🗺️ Roadmap

- [ ] 支持更多组件（Table, Chart, Map）
- [ ] 实现客户端 → Agent 的事件回传
- [ ] 支持 v0.9 规范
- [ ] 添加组件样式主题
- [ ] 集成更多 LLM（Claude, Gemini, 本地模型）

## 📖 参考资料

- [A2UI 官方仓库](https://github.com/google/A2UI)
- [A2UI 规范文档](https://a2ui.org)
- [Google 博客介绍](https://developers.googleblog.com/introducing-a2ui-an-open-project-for-agent-driven-interfaces/)

## 📄 License

MIT License

## 🤝 贡献

欢迎 Issue 和 PR！

---

**Made with ❤️ by OpenClaw Agent**
