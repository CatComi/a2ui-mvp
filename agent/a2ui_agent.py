"""
A2UI Agent - 使用 LLM 生成 A2UI 消息

核心逻辑：
1. 解析用户意图
2. 生成 A2UI 组件结构
3. 填充数据模型
4. 返回 A2UI JSON 消息流
"""

import os
import json
import logging
from typing import AsyncIterator, List, Dict, Any, Optional
from openai import AsyncOpenAI

from a2ui_schema import A2UIBuilder, ComponentType

logger = logging.getLogger(__name__)


# A2UI Agent 系统提示
A2UI_SYSTEM_PROMPT = """你是一个智能 UI 生成助手。当用户提出需求时，你需要生成 A2UI 格式的 JSON 来描述界面。

## A2UI 组件说明

你可以使用以下组件：

### 布局组件
- Column: 垂直布局容器，children 为子组件 ID 列表
- Row: 水平布局容器
- Card: 卡片容器，child 为单个子组件 ID

### 显示组件
- Text: 文本，text 为内容，usageHint 可以是 h1/h2/h3/body/caption
- Image: 图片，url 为图片地址
- Divider: 分隔线

### 交互组件
- Button: 按钮，child 为子组件 ID，action.name 为动作名称
- TextField: 文本输入，label 为标签，text.path 为数据路径
- CheckBox: 复选框，label 为标签，value.path 为数据路径
- Slider: 滑块，value.path 为数据路径，minValue/maxValue 为范围
- DateTimeInput: 日期时间选择，value.path 为数据路径
- MultipleChoice: 单选/多选，options 为选项列表

## 输出格式

你需要返回 JSON 数组，每个元素是一条 A2UI 消息：

1. surfaceUpdate: 定义组件
2. dataModelUpdate: 设置初始数据
3. beginRendering: 通知渲染

## 示例

用户："帮我创建一个登录表单"

返回：
```json
[
  {
    "surfaceUpdate": {
      "surfaceId": "main",
      "components": [
        {"id": "root", "component": {"Column": {"children": {"explicitList": ["title", "form-card"]}}}},
        {"id": "title", "component": {"Text": {"text": {"literalString": "登录"}, "usageHint": "h1"}}},
        {"id": "form-card", "component": {"Card": {"child": "form-content"}}},
        {"id": "form-content", "component": {"Column": {"children": {"explicitList": ["email-field", "password-field", "submit-btn"]}}}},
        {"id": "email-field", "component": {"TextField": {"label": {"literalString": "邮箱"}, "text": {"path": "/form/email"}, "textFieldType": "shortText"}}},
        {"id": "password-field", "component": {"TextField": {"label": {"literalString": "密码"}, "text": {"path": "/form/password"}, "textFieldType": "obscured"}}},
        {"id": "submit-btn", "component": {"Button": {"child": "submit-text", "primary": true, "action": {"name": "login"}}}},
        {"id": "submit-text", "component": {"Text": {"text": {"literalString": "登录"}}}}
      ]
    }
  },
  {
    "dataModelUpdate": {
      "surfaceId": "main",
      "contents": [
        {"key": "form", "valueMap": [
          {"key": "email", "valueString": ""},
          {"key": "password", "valueString": ""}
        ]}
      ]
    }
  },
  {
    "beginRendering": {
      "surfaceId": "main",
      "root": "root"
    }
  }
]
```

## 规则

1. 组件必须有唯一的 id
2. 布局组件的 children 必须是已定义的组件 ID
3. 数据绑定使用 JSON Pointer 路径（如 "/form/email"）
4. beginRendering 的 root 必须是根组件 ID
5. 只返回 JSON，不要有其他文字说明
"""


