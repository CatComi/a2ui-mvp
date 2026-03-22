"""
A2UI Schema Builder - 构建 A2UI v0.8 消息

提供类型安全的 A2UI 消息构建器。
"""

from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
from enum import Enum


class ComponentType(Enum):
    """A2UI v0.8 标准组件类型"""
    # Layout
    COLUMN = "Column"
    ROW = "Row"
    CARD = "Card"
    LIST = "List"
    
    # Display
    TEXT = "Text"
    IMAGE = "Image"
    ICON = "Icon"
    DIVIDER = "Divider"
    
    # Interactive
    BUTTON = "Button"
    TEXT_FIELD = "TextField"
    CHECKBOX = "CheckBox"
    SLIDER = "Slider"
    DATE_TIME_INPUT = "DateTimeInput"
    MULTIPLE_CHOICE = "MultipleChoice"
    
    # Container
    MODAL = "Modal"
    TABS = "Tabs"


@dataclass
class BoundValue:
    """数据绑定值"""
    literal_string: Optional[str] = None
    path: Optional[str] = None
    literal_number: Optional[float] = None
    literal_boolean: Optional[bool] = None
    
    def to_dict(self) -> Dict[str, Any]:
        if self.literal_string is not None:
            return {"literalString": self.literal_string}
        elif self.path is not None:
            return {"path": self.path}
        elif self.literal_number is not None:
            return {"literalNumber": self.literal_number}
        elif self.literal_boolean is not None:
            return {"literalBoolean": self.literal_boolean}
        return {}


@dataclass
class Component:
    """A2UI 组件"""
    id: str
    component_type: ComponentType
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "component": {
                self.component_type.value: self.properties
            }
        }


