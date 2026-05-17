<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-%3E%3D3.8-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-0-success" alt="Zero Dependencies">
</p>

<p align="center">
  <b>简体中文</b> | <a href="#繁體中文-zh-tw">繁體中文</a> | <a href="#english">English</a>
</p>

---

# 简体中文 (zh-CN)

## 🎉 项目介绍

<p align="center">
  <b>IntelPulse</b> — 轻量级终端 OSINT 公开情报查询 CLI 引擎
</p>

IntelPulse 是一款专为安全研究员、OSINT 从业者和运维工程师打造的**命令行情报查询工具**。它将航班追踪、船舶监控、地震预警、卫星过境预测、IP 地理定位、天气查询、WHOIS 查询和 DNS 记录解析这 **8 大核心情报能力**整合到一个零依赖的 CLI 工具中。

无需安装 Node.js、无需编译 Rust、无需拉取 Docker 镜像——只需 **Python 3.8+**，一行命令即可开始查询全球公开情报。

> 💡 **与 Shadowbroker 的定位差异**：Shadowbroker 是一款重量级全栈平台（Next.js + FastAPI + Rust + Tauri），适合团队协作与可视化大屏场景；而 IntelPulse 专注于**轻量、即时、零门槛**的终端体验，pip install 即用，特别适合快速研判和日常 OSINT 工作。此外，IntelPulse 额外提供了天气、IP 地理定位、WHOIS、DNS 等实用工具，覆盖面更广。

---

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🧹 **零外部依赖** | 纯 Python 标准库实现，无需 pip install 任何第三方包 |
| ⚡ **内置响应缓存** | 5 分钟 TTL 缓存机制，避免重复请求，提升查询效率 |
| 📊 **多格式输出** | 支持 `table`（表格）、`json`、`csv` 三种输出格式 |
| 🎨 **ANSI 彩色输出** | 终端结果高亮显示，关键信息一目了然 |
| 🔤 **命令别名** | `fl`=flight, `vl`=vessel, `eq`=quake, `sat`=satellite，输入更高效 |
| 🛡️ **完善的错误处理** | 网络超时、API 异常、参数错误均有友好提示 |
| 💻 **跨平台兼容** | Windows / macOS / Linux 全平台支持 |

---

## 🚀 快速开始

### 📦 安装

**方式一：从 GitHub 直接安装（推荐）**

```bash
pip install git+https://github.com/gitstq/IntelPulse.git
```

**方式二：克隆仓库后本地安装**

```bash
git clone https://github.com/gitstq/IntelPulse.git
cd IntelPulse
pip install .
```

### 🎯 基本使用

安装完成后，在终端中输入 `intelpulse` 即可开始使用：

```bash
# 查看帮助信息
intelpulse --help

# 查看所有数据源
intelpulse sources
```

### ⚡ 快速示例

```bash
# 追踪航班 AFA1Z 的实时位置
intelpulse flight AFA1Z

# 查询 EVER GIVEN 号船舶的 AIS 信息
intelpulse vessel EVER GIVEN

# 获取太平洋地区 5 级以上地震
intelpulse quake --region pacific --min-mag 5

# 预测北京上空的卫星过境
intelpulse satellite --lat 39.9 --lon 116.4

# 查询 8.8.8.8 的地理位置
intelpulse ip 8.8.8.8

# 查询东京天气
intelpulse weather Tokyo

# 查询域名 WHOIS 信息
intelpulse whois example.com

# 查询 DNS MX 记录
intelpulse dns google.com --type MX

# 以 JSON 格式输出最近 5 条 4 级以上地震
intelpulse quake --min-mag 4 --limit 5 -o json
```

---

## 📖 详细使用指南

### ✈️ `flight` — 航班实时追踪

通过 **OpenSky Network API** 获取全球航班的实时飞行数据，包括位置、高度、速度和航向。

```bash
# 基本用法
intelpulse flight <航班号>

# 示例
intelpulse flight AFA1Z
intelpulse flight CCA981

# 使用别名
intelpulse fl AFA1Z
```

| 参数 | 说明 |
|------|------|
| `<航班号>` | ICAO 或 IATA 航班号，如 `AFA1Z`、`CA981` |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：航班号、呼号、经纬度、高度（米）、地面速度（km/h）、航向、垂直速率、更新时间

---

### 🚢 `vessel` — 船舶 AIS 追踪

通过 **MarineTraffic / AIS 数据源** 查询船舶的实时位置与航行信息。

```bash
# 基本用法
intelpulse vessel <船名或MMSI>

# 示例
intelpulse vessel EVER GIVEN
intelpulse vessel 353136000

# 使用别名
intelpulse vl EVER GIVEN
```

| 参数 | 说明 |
|------|------|
| `<船名或MMSI>` | 船舶名称或 MMSI 编号 |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：船名、MMSI、IMO、船舶类型、经纬度、航速、航向、目的地、状态

---

### 🌍 `quake` — 地震实时监测

通过 **USGS API** 获取全球地震数据，支持按区域和震级筛选。

