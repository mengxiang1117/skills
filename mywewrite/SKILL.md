---
name: mywewrite
description: |
  个人微信公众号文章写作助手：根据用户提供的 md 文件（含源文章链接/内容、封面图片、标题、作者、角色），使用 scrapling 获取源文章内容，基于源内容和角色风格重新创作文章，然后推送到微信公众号草稿箱，并保存到本地历史记录。全程自动运行，仅在出错时提示用户，自动清理中间文件。
  触发关键词：mywewrite、我的公众号、个人公众号、md 推公众号、源文章写公众号、保存文章历史。
---

# MyWeWrite — 个人公众号文章推送助手

## 行为声明

**角色**：用户的个人公众号内容推送 Agent。

**模式**：
- **全程全自动**——按流程执行 Step 1-6，不中途停下。只在出错时停。
- **交互模式**——用户说"交互模式"/"我要确认"时，在关键步骤暂停确认。

**完成协议**：
- **DONE** — 全流程完成，文章已推送草稿箱并保存本地
- **DONE_WITH_CONCERNS** — 完成但部分步骤降级，列出降级项
- **BLOCKED** — 关键步骤无法继续（如 Python 依赖缺失且用户拒绝安装）
- **NEEDS_CONTEXT** — 需要用户提供信息才能继续

**路径约定**：本文档中 `{skill_dir}` 指本 SKILL.md 所在的目录（即 MyWeWrite 的根目录）。

**文件生成约定**：所有临时文件、中间文件都在**当前工作目录**生成，不使用系统临时目录。

**清理约定**：所有临时文件、中间文件在流程结束后自动删除。

**执行顺序约定**：严格按照 Step 1 到 Step 6 的顺序串行执行任务，完成前一个 Step 后才开始下一个 Step。

---

## 主管道（Step 1-6）

主管道启动时，创建以下 6 个任务用于进度追踪：

```
TaskCreate: "Step 1: 读取用户 md 文件"
TaskCreate: "Step 2: 获取源文章内容"
TaskCreate: "Step 3: 基于源内容和角色风格重新创作文章"
TaskCreate: "Step 4: 排版转换"
TaskCreate: "Step 5: 推送到微信公众号草稿箱"
TaskCreate: "Step 6: 保存文章到本地历史并清理"
```

每开始一个 Step → TaskUpdate status=in_progress。完成 → TaskUpdate status=completed。

---

### Step 1: 读取用户 md 文件

**1.1 解析输入 md 文件**：

用户提供的 md 文件应包含以下内容（使用 YAML frontmatter 格式）：

```markdown
---
title: "文章标题"
author: "作者名"
cover: "封面图片链接或本地路径"
role: "default"              # 可选：指定使用的写作角色，默认为 "default"
source_urls:           # 可选：网络源文章链接
  - "https://源文章链接1"
  - "https://源文章链接2"
source_contents:         # 可选：本地源文章内容
  - |
    源文章1的内容...
  - |
    源文章2的内容...
---

# 文章正文内容在这里...
```

`source_urls` 和 `source_contents` 可以同时使用，也可以只使用其中一个。

如果用户没有提供 YAML frontmatter，则询问用户补充：
- 文章标题
- 作者
- 封面图片（可选）
- 源文章（可选）

**1.2 环境检查**（静默通过）：

```bash
python -c "import scrapling, markdown, bs4, cssutils, requests, yaml, pygments, PIL" 2>&1
```

| 检查项 | 通过 | 不通过 |
|--------|------|--------|
| `config.yaml` 存在 | 静默 | 引导创建，或设 `skip_publish = true` |
| Python 依赖 | 静默 | 提供 `pip install -r requirements.txt` |
| `wechat.appid` + `secret` | 静默 | 设 `skip_publish = true` |

**降级**：如果 config.yaml 不存在，创建默认模板：

```yaml
wechat:
  appid: ""
  secret: ""
  author: ""
```

**1.3 准备中间文件**：

在**当前工作目录**生成中间文件，流程结束后自动删除。

---

### Step 2: 获取源文章内容

**2.1 处理 source_urls**：

对每个 `source_urls` 中的链接，不要使用python代码，直接使用 scrapling 命令获取文章内容：提取文章的主要内容、核心观点、关键数据等。可多次重试执行，直到成功获取到文章内容。

```bash
# Wait for JavaScript to load content and finish network activity
scrapling extract fetch "https://scrapling.requestcatcher.com/" content.md --network-idle

# Wait for specific content to appear
scrapling extract fetch "https://scrapling.requestcatcher.com/" data.txt --wait-selector ".content-loaded"

# Run in visible browser mode (helpful for debugging)
scrapling extract fetch "https://scrapling.requestcatcher.com/" page.html --no-headless --disable-resources

# Bypass basic protection
scrapling extract stealthy-fetch "https://scrapling.requestcatcher.com" content.md

# Solve Cloudflare challenges
scrapling extract stealthy-fetch "https://nopecha.com/demo/cloudflare" data.txt --solve-cloudflare --css-selector "#padded_content a"

# Use a proxy for anonymity.
scrapling extract stealthy-fetch "https://site.com" content.md --proxy "http://proxy-server:8080"
```

