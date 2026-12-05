# 多格式规则集自托管工具  
**个人使用，请勿推广**

## 🧩 功能概述  

将不同来源的规则集统一管理，进行格式标准化、合并、去重，生成 sing-box（.srs/.json）规则集。主要功能包括：

- 🗂️ 支持多种上游规则来源：sing-box（.srs/.json）、Quantumult X、Loon、Little Snitch、Adblock（仅转换为 sing-box 规则）  
- 🔄 对所有上游规则统一管理，进行格式标准化、合并、去重及校验。  
- 📤 sing-box（.srs/.json）规则由 Actions 构建，并发布到 `release` 分支的 `sing-box/` 目录。  

---

## 使用说明  
用户可直接使用 `release` 分支 `sing-box/` 目录中的规则文件。

如果有自定义规则列表需求，可 fork 本仓库，并在 `./singbox/source/xx.yaml` 添加上游规则集链接，系统将每日自动更新并构建规则。

1. 在 `./singbox/source/xx.yaml` 添加规则集链接。  
2. 按照 `geosite`、`geoip`、`geositeip`、`process` 分类链接。  
3. 配置仓库权限，允许 Actions 读写权限。  
4. 手动或自动触发 sing-box Actions，构建并发布规则文件至 `release/sing-box/`。

---

## 仓库配置  
前往 **Settings** -> **Actions** -> **General** -> **Workflow permissions**，勾选：  
- **Read and write permissions**  

---

## 合并去重逻辑  
1. 同一 YAML 文件内自动去重重复链接。  
2. 过滤链接内重复的规则项。  
3. 合并后的规则集生成单个 JSON 文件。  
4. 优化规则，移除被 `domain_suffix` 覆盖的 `domain` 条目。

---

## 文件生成逻辑  
- 根据 `./singbox/source/<文件名>.yaml` 配置生成 JSON 文件。  
- 输出文件命名格式为：  
  `<分类>-<文件名>.json`  
  其中分类包括 geosite、geoip、geositeip、process。

### **示例**  
假设 `./singbox/source/category-direct.yaml` 内容如下：

```yaml
geosite:
  - "https://raw.githubusercontent.com/SagerNet/sing-geosite/rule-set/geosite-category-media-cn.srs"
  - "https://raw.githubusercontent.com/SagerNet/sing-geosite/rule-set/geosite-tencent@cn.srs"
  - "https://raw.githubusercontent.com/SagerNet/sing-geosite/rule-set/geosite-google@cn.srs"
  - "https://raw.githubusercontent.com/SagerNet/sing-geosite/rule-set/geosite-apple@cn.srs"
  - "https://github.com/SagerNet/sing-geosite/raw/refs/heads/rule-set/geosite-microsoft@cn.srs"
  - "https://raw.githubusercontent.com/SagerNet/sing-geosite/rule-set/geosite-cn.srs"
  - "https://raw.githubusercontent.com/SagerNet/sing-geosite/rule-set/geosite-private.srs"
  - "https://raw.githubusercontent.com/peiyingyao/Rule-for-OCD/refs/heads/master/rule/Clash/SteamCN/SteamCN_OCD_Domain.yaml"
  - "https://raw.githubusercontent.com/peiyingyao/Rule-for-OCD/refs/heads/master/rule/Clash/Game/GameDownloadCN/GameDownloadCN_OCD_Domain.yaml"
  - "https://github.com/DustinWin/ruleset_geodata/releases/download/sing-box-ruleset-compatible/games-cn.srs"

geoip:
  - "https://github.com/DustinWin/ruleset_geodata/releases/download/sing-box-ruleset-compatible/cnip.srs"
  - "https://github.com/DustinWin/ruleset_geodata/releases/download/sing-box-ruleset-compatible/privateip.srs"
```

执行后，将生成两个文件：**`geosite-category-direct.json`** 和 **`geoip-category-direct.json`**。


---

## Honk geodata（新增独立构建通道）

本仓库同时维护 Honk 桌面端 / Android 端使用的 `geosite.dat` 与 `geoip.dat`。该通道独立于现有 sing-box 规则转换流程，不覆盖 sing-box 的 `singbox/source/` 配置与构建产物。

- 构建脚本：`honk/scripts/`
- 独立工作流：`.github/workflows/singbox-rules.yml`
- 与 sing-box 共用工作流 `.github/workflows/singbox-rules.yml`，每天北京时间 00:00 定时构建；sing-box 与 Honk 并行构建，也可在 Actions 手动触发。
- 直链目录：`release` 分支的 `honk/` 子目录（不经过 GitHub Release 重定向）
  - geosite.dat：`https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geosite.dat`
  - geoip.dat：`https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/honk/geoip.dat`
  - SHA-256 校验文件：同目录下的 `.sha256sum`

详细数据源、去重逻辑和使用说明见 [honk/README.md](honk/README.md)。


## sing-box 构建与下载

- 构建脚本：`singbox/scripts/`
- 独立依赖清单：`singbox/requirements.txt`
- 构建产物暂存目录：`singbox/dist/`（不提交到 main）
- 发布目录：`release` 分支的 `sing-box/`
- 规则直链格式：`https://raw.githubusercontent.com/HuangSuWn/rules-dat/release/sing-box/<文件名>`

根目录 `main.py` 保留为兼容入口。规则解析、合并、去重、分类拆分和输出文件命名逻辑保持不变。
