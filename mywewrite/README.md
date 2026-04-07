# MyWeWrite — 个人公众号文章推送助手

根据用户提供的 Markdown 文件，使用 scrapling 获取源文章内容，基于源内容和角色风格重新创作文章，然后推送到微信公众号草稿箱，并保存到本地历史记录。全程自动运行，仅在出错时提示用户，自动清理中间文件。

## 功能特点

- 📝 读取带有 YAML frontmatter 的 Markdown 文件
- 🔗 使用 scrapling 获取源文章内容（支持 source_urls 和 source_contents）
- 🎭 多角色支持
- ✍️ 基于源内容和角色风格 AI 重新创作文章
- 🎨 自动排版转换（每个角色有独立主题）
- 🚀 推送到微信公众号草稿箱
- 💾 保存文章到本地历史记录
- 🧹 自动清理临时文件

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置微信公众号

编辑 `config.yaml`，填入你的微信公众号 AppID 和 AppSecret：

```yaml
wechat:
  appid: "wx你的AppID"
  secret: "你的AppSecret"
  author: "你的名字"
```

**注意**：需要在微信公众平台后台将当前 IP 加入白名单才能推送草稿箱。

### 3. 准备文章

创建一个 Markdown 文件，使用 YAML frontmatter 格式：

```markdown
---
title: "文章标题"
author: "作者名"
cover: "cover.jpg"              # 封面图片路径或URL
role: "default"                 # 可选：使用的角色（default/tech-reviewer/lifestyle-blogger）
source_urls:                    # 可选：网络源文章链接
  - "https://源文章链接1"
  - "https://源文章链接2"
source_contents:                # 可选：本地源文章内容
  - |
    源文章1的内容...
  - |
    源文章2的内容...
---

# 文章正文

这里写你的文章内容（如果提供了 source_urls/source_contents，会基于源内容重新创作）...
```

### 4. 使用技能

触发关键词：`mywewrite`、`我的公众号`、`个人公众号`、`md 推公众号`、`源文章写公众号`、`保存文章历史`

使用示例：
- `@test.md 使用 mywewrite skill 完成文章`
- `mywewrite 处理这篇文章`

## 角色系统

MyWeWrite 支持多种写作角色，每个角色有独立的写作风格和排版主题：

| 角色 | 说明 |
|------|------|
| `default` | 默认角色，专业、客观、中立的风格 |
| `zjwx_role` | 浙江宣传微信公号号风角色 |

在文章的 YAML frontmatter 中指定 `role` 字段即可使用对应角色。

更多角色说明请参考 [roles/README.md](roles/README.md)。

## 目录结构

```
mywewrite/
├── SKILL.md                  # 技能说明文档
├── README.md                 # 本文件
├── config.yaml               # 配置文件
├── requirements.txt          # Python 依赖
├── history.yaml              # 历史记录（自动生成）
├── toolkit/                  # 工具模块
│   ├── cli.py               # 命令行接口
│   ├── converter.py         # Markdown 转微信 HTML
│   ├── publisher.py         # 微信草稿箱推送
│   ├── wechat_api.py        # 微信 API 封装
│   ├── theme.py             # 主题系统
│   └── role.py              # 角色系统
├── roles/                    # 角色定义
│   ├── default/             # 默认角色
│   │   ├── style.md         # 写作风格指南
│   │   └── theme.yaml       # 排版主题
│   └── README.md            # 角色使用说明
├── output/                   # 输出目录（自动生成）
│   └── {YYYYMMDD}-{slug}.md
└── images/                   # 图片资源
```

## 辅助功能

- **查看历史**：说"查看历史"展示最近 10 条记录
- **重新推送**：说"重新推送 {文件名}"重新推送指定文章
- **设置配置**：说"设置 config"引导编辑配置文件

## 工作流程

MyWeWrite 按以下流程自动执行：

1. **Step 1**：读取用户 md 文件，解析 YAML frontmatter
2. **Step 2**：使用 scrapling 获取 source_urls 的源文章内容
3. **Step 3**：基于源内容和角色风格 AI 重新创作文章
4. **Step 4**：Markdown 转微信兼容 HTML 排版
5. **Step 5**：上传封面（如果有），推送到微信公众号草稿箱
6. **Step 6**：保存文章到 output/，更新 history.yaml，清理临时文件

## 降级策略

| 步骤 | 降级方案 |
|------|----------|
| 读取 md 文件 | 引导用户补全缺失信息 |
| 获取源文章 | 提示用户后继续，不阻断 |
| 重新创作文章 | 使用用户原文继续 |
| 排版转换 | 使用默认主题重试 |
| 推送草稿箱 | 保存 HTML 到本地，提示用户 |
| 保存历史 | 警告不阻断 |
| 清理文件 | 静默跳过，不阻断 |

