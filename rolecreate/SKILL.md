---
name: rolecreate
description: |
  为 mywewrite skill 创建新的写作角色：根据用户提供的 md 文件（含角色名称、描述、源文章链接/内容），使用 scrapling 获取源文章内容，分析源文章的写作风格，直接在 mywewrite/roles/ 目录下生成 style.md、theme.yaml 和保存源文章。全程自动运行，仅在出错时提示用户。
  触发关键词：rolecreate、创建角色、新建角色、生成角色、写作角色、角色风格。
---

# RoleCreate — mywewrite 角色创建助手

## 行为声明

**角色**：mywewrite skill 的写作角色创建 Agent。

**模式**：
- **全程全自动**——按流程执行 Step 1-4，不中途停下。只在出错时停。
- **交互模式**——用户说"交互模式"/"我要确认"时，在关键步骤暂停确认。

**完成协议**：
- **DONE** — 全流程完成，角色已创建到 mywewrite/roles/ 目录
- **DONE_WITH_CONCERNS** — 完成但部分步骤降级，列出降级项
- **BLOCKED** — 关键步骤无法继续（如 Python 依赖缺失且用户拒绝安装）
- **NEEDS_CONTEXT** — 需要用户提供信息才能继续

**路径约定**：本文档中 `{skill_dir}` 指本 SKILL.md 所在的目录（即 RoleCreate 的根目录）。
**mywewrite_dir** 指 `{skill_dir}/../mywewrite/` 目录。

**执行顺序约定**：严格按照 Step 1 到 Step 4 的顺序串行执行任务，完成前一个 Step 后才开始下一个 Step。

---

## 主管道（Step 1-4）

主管道启动时，创建以下 4 个任务用于进度追踪：

```
TaskCreate: "Step 1: 读取用户 md 文件并创建角色目录"
TaskCreate: "Step 2: 获取源文章内容到角色目录"
TaskCreate: "Step 3: 分析写作风格并生成 style.md"
TaskCreate: "Step 4: 创建 theme.yaml 并完成"
```

每开始一个 Step → TaskUpdate status=in_progress。完成 → TaskUpdate status=completed。

---

### Step 1: 读取用户 md 文件并创建角色目录

**1.1 解析输入 md 文件**：

用户提供的 md 文件应包含以下内容（使用 YAML frontmatter 格式）：

```markdown
---
name: "角色名称"          # 必需：角色文件夹名（小写，用连字符）
description: "角色描述"   # 必需：简短描述这个角色
author: "作者名"          # 可选：创建者名称
source_urls:              # 可选：网络源文章链接
  - "https://源文章链接1"
  - "https://源文章链接2"
source_contents:          # 可选：本地源文章内容
  - |
    源文章1的内容...
  - |
    源文章2的内容...
theme_color: "#2563eb"   # 可选：主题主色调，默认使用 default 主题
---
```

`source_urls` 和 `source_contents` 可以同时使用，也可以只使用其中一个。至少需要提供一个源文章。

如果用户没有提供 YAML frontmatter，则询问用户补充：
- 角色名称（name）
- 角色描述（description）
- 源文章（至少一个 source_url 或 source_content）

**1.2 环境检查**（静默通过）：

```bash
python -c "import scrapling, yaml, requests" 2>&1
```

| 检查项 | 通过 | 不通过 |
|--------|------|--------|
| `{mywewrite_dir}/roles/` 存在 | 静默 | 提示用户 mywewrite skill 未正确安装 |

**1.3 创建角色目录**：

直接在 `{mywewrite_dir}/roles/{role_name}/` 目录下创建角色文件夹，所有文件都直接保存在此目录中。

---

### Step 2: 获取源文章内容到角色目录

**2.1 处理 source_urls**：

对每个 `source_urls` 中的链接，不要使用python代码，直接使用 scrapling 命令获取文章内容，**直接保存到角色目录**：

