# 公众号排版助手 · DSH 插件

把 Markdown 排成可以直接粘贴进微信公众号编辑器的 HTML。内置六套有结构差异的主题和平台兼容性校验，全部资源随插件本地部署，不依赖任何在线服务。

派生自 [isjiamu/gzh-design-skill](https://github.com/isjiamu/gzh-design-skill)，以 AGPL-3.0 发布。

## 安装

1. 打开 DSH 的 **Plugins** 页面 → **Add plugin** → 选择本仓库目录（`dsh-plugin-gzh-design/`）。
2. 安装后插件行出现「公众号排版助手」，图标为绿灰文档标记。
3. 新开一个会话，技能 `gzh-design` 即可被调用。

技能靠描述触发：说「公众号排版」「把这篇文章排成公众号文章」「用石墨极简风重排」「按这张图做一套主题」都会命中；说「普通网页/落地页」不会误触。

## 使用

```
把这篇文章排成公众号文章：@文章.md
用红白色系重排这篇
先别问，直接排
参考这张图，生成一套公众号排版主题
```

流程：输入归一化 → 选主题 → 读组件库 → 解析结构 → 装配 HTML → 强制校验 → 输出产物。校验有 ERROR 会回到装配步骤修，直到清零。

**默认保真模式**：只做排版，不增删原文内容——不加引言卡、目录、章节编号、END 线、签名区，不把某段拎出来重做金句块。要这些增强时明确说一句「加个引言卡 / 加目录 / 加签名」即可。规则细节见 `assets/gzh-design/references/fidelity-mode.md`。

## 产物

```
gzh-output/<文章slug>/
├── <原文件名>_排版_摸鱼绿(moyu-green).html    # 纯 <section> 正文片段
└── <原文件名>_排版_摸鱼绿(moyu-green)_预览.html  # 带「复制到公众号」按钮
```

**复制请在系统浏览器里做**：DSH 侧边栏的 HTML 预览会给页面加沙箱或禁用脚本，预览页的按钮不会执行。右键文件 →「在应用中打开」，或直接双击用 Chrome/Edge 打开 `*_预览.html`，点右上角按钮，再去公众号编辑器粘贴。

## 六套主题

| 主题 | 主色 | 适用场景 |
|---|---|---|
| 摸鱼绿（默认） | `#059669` | 教程、测评、工具盘点 |
| 红白色系 | `#DC2626` | 深度分析、观点文章 |
| 石墨极简风 | `#52525B` | 科技评论、专业文章 |
| 留白禅意风 | `#4A5D52` | 随笔、生活类文章 |
| 摸鱼票据风 | `#059669` | 工具对比、创意评测 |
| 橄榄手记 | `#1e1f23` + `#ed7b2f` | 内刊、案例复盘 |

主题清单以 `assets/gzh-design/references/theme-index.md` 为单一来源。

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
    ├── SKILL.md             # 已适配 DSH（Python 调用、产物路径、预览限制）
    ├── references/          # 六套主题 + 通用库 + 主题生成器 + 格式归一化
    ├── scripts/             # 校验、组件库 lint、docx 提取、预览包装
    └── assets/              # 预览模板与样例文章
```

## 回归检查

```powershell
# 组件库源头反模式检查（0 ERROR 为通过）
python assets/gzh-design/scripts/component_lint.py assets/gzh-design

# 产物合规校验（ERROR 清零，退出码 0 为通过）
python assets/gzh-design/scripts/validate_gzh_html.py "<产物路径>"
```

两个脚本在 Windows 默认 cp936 控制台下也能直接跑（已内置 UTF-8 兜底）。

## 已知限制

- 微信端粘贴效果必须人工确认：校验脚本只能保证产物不含会被过滤的写法，不能保证编辑器渲染逐像素一致。
- 不负责图片上传；外链图在公众号编辑器里可能被拦截，需要重新上传。
- PDF 输入只做分页阅读，不做结构归一化；DOCX 由脚本提取。
- 主题库在插件目录内，手改会被升级覆盖；改之前先备份。

更多细节见 `docs/DETAIL.md`。

## 协议与致谢

- 上游：[gzh-design-skill](https://github.com/isjiamu/gzh-design-skill)，AGPL-3.0，© 2026 甲木 × 摸鱼小李。
- 本插件：AGPL-3.0，修改内容见 `NOTICE`。
- 复用范围为技能资产（SKILL.md / references / scripts / 预览模板），插件外壳为新增代码。