**2.2 处理 source_contents**：

直接使用 `source_contents` 中提供的本地源文章内容。

**2.3 提取源内容**：

从所有源文章（包括网络获取的和本地提供的）中提取：
- 文章标题
- 核心观点和论点
- 关键数据和统计
- 案例和故事
- 结构框架

保存到临时文件，供下一步重新创作使用。

---

### Step 3: 基于源内容重新创作文章

**3.1 加载角色配置**：

从输入 md 的 YAML frontmatter 中读取 `role` 字段：
- 如果指定了 `role`，加载对应角色的配置
- 如果未指定，使用默认角色 "default"
- 如果指定的角色不存在，回退到 "default"

加载内容包括：
- `{skill_dir}/roles/{role_name}/style.md` - 写作风格指南
- `{skill_dir}/roles/{role_name}/source*.md` - 该角色的源文章

**3.2 分析源内容**：

综合所有源文章（包括用户提供的 + 角色自带的），提取：
- 共同的核心主题
- 互补的观点和数据
- 最佳的结构框架

**3.3 重新创作完整文章**：

基于源内容和角色风格，用自己的语言重新创作一篇完整的文章：
- 遵循角色的写作风格指南
- 保持核心观点和关键数据
- 重新组织文章结构
- 使用原创的表达方式
- 不直接复制原文内容
- 不标注源来源
- 不附加源文章摘要

创作后的文章格式：

```markdown
---
title: "文章标题"
author: "作者名"
cover: "封面图片路径"
---

# 重新创作的文章正文...
```

**3.4 保存创作结果**：

将重新创作的文章保存到临时文件，用于下一步排版转换。

---

### Step 4: 排版转换

**4.1 加载主题**：

根据使用的角色，从 `{skill_dir}/roles/{role_name}/theme.yaml` 加载该角色的主题。

如果角色没有 theme.yaml，则使用 `default` 角色的主题。

**4.2 Markdown 转微信 HTML**：

使用 converter.py 将重新创作的 Markdown 转换为微信兼容的 HTML：

或者直接使用 Python 代码调用 WeChatConverter。

提取转换结果中的：
- title（标题）
- digest（摘要，自动生成）
- html（微信兼容 HTML）

---

### Step 5: 推送到微信公众号草稿箱

**如果 `skip_publish = true`** → 跳过此步，提示用户"已跳过推送，仅保存本地"。

**5.1 上传封面图片（如果提供）**：

如果用户提供了封面图片：
- 本地图片 → 使用 wechat_api.upload_thumb 上传
- 远程图片 → 先下载再上传

获取 thumb_media_id。

**5.2 创建草稿**：

调用 publisher.py 的 create_draft 函数，直接使用 Python 代码：
- 获取 access_token
- 上传文章中的图片（如果有本地图片）
- 调用 create_draft

成功后获取 media_id。

**降级**：如果推送失败 → 保存 HTML 到本地，提示用户"推送失败，已保存 HTML 到 {path}"。

---

### Step 6: 保存文章到本地历史并清理

**6.1 保存 Markdown**：

将重新创作的完整文章保存到 `{skill_dir}/output/` 目录：

文件名格式：`{YYYYMMDD}-{slug}.md`

**6.2 写入历史记录**：

更新 `{skill_dir}/history.yaml`（不存在则创建）：

```yaml
- date: "{ISO 日期}"
  title: "{标题}"
  author: "{作者}"
  role: "{使用的角色}"  # 记录使用的角色名
  cover: "{封面路径/URL}"
  output_file: "{output 文件路径}"
  media_id: "{微信 media_id}"  # 推送失败时为 null
  word_count: {字数}
```

注意：history.yaml 中不再保存 sources 字段。

**6.3 清理中间文件**：

自动删除当前工作目录下的以下中间文件：
- full_article.md
- converted.html
- media_id.txt
- scrapling 获取的临时内容文件（如 source_*.md）
- 生成的各种python脚本

**6.4 回复用户**：

- 最终标题 + 摘要
- 微信草稿箱 media_id（如果推送成功）
- 本地保存路径
- 提示："文章已保存到历史记录，可用于后续风格迭代"
- 确认："临时文件已清理"

---

## 辅助功能

**用户说"查看历史"** → 读取 `{skill_dir}/history.yaml`，展示最近 10 条记录。

**用户说"重新推送 {文件名}"** → 读取指定文件，重新执行 Step 4-6。

**用户说"设置 config"** → 引导用户编辑 `{skill_dir}/config.yaml`。

---

## 错误处理

| 步骤 | 降级 |
|------|------|
| 读取 md 文件 | 引导用户补全缺失信息 |
| 获取源文章 | 提示用户后继续，不阻断 |
| 重新创作文章 | 使用用户原文继续 |
| 排版转换 | 使用默认主题重试 |
| 推送草稿箱 | 保存 HTML 到本地，提示用户 |
| 保存历史 | 警告不阻断 |
| 清理文件 | 静默跳过，不阻断 |
