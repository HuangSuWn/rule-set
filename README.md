# 多格式规则集自托管工具  
**个人使用，请勿推广**

## 功能概述

将不同来源的规则集统一管理，进行格式标准化、合并、去重，生成 sing-box（.srs/.json）规则集，以及 Honk 使用的 geodata。

- 支持 sing-box（.srs/.json）、Quantumult X、Loon、Little Snitch、Adblock 等上游规则来源（Adblock 仅转换为 sing-box 规则）。
- 对上游规则统一管理，执行格式标准化、合并、去重及校验。
- sing-box 规则输出至 `rule/singbox/`。
- Honk geodata 使用独立构建通道，输出 `geosite.dat` 与 `geoip.dat`。

## 使用说明

用户可以直接使用本项目 `rule/` 目录下的规则。自定义规则列表可 fork 本仓库，并在 `./source/xx.yaml` 添加上游规则集链接。规则源由 sing-box 构建通道读取。

1. 在 `./source/xx.yaml` 添加规则集链接。
2. 按照 `geosite`、`geoip`、`geositeip`、`process` 分类链接。
3. 配置仓库权限，允许 Actions 读写权限。
4. 手动或自动触发对应 Actions，生成规则文件。

## 仓库权限

前往 **Settings** -> **Actions** -> **General** -> **Workflow permissions**，勾选 **Read and write permissions**。

## sing-box 构建通道

sing-box 构建已独立整理为与 Honk 类似的目录化架构：

- 构建入口、配置、工具及校验脚本：`singbox/scripts/`
- 独立依赖清单：`singbox/requirements.txt`
- 独立工作流：`.github/workflows/singbox-rules.yml`
- 产物目录及既有直链路径保持不变：`rule/singbox/`
- 原有根目录 `main.py` 继续作为兼容入口。

详细说明见 [singbox/README.md](singbox/README.md)。

## Honk geodata（独立构建通道）

本仓库同时维护 Honk 桌面端 / Android 端使用的 `geosite.dat` 与 `geoip.dat`。该通道独立于 sing-box 规则转换流程，不覆盖 `source/`、`rule/` 数据。

- 构建脚本：`honk/scripts/`
- 独立工作流：`.github/workflows/honk-geodata.yml`
- 每天北京时间 00:00、12:00 自动构建，也可在 Actions 手动触发。
- 直链分支：`honk-release`
  - geosite.dat：`https://raw.githubusercontent.com/HuangSuWn/rule-set/honk-release/geosite.dat`
  - geoip.dat：`https://raw.githubusercontent.com/HuangSuWn/rule-set/honk-release/geoip.dat`
  - SHA-256 校验文件：同目录下的 `.sha256sum`
- GitHub Release：[`latest`](https://github.com/HuangSuWn/rule-set/releases/tag/latest)

详细数据源、去重逻辑和使用说明见 [honk/README.md](honk/README.md)。