```bash
# 基本用法
intelpulse quake [选项]

# 示例
intelpulse quake                              # 最近全球地震
intelpulse quake --region pacific --min-mag 5 # 太平洋地区5级以上
intelpulse quake --min-mag 4 --limit 5 -o json  # JSON格式输出

# 使用别名
intelpulse eq --min-mag 6
```

| 参数 | 说明 |
|------|------|
| `--region` | 区域筛选：`global`（默认）、`pacific`、`asia`、`europe`、`americas` |
| `--min-mag` | 最小震级（默认：`0`） |
| `--limit` | 返回条数（默认：`10`） |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：时间、震级、深度（km）、位置、经纬度、震源信息

---

### 🛰️ `satellite` — 卫星 TLE 数据与过境预测

通过 **CelesTrak** 获取卫星 TLE（两行根数）数据，并预测指定位置的卫星过境时间。

```bash
# 基本用法
intelpulse satellite [选项]

# 示例
intelpulse satellite                          # 列出热门卫星
intelpulse satellite --lat 39.9 --lon 116.4   # 预测北京上空过境
intelpulse satellite --name ISS               # 查询国际空间站

# 使用别名
intelpulse sat --lat 31.2 --lon 121.5
```

| 参数 | 说明 |
|------|------|
| `--lat` | 观测点纬度（十进制） |
| `--lon` | 观测点经度（十进制） |
| `--name` | 卫星名称（如 `ISS`、`STARLINK`） |
| `--catalog` | NORAD 目录编号 |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：卫星名称、NORAD 编号、TLE 数据、过境时间、最大仰角、可见时长

---

### 🌐 `ip` — IP 地址地理定位

通过 **ip-api.com** 查询 IP 地址的地理位置、ISP 和时区等信息。

```bash
# 基本用法
intelpulse ip <IP地址>

# 示例
intelpulse ip 8.8.8.8
intelpulse ip 1.1.1.1
intelpulse ip 114.114.114.114
```

| 参数 | 说明 |
|------|------|
| `<IP地址>` | IPv4 或 IPv6 地址 |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：IP 地址、国家、地区/省份、城市、ISP、组织、时区、经纬度

---

### 🌤️ `weather` — 天气查询与预报

通过 **Open-Meteo API** 获取全球任意地点的当前天气和未来预报，无需 API Key。

```bash
# 基本用法
intelpulse weather <地点>

# 示例
intelpulse weather Tokyo
intelpulse weather Beijing
intelpulse weather "New York"
intelpulse weather London --forecast 7
```

| 参数 | 说明 |
|------|------|
| `<地点>` | 城市名称或 "纬度,经度" 格式 |
| `--forecast` | 预报天数（默认：`3`，最大：`7`） |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：地点、当前温度、体感温度、湿度、风速、天气状况、未来预报

---

### 📋 `whois` — 域名 WHOIS 查询

通过 **RDAP 协议**（Registration Data Access Protocol）查询域名的注册信息，比传统 WHOIS 协议更安全、更标准化。

```bash
# 基本用法
intelpulse whois <域名>

# 示例
intelpulse whois example.com
intelpulse whois github.com
intelpulse whois google.cn
```

| 参数 | 说明 |
|------|------|
| `<域名>` | 要查询的域名 |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**输出字段**：域名、注册商、注册日期、到期日期、注册人、DNS 服务器、状态

---

### 🔗 `dns` — DNS 记录查询

支持查询多种 DNS 记录类型，帮助快速诊断域名解析问题。

```bash
# 基本用法
intelpulse dns <域名> [--type <记录类型>]

# 示例
intelpulse dns google.com              # 默认查询 A 记录
intelpulse dns google.com --type MX    # 查询邮件交换记录
intelpulse dns github.com --type NS    # 查询域名服务器
intelpulse dns cloudflare.com --type TXT
intelpulse dns example.com --type AAAA
intelpulse dns example.com --type CNAME
intelpulse dns example.com --type SOA
```

| 参数 | 说明 |
|------|------|
| `<域名>` | 要查询的域名 |
| `--type` | 记录类型：`A`（默认）、`AAAA`、`MX`、`NS`、`TXT`、`CNAME`、`SOA` |
| `-o, --output` | 输出格式：`table`（默认）、`json`、`csv` |

**支持的记录类型**：

| 类型 | 说明 |
|------|------|
| `A` | IPv4 地址记录 |
| `AAAA` | IPv6 地址记录 |
| `MX` | 邮件交换记录 |
| `NS` | 域名服务器记录 |
| `TXT` | 文本记录 |
| `CNAME` | 别名记录 |
| `SOA` | 起始授权记录 |

---

### 🔍 `sources` — 查看数据源

显示所有情报查询命令及其对应的数据源信息。

```bash
intelpulse sources
```

---

## 💡 设计思路与迭代规划

### 🎯 设计理念

IntelPulse 的核心设计哲学是 **"轻量即正义"**：