@dataclass
class A2UIBuilder:
    """A2UI 消息构建器"""
    surface_id: str = "main"
    components: List[Component] = field(default_factory=list)
    data_model: Dict[str, Any] = field(default_factory=dict)
    
    # ============ 布局组件 ============
    
    def add_column(
        self,
        component_id: str,
        children: List[str],
        distribution: str = "start",
        alignment: str = "stretch"
    ) -> "A2UIBuilder":
        """添加垂直布局"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.COLUMN,
            properties={
                "children": {"explicitList": children},
                "distribution": distribution,
                "alignment": alignment
            }
        ))
        return self
    
    def add_row(
        self,
        component_id: str,
        children: List[str],
        distribution: str = "start",
        alignment: str = "center"
    ) -> "A2UIBuilder":
        """添加水平布局"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.ROW,
            properties={
                "children": {"explicitList": children},
                "distribution": distribution,
                "alignment": alignment
            }
        ))
        return self
    
    def add_card(self, component_id: str, child: str) -> "A2UIBuilder":
        """添加卡片"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.CARD,
            properties={"child": child}
        ))
        return self
    
    # ============ 显示组件 ============
    
    def add_text(
        self,
        component_id: str,
        text: Union[str, BoundValue],
        usage_hint: str = "body"
    ) -> "A2UIBuilder":
        """添加文本"""
        if isinstance(text, str):
            text = BoundValue(literal_string=text)
        
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.TEXT,
            properties={
                "text": text.to_dict(),
                "usageHint": usage_hint
            }
        ))
        return self
    
    def add_image(
        self,
        component_id: str,
        url: str,
        fit: str = "cover",
        usage_hint: str = "standard"
    ) -> "A2UIBuilder":
        """添加图片"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.IMAGE,
            properties={
                "url": {"literalString": url},
                "fit": fit,
                "usageHint": usage_hint
            }
        ))
        return self
    
    def add_divider(self, component_id: str, axis: str = "horizontal") -> "A2UIBuilder":
        """添加分隔线"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.DIVIDER,
            properties={"axis": axis}
        ))
        return self
    
    # ============ 交互组件 ============
    
    def add_button(
        self,
        component_id: str,
        child: str,
        action_name: str,
        primary: bool = False
    ) -> "A2UIBuilder":
        """添加按钮"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.BUTTON,
            properties={
                "child": child,
                "primary": primary,
                "action": {"name": action_name}
            }
        ))
        return self
    
    def add_text_field(
        self,
        component_id: str,
        label: str,
        data_path: str,
        field_type: str = "shortText",
        validation_regexp: Optional[str] = None
    ) -> "A2UIBuilder":
        """添加文本输入框"""
        props = {
            "label": {"literalString": label},
            "text": {"path": data_path},
            "textFieldType": field_type
        }
        if validation_regexp:
            props["validationRegexp"] = validation_regexp
        
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.TEXT_FIELD,
            properties=props
        ))
        return self
    
    def add_checkbox(
        self,
        component_id: str,
        label: str,
        data_path: str
    ) -> "A2UIBuilder":
        """添加复选框"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.CHECKBOX,
            properties={
                "label": {"literalString": label},
                "value": {"path": data_path}
            }
        ))
        return self
    
    def add_slider(
        self,
        component_id: str,
        data_path: str,
        min_value: float = 0,
        max_value: float = 100
    ) -> "A2UIBuilder":
        """添加滑块"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.SLIDER,
            properties={
                "value": {"path": data_path},
                "minValue": min_value,
                "maxValue": max_value
            }
        ))
        return self
    
    def add_date_time_input(
        self,
        component_id: str,
        data_path: str,
        enable_date: bool = True,
        enable_time: bool = True
    ) -> "A2UIBuilder":
        """添加日期时间选择器"""
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.DATE_TIME_INPUT,
            properties={
                "value": {"path": data_path},
                "enableDate": enable_date,
                "enableTime": enable_time
            }
        ))
        return self
    
    def add_multiple_choice(
        self,
        component_id: str,
        options: List[Dict[str, str]],
        data_path: str,
        max_selections: int = 1
    ) -> "A2UIBuilder":
        """添加多选/单选"""
        formatted_options = [
            {"label": {"literalString": opt["label"]}, "value": opt["value"]}
            for opt in options
        ]
        
        self.components.append(Component(
            id=component_id,
            component_type=ComponentType.MULTIPLE_CHOICE,
            properties={
                "options": formatted_options,
                "selections": {"path": data_path},
                "maxAllowedSelections": max_selections
            }
        ))
        return self
    
    # ============ 数据模型 ============
    
    def set_data(self, path: str, value: Any) -> "A2UIBuilder":
        """设置数据模型"""
        keys = path.strip("/").split("/")
        current = self.data_model
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
        return self
    
    # ============ 生成消息 ============
    
    def build_surface_update(self) -> Dict[str, Any]:
        """生成 surfaceUpdate 消息"""
        return {
            "surfaceUpdate": {
                "surfaceId": self.surface_id,
                "components": [c.to_dict() for c in self.components]
            }
        }
    
    def build_data_model_update(self) -> Dict[str, Any]:
        """生成 dataModelUpdate 消息"""
        def build_contents(data: Dict[str, Any], prefix: str = "") -> List[Dict]:
            contents = []
            for key, value in data.items():
                full_key = f"{prefix}{key}" if prefix else key
                
                if isinstance(value, dict):
                    contents.append({
                        "key": full_key,
                        "valueMap": build_contents(value, f"{full_key}/")
                    })
                elif isinstance(value, str):
                    contents.append({"key": full_key, "valueString": value})
                elif isinstance(value, bool):
                    contents.append({"key": full_key, "valueBoolean": value})
                elif isinstance(value, (int, float)):
                    contents.append({"key": full_key, "valueNumber": value})
            
            return contents
        
        return {
            "dataModelUpdate": {
                "surfaceId": self.surface_id,
                "contents": build_contents(self.data_model)
            }
        }
    
    def build_begin_rendering(self, root_id: str) -> Dict[str, Any]:
        """生成 beginRendering 消息"""
        return {
            "beginRendering": {
                "surfaceId": self.surface_id,
                "root": root_id
            }
        }
    
    def build_messages(self, root_id: str) -> List[Dict[str, Any]]:
        """生成完整的消息序列"""
        messages = []
        
        # 1. 组件定义
        if self.components:
            messages.append(self.build_surface_update())
        
        # 2. 数据模型
        if self.data_model:
            messages.append(self.build_data_model_update())
        
        # 3. 开始渲染
        messages.append(self.build_begin_rendering(root_id))
        
        return messages


# ============ 便捷函数 ============

def create_form_example() -> List[Dict[str, Any]]:
    """创建示例表单"""
    builder = A2UIBuilder(surface_id="main")
    
    # 布局结构
    builder.add_column("root", ["title", "form-card"])
    builder.add_text("title", "餐厅预订", usage_hint="h1")
    builder.add_card("form-card", "form-content")
    builder.add_column("form-content", [
        "name-field", "date-field", "guests-slider",
        "divider", "submit-row"
    ])
    
    # 表单字段
    builder.add_text_field("name-field", "联系人姓名", "/form/name")
    builder.add_date_time_input("date-field", "/form/datetime", enable_time=True)
    builder.add_slider("guests-slider", "/form/guests", 1, 20)
    
    # 提交按钮
    builder.add_divider("divider")
    builder.add_row("submit-row", ["cancel-btn", "submit-text"])
    builder.add_button("cancel-btn", "cancel-text", "cancel")
    builder.add_text("cancel-text", "取消")
    builder.add_button("submit-text", "submit-text-content", "submit", primary=True)
    builder.add_text("submit-text-content", "确认预订")
    
    # 初始数据
    builder.set_data("/form/guests", 2)
    
    return builder.build_messages("root")


if __name__ == "__main__":
    # 测试
    import json
    
    messages = create_form_example()
    for msg in messages:
        print(json.dumps(msg, ensure_ascii=False))
