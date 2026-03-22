/**
 * A2UI v0.8 TypeScript 类型定义
 */

// ============ 基础类型 ============

export interface BoundValue {
  literalString?: string;
  literalNumber?: number;
  literalBoolean?: boolean;
  path?: string; // JSON Pointer
}

// ============ 消息类型 ============

export interface SurfaceUpdateMessage {
  surfaceUpdate: {
    surfaceId: string;
    components: Component[];
  };
}

export interface DataModelUpdateMessage {
  dataModelUpdate: {
    surfaceId: string;
    path?: string;
    contents: DataModelEntry[];
  };
}

export interface BeginRenderingMessage {
  beginRendering: {
    surfaceId: string;
    root: string;
    catalogId?: string;
    styles?: Record<string, unknown>;
  };
}

export interface DeleteSurfaceMessage {
  deleteSurface: {
    surfaceId: string;
  };
}

export type A2UIMessage =
  | SurfaceUpdateMessage
  | DataModelUpdateMessage
  | BeginRenderingMessage
  | DeleteSurfaceMessage;

// ============ 组件类型 ============

export interface Component {
  id: string;
  component: ComponentProperties;
}

export type ComponentProperties =
  | { Column: ColumnProps }
  | { Row: RowProps }
  | { Card: CardProps }
  | { List: ListProps }
  | { Text: TextProps }
  | { Image: ImageProps }
  | { Icon: IconProps }
  | { Divider: DividerProps }
  | { Button: ButtonProps }
  | { TextField: TextFieldProps }
  | { CheckBox: CheckBoxProps }
  | { Slider: SliderProps }
  | { DateTimeInput: DateTimeInputProps }
  | { MultipleChoice: MultipleChoiceProps }
  | { Modal: ModalProps }
  | { Tabs: TabsProps };

// ============ 组件属性 ============

export interface ColumnProps {
  children: { explicitList?: string[]; template?: TemplateRef };
  distribution?: "start" | "center" | "end" | "spaceBetween" | "spaceAround";
  alignment?: "start" | "center" | "end" | "stretch";
}

export interface RowProps {
  children: { explicitList?: string[]; template?: TemplateRef };
  distribution?: "start" | "center" | "end" | "spaceBetween" | "spaceAround";
  alignment?: "start" | "center" | "end" | "stretch";
}

export interface CardProps {
  child: string;
}

export interface ListProps {
  children: { explicitList?: string[]; template?: TemplateRef };
  direction?: "vertical" | "horizontal";
  alignment?: "start" | "center" | "end" | "stretch";
}

export interface TextProps {
  text: BoundValue;
  usageHint?: "h1" | "h2" | "h3" | "h4" | "h5" | "body" | "caption";
}

export interface ImageProps {
  url: BoundValue;
  fit?: "cover" | "contain" | "fill" | "none";
  usageHint?: "hero" | "standard" | "thumbnail";
}

export interface IconProps {
  name: BoundValue;
}

export interface DividerProps {
  axis?: "horizontal" | "vertical";
}

export interface ButtonProps {
  child: string;
  primary?: boolean;
  action?: { name: string; payload?: Record<string, unknown> };
}

export interface TextFieldProps {
  label: BoundValue;
  text: BoundValue;
  textFieldType?: "shortText" | "longText" | "number" | "obscured" | "date";
  validationRegexp?: string;
}

export interface CheckBoxProps {
  label: BoundValue;
  value: BoundValue;
}

export interface SliderProps {
  value: BoundValue;
  minValue?: number;
  maxValue?: number;
}

export interface DateTimeInputProps {
  value: BoundValue;
  enableDate?: boolean;
  enableTime?: boolean;
}

export interface MultipleChoiceProps {
  options: Array<{ label: BoundValue; value: string }>;
  selections: BoundValue;
  maxAllowedSelections?: number;
}

export interface ModalProps {
  entryPointChild: string;
  contentChild: string;
}

export interface TabsProps {
  tabItems: Array<{ title: BoundValue; child: string }>;
}

export interface TemplateRef {
  dataBinding: string;
  componentId: string;
}

// ============ 数据模型 ============

export interface DataModelEntry {
  key: string;
  valueString?: string;
  valueNumber?: number;
  valueBoolean?: boolean;
  valueMap?: DataModelEntry[];
}

// ============ 辅助函数 ============

export function getComponentType(component: ComponentProperties): string {
  return Object.keys(component)[0];
}

export function getComponentProps<T extends keyof ComponentProperties>(
  component: ComponentProperties,
  type: T
): ComponentProperties[T] {
  return component[type];
}

export function resolveBoundValue(
  value: BoundValue,
  dataModel: Record<string, unknown>
): string | number | boolean | null {
  if (value.literalString !== undefined) return value.literalString;
  if (value.literalNumber !== undefined) return value.literalNumber;
  if (value.literalBoolean !== undefined) return value.literalBoolean;
  
  if (value.path) {
    // 解析 JSON Pointer
    const keys = value.path.replace(/^\//, "").split("/");
    let current: unknown = dataModel;
    
    for (const key of keys) {
      if (current && typeof current === "object" && key in current) {
        current = (current as Record<string, unknown>)[key];
      } else {
        return null;
      }
    }
    
    return current as string | number | boolean | null;
  }
  
  return null;
}
