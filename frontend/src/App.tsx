/**
 * A2UI MVP - 主应用
 */

import React from "react";
import { Send, Loader2, Sparkles } from "lucide-react";
import { A2UIRenderer } from "./A2UIRenderer";
import { A2UIMessage } from "./types";

// ============ 主应用 ============

function App() {
  const [messages, setMessages] = React.useState<A2UIMessage[]>([]);
  const [input, setInput] = React.useState("");
  const [isLoading, setIsLoading] = React.useState(false);
  const [selectedExample, setSelectedExample] = React.useState<string | null>(null);
  
  const messagesEndRef = React.useRef<HTMLDivElement>(null);

  // 滚动到底部
  React.useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // 加载预设示例
  const loadExample = async (exampleId: string) => {
    setIsLoading(true);
    setSelectedExample(exampleId);
    setMessages([]);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ use_example: exampleId }),
      });

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) return;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const text = decoder.decode(value);
        const lines = text.split("\n");

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            const data = line.slice(6);
            if (data === "[DONE]") continue;

            try {
              const msg = JSON.parse(data);
              setMessages((prev) => [...prev, msg]);
            } catch (e) {
              console.error("Parse error:", e);
            }
          }
        }
      }
    } catch (error) {
      console.error("加载示例失败:", error);
    } finally {
      setIsLoading(false);
    }
  };

  // 发送消息
  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    setIsLoading(true);
    const userMessage = input;
    setInput("");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage }),
      });

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) return;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const text = decoder.decode(value);
        const lines = text.split("\n");

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            const data = line.slice(6);
            if (data === "[DONE]") continue;

            try {
              const msg = JSON.parse(data);
              setMessages((prev) => [...prev, msg]);
            } catch (e) {
              console.error("Parse error:", e);
            }
          }
        }
      }
    } catch (error) {
      console.error("发送失败:", error);
    } finally {
      setIsLoading(false);
    }
  };

  // 处理按键
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  // 处理动作
  const handleAction = (actionName: string, payload?: Record<string, unknown>) => {
    console.log("Action:", actionName, payload);
    // 这里可以发送动作到后端
  };

  return (
    <div className="app">
      {/* 头部 */}
      <header className="header">
        <div className="header-content">
          <div className="logo">
            <Sparkles size={24} />
            <h1>A2UI MVP</h1>
          </div>
          <p className="subtitle">Agent-to-UI 最小可行实现</p>
        </div>
      </header>

      {/* 示例选择 */}
      <div className="examples-bar">
        <span className="examples-label">快速示例：</span>
        <button
          className={`example-btn ${selectedExample === "restaurant_booking" ? "active" : ""}`}
          onClick={() => loadExample("restaurant_booking")}
        >
          🍽️ 餐厅预订
        </button>
        <button
          className={`example-btn ${selectedExample === "login_form" ? "active" : ""}`}
          onClick={() => loadExample("login_form")}
        >
          🔐 登录表单
        </button>
        <button
          className={`example-btn ${selectedExample === "survey_form" ? "active" : ""}`}
          onClick={() => loadExample("survey_form")}
        >
          📊 调查问卷
        </button>
      </div>

      {/* 主内容区 */}
      <main className="main">
        {messages.length === 0 ? (
          <div className="empty-state">
            <Sparkles size={48} className="empty-icon" />
            <h2>开始创建 UI</h2>
            <p>选择一个预设示例，或输入你的需求让 AI 生成界面</p>
            <div className="quick-prompts">
              <button onClick={() => setInput("创建一个注册表单")}>
                创建注册表单
              </button>
              <button onClick={() => setInput("创建一个联系表单")}>
                创建联系表单
              </button>
              <button onClick={() => setInput("创建一个产品展示卡片")}>
                创建产品卡片
              </button>
            </div>
          </div>
        ) : (
          <div className="a2ui-container">
            <A2UIRenderer messages={messages} onAction={handleAction} />
            <div ref={messagesEndRef} />
          </div>
        )}

        {isLoading && (
          <div className="loading-indicator">
            <Loader2 className="spin" size={24} />
            <span>生成中...</span>
          </div>
        )}
      </main>

      {/* 输入区 */}
      <footer className="footer">
        <div className="input-container">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="描述你想要的界面，例如：创建一个登录表单"
            disabled={isLoading}
          />
          <button
            className="send-btn"
            onClick={sendMessage}
            disabled={isLoading || !input.trim()}
          >
            {isLoading ? <Loader2 className="spin" size={20} /> : <Send size={20} />}
          </button>
        </div>
      </footer>
    </div>
  );
}

export default App;

// ============ 样式（内联） ============

const styles = `
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 24px;
  text-align: center;
  color: white;
}

.header-content {
  max-width: 800px;
  margin: 0 auto;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 8px;
}

.logo h1 {
  font-size: 28px;
  font-weight: 700;
}

.subtitle {
  opacity: 0.9;
  font-size: 14px;
}

.examples-bar {
  background: white;
  padding: 16px 24px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid var(--border);
  overflow-x: auto;
}

.examples-label {
  font-size: 14px;
  color: var(--text-secondary);
  white-space: nowrap;
}

.example-btn {
  padding: 8px 16px;
  border-radius: 20px;
  border: 1px solid var(--border);
  background: white;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
}

.example-btn:hover {
  background: var(--background);
}

.example-btn.active {
  background: var(--primary-color);
  color: white;
  border-color: var(--primary-color);
}

.main {
  flex: 1;
  overflow-y: auto;
  background: var(--background);
  padding: 24px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  text-align: center;
  color: var(--text-secondary);
}

.empty-icon {
  margin-bottom: 16px;
  color: var(--primary-color);
}

.empty-state h2 {
  color: var(--text-primary);
  margin-bottom: 8px;
}

.quick-prompts {
  display: flex;
  gap: 12px;
  margin-top: 24px;
}

.quick-prompts button {
  padding: 10px 20px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: white;
  cursor: pointer;
  transition: all 0.2s;
}

.quick-prompts button:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.loading-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 24px;
  color: var(--text-secondary);
}

.spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.footer {
  background: white;
  padding: 16px 24px;
  border-top: 1px solid var(--border);
}

.input-container {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  gap: 12px;
}

.input-container input {
  flex: 1;
  padding: 14px 20px;
  border: 1px solid var(--border);
  border-radius: 12px;
  font-size: 15px;
  outline: none;
  transition: border-color 0.2s;
}

.input-container input:focus {
  border-color: var(--primary-color);
}

.send-btn {
  padding: 14px 20px;
  border-radius: 12px;
  border: none;
  background: var(--primary-color);
  color: white;
  cursor: pointer;
  transition: background 0.2s;
}

.send-btn:hover:not(:disabled) {
  background: var(--primary-hover);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .examples-bar {
    padding: 12px 16px;
  }
  
  .quick-prompts {
    flex-direction: column;
  }
  
  .input-container input {
    font-size: 16px;
  }
}
`;

// 注入样式
const styleElement = document.createElement("style");
styleElement.textContent = styles;
document.head.appendChild(styleElement);
