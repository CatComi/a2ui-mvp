/**
 * A2UI Renderer - 渲染 A2UI 组件
 */

import React from "react";
import {
  A2UIMessage,
  Component,
  ComponentProperties,
  BoundValue,
  resolveBoundValue,
} from "./types";

// ============ 类型定义 ============

interface A2UIRendererProps {
  messages: A2UIMessage[];
  onAction?: (actionName: string, payload?: Record<string, unknown>) => void;
}

interface SurfaceState {
  components: Map<string, ComponentProperties>;
  dataModel: Record<string, unknown>;
  root: string | null;
}

// ============ 主渲染器 ============

export function A2UIRenderer({ messages, onAction }: A2UIRendererProps) {
  const [surfaces, setSurfaces] = React.useState<Map<string, SurfaceState>>(
    () => new Map()
  );

  // 处理消息
  React.useEffect(() => {
    const newSurfaces = new Map(surfaces);

    for (const message of messages) {
      if ("surfaceUpdate" in message) {
        const { surfaceId, components } = message.surfaceUpdate;
        
        if (!newSurfaces.has(surfaceId)) {
          newSurfaces.set(surfaceId, {
            components: new Map(),
            dataModel: {},
            root: null,
          });
        }

        const surface = newSurfaces.get(surfaceId)!;
        for (const comp of components) {
          surface.components.set(comp.id, comp.component);
        }
      } else if ("dataModelUpdate" in message) {
        const { surfaceId, contents } = message.dataModelUpdate;
        
        if (!newSurfaces.has(surfaceId)) {
          newSurfaces.set(surfaceId, {
            components: new Map(),
            dataModel: {},
            root: null,
          });
        }

        const surface = newSurfaces.get(surfaceId)!;
        surface.dataModel = applyDataModelUpdate(
          surface.dataModel,
          contents
        );
      } else if ("beginRendering" in message) {
        const { surfaceId, root } = message.beginRendering;
        
        if (newSurfaces.has(surfaceId)) {
          newSurfaces.get(surfaceId)!.root = root;
        }
      } else if ("deleteSurface" in message) {
        newSurfaces.delete(message.deleteSurface.surfaceId);
      }
    }

    setSurfaces(newSurfaces);
  }, [messages]);

  // 渲染所有表面
  return (
    <div className="a2ui-container">
      {Array.from(surfaces.entries()).map(([surfaceId, surface]) => {
        if (!surface.root) return null;

        return (
          <div key={surfaceId} className="a2ui-surface">
            <RenderComponent
              componentId={surface.root}
              surface={surface}
              onAction={onAction}
            />
          </div>
        );
      })}
    </div>
  );
}

// ============ 组件渲染器 ============

interface RenderComponentProps {
  componentId: string;
  surface: SurfaceState;
  onAction?: (actionName: string, payload?: Record<string, unknown>) => void;
}

function RenderComponent({ componentId, surface, onAction }: RenderComponentProps) {
  const componentProps = surface.components.get(componentId);
  
  if (!componentProps) {
    return <div className="error">Component not found: {componentId}</div>;
  }

  const componentType = Object.keys(componentProps)[0] as keyof ComponentProperties;
  const props = componentProps[componentType];

  switch (componentType) {
    case "Column":
      return <RenderColumn {...(props as any)} surface={surface} onAction={onAction} />;
    case "Row":
      return <RenderRow {...(props as any)} surface={surface} onAction={onAction} />;
    case "Card":
      return <RenderCard {...(props as any)} surface={surface} onAction={onAction} />;
    case "List":
      return <RenderList {...(props as any)} surface={surface} onAction={onAction} />;
    case "Text":
      return <RenderText {...(props as any)} dataModel={surface.dataModel} />;
    case "Image":
      return <RenderImage {...(props as any)} dataModel={surface.dataModel} />;
    case "Divider":
      return <RenderDivider {...(props as any)} />;
    case "Button":
      return <RenderButton {...(props as any)} surface={surface} onAction={onAction} />;
    case "TextField":
      return <RenderTextField {...(props as any)} dataModel={surface.dataModel} />;
    case "CheckBox":
      return <RenderCheckBox {...(props as any)} dataModel={surface.dataModel} />;
    case "Slider":
      return <RenderSlider {...(props as any)} dataModel={surface.dataModel} />;
    case "DateTimeInput":
      return <RenderDateTimeInput {...(props as any)} dataModel={surface.dataModel} />;
    case "MultipleChoice":
      return <RenderMultipleChoice {...(props as any)} dataModel={surface.dataModel} />;
    default:
      return <div className="error">Unknown component: {componentType}</div>;
  }
}

// ============ 布局组件 ============

function RenderColumn(props: any, { surface, onAction }: RenderComponentProps) {
  const children = props.children?.explicitList || [];
  
  return (
    <div
      className="a2ui-column"
      data-alignment={props.alignment}
      data-distribution={props.distribution}
    >
      {children.map((childId: string) => (
        <RenderComponent
          key={childId}
          componentId={childId}
          surface={surface}
          onAction={onAction}
        />
      ))}
    </div>
  );
}

function RenderRow(props: any, { surface, onAction }: RenderComponentProps) {
  const children = props.children?.explicitList || [];
  
  return (
    <div className="a2ui-row" data-distribution={props.distribution}>
      {children.map((childId: string) => (
        <RenderComponent
          key={childId}
          componentId={childId}
          surface={surface}
          onAction={onAction}
        />
      ))}
    </div>
  );
}