class A2UIAgent:
    """A2UI Agent 实现"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.base_url = base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
        
        if not self.api_key:
            logger.warning("LLM_API_KEY 未设置，Agent 将无法正常工作")
        
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        self.conversation_history: List[Dict[str, str]] = []
    
    async def chat(
        self,
        user_message: str,
        system_prompt: Optional[str] = None
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        处理用户消息，生成 A2UI 消息流
        
        Args:
            user_message: 用户输入
            system_prompt: 自定义系统提示（可选）
        
        Yields:
            A2UI 消息（JSON 对象）
        """
        # 构建消息历史
        messages = [
            {"role": "system", "content": system_prompt or A2UI_SYSTEM_PROMPT}
        ]
        messages.extend(self.conversation_history)
        messages.append({"role": "user", "content": user_message})
        
        # 调用 LLM
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=4096
            )
            
            content = response.choices[0].message.content
            
            # 更新历史
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": content})
            
            # 解析 A2UI 消息
            a2ui_messages = self._parse_a2ui_response(content)
            
            for msg in a2ui_messages:
                yield msg
                
        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            # 返回错误提示 UI
            error_builder = A2UIBuilder(surface_id="main")
            error_builder.add_column("root", ["error-title", "error-message"])
            error_builder.add_text("error-title", "出错了", usage_hint="h2")
            error_builder.add_text("error-message", f"生成 UI 时发生错误：{str(e)}")
            
            for msg in error_builder.build_messages("root"):
                yield msg
    
    def _parse_a2ui_response(self, content: str) -> List[Dict[str, Any]]:
        """解析 LLM 返回的 A2UI 消息"""
        # 尝试提取 JSON
        try:
            # 可能是 JSON 数组
            if content.strip().startswith("["):
                return json.loads(content)
            
            # 可能是 JSONL 格式
            if "\n{" in content:
                messages = []
                for line in content.strip().split("\n"):
                    if line.strip().startswith("{"):
                        messages.append(json.loads(line))
                return messages
            
            # 尝试从 markdown 代码块提取
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0]
                return json.loads(json_str)
            
            if "```" in content:
                json_str = content.split("```")[1].split("```")[0]
                return json.loads(json_str)
            
            # 直接解析
            return json.loads(content)
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON 解析失败: {e}\n原始内容: {content}")
            
            # 返回文本显示
            builder = A2UIBuilder(surface_id="main")
            builder.add_column("root", ["title", "content"])
            builder.add_text("title", "AI 响应", usage_hint="h2")
            builder.add_text("content", content)
            
            return builder.build_messages("root")
    
    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []


# ============ 预设示例 ============

def get_restaurant_booking_example() -> List[Dict[str, Any]]:
    """餐厅预订示例"""
    builder = A2UIBuilder(surface_id="main")
    
    # 布局
    builder.add_column("root", ["title", "form-card"])
    builder.add_text("title", "🍽️ 餐厅预订", usage_hint="h1")
    builder.add_card("form-card", "form-content")
    builder.add_column("form-content", [
        "restaurant-name", "divider1",
        "date-field", "time-hint", "guests-field",
        "divider2", "contact-section"
    ])
    
    # 餐厅信息
    builder.add_text("restaurant-name", "请填写预订信息", usage_hint="h3")
    builder.add_divider("divider1")
    
    # 预订字段
    builder.add_date_time_input("date-field", "/booking/date", enable_time=True)
    builder.add_text("time-hint", "选择预订日期和时间", usage_hint="caption")
    builder.add_slider("guests-field", "/booking/guests", 1, 20)
    
    # 联系方式
    builder.add_divider("divider2")
    builder.add_column("contact-section", ["contact-title", "name-field", "phone-field", "notes-field"])
    builder.add_text("contact-title", "联系方式", usage_hint="h4")
    builder.add_text_field("name-field", "姓名", "/booking/name")
    builder.add_text_field("phone-field", "电话", "/booking/phone")
    builder.add_text_field("notes-field", "备注", "/booking/notes", field_type="longText")
    
    # 初始数据
    builder.set_data("/booking/guests", 2)
    
    return builder.build_messages("root")


