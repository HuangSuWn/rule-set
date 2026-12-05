# Rules Data

多来源网络规则的自动整理、格式转换与发布仓库，分别为 **sing-box** 和 **Honk** 维护规则数据。项目通过 GitHub Actions 定时获取上游数据、执行转换与去重、校验构建结果，并将可直接使用的文件发布到 `release` 分支。

## 项目用途

本仓库将分散在不同项目和格式中的网络规则集中处理，减少手动下载、转换、合并和维护规则文件的工作。

目前包含两条相互独立的规则数据构建通道：

| 构建通道 | 主要产物 | 发布位置 |
| --- | --- | --- |
| sing-box | JSON 规则集及 SRS 规则集 | `release/sing-box/` |
| Honk | `geosite.dat`、`geoip.dat` | `release/honk/` |

两条通道使用同一套 GitHub Actions 工作流，但分别准备数据、独立构建和校验；构建任务并行执行，最后统一更新 `release` 分支。某一通道构建失败时，不会因此覆盖另一通道已有的有效发布文件。

## 规则数据通道

### sing-box

sing-box 通道负责读取配置文件中列出的上游规则，转换为 sing-box 可用的规则格式，并完成合并、去重和分类输出。

**支持的规则来源与处理类型：**

- sing-box：`.srs`、`.json`
- Quantumult X、Loon
- Little Snitch
- AdGuard（转换为 sing-box 规则）
- YAML 规则配置

**规则分类：**

- `geosite`
- `geoip`
- `geositeip`
- `process`

**处理流程：**

1. 读取 `singbox/source/*.yaml` 中配置的上游链接。
2. 下载并解析不同来源的规则数据。
3. 按规则类型转换、合并并去除重复项。
4. 根据配置执行规则优化，例如清理被 `domain_suffix` 覆盖的 `domain` 条目。
5. 生成 JSON 规则文件，并执行构建结果校验。

配置示例：

```yaml
geosite:
  - "https://example.com/geosite.srs"

geoip:
  - "https://example.com/geoip.srs"
```

将配置文件放入 `singbox/source/`，即可纳入后续构建。实际可用的字段和上游格式以现有构建脚本支持范围为准。

### Honk geodata

Honk 通道为 Honk 桌面端和 Android 端构建 geodata 数据文件：

- `geosite.dat`
- `geoip.dat`

构建时融合多个上游数据源，包括 MetaCubeX、blackmatrix7、GitMetaio/Surfing、Hackl0us、clang.cn、X-Shelby 和 IPinfo Lite。

**主要处理内容：**

- 多来源域名规则合并与规范化。
- 使用 Trie 处理域名后缀覆盖和重复项。
- 按规则类别处理放行、拦截及跨类别冲突。
- 合并并聚合 IPv4、IPv6 CIDR 网段。
- 对大陆与海外等规则集合进行冲突扣减。
- 生成 SHA-256 校验文件，并验证输出数据。

Honk 通道的数据源和处理逻辑由 `honk/scripts/build-geo.py` 维护，详细说明见 [honk/README.md](honk/README.md)。

## 自动构建与发布

工作流文件：`.github/workflows/singbox-rules.yml`

- **自动构建：** 每天北京时间 00:00（UTC 16:00）。
- **手动构建：** 可在 GitHub 仓库的 Actions 页面手动运行工作流。
- **并行执行：** sing-box 与 Honk 分别构建、校验。
- **统一发布：** 构建任务结束后，将成功生成的产物更新到 `release` 分支对应目录。
- **历史运行清理：** 工作流完成后清理此前已完成的 Actions 运行记录，仅保留当前运行记录。

工作流不依赖向 `main` 分支推送代码来触发构建。

## 下载规则

所有正式构建产物均从 `release` 分支获取。

### sing-box

目录：`release/sing-box/`

下载地址格式：

```text
https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/sing-box/<文件名>
```

### Honk

目录：`release/honk/`

- geosite：  
  https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geosite.dat
- geoip：  
  https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geoip.dat

同目录提供对应的 `.sha256sum` 校验文件。Honk 使用时应优先采用上述直链，避免使用可能发生 HTTP 重定向的下载地址。

## 目录结构

```text
.
├── .github/workflows/
│   └── singbox-rules.yml       # 自动构建、校验与统一发布
├── singbox/
│   ├── source/                 # sing-box 上游规则配置
│   ├── scripts/                # 解析、转换、合并与校验脚本
│   └── requirements.txt       # sing-box Python 依赖
├── honk/
│   ├── scripts/                # Honk geodata 构建与校验脚本
│   └── README.md               # Honk 数据源与处理说明
├── main.py                     # 旧版 sing-box 构建入口兼容脚本
└── README.md
```

## 自行构建 sing-box 规则

在仓库根目录执行：

```bash
python -m pip install -r singbox/requirements.txt
python singbox/scripts/build.py
python singbox/scripts/verify.py --output-dir singbox/dist
```

也可以继续使用兼容入口：

```bash
python main.py
```

构建产物默认写入 `singbox/dist/`。Honk 的构建参数、数据准备步骤和校验方式请参阅 [honk/README.md](honk/README.md)。

## 仓库权限

如需使用自己的 fork 自动发布，请在仓库设置中开启：

**Settings → Actions → General → Workflow permissions → Read and write permissions**

该权限用于工作流将构建产物提交到 `release` 分支。
