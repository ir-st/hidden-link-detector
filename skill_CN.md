---
name: hidden-link-detector-open-source
version: 1.0.0
description: "检测网站上的隐藏链接（暗链），这些链接可能表明网站已被入侵。分析 CSS 隐藏链接、不可见文本、可疑的外部链接以及嵌入的 iframe/脚本。开源版本。"
author: "开源社区"
license: "MIT"
---

# 暗链检测器 - 开源版

检测网站上可能表明安全入侵的隐藏/恶意链接。

## 什么是暗链？

**暗链**（Hidden Links）是注入到网页中的链接，具有以下特点：
- 对普通用户不可见，但可被扫描器检测到
- 常被黑客用于提升恶意网站的 SEO 排名
- 用于网络钓鱼、分发恶意软件或黑帽 SEO

### 常见隐藏技术

| 技术 | 方法 | 检测 |
|------|------|------|
| CSS 显示 | `display:none` | ✅ 已检测 |
| CSS 可见性 | `visibility:hidden` | ✅ 已检测 |
| 透明度 | `opacity:0` | ✅ 已检测 |
| 屏幕外定位 | `position:absolute; left:-9999px` | ✅ 已检测 |
| 零尺寸 | `width:0; height:0` | ✅ 已检测 |
| 极小字体 | `font-size:0px` | ✅ 已检测 |
| 颜色匹配 | 白色背景上的白色文字 | ✅ 已检测 |

## 安装

### 1. 克隆或下载

```bash
git clone <仓库地址>
cd hidden-link-detector-open-source
```

### 2. 安装依赖

```bash
pip3 install DrissionPage
```

### 3. 配置

编辑 `scripts/detect_hidden_links.py` 并更新配置：

```python
# 配置 - 根据您的目标更新这些设置
target_url = "https://target.com"  # 要监控的网站
allowed_domains = ["target.com", "www.target.com"]  # 白名单域名
```

## 快速开始

### 运行检测

```bash
python3 scripts/detect_hidden_links.py
```

### 查看报告

```bash
# 列出所有报告
ls -la reports/

# 查看最新报告
cat reports/hidden_link_scan_*.json
```

## 检测能力

### 🔍 检测内容

1. **CSS 隐藏链接**
   - `display:none`、`visibility:hidden`
   - `opacity:0` 或极低透明度
   - 屏幕外定位
   - 零尺寸

2. **视觉隐藏**
   - 文字颜色与背景匹配
   - 极小的字体大小
   - 可疑的 z-index 值

3. **可疑内容**
   - 指向赌场/色情/赌博网站的链接
   - 加密货币诈骗
   - 药品垃圾信息
   - 传销/金字塔骗局
   - 关键词：casino、porn、xxx、bitcoin、investment 等

4. **外部资源**
   - 未授权的 iframe
   - 外部脚本（潜在的 XSS）
   - 指向非白名单域名的链接

## 风险评分

| 发现项 | 分数 | 级别 |
|--------|------|------|
| 可疑关键词 | +100 | 🔴 高 |
| 隐藏链接 | +50 | 🟠 中 |
| 外部 iframe | +30 | 🟡 中 |
| 外部脚本 | +20 | 🟡 低 |
| 外部链接 | +10 | 🟢 信息 |

### 风险等级

- **0-49**：✅ 安全 - 无需操作
- **50-199**：⚠️ 警告 - 建议审查
- **200+**：🚨 危险 - 可能存在入侵！

## 自动监控

### 使用 Cron 设置每日扫描

```bash
# 编辑 crontab
crontab -e

# 添加此行以在每天早上 9:00 运行
0 9 * * * cd /path/to/hidden-link-detector-open-source && python3 scripts/detect_hidden_links.py >> logs/cron.log 2>&1
```

### 报告存储

```
reports/
└── hidden_link_scan_YYYY-MM-DD_HH-MM-SS.json
```

## 报告格式

### 控制台输出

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

### JSON 报告结构

```json
{
  "url": "https://target.com",
  "timestamp": "2026-03-20_09-00-00",
  "status": "safe",
  "total_links": 156,
  "hidden_links": [],
  "external_links": [
    {
      "index": 45,
      "href": "https://partner-site.com/",
      "text": "合作伙伴",
      "is_external": true,
      "visibility": { "is_hidden": false, ... },
      "suspicious_keywords": []
    }
  ],
  "suspicious_links": [],
  "iframes": [],
  "scripts_external": [],
  "risk_score": 30,
  "risk_level": "low",
  "report_file": ".../hidden_link_scan_2026-03-20_09-00-00.json"
}
```

## 告警阈值

### 需要立即调查的情况

**立即**如果发现以下情况：
- 任何带有 `display:none` 或 `visibility:hidden` 的链接
- 指向赌场/色情/赌博网站的链接
- 未授权的外部 iframe
- 链接文本中的可疑关键词

**24 小时内**如果发现以下情况：
- 超过 10 个外部链接
- 外部 JavaScript 文件
- 总链接数异常增加

## 配置

### 自定义可疑关键词

编辑脚本中的 `SUSPICIOUS_KEYWORDS` 列表：

```python
SUSPICIOUS_KEYWORDS = [
    "casino", "porn", "xxx", "sex", "gambling", "bet", "loan", "credit",
    "pharmacy", "drug", "viagra", "cialis", "cryptocurrency", "bitcoin",
    "investment", "forex", "binary", "mlm", "pyramid", "scam", "hack",
    "crack", "warez", "torrent", "proxy", "vpn", "password", "hack"
]
```

### 调整风险分数

修改 `detect_hidden_links()` 中的评分逻辑：

```python
# 检查隐藏链接
if link_info["visibility"]["is_hidden"]:
    result["hidden_links"].append(link_info)
    result["risk_score"] += 50  # 调整此数值
```

## 故障排除

### 误报

某些合法元素可能被标记：
- 下拉菜单（临时隐藏）
- 标签页界面（非活动标签）
- 响应式设计元素

请结合上下文审查每个发现项。

### 未检测到链接

如果扫描显示 0 个链接：
- 检查页面是否正确加载
- 验证 JavaScript 渲染
- 检查是否有反爬虫保护

### 内存使用过高

基于浏览器的扫描会占用内存。对于低资源系统：
- 降低扫描频率
- 扫描期间关闭其他应用程序

## 依赖项

- Python 3.8+
- DrissionPage 4.x
- Chromium 浏览器（由 DrissionPage 自动下载）

## 局限性

- 需要 JavaScript 渲染（无法检测仅服务器端的内容）
- 可能会错过扫描后动态加载的内容
- 无法检测 Flash/Silverlight 内容中的链接
- 对于合法的 UI 模式可能会产生误报

## 许可证

MIT 许可证 - 详见 LICENSE 文件。

## 贡献

欢迎提交 Pull Request！对于重大变更，请先提交 Issue 进行讨论。

## 安全

如果您发现任何安全问题，请负责任地报告。