def get_login_form_example() -> List[Dict[str, Any]]:
    """登录表单示例"""
    builder = A2UIBuilder(surface_id="main")
    
    builder.add_column("root", ["title", "form-card"])
    builder.add_text("title", "🔐 用户登录", usage_hint="h1")
    builder.add_card("form-card", "form-content")
    builder.add_column("form-content", [
        "email-field", "password-field",
        "remember-row", "divider", "button-row"
    ])
    
    builder.add_text_field("email-field", "邮箱地址", "/login/email")
    builder.add_text_field("password-field", "密码", "/login/password", field_type="obscured")
    
    builder.add_row("remember-row", ["remember-checkbox", "remember-label"])
    builder.add_checkbox("remember-checkbox", "", "/login/remember")
    builder.add_text("remember-label", "记住我")
    
    builder.add_divider("divider")
    
    builder.add_row("button-row", ["submit-btn", "cancel-btn"])
    builder.add_button("submit-btn", "submit-text", "login", primary=True)
    builder.add_text("submit-text", "登录")
    builder.add_button("cancel-btn", "cancel-text", "cancel")
    builder.add_text("cancel-text", "取消")
    
    return builder.build_messages("root")


def get_survey_form_example() -> List[Dict[str, Any]]:
    """调查问卷示例"""
    builder = A2UIBuilder(surface_id="main")
    
    builder.add_column("root", ["title", "form-card"])
    builder.add_text("title", "📊 用户满意度调查", usage_hint="h1")
    builder.add_card("form-card", "form-content")
    builder.add_column("form-content", [
        "q1-title", "q1-choice",
        "divider1", "q2-title", "q2-choice",
        "divider2", "q3-title", "q3-slider",
        "divider3", "submit-btn"
    ])
    
    # Q1
    builder.add_text("q1-title", "1. 您对我们的服务满意吗？", usage_hint="h4")
    builder.add_multiple_choice(
        "q1-choice",
        [
            {"label": "非常满意", "value": "5"},
            {"label": "满意", "value": "4"},
            {"label": "一般", "value": "3"},
            {"label": "不满意", "value": "2"},
            {"label": "非常不满意", "value": "1"}
        ],
        "/survey/satisfaction"
    )
    
    builder.add_divider("divider1")
    
    # Q2
    builder.add_text("q2-title", "2. 您最常使用的功能是？", usage_hint="h4")
    builder.add_multiple_choice(
        "q2-choice",
        [
            {"label": "聊天对话", "value": "chat"},
            {"label": "文档处理", "value": "document"},
            {"label": "代码生成", "value": "code"},
            {"label": "其他", "value": "other"}
        ],
        "/survey/feature",
        max_selections=3
    )
    
    builder.add_divider("divider2")
    
    # Q3
    builder.add_text("q3-title", "3. 请为我们的产品质量打分（1-10）", usage_hint="h4")
    builder.add_slider("q3-slider", "/survey/quality", 1, 10)
    
    builder.add_divider("divider3")
    
    # 提交
    builder.add_button("submit-btn", "submit-text", "submit_survey", primary=True)
    builder.add_text("submit-text", "提交问卷")
    
    # 初始数据
    builder.set_data("/survey/satisfaction", [])
    builder.set_data("/survey/feature", [])
    builder.set_data("/survey/quality", 5)
    
    return builder.build_messages("root")


if __name__ == "__main__":
    # 测试示例
    import asyncio
    
    async def test():
        agent = A2UIAgent()
        
        # 如果没有 API key，使用预设示例
        if not agent.api_key:
            print("⚠️  未配置 LLM_API_KEY，显示预设示例\n")
            
            print("=" * 60)
            print("餐厅预订表单：")
            print("=" * 60)
            for msg in get_restaurant_booking_example():
                print(json.dumps(msg, ensure_ascii=False, indent=2))
            
            return
        
        # 有 API key，测试 LLM 生成
        print("测试：帮我创建一个注册表单\n")
        
        async for msg in agent.chat("帮我创建一个注册表单，包含用户名、邮箱、密码和确认密码字段"):
            print(json.dumps(msg, ensure_ascii=False, indent=2))
    
    asyncio.run(test())