- **零依赖**：不引入任何第三方库，全部基于 Python 标准库（`urllib`、`json`、`socket`、`ssl`、`datetime` 等），确保在任何 Python 3.8+ 环境中开箱即用。
- **结构化输出**：所有查询结果以表格形式呈现，支持 JSON/CSV 导出，方便与其他工具链集成。
- **缓存优先**：内置 5 分钟 TTL 缓存，同一查询短时间内不会重复请求 API，既节省带宽又降低被限流的风险。
- **渐进式体验**：提供命令别名（`fl`、`eq`、`sat` 等），高频用户可以更快速地输入命令。

### 📐 架构概览

```
intelpulse/
├── __init__.py          # 包初始化
├── cli.py               # CLI 入口与命令路由
├── commands/            # 各情报查询命令实现
│   ├── flight.py
│   ├── vessel.py
│   ├── quake.py
│   ├── satellite.py
│   ├── ip.py
│   ├── weather.py
│   ├── whois.py
│   └── dns.py
├── utils/
│   ├── cache.py         # 响应缓存机制
│   ├── formatter.py     # 输出格式化（table/json/csv）
│   ├── color.py         # ANSI 彩色输出
│   └── network.py       # 网络请求封装
└── setup.py             # 打包配置
```

### 🗺️ 迭代规划

| 阶段 | 内容 | 状态 |
|------|------|------|
| **v1.0** | 8 大核心情报命令 + 缓存 + 多格式输出 | ✅ 已完成 |
| **v1.1** | 增加配置文件支持（自定义 API Key、默认输出格式） | 📋 计划中 |
| **v1.2** | 增加历史查询记录与本地数据库 | 📋 计划中 |
| **v2.0** | 插件系统 + 第三方数据源扩展 | 🔮 远期规划 |

---

## 📦 打包与部署指南

### 🔧 开发环境搭建

```bash
# 克隆仓库
git clone https://github.com/gitstq/IntelPulse.git
cd IntelPulse

# 安装（开发模式）
pip install -e .
```

### 📦 构建发布包

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 构建产物位于 dist/ 目录
ls dist/
# intelpulse-1.0.0.tar.gz
# intelpulse-1.0.0-py3-none-any.whl
```

### 🚀 发布到 PyPI

```bash
# 安装 Twine
pip install twine

