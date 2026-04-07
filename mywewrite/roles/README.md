# 角色（Roles）使用说明

## 目录结构

```
roles/
├── default/                    # 默认角色
│   ├── style.md               # 写作风格指南（必需）
│   ├── theme.yaml             # 排版主题（必需）
│   ├── source_1.md         # 源文章 1（可选）
│   └── source_2.md         # 源文章 2（可选）
├── tech-reviewer/             # 科技评论员角色
│   ├── style.md
│   └── theme.yaml
└── lifestyle-blogger/          # 生活方式博主角色
    ├── style.md
    └── theme.yaml
```

## 创建新角色

1. 在 `roles/` 目录下创建新文件夹，使用角色名作为文件夹名
2. 在该文件夹中创建 `style.md`，描述该角色的写作风格
3. 在该文件夹中创建 `theme.yaml`，定义该角色的排版主题
4. （可选）添加多个 `source*.md` 文件，作为该角色的源文章

## style.md 格式

`style.md` 应该包含以下内容：

- **语气与调性**：该角色的写作语气
- **文章结构**：偏好的文章组织结构
- **语言风格**：用词和句式特点
- **重点关注**：该角色关注的内容方向
- **标题风格**：标题的写作特点

示例请源 `default/style.md`。

## theme.yaml 格式

`theme.yaml` 定义该角色的排版主题，包含：

- **name**: 主题名称
- **description**: 主题描述
- **colors**: 颜色配置（主色、文字色、背景色等）
- **base_css**: 基础 CSS 样式

示例请源 `default/theme.yaml`。

如果某个角色没有 `theme.yaml`，会自动使用 `default` 角色的主题。

## 在文章中使用角色

在输入的 Markdown 文件的 YAML frontmatter 中添加 `role` 字段：

```markdown
---
title: "文章标题"
author: "作者"
role: "tech-reviewer"    # 指定使用的角色
source_urls:
  - "https://..."
source_contents:
  - "Source content 1"
  - "Source content 2"
---
```

如果没有指定 `role`，默认使用 `default` 角色。
