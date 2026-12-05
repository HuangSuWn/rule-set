# Rules Data

**Rules Data** 是一个用于集中获取、整理、转换和发布网络规则数据的仓库，面向 **sing-box** 与 **Honk** 两种规则格式维护独立的构建通道。

项目通过 GitHub Actions 定时同步上游规则源，完成数据解析、格式转换、合并去重和完整性校验，再将构建产物发布到 `release` 分支。使用者可以直接下载发布文件，无需自行维护上游数据或执行转换流程。

## 项目内容

仓库目前维护两类规则数据：

| 规则通道 | 用途 | 主要产物 | 发布目录 |
| --- | --- | --- | --- |
| **sing-box** | 将多种来源的规则转换并整理为 sing-box 规则集 | JSON、SRS（按规则来源及转换流程生成） | `release/sing-box/` |
| **Honk geodata** | 汇总多来源域名与 IP 数据，生成 Honk 使用的 geodata | `geosite.dat`、`geoip.dat` | `release/honk/` |

两条通道共用一个 Actions 工作流，但分别运行构建和校验任务，并行处理数据。发布阶段统一更新 `release` 分支中对应的目录，不会主动清空另一通道的发布目录。

## sing-box 规则

sing-box 通道读取 `singbox/source/` 中的 YAML 配置，根据配置下载上游规则并转换为 sing-box 可用的数据。

### 支持的规则来源

- sing-box 规则集：`.srs`、`.json`
- Quantumult X、Loon 规则
- Little Snitch 规则
- AdGuard 规则（转换为 sing-box 规则格式）

### 规则分类

- `geosite`
- `geoip`
- `geositeip`
- `process`

### 处理流程

1. 读取 `singbox/source/*.yaml` 中配置的规则链接。
2. 下载上游文件，并根据文件格式解析规则。
3. 将不同来源的数据转换为统一的规则结构。
4. 按配置合并、去重，并执行规则优化。
5. 输出规则文件，运行校验脚本检查构建结果。

例如，新增一个配置文件 `singbox/source/example.yaml`：

```yaml
geosite:
  - "https://example.com/geosite.srs"

geoip:
  - "https://example.com/geoip.srs"
```

配置字段及支持的上游格式以当前构建脚本的实现为准。新增或修改配置后，可通过 Actions 手动运行构建，也可以等待每日定时任务。

更多构建细节见 [singbox/README.md](singbox/README.md)。

## Honk geodata

Honk 通道面向 Honk 桌面端和 Android 端，生成以下数据文件：

- `geosite.dat`：域名类规则数据。
- `geoip.dat`：IPv4、IPv6 网络地址规则数据。

构建过程整合多个公开数据源，包括 MetaCubeX、blackmatrix7、GitMetaio/Surfing、Hackl0us、ispip.clang.cn、X-Shelby，以及可选的 IPinfo Lite 数据。

主要处理步骤：

- 规范化并合并多来源域名规则。
- 使用 Trie 处理域名后缀覆盖和重复项。
- 对不同规则类别执行冲突检查与排除。
- 汇总 IPv4、IPv6 CIDR，并进行网段聚合与重复清理。
- 生成 geodata 文件，执行完整性校验并计算 SHA-256。

IPinfo Lite 需要在仓库 Secrets 中配置 `IPINFO_TOKEN`；未配置时会跳过该数据源，其余数据源仍按工作流流程处理。部分上游不可用时是否允许继续构建，以工作流中的具体处理步骤为准。

数据源和处理逻辑详见 [honk/README.md](honk/README.md)。

## 自动构建与发布

工作流：[`.github/workflows/singbox-rules.yml`](.github/workflows/singbox-rules.yml)

- **定时执行：** 每天北京时间 00:00（UTC 16:00）。
- **手动执行：** 可在仓库的 GitHub Actions 页面运行 `sing-box + Honk Scheduled Build & Publish`。
- **并行构建：** sing-box 与 Honk 分别下载数据、构建并校验。
- **统一发布：** 发布任务将成功构建的产物更新到 `release` 分支对应目录。
- **独立目录：** sing-box 发布到 `sing-box/`，Honk 发布到 `honk/`；发布时只替换对应通道的目录内容。
- **运行记录清理：** 工作流结束后会清理其他已完成的 Actions 运行记录，仅保留当前运行记录。

发布任务要求 sing-box 构建成功；若 Honk 构建失败，工作流仍可发布成功的 sing-box 产物，并保留 `release/honk/` 中已有的数据。向 `main` 分支推送代码不会自动触发构建。

## 下载构建产物

所有正式产物均从 `release` 分支下载。

### sing-box

发布目录：

```text
release/sing-box/
```

下载地址格式：

```text
https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/sing-box/<文件名>
```

### Honk

发布目录：

```text
release/honk/
```

文件直链：

- [geosite.dat](https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geosite.dat)
- [geoip.dat](https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geoip.dat)
- [geosite.dat.sha256sum](https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geosite.dat.sha256sum)
- [geoip.dat.sha256sum](https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geoip.dat.sha256sum)

Honk 下载器应使用上述 `raw.githubusercontent.com` 直链或 README 中说明的 CDN 直链，避免使用可能发生 HTTP 重定向的下载地址。下载后可使用对应的 SHA-256 文件校验完整性。

## 目录结构

```text
.
├── .github/
│   └── workflows/
│       └── singbox-rules.yml    # 定时构建、手动触发与统一发布
├── singbox/
│   ├── source/                  # sing-box 上游规则 YAML 配置
│   ├── scripts/
│   │   ├── build.py             # 规则下载、解析、转换与构建
│   │   ├── config.py            # 构建配置
│   │   ├── utils.py             # 规则处理工具
│   │   └── verify.py            # 构建产物校验
│   ├── requirements.txt         # sing-box Python 依赖
│   └── README.md                # sing-box 通道说明
├── honk/
│   ├── scripts/
│   │   ├── build-geo.py         # geodata 构建
│   │   ├── pbmini.py            # protobuf 数据处理支持
│   │   └── verify-geo.py        # geodata 完整性校验
│   └── README.md                # Honk 数据源与处理说明
├── main.py                      # 旧版 sing-box 构建入口兼容脚本
├── requirements.txt             # 根目录兼容依赖清单
└── README.md
```

## 本地构建

### sing-box

在仓库根目录执行：

```bash
python -m pip install -r singbox/requirements.txt
python singbox/scripts/build.py
python singbox/scripts/verify.py --output-dir singbox/dist
```

也可以使用兼容入口：

```bash
python main.py
```

默认构建产物写入 `singbox/dist/`。该目录用于本地或 CI 临时构建，不提交到 `main`。

### Honk

Honk 构建需要先准备各上游数据文件，再运行 `honk/scripts/build-geo.py`；具体输入参数、目录要求和校验步骤请参阅 [honk/README.md](honk/README.md)。自动构建时，数据下载、构建和校验由 GitHub Actions 工作流完成。

## Fork 与仓库权限

如需使用自己的仓库维护规则：

1. Fork 本仓库。
2. 修改或新增 `singbox/source/*.yaml` 中的规则配置；Honk 数据源及构建逻辑按 `honk/` 目录中的说明维护。
3. 在仓库设置中开启 **Settings → Actions → General → Workflow permissions → Read and write permissions**，允许 Actions 更新 `release` 分支。
4. 如需启用 IPinfo Lite 数据源，在 **Settings → Secrets and variables → Actions** 中添加 `IPINFO_TOKEN`。

本仓库的 Actions 不会因向 `main` 推送代码而自动启动；可使用每日定时任务或在 Actions 页面手动触发。
