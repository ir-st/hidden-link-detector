# 暗链检测器 - 开源版

🕵️ 一个用于检测网站上隐藏/恶意链接的 Python 工具，可帮助发现潜在的安全入侵迹象。

## 概述

**暗链**（Hidden Links）是注入到网页中的链接，具有以下特点：
- 对普通用户不可见，但可被扫描器检测到
- 常被黑客用于提升恶意网站的 SEO 排名
- 用于分发恶意软件、网络钓鱼或黑帽 SEO

本工具帮助网站所有者及早发现此类安全入侵。

## 功能特性

- 🔍 **CSS 隐藏链接检测**：检测通过 `display:none`、`visibility:hidden`、`opacity:0` 等方式隐藏的链接
- 🌐 **外链监控**：识别指向非白名单域名的链接
- 🚫 **可疑内容检测**：扫描赌场、色情、赌博等恶意关键词
- 📦 **Iframe 和脚本分析**：检测未授权的外部 iframe 和脚本
- 📊 **风险评分**：为发现的问题分配风险分数和等级
- 📄 **JSON 报告**：生成详细的 JSON 报告供进一步分析

## 快速开始

### 1. 安装依赖

```bash
pip3 install DrissionPage
```

### 2. 配置

编辑 `scripts/detect_hidden_links.py` 并更新配置：

```python
DEFAULT_TARGET_URL = "https://your-website.com"
DEFAULT_ALLOWED_DOMAINS = ["your-website.com", "www.your-website.com"]
```

或使用命令行参数：

```bash
python3 scripts/detect_hidden_links.py --url https://your-website.com
```

### 3. 运行

```bash
python3 scripts/detect_hidden_links.py
```

## 检测能力

| 技术 | 方法 | 检测 |
|------|------|------|
| CSS 显示 | `display:none` | ✅ |
| CSS 可见性 | `visibility:hidden` | ✅ |
| 透明度 | `opacity:0` | ✅ |
| 屏幕外定位 | `position:absolute; left:-9999px` | ✅ |
| 零尺寸 | `width:0; height:0` | ✅ |
| 极小字体 | `font-size:0px` | ✅ |
| 颜色匹配 | 白色背景上的白色文字 | ✅ |

## 使用方法

### 基本用法

```bash
# 扫描默认目标（在脚本中配置）
python3 scripts/detect_hidden_links.py

# 扫描指定 URL
python3 scripts/detect_hidden_links.py --url https://example.com

# 指定允许的域名
python3 scripts/detect_hidden_links.py --url https://example.com --domains example.com cdn.example.com

# 自定义输出目录
python3 scripts/detect_hidden_links.py --output ./my-reports
```

### 使用 Cron 进行自动监控

```bash
# 每天早上 9:00 运行
0 9 * * * cd /path/to/hidden-link-detector-open-source && python3 scripts/detect_hidden_links.py >> logs/cron.log 2>&1
```

## 风险评分

| 发现项 | 分数 | 级别 |
|--------|------|------|
| 可疑关键词 | +100 | 🔴 高 |
| 隐藏链接 | +50 | 🟠 中 |
| 外部 iframe | +30 | 🟡 中 |
| 外部脚本 | +20 | 🟡 低 |
| 外部链接 | +10 | 🟢 信息 |

### 风险等级

- **0-49**：✅ 安全
- **50-199**：⚠️ 警告
- **200+**：🚨 危险

## 输出示例

```
🕵️  暗链检测报告
======================================================================

📋 扫描信息
   URL: https://target.com
   时间: 2026-03-20_09-00-00
   总链接数: 156

✅ 风险等级: 低
   风险分数: 0/1000

🫥 隐藏链接: 0
🌐 外部链接: 3
🚫 可疑链接: 0
📦 Iframes: 0
📜 外部脚本: 0

✅ 未检测到隐藏链接或可疑内容！
```

## 项目结构

```
hidden-link-detector-open-source/
├── SKILL.md                    # 详细文档
├── README.md                   # 本文件
├── LICENSE                     # MIT 许可证
├── scripts/
│   └── detect_hidden_links.py  # 主检测脚本
└── reports/                    # 生成的报告（首次运行时创建）
```

## 系统要求

- Python 3.8+
- DrissionPage 4.x
- Chromium 浏览器（由 DrissionPage 自动下载）

## 许可证

MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 贡献

欢迎提交 Pull Request！对于重大变更，请先提交 Issue 进行讨论。

## 安全

如果您发现任何安全问题，请负责任地报告。
