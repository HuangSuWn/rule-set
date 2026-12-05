# sing-box rules builder

独立维护 sing-box 规则构建通道。该通道沿用仓库现有 `source/*.yaml` 数据源、解析和合并去重逻辑，生成的 JSON 与 SRS 仍写入仓库根目录的 `rule/singbox/`，不改变现有文件命名和下载路径。

## 架构

- `scripts/build.py`：构建入口，承载原有解析、合并、去重、国家/地区拆分及 sing-box 编译逻辑。
- `scripts/config.py`：构建配置。
- `scripts/utils.py`：规则读取、转换、合并和去重工具。
- `scripts/verify.py`：构建产物完整性检查。
- `requirements.txt`：本构建通道的 Python 依赖。
- `.github/workflows/singbox-rules.yml`：独立自动构建工作流。

## 数据流

1. 从仓库根目录的 `source/*.yaml` 读取现有规则来源。
2. 下载并解析 sing-box SRS/JSON、Quantumult X、Loon、Little Snitch 与 AdGuard 等当前支持的输入。
3. 执行现有合并、去重及 `@cn` / `@!cn` 分类处理。
4. 使用 sing-box CLI 编译 JSON 为 SRS。
5. 校验 JSON 结构及 SRS 产物非空。
6. 仅提交 `rule/singbox/` 和构建日志。

## 运行

从仓库根目录执行：

```bash
python -m pip install -r singbox/requirements.txt
python singbox/scripts/build.py
python singbox/scripts/verify.py --output-dir rule/singbox
```

根目录的 `python main.py` 仍保留为兼容入口，内部转发到新的构建脚本。

## 自动构建

工作流支持每日定时构建、手动触发，以及规则源或 sing-box 构建代码变更触发。工作流独立于 Honk geodata 工作流运行；两者的构建目录、校验逻辑和发布目标互不覆盖。
