# RoleCreate — mywewrite 角色创建助手

根据用户提供的 Markdown 文件，使用 scrapling 获取源文章内容，分析源文章的写作风格，直接在 mywewrite/roles/ 目录下生成 style.md、theme.yaml 和保存源文章。全程自动运行，仅在出错时提示用户。

## 功能特点

- 📝 读取带有 YAML frontmatter 的 Markdown 文件
- 🔗 使用 scrapling 获取源文章内容（支持 source_urls 和 source_contents）
- ✍️ AI 分析源文章写作风格，自动生成 style.md
- 🎨 基于 default 主题创建 theme.yaml（支持自定义主题色）
- 💾 直接保存角色到 mywewrite/roles/ 目录

## 快速开始

### 1. 准备角色定义

创建一个 Markdown 文件，使用 YAML frontmatter 格式：

```markdown
---
name: "my-role"              # 必需：角色文件夹名（小写，用连字符）
description: "我的自定义角色"  # 必需：简短描述这个角色
author: "xxx"                  # 可选：创建者名称
source_urls:                   # 可选：网络源文章链接
  - "https://源文章链接1"
  - "https://源文章链接2"
source_contents:               # 可选：本地源文章内容
  - |
    源文章1的内容...
  - |
    源文章2的内容...
theme_color: "#2563eb"         # 可选：主题主色调（如 #0f172a 科技深、#db2777 生活粉、#2563eb 专业蓝）
theme_style: "professional"      # 可选：主题风格（professional/tech/lifestyle）
---
```

**注意**：至少需要提供一个源文章（source_urls 或 source_contents）。

### 2. 使用技能

触发关键词：`rolecreate`、`创建角色`、`新建角色`、`生成角色`、`写作角色`、`角色风格`

使用示例：
- `@rolecreate_test.md 使用 rolecreate skill 创建角色`
- `rolecreate 处理这个角色定义`

### 3. 使用创建的角色

在 mywewrite 中，通过在文章的 YAML frontmatter 中指定 `role` 字段来使用：

```markdown
---
title: "文章标题"
author: "作者"
role: "my-role"    # 使用刚创建的角色
source_urls:
  - "https://..."
---
```

## 目录结构

```
rolecreate/
├── SKILL.md                  # 技能说明文档
├── README.md                 # 本文件
└── requirements.txt          # Python 依赖
```

## 工作流程

RoleCreate 按以下流程自动执行，所有文件直接在最终角色目录操作：

1. **Step 1**：读取用户 md 文件，解析 YAML frontmatter，创建角色目录
2. **Step 2**：使用 scrapling 获取 source_urls 的源文章内容，直接保存到角色目录
3. **Step 3**：分析源文章写作风格，直接在角色目录生成 style.md
4. **Step 4**：在角色目录创建 theme.yaml，完成角色创建

## 主题预设

rolecreate 支持三种主题风格，也可以自定义主色调：

| 主题风格 | theme_style | 主色调示例 | 圆角 | 适用场景 |
|----------|-------------|-----------|------|---------|
| 专业风 | `professional` | `#2563eb` (蓝) | 8px | 商业、企业、教育 |
| 科技风 | `tech` | `#0f172a` (深) | 4px | 技术、编程、产品 |
| 生活风 | `lifestyle` | `#db2777` (粉) | 12px | 生活、时尚、情感 |

自定义主题色示例：
- `#10b981` - 清新绿
- `#f97316` - 活力橙
- `#8b5cf6` - 优雅紫
- `#059669` - 自然绿

## 角色格式

创建的角色会包含以下文件（参考 mywewrite/roles/default/）：

```
mywewrite/roles/{role_name}/
├── style.md          # 写作风格指南（必需）
├── theme.yaml        # 排版主题（必需）
├── source_1.md       # 源文章 1（可选）
├── source_2.md       # 源文章 2（可选）
└── ...
```

## theme.yaml 创建规则

theme.yaml 基于 default 主题模板智能生成：

1. **颜色替换**：将所有 `#2563eb` 替换为你的主题色
2. **深色模式**：自动生成适配的 darkmode 颜色
3. **圆角调整**：根据主题风格设置不同的 border-radius
4. **样式保持**：保留所有 CSS 结构，只替换颜色和圆角值

生成的 theme.yaml 包含：
- 完整的颜色配置（含 darkmode）
- 微信兼容的内联 CSS 样式
- 表格、代码块、引用等特殊样式


## 辅助功能

- **查看角色**：说"查看角色"列出所有可用角色
- **删除角色**：说"删除角色 {角色名}"删除指定角色

## 降级策略

| 步骤 | 降级方案 |
|------|----------|
| 读取 md 文件 | 引导用户补全缺失信息 |
| 获取源文章 | 跳过失败的链接，至少保留一个成功的 |
| 分析写作风格 | 使用通用模板，提示用户手动编辑 |
| 创建 theme.yaml | 使用 default 主题 |