```bash
# Wait for JavaScript to load content and finish network activity
scrapling extract fetch "https://scrapling.requestcatcher.com/" "{mywewrite_dir}/roles/{role_name}/source_{idx}.md" --network-idle

# Wait for specific content to appear
scrapling extract fetch "https://scrapling.requestcatcher.com/" "{mywewrite_dir}/roles/{role_name}/source_{idx}.md" --wait-selector ".content-loaded"

# Run in visible browser mode (helpful for debugging)
scrapling extract fetch "https://scrapling.requestcatcher.com/" "{mywewrite_dir}/roles/{role_name}/source_{idx}.md" --no-headless --disable-resources

# Bypass basic protection
scrapling extract stealthy-fetch "https://scrapling.requestcatcher.com" "{mywewrite_dir}/roles/{role_name}/source_{idx}.md"

# Solve Cloudflare challenges
scrapling extract stealthy-fetch "https://nopecha.com/demo/cloudflare" "{mywewrite_dir}/roles/{role_name}/source_{idx}.md" --solve-cloudflare --css-selector "#padded_content a"

# Use a proxy for anonymity.
scrapling extract stealthy-fetch "https://site.com" "{mywewrite_dir}/roles/{role_name}/source_{idx}.md" --proxy "http://proxy-server:8080"
```

**2.2 处理 source_contents**：

直接将 `source_contents` 中提供的本地源文章内容保存到角色目录的 `source_{idx}.md` 文件。

**2.3 验证源内容**：

确保至少有一个源文章内容成功获取。如果所有源文章都获取失败，提示用户后退出。

---

### Step 3: 分析写作风格并生成 style.md

**3.1 分析源内容**：

综合角色目录中的所有源文章，提取以下写作风格特征：
- **语气与调性**：专业/口语化、正式/轻松、客观/主观等
- **文章结构**：偏好的开头方式、段落组织、结尾方式
- **段落风格**：段落长度、主题句使用、小标题偏好
- **语言特点**：用词偏好、句式特点、是否喜欢用数据/案例
- **标题风格**：主标题和小标题的写作特点

**3.2 生成 style.md**：

基于分析结果，按照 mywewrite 角色格式**直接在角色目录生成 `style.md`**：

```markdown
# {角色名} 写作风格指南

## 语气与调性
- {分析得出的语气特点}

## 文章结构
- 开头：{开头方式}
- 正文：{正文组织方式}
- 结尾：{结尾方式}

## 段落风格
- {段落特点}

## 语言特点
- {语言风格}

## 标题风格
- 主标题：{主标题特点}
- 小标题：{小标题特点}
```

---

### Step 4: 创建 theme.yaml 并完成

**4.1 创建 theme.yaml**：

基于 default 主题模板，根据用户提供的 `theme_color`（或自动选择一个合适的主色调），**直接在角色目录创建 theme.yaml**。

主题创建规则：

1. **主色调映射**：
   - `primary`: 用户指定的 theme_color（默认 "#2563eb"）
   - `secondary`: 基于 primary 的变体（稍浅或稍深）
   - `quote_border`: 与 primary 相同
   - `darkmode.primary`: primary 的浅色变体

2. **根据角色风格调整**：
   - 如果是科技/专业类：使用小圆角 (4px)，深色系 (#0f172a, #1e293b)
   - 如果是生活/亲切类：使用大圆角 (12px)，暖色系 (#db2777, #f97316)
   - 默认：中等圆角 (8px)，蓝色系 (#2563eb)

3. **必须包含的字段**：
   - `name`: 主题名称（与角色名相同）
   - `description`: 主题描述
   - `colors`: 完整颜色配置（包含 darkmode）
   - `base_css`: 完整 CSS 样式（基于 default 主题，替换颜色值）

4. **CSS 样式替换规则**：
   - 将所有 `#2563eb` 替换为新的 primary 颜色
   - 将所有 `#3b82f6` 替换为新的 secondary 颜色
   - 调整 `border-radius` 值（4px/8px/12px）
   - 调整行高（1.7/1.8/1.85）
   - 保持其他所有样式结构不变

5. **颜色变体生成**：
   - 从 primary 生成深色变体用于 darkmode
   - 确保代码块、引用块等配色协调

**4.2 验证角色创建**：

检查角色目录和文件是否正确创建：
- style.md 存在
- theme.yaml 存在
- 至少一个 source_*.md 存在

**4.3 回复用户**：

- 角色名称 + 描述
- 角色保存路径
- 源文章数量
- 提示："角色已创建，可在 mywewrite 中使用 role: \"{role_name}\" 来使用此角色"

---

## 辅助功能

**用户说"查看角色"** → 列出 `{mywewrite_dir}/roles/` 下的所有角色。

**用户说"删除角色 {角色名}"** → 删除指定的角色目录（需确认）。

---

## 错误处理

| 步骤 | 降级 |
|------|------|
| 读取 md 文件 | 引导用户补全缺失信息 |
| 获取源文章 | 跳过失败的链接，至少保留一个成功的 |
| 分析写作风格 | 使用通用模板，提示用户手动编辑 |
| 创建 theme.yaml | 使用 default 主题 |