# 检查包
twine check dist/*

# 上传到 PyPI
twine upload dist/*
```

### 🐳 Docker 部署（可选）

```dockerfile
FROM python:3.11-slim
RUN pip install git+https://github.com/gitstq/IntelPulse.git
ENTRYPOINT ["intelpulse"]
```

```bash
docker build -t intelpulse .
docker run --rm intelpulse sources
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug、改进文档，还是添加新功能。

### 📋 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

### 📝 代码规范

- 遵循 **PEP 8** 编码规范
- 所有函数和类需添加**文档字符串**
- 新增命令需同步更新**帮助文档**和 **README**
- 提交信息遵循 **Conventional Commits** 格式

### 🐛 提交 Issue

提交 Issue 时，请尽量包含以下信息：

- **操作系统**与 **Python 版本**
- **复现步骤**
- **期望行为**与 **实际行为**
- **错误日志**（如有）

---

## 📄 开源协议

本项目基于 [MIT License](https://opensource.org/licenses/MIT) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a> | IntelPulse v1.0.0
</p>

---
---

<p align="center">
  <a href="#简体中文-zh-cn">简体中文</a> | <b>繁體中文</b> | <a href="#english">English</a>
</p>

# 繁體中文 (zh-TW)

## 🎉 專案介紹

<p align="center">
  <b>IntelPulse</b> — 輕量級終端 OSINT 公開情報查詢 CLI 引擎
</p>

IntelPulse 是一款專為資安研究員、OSINT 實務工作者及維運工程師打造的**命令列情報查詢工具**。它將航班追蹤、船舶監控、地震預警、衛星過境預測、IP 地理定位、天氣查詢、WHOIS 查詢和 DNS 紀錄解析這 **8 大核心情報能力**整合到一個零依賴的 CLI 工具中。

無需安裝 Node.js、無需編譯 Rust、無需拉取 Docker 映像檔——只需 **Python 3.8+**，一行指令即可開始查詢全球公開情報。

> 💡 **與 Shadowbroker 的定位差異**：Shadowbroker 是一款重量級全端平台（Next.js + FastAPI + Rust + Tauri），適合團隊協作與視覺化大螢幕場景；而 IntelPulse 專注於**輕量、即時、零門檻**的終端體驗，pip install 即用，特別適合快速研判與日常 OSINT 工作。此外，IntelPulse 額外提供了天氣、IP 地理定位、WHOIS、DNS 等實用工具，涵蓋範圍更廣。

---

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🧹 **零外部依賴** | 純 Python 標準函式庫實作，無需 pip install 任何第三方套件 |
| ⚡ **內建回應快取** | 5 分鐘 TTL 快取機制，避免重複請求，提升查詢效率 |
| 📊 **多格式輸出** | 支援 `table`（表格）、`json`、`csv` 三種輸出格式 |
| 🎨 **ANSI 彩色輸出** | 終端結果高亮顯示，關鍵資訊一目瞭然 |
| 🔤 **指令別名** | `fl`=flight, `vl`=vessel, `eq`=quake, `sat`=satellite，輸入更高效 |
| 🛡️ **完善的錯誤處理** | 網路逾時、API 異常、參數錯誤均有友善提示 |
| 💻 **跨平台相容** | Windows / macOS / Linux 全平台支援 |

---

## 🚀 快速開始

### 📦 安裝

**方式一：從 GitHub 直接安裝（推薦）**

```bash
pip install git+https://github.com/gitstq/IntelPulse.git
```

**方式二：複製儲存庫後本機安裝**

```bash
git clone https://github.com/gitstq/IntelPulse.git
cd IntelPulse
pip install .
```

### 🎯 基本使用

安裝完成後，在終端中輸入 `intelpulse` 即可開始使用：

```bash
# 查看說明資訊
intelpulse --help

# 查看所有資料來源
intelpulse sources
```

### ⚡ 快速示例

```bash
# 追蹤航班 AFA1Z 的即時位置
intelpulse flight AFA1Z

# 查詢 EVER GIVEN 號船舶的 AIS 資訊
intelpulse vessel EVER GIVEN

# 取得太平洋地區 5 級以上地震
intelpulse quake --region pacific --min-mag 5

# 預測北京上空的衛星過境
intelpulse satellite --lat 39.9 --lon 116.4

# 查詢 8.8.8.8 的地理位置
intelpulse ip 8.8.8.8

# 查詢東京天氣
intelpulse weather Tokyo

# 查詢網域 WHOIS 資訊
intelpulse whois example.com

# 查詢 DNS MX 紀錄
intelpulse dns google.com --type MX

# 以 JSON 格式輸出最近 5 條 4 級以上地震
intelpulse quake --min-mag 4 --limit 5 -o json
```

---

## 📖 詳細使用指南

### ✈️ `flight` — 航班即時追蹤

透過 **OpenSky Network API** 取得全球航班的即時飛行資料，包括位置、高度、速度和航向。

```bash
# 基本用法
intelpulse flight <航班號>

# 示例
intelpulse flight AFA1Z
intelpulse flight CCA981

# 使用別名
intelpulse fl AFA1Z
```

| 參數 | 說明 |
|------|------|
| `<航班號>` | ICAO 或 IATA 航班號，如 `AFA1Z`、`CA981` |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：航班號、呼號、經緯度、高度（公尺）、地面速度（km/h）、航向、垂直速率、更新時間

---

### 🚢 `vessel` — 船舶 AIS 追蹤

透過 **MarineTraffic / AIS 資料來源** 查詢船舶的即時位置與航行資訊。

```bash
# 基本用法
intelpulse vessel <船名或MMSI>

# 示例
intelpulse vessel EVER GIVEN
intelpulse vessel 353136000

# 使用別名
intelpulse vl EVER GIVEN
```

| 參數 | 說明 |
|------|------|
| `<船名或MMSI>` | 船舶名稱或 MMSI 編號 |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：船名、MMSI、IMO、船舶類型、經緯度、航速、航向、目的地、狀態

---

### 🌍 `quake` — 地震即時監測

透過 **USGS API** 取得全球地震資料，支援依區域和震級篩選。

```bash
# 基本用法
intelpulse quake [選項]

# 示例
intelpulse quake                              # 最近全球地震
intelpulse quake --region pacific --min-mag 5 # 太平洋地區5級以上
intelpulse quake --min-mag 4 --limit 5 -o json  # JSON格式輸出

# 使用別名
intelpulse eq --min-mag 6
```

| 參數 | 說明 |
|------|------|
| `--region` | 區域篩選：`global`（預設）、`pacific`、`asia`、`europe`、`americas` |
| `--min-mag` | 最小震級（預設：`0`） |
| `--limit` | 回傳筆數（預設：`10`） |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：時間、震級、深度（km）、位置、經緯度、震源資訊

---

### 🛰️ `satellite` — 衛星 TLE 資料與過境預測

透過 **CelesTrak** 取得衛星 TLE（兩行根數）資料，並預測指定位置的衛星過境時間。

```bash
# 基本用法
intelpulse satellite [選項]

# 示例
intelpulse satellite                          # 列出熱門衛星
intelpulse satellite --lat 39.9 --lon 116.4   # 預測北京上空過境
intelpulse satellite --name ISS               # 查詢國際太空站

# 使用別名
intelpulse sat --lat 31.2 --lon 121.5
```

| 參數 | 說明 |
|------|------|
| `--lat` | 觀測點緯度（十進位） |
| `--lon` | 觀測點經度（十進位） |
| `--name` | 衛星名稱（如 `ISS`、`STARLINK`） |
| `--catalog` | NORAD 目錄編號 |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：衛星名稱、NORAD 編號、TLE 資料、過境時間、最大仰角、可見時長

---

### 🌐 `ip` — IP 位址地理定位

透過 **ip-api.com** 查詢 IP 位址的地理位置、ISP 和時區等資訊。

```bash
# 基本用法
intelpulse ip <IP位址>

# 示例
intelpulse ip 8.8.8.8
intelpulse ip 1.1.1.1
intelpulse ip 114.114.114.114
```

| 參數 | 說明 |
|------|------|
| `<IP位址>` | IPv4 或 IPv6 位址 |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：IP 位址、國家、地區/省分、城市、ISP、組織、時區、經緯度

---

### 🌤️ `weather` — 天氣查詢與預報

透過 **Open-Meteo API** 取得全球任意地點的當前天氣和未來預報，無需 API Key。

```bash
# 基本用法
intelpulse weather <地點>

# 示例
intelpulse weather Tokyo
intelpulse weather Beijing
intelpulse weather "New York"
intelpulse weather London --forecast 7
```

| 參數 | 說明 |
|------|------|
| `<地點>` | 城市名稱或 "緯度,經度" 格式 |
| `--forecast` | 預報天數（預設：`3`，最大：`7`） |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：地點、當前溫度、體感溫度、濕度、風速、天氣狀況、未來預報

---

### 📋 `whois` — 網域 WHOIS 查詢

透過 **RDAP 協定**（Registration Data Access Protocol）查詢網域的註冊資訊，比傳統 WHOIS 協定更安全、更標準化。

```bash
# 基本用法
intelpulse whois <網域>

# 示例
intelpulse whois example.com
intelpulse whois github.com
intelpulse whois google.cn
```

| 參數 | 說明 |
|------|------|
| `<網域>` | 要查詢的網域 |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**輸出欄位**：網域、註冊商、註冊日期、到期日期、註冊人、DNS 伺服器、狀態

---

### 🔗 `dns` — DNS 紀錄查詢

支援查詢多種 DNS 紀錄類型，幫助快速診斷網域解析問題。

```bash
# 基本用法
intelpulse dns <網域> [--type <紀錄類型>]

# 示例
intelpulse dns google.com              # 預設查詢 A 紀錄
intelpulse dns google.com --type MX    # 查詢郵件交換紀錄
intelpulse dns github.com --type NS    # 查詢網域伺服器
intelpulse dns cloudflare.com --type TXT
intelpulse dns example.com --type AAAA
intelpulse dns example.com --type CNAME
intelpulse dns example.com --type SOA
```

| 參數 | 說明 |
|------|------|
| `<網域>` | 要查詢的網域 |
| `--type` | 紀錄類型：`A`（預設）、`AAAA`、`MX`、`NS`、`TXT`、`CNAME`、`SOA` |
| `-o, --output` | 輸出格式：`table`（預設）、`json`、`csv` |

**支援的紀錄類型**：

| 類型 | 說明 |
|------|------|
| `A` | IPv4 位址紀錄 |
| `AAAA` | IPv6 位址紀錄 |
| `MX` | 郵件交換紀錄 |
| `NS` | 網域伺服器紀錄 |
| `TXT` | 文字紀錄 |
| `CNAME` | 別名紀錄 |
| `SOA` | 起始授權紀錄 |

---

### 🔍 `sources` — 查看資料來源

顯示所有情報查詢指令及其對應的資料來源資訊。

```bash
intelpulse sources
```

---

## 💡 設計思路與迭代規劃

### 🎯 設計理念

IntelPulse 的核心設計哲學是 **「輕量即正義」**：

- **零依賴**：不引入任何第三方函式庫，全部基於 Python 標準函式庫（`urllib`、`json`、`socket`、`ssl`、`datetime` 等），確保在任何 Python 3.8+ 環境中開箱即用。
- **結構化輸出**：所有查詢結果以表格形式呈現，支援 JSON/CSV 匯出，方便與其他工具鏈整合。
- **快取優先**：內建 5 分鐘 TTL 快取，同一查詢短時間內不會重複請求 API，既節省頻寬又降低被限流的風險。
- **漸進式體驗**：提供指令別名（`fl`、`eq`、`sat` 等），高頻使用者可以更快速地輸入指令。

### 📐 架構概覽

```
intelpulse/
├── __init__.py          # 套件初始化
├── cli.py               # CLI 進入點與指令路由
├── commands/            # 各情報查詢指令實作
│   ├── flight.py
│   ├── vessel.py
│   ├── quake.py
│   ├── satellite.py
│   ├── ip.py
│   ├── weather.py
│   ├── whois.py
│   └── dns.py
├── utils/
│   ├── cache.py         # 回應快取機制
│   ├── formatter.py     # 輸出格式化（table/json/csv）
│   ├── color.py         # ANSI 彩色輸出
│   └── network.py       # 網路請求封裝
└── setup.py             # 打包設定
```

### 🗺️ 迭代規劃

| 階段 | 內容 | 狀態 |
|------|------|------|
| **v1.0** | 8 大核心情報指令 + 快取 + 多格式輸出 | ✅ 已完成 |
| **v1.1** | 增加設定檔支援（自訂 API Key、預設輸出格式） | 📋 計畫中 |
| **v1.2** | 增加歷史查詢紀錄與本機資料庫 | 📋 計畫中 |
| **v2.0** | 外掛系統 + 第三方資料來源擴充 | 🔮 遠期規劃 |

---

## 📦 打包與部署指南

### 🔧 開發環境建置

```bash
# 複製儲存庫
git clone https://github.com/gitstq/IntelPulse.git
cd IntelPulse

# 安裝（開發模式）
pip install -e .
```

### 📦 建構發布包

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 建構產物位於 dist/ 目錄
ls dist/
# intelpulse-1.0.0.tar.gz
# intelpulse-1.0.0-py3-none-any.whl
```

### 🚀 發布到 PyPI

```bash
# 安裝 Twine
pip install twine

# 檢查套件
twine check dist/*

# 上傳到 PyPI
twine upload dist/*
```

### 🐳 Docker 部署（選用）

```dockerfile
FROM python:3.11-slim
RUN pip install git+https://github.com/gitstq/IntelPulse.git
ENTRYPOINT ["intelpulse"]
```

```bash
docker build -t intelpulse .
docker run --rm intelpulse sources
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug、改善文件，還是新增功能。

### 📋 貢獻流程

1. **Fork** 本儲存庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 提交變更：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

### 📝 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 所有函式與類別需新增**文件字串**
- 新增指令需同步更新**說明文件**和 **README**
- 提交訊息遵循 **Conventional Commits** 格式

### 🐛 提交 Issue

提交 Issue 時，請盡量包含以下資訊：

- **作業系統**與 **Python 版本**
- **重現步驟**
- **期望行為**與 **實際行為**
- **錯誤日誌**（如有）

---

## 📄 開源授權

本專案基於 [MIT License](https://opensource.org/licenses/MIT) 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a> | IntelPulse v1.0.0
</p>

---
---

<p align="center">
  <a href="#简体中文-zh-cn">简体中文</a> | <a href="#繁體中文-zh-tw">繁體中文</a> | <b>English</b>
</p>

# English

## 🎉 Project Introduction

<p align="center">
  <b>IntelPulse</b> — Lightweight Terminal OSINT Intelligence Query CLI Engine
</p>

IntelPulse is a **command-line intelligence query tool** designed for security researchers, OSINT practitioners, and DevOps engineers. It integrates **8 core intelligence capabilities** — flight tracking, vessel monitoring, earthquake monitoring, satellite pass prediction, IP geolocation, weather queries, WHOIS lookups, and DNS record resolution — into a single CLI tool with **zero external dependencies**.

No Node.js, no Rust compilation, no Docker images — just **Python 3.8+**, and you're ready to query global open-source intelligence with a single command.

> 💡 **How it differs from Shadowbroker**: Shadowbroker is a heavyweight full-stack platform (Next.js + FastAPI + Rust + Tauri) designed for team collaboration and visual dashboards. IntelPulse, on the other hand, focuses on a **lightweight, instant, zero-barrier** terminal experience — install via pip and go. It's particularly well-suited for rapid assessment and day-to-day OSINT work. Additionally, IntelPulse provides extra utilities like weather, IP geolocation, WHOIS, and DNS lookups for broader coverage.

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🧹 **Zero Dependencies** | Built entirely with Python standard library — no third-party packages required |
| ⚡ **Built-in Response Cache** | 5-minute TTL caching to avoid redundant API calls and boost query efficiency |
| 📊 **Multiple Output Formats** | Supports `table`, `json`, and `csv` output formats |
| 🎨 **ANSI Colored Output** | Terminal results are highlighted for at-a-glance readability |
| 🔤 **Command Aliases** | `fl`=flight, `vl`=vessel, `eq`=quake, `sat`=satellite for faster input |
| 🛡️ **Robust Error Handling** | Friendly error messages for network timeouts, API failures, and invalid arguments |
| 💻 **Cross-Platform** | Full support for Windows / macOS / Linux |

---

## 🚀 Quick Start

### 📦 Installation

**Option 1: Install directly from GitHub (recommended)**

```bash
pip install git+https://github.com/gitstq/IntelPulse.git
```

**Option 2: Clone and install locally**

```bash
git clone https://github.com/gitstq/IntelPulse.git
cd IntelPulse
pip install .
```

### 🎯 Basic Usage

Once installed, simply type `intelpulse` in your terminal:

```bash
# Show help information
intelpulse --help

# List all data sources
intelpulse sources
```

### ⚡ Quick Examples

```bash
# Track flight AFA1Z in real time
intelpulse flight AFA1Z

# Look up EVER GIVEN vessel AIS data
intelpulse vessel EVER GIVEN

# Get earthquakes above magnitude 5 in the Pacific region
intelpulse quake --region pacific --min-mag 5

# Predict satellite passes over Beijing
intelpulse satellite --lat 39.9 --lon 116.4

# Geolocate IP address 8.8.8.8
intelpulse ip 8.8.8.8

# Check the weather in Tokyo
intelpulse weather Tokyo

# Look up WHOIS information for a domain
intelpulse whois example.com

# Query DNS MX records
intelpulse dns google.com --type MX

# Output the latest 5 earthquakes above magnitude 4 in JSON format
intelpulse quake --min-mag 4 --limit 5 -o json
```

---

## 📖 Detailed Usage Guide

### ✈️ `flight` — Real-Time Flight Tracking

Fetches real-time flight data worldwide via the **OpenSky Network API**, including position, altitude, speed, and heading.

```bash
# Basic usage
intelpulse flight <flight_number>

# Examples
intelpulse flight AFA1Z
intelpulse flight CCA981

# Using alias
intelpulse fl AFA1Z
```

| Parameter | Description |
|-----------|-------------|
| `<flight_number>` | ICAO or IATA flight number, e.g., `AFA1Z`, `CA981` |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: Flight number, callsign, latitude/longitude, altitude (m), ground speed (km/h), heading, vertical rate, last updated

---

### 🚢 `vessel` — Vessel AIS Tracking

Queries real-time vessel position and voyage information via **MarineTraffic / AIS data sources**.

```bash
# Basic usage
intelpulse vessel <vessel_name_or_MMSI>

# Examples
intelpulse vessel EVER GIVEN
intelpulse vessel 353136000

# Using alias
intelpulse vl EVER GIVEN
```

| Parameter | Description |
|-----------|-------------|
| `<vessel_name_or_MMSI>` | Vessel name or MMSI number |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: Vessel name, MMSI, IMO, vessel type, latitude/longitude, speed, heading, destination, status

---

### 🌍 `quake` — Real-Time Earthquake Monitoring

Retrieves global earthquake data via the **USGS API**, with support for region and magnitude filtering.

```bash
# Basic usage
intelpulse quake [options]

# Examples
intelpulse quake                              # Recent global earthquakes
intelpulse quake --region pacific --min-mag 5 # Magnitude 5+ in the Pacific
intelpulse quake --min-mag 4 --limit 5 -o json  # JSON output

# Using alias
intelpulse eq --min-mag 6
```

| Parameter | Description |
|-----------|-------------|
| `--region` | Region filter: `global` (default), `pacific`, `asia`, `europe`, `americas` |
| `--min-mag` | Minimum magnitude (default: `0`) |
| `--limit` | Number of results (default: `10`) |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: Time, magnitude, depth (km), location, latitude/longitude, source info

---

### 🛰️ `satellite` — Satellite TLE Data & Pass Prediction

Fetches satellite TLE (Two-Line Element) data via **CelesTrak** and predicts satellite pass times for a given location.

```bash
# Basic usage
intelpulse satellite [options]

# Examples
intelpulse satellite                          # List popular satellites
intelpulse satellite --lat 39.9 --lon 116.4   # Predict passes over Beijing
intelpulse satellite --name ISS               # Query the ISS

# Using alias
intelpulse sat --lat 31.2 --lon 121.5
```

| Parameter | Description |
|-----------|-------------|
| `--lat` | Observer latitude (decimal degrees) |
| `--lon` | Observer longitude (decimal degrees) |
| `--name` | Satellite name (e.g., `ISS`, `STARLINK`) |
| `--catalog` | NORAD catalog number |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: Satellite name, NORAD number, TLE data, pass time, max elevation, visibility duration

---

### 🌐 `ip` — IP Address Geolocation

Looks up geographic location, ISP, and timezone information for an IP address via **ip-api.com**.

```bash
# Basic usage
intelpulse ip <ip_address>

# Examples
intelpulse ip 8.8.8.8
intelpulse ip 1.1.1.1
intelpulse ip 114.114.114.114
```

| Parameter | Description |
|-----------|-------------|
| `<ip_address>` | IPv4 or IPv6 address |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: IP address, country, region/province, city, ISP, organization, timezone, latitude/longitude

---

### 🌤️ `weather` — Weather Query & Forecast

Retrieves current weather conditions and forecasts for any location worldwide via the **Open-Meteo API** — no API key required.

```bash
# Basic usage
intelpulse weather <location>

# Examples
intelpulse weather Tokyo
intelpulse weather Beijing
intelpulse weather "New York"
intelpulse weather London --forecast 7
```

| Parameter | Description |
|-----------|-------------|
| `<location>` | City name or `"latitude,longitude"` format |
| `--forecast` | Forecast days (default: `3`, max: `7`) |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: Location, current temperature, feels-like temperature, humidity, wind speed, weather condition, forecast

---

### 📋 `whois` — Domain WHOIS Lookup

Queries domain registration information via the **RDAP protocol** (Registration Data Access Protocol) — a more secure and standardized alternative to the traditional WHOIS protocol.

```bash
# Basic usage
intelpulse whois <domain>

# Examples
intelpulse whois example.com
intelpulse whois github.com
intelpulse whois google.cn
```

| Parameter | Description |
|-----------|-------------|
| `<domain>` | Domain to query |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Output fields**: Domain, registrar, registration date, expiry date, registrant, DNS servers, status

---

### 🔗 `dns` — DNS Record Query

Supports querying multiple DNS record types for quick domain resolution diagnostics.

```bash
# Basic usage
intelpulse dns <domain> [--type <record_type>]

# Examples
intelpulse dns google.com              # Default: A record
intelpulse dns google.com --type MX    # Mail exchange records
intelpulse dns github.com --type NS    # Name servers
intelpulse dns cloudflare.com --type TXT
intelpulse dns example.com --type AAAA
intelpulse dns example.com --type CNAME
intelpulse dns example.com --type SOA
```

| Parameter | Description |
|-----------|-------------|
| `<domain>` | Domain to query |
| `--type` | Record type: `A` (default), `AAAA`, `MX`, `NS`, `TXT`, `CNAME`, `SOA` |
| `-o, --output` | Output format: `table` (default), `json`, `csv` |

**Supported record types**:

| Type | Description |
|------|-------------|
| `A` | IPv4 address record |
| `AAAA` | IPv6 address record |
| `MX` | Mail exchange record |
| `NS` | Name server record |
| `TXT` | Text record |
| `CNAME` | Canonical name (alias) record |
| `SOA` | Start of Authority record |

---

### 🔍 `sources` — View Data Sources

Displays all intelligence query commands and their corresponding data sources.

```bash
intelpulse sources
```

---

## 💡 Design Philosophy & Roadmap

### 🎯 Design Principles

IntelPulse is built on the core philosophy of **"Lightweight is Right"**:

- **Zero dependencies**: No third-party libraries — everything is built on the Python standard library (`urllib`, `json`, `socket`, `ssl`, `datetime`, etc.), ensuring it works out of the box on any Python 3.8+ environment.
- **Structured output**: All query results are presented in tabular format with JSON/CSV export support for easy integration with other toolchains.
- **Cache-first**: Built-in 5-minute TTL cache prevents redundant API requests for the same query, saving bandwidth and reducing rate-limit risks.
- **Progressive experience**: Command aliases (`fl`, `eq`, `sat`, etc.) allow power users to input commands more efficiently.

### 📐 Architecture Overview

```
intelpulse/
├── __init__.py          # Package initialization
├── cli.py               # CLI entry point & command routing
├── commands/            # Intelligence query command implementations
│   ├── flight.py
│   ├── vessel.py
│   ├── quake.py
│   ├── satellite.py
│   ├── ip.py
│   ├── weather.py
│   ├── whois.py
│   └── dns.py
├── utils/
│   ├── cache.py         # Response caching mechanism
│   ├── formatter.py     # Output formatting (table/json/csv)
│   ├── color.py         # ANSI colored output
│   └── network.py       # HTTP request wrapper
└── setup.py             # Package configuration
```

### 🗺️ Roadmap

| Phase | Content | Status |
|-------|---------|--------|
| **v1.0** | 8 core intelligence commands + caching + multi-format output | ✅ Done |
| **v1.1** | Config file support (custom API keys, default output format) | 📋 Planned |
| **v1.2** | Query history & local database | 📋 Planned |
| **v2.0** | Plugin system & third-party data source extensions | 🔮 Future |

---

## 📦 Packaging & Deployment Guide

### 🔧 Setting Up a Development Environment

```bash
# Clone the repository
git clone https://github.com/gitstq/IntelPulse.git
cd IntelPulse

# Install in development mode
pip install -e .
```

### 📦 Building a Release Package

```bash
# Install the build tool
pip install build

# Build sdist and wheel
python -m build

# Build artifacts are in the dist/ directory
ls dist/
# intelpulse-1.0.0.tar.gz
# intelpulse-1.0.0-py3-none-any.whl
```

### 🚀 Publishing to PyPI

```bash
# Install Twine
pip install twine

# Verify the package
twine check dist/*

# Upload to PyPI
twine upload dist/*
```

### 🐳 Docker Deployment (Optional)

```dockerfile
FROM python:3.11-slim
RUN pip install git+https://github.com/gitstq/IntelPulse.git
ENTRYPOINT ["intelpulse"]
```

```bash
docker build -t intelpulse .
docker run --rm intelpulse sources
```

---

## 🤝 Contributing

We welcome and appreciate contributions of all kinds — whether it's reporting a bug, improving documentation, or adding new features.

### 📋 Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push the branch: `git push origin feature/your-feature`
5. Submit a **Pull Request**

### 📝 Code Standards

- Follow **PEP 8** coding conventions
- All functions and classes must include **docstrings**
- New commands must be accompanied by updated **help documentation** and **README**
- Commit messages should follow the **Conventional Commits** format

### 🐛 Submitting Issues

When submitting an issue, please include as much of the following information as possible:

- **Operating system** and **Python version**
- **Steps to reproduce**
- **Expected behavior** vs. **actual behavior**
- **Error logs** (if applicable)

---

## 📄 License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a> | IntelPulse v1.0.0
</p>