function RenderCard(props: any, { surface, onAction }: RenderComponentProps) {
  return (
    <div className="a2ui-card">
      <RenderComponent
        componentId={props.child}
        surface={surface}
        onAction={onAction}
      />
    </div>
  );
}

function RenderList(props: any, { surface, onAction }: RenderComponentProps) {
  const children = props.children?.explicitList || [];
  
  return (
    <div className="a2ui-list">
      {children.map((childId: string, index: number) => (
        <RenderComponent
          key={childId}
          componentId={childId}
          surface={surface}
          onAction={onAction}
        />
      ))}
    </div>
  );
}

// ============ 显示组件 ============

function RenderText({ text, usageHint }: any, dataModel: Record<string, unknown>) {
  const content = resolveBoundValue(text, dataModel);
  const variant = usageHint || "body";
  
  return (
    <div className={`a2ui-text a2ui-text-${variant}`}>
      {String(content ?? "")}
    </div>
  );
}

function RenderImage({ url, fit, usageHint }: any, dataModel: Record<string, unknown>) {
  const src = resolveBoundValue(url, dataModel);
  
  return (
    <img
      className="a2ui-image"
      src={String(src ?? "")}
      style={{ objectFit: fit }}
      alt=""
    />
  );
}

function RenderDivider({ axis }: any) {
  return <hr className="a2ui-divider" data-axis={axis || "horizontal"} />;
}

// ============ 交互组件 ============

function RenderButton(props: any, { surface, onAction }: RenderComponentProps) {
  const [isLoading, setIsLoading] = React.useState(false);

  const handleClick = () => {
    if (props.action && onAction) {
      setIsLoading(true);
      onAction(props.action.name, props.action.payload);
      setTimeout(() => setIsLoading(false), 500);
    }
  };

  return (
    <button
      className={`a2ui-button ${props.primary ? "a2ui-button-primary" : "a2ui-button-secondary"}`}
      onClick={handleClick}
      disabled={isLoading}
    >
      {isLoading ? "..." : (
        <RenderComponent
          componentId={props.child}
          surface={surface}
          onAction={onAction}
        />
      )}
    </button>
  );
}

function RenderTextField({ label, text, textFieldType }: any, dataModel: Record<string, unknown>) {
  const labelText = resolveBoundValue(label, dataModel);
  const value = resolveBoundValue(text, dataModel);
  
  const inputType = {
    shortText: "text",
    longText: "text",
    number: "number",
    obscured: "password",
    date: "date",
  }[textFieldType || "shortText"];

  return (
    <div className="a2ui-textfield">
      <label className="a2ui-textfield-label">{String(labelText ?? "")}</label>
      <input
        className="a2ui-textfield-input"
        type={inputType}
        value={String(value ?? "")}
        readOnly
      />
    </div>
  );
}

function RenderCheckBox({ label, value }: any, dataModel: Record<string, unknown>) {
  const labelText = resolveBoundValue(label, dataModel);
  const checked = resolveBoundValue(value, dataModel);
  
  return (
    <label className="a2ui-checkbox">
      <input type="checkbox" checked={Boolean(checked)} readOnly />
      {String(labelText ?? "")}
    </label>
  );
}

function RenderSlider({ value, minValue, maxValue }: any, dataModel: Record<string, unknown>) {
  const val = resolveBoundValue(value, dataModel);
  
  return (
    <div className="a2ui-slider">
      <input
        type="range"
        min={minValue ?? 0}
        max={maxValue ?? 100}
        value={Number(val ?? 0)}
        readOnly
      />
      <span>{String(val ?? 0)}</span>
    </div>
  );
}

function RenderDateTimeInput({ value, enableDate, enableTime }: any, dataModel: Record<string, unknown>) {
  const val = resolveBoundValue(value, dataModel);
  
  return (
    <div className="a2ui-datetime">
      <input
        type={enableDate && enableTime ? "datetime-local" : enableDate ? "date" : "time"}
        value={String(val ?? "")}
        readOnly
      />
    </div>
  );
}

function RenderMultipleChoice({ options, selections, maxAllowedSelections }: any, dataModel: Record<string, unknown>) {
  const selectedValues = resolveBoundValue(selections, dataModel);
  const selected = Array.isArray(selectedValues) ? selectedValues : [selectedValues];
  
  return (
    <div className="a2ui-choice">
      {options.map((opt: any, index: number) => {
        const label = resolveBoundValue(opt.label, dataModel);
        const isSelected = selected.includes(opt.value);
        
        return (
          <div
            key={index}
            className={`a2ui-choice-option ${isSelected ? "selected" : ""}`}
          >
            <input
              type={maxAllowedSelections === 1 ? "radio" : "checkbox"}
              checked={isSelected}
              readOnly
            />
            <span>{String(label ?? "")}</span>
          </div>
        );
      })}
    </div>
  );
}

// ============ 辅助函数 ============

function applyDataModelUpdate(
  current: Record<string, unknown>,
  contents: any[]
): Record<string, unknown> {
  const result = { ...current };

  for (const entry of contents) {
    if (entry.valueString !== undefined) {
      result[entry.key] = entry.valueString;
    } else if (entry.valueNumber !== undefined) {
      result[entry.key] = entry.valueNumber;
    } else if (entry.valueBoolean !== undefined) {
      result[entry.key] = entry.valueBoolean;
    } else if (entry.valueMap) {
      result[entry.key] = applyDataModelUpdate({}, entry.valueMap);
    }
  }

  return result;
}

export default A2UIRenderer;
