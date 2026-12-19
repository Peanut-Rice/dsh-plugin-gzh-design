# 公众号排版助手 · DSH 插件

把 Markdown 排成可以直接粘贴进微信公众号编辑器的 HTML。**一次产出三套完整排版**（石墨极简 / 朱砂 / 青瓷），合成一个带复制按钮的预览页；全部资源随插件本地部署，不依赖在线服务。

派生自 [isjiamu/gzh-design-skill](https://github.com/isjiamu/gzh-design-skill)，以 AGPL-3.0 发布。

## 安装

1. 打开 DSH 的 **Plugins** 页面 → **Add plugin** → 选择本仓库目录（`dsh-plugin-gzh-design/`）。
2. 安装后插件行出现「公众号排版助手」，图标为绿灰文档标记。
3. 新开一个会话，技能 `gzh-design` 即可被调用。

技能靠描述触发：说「公众号排版」「把这篇文章排成公众号文章」「用朱砂重排」「按这张图做一套主题」都会命中；说「普通网页/落地页」不会误触。

## 使用

```
把这篇文章排成公众号文章：@文章.md
先别问，直接排
用朱砂那套，我只要这一套
```

流程：输入归一化 → 一条命令生成三套 → 合规校验 + 文字保真校验 → 打开预览页挑一套复制。

**默认保真**：只做排版，不增删原文内容——不加引言卡、目录、章节编号、END 线、签名区，不把某段拎出来重做金句块。标题默认不进正文（公众号后台单独填）；需要时加 `--with-title`。规则细节见 `assets/gzh-design/references/fidelity-mode.md`。

## 三套风格

| 风格 | 主色 | 气质 | 适合 |
|---|---|---|---|
| 石墨极简 | `#1B1A18` | 灰阶、细线、留白 | 科技评论、产品分析、专业观点、方法论 |
| 朱砂 | `#B23A2E` | 宋体居中标题 + 朱红细线，期刊感 | 观点文章、深度报道、品牌叙事 |
| 青瓷 | `#7E9A88` | 宋体正文、2.0 行高、大留白 | 随笔、文化评论、访谈、个人叙事 |

三套不是同一个版式换颜色：无衬线理性 / 宋体编辑 / 宋体留白，是三种排版语汇。主题清单以 `assets/gzh-design/references/theme-index.md` 为单一来源。

## 参考文献与文中引用

正文里的 `[1]`、`\[1\]`、`[1,3]`、`[1–3]` 会排成小号主题深色上标，并紧跟上一句，不会让句末编号单独掉行。以「参考文献」「参考资料」「引用文献」「References」「Bibliography」等为标题的章节，会自动排成独立的参考文献区：

- 条目支持 `[1]`、`\[1\]`、`（1）`、`1.` 和 Markdown 有/无序列表；无空行分隔的 `[1] … [2] …` 也会按编号拆条。
- 编号统一对齐、条目悬挂缩进；正文与 URL 分两行，长 URL 可自然断行，不生成会被微信剥离的 `<a>`。
- `[题名](url)` 形式的文献链接会同时保留题名与 URL；只改排版，不新增文献、不改写条目、不编造编号。
- 三套主题各自适配：石墨用灰褐无衬线、朱砂用深朱宋体与红线、青瓷用深青宋体与青线。
- 文中引用编号继承段落行高，不单独设置 `line-height:0`，避免公众号预检把带引用的段落提示为「行高异常」。

## 产物

```
gzh-output/<文章slug>/
├── <slug>_三风格预览.html     # 一个文件，三套完整排版 + 三套复制按钮
├── assets/                    # 原文里的本地图片（预览用）
└── fragments/                 # 可选：--fragments 时落盘三份纯正文片段
```

预览页：

- 顶部标签切换三套，按 `1 / 2 / 3`；按 `0` 全部对照。
- 右上角「复制这套」复制的是纯内联样式的正文片段，不含按钮和脚本。
- **复制要在系统浏览器里做**：DSH 侧栏的 HTML 预览会禁用脚本，按钮不会执行。右键文件 →「在应用中打开」，或双击用 Chrome/Edge 打开。

## 一条命令

```powershell
python assets/gzh-design/scripts/build_gzh.py 文章.md -o gzh-output/文章slug
```

脚本做四件事：

1. 解析 Markdown（标题、段落、引用、列表、表格、图片、代码、分割线）；
2. 用 `gzh_themes.py` 里的三套设计变量渲染内联 HTML；
3. 逐套跑平台合规校验（禁用标签、`<span leaf>` 包裹、半角标点、渐变）和文字保真检查（默认必须 100%）；
4. 写出一个预览页；本地图片自动复制到 `assets/`。

## 仓库结构

```
dsh-plugin-gzh-design/
├── index.js                 # 把 SKILL.md 注册进 DSH 技能目录（无第三方依赖）
├── package.json             # dsh.bundle.patch 声明
├── cordis.patch.yml         # Loader 插入行
├── locale/{zh,en}.json      # Plugins 页面标题与描述
├── icon.svg
├── docs/DETAIL.md           # 插件详情页
├── LICENSE                  # 上游 AGPL-3.0 原文（未改动）
├── NOTICE                   # 上游署名与修改说明
└── assets/gzh-design/
    ├── SKILL.md             # 工作流（已适配 DSH）
    ├── references/          # 三套风格规范、排印基线、标题签名、保真与归一化规则
    ├── scripts/             # 构建引擎、风格定义、校验、docx 提取、测试
    └── assets/              # 三风格预览模板与样例文章
```

## 回归检查

```powershell
# 组件库源头反模式检查（0 ERROR 为通过）
python assets/gzh-design/scripts/component_lint.py assets/gzh-design

# 产物合规校验
python assets/gzh-design/scripts/validate_gzh_html.py "<片段.html>"
python assets/gzh-design/scripts/validate_gzh_html.py --preview "<预览.html>"

# 引擎回归（36 个用例：解析、标点、保真、预览、图片、注脚、参考文献、行高校验、幂等）
cd assets/gzh-design/scripts
python -m unittest discover -p "test_*.py"
```

脚本在 Windows 默认 cp936 控制台下也能直接跑（已内置 UTF-8 兜底）。

## 已知限制

- 微信端粘贴效果必须人工确认：校验脚本只能保证产物不含会被过滤的写法，不能保证编辑器渲染逐像素一致。
- 不负责图片上传；外链图可能被拦截，本地图需要重新上传。
- PDF 输入只做分页阅读，不做结构归一化；DOCX 由脚本提取（表格转 Markdown 表格）。
- 主题定义在插件目录内，手改会被升级覆盖；改之前先备份。

更多细节见 `docs/DETAIL.md`。

## 协议与致谢

- 上游：[gzh-design-skill](https://github.com/isjiamu/gzh-design-skill)，AGPL-3.0，© 2026 甲木 × 摸鱼小李。
- 本插件：AGPL-3.0，修改内容见 `NOTICE`。
- 复用范围为技能资产（SKILL.md / references / scripts / 样例文章）；三套新风格、构建引擎与预览模板为本仓库新增。
