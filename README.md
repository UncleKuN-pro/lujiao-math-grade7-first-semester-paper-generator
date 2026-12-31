# 鲁教版（五四制）7年级数学上册试卷生成器

按《义务教育教科书（五·四学制）数学 七年级 上册》（山东教育出版社 2024 审定版）与山东省 14 份带全部原图的近年真题，生成可直接打印的成套试卷：学生卷、教师卷（含答案解析、评分标准、命题说明与双向细目表）、答题卡、逐页 JPG，并自动绘制几何/函数配图、支持把网上带图原题完整导入为 Word。卷型覆盖课时分层作业（基础对点练＋能力提升练）、单章小测、单元检测、期中期末模拟卷、专项训练、易错卷、重难点卷及压轴大题专项。

## 1. 安装（WorkBuddy 用户级技能）

把整个技能文件夹放到 WorkBuddy 的用户级技能目录：

| 系统 | 目录 |
|---|---|
| Windows | `%USERPROFILE%\.workbuddy\skills\lujiao-math-grade7-first-semester-paper-generator\` |
| macOS / Linux | `~/.workbuddy/skills/lujiao-math-grade7-first-semester-paper-generator\` |

重启或新开一个 WorkBuddy 对话即可生效；在对话中说「用鲁教版（五四制）七年级上册出一套期末模拟卷」自动命中，或输入 `@` 选中「鲁教版（五四制）7年级数学上册试卷生成器」。

Python 依赖（首次使用安装一次）：

```bash
python -m pip install python-docx pillow
```

中文字体自动探测（Windows / macOS / Linux），如需指定可用 `--font` 或环境变量 `LUJIAO_CN_FONT`、`LUJIAO_LATIN_FONT`、`LUJIAO_ITALIC_FONT`。

## 2. 换电脑使用（单位 ↔ 家里）与一句话安装

技能包**不含任何账号绑定或本机绝对路径依赖**（教材 PDF、真题归档路径均为可选，找不到时自动改为联网检索）。公开仓库地址：

`https://github.com/UncleKuN-pro/lujiao-math-grade7-first-semester-paper-generator`

**把下面这句话发给别人，或贴到家里电脑的 WorkBuddy 里即可安装**（仓库为公开仓库，无需登录 GitHub）：

> 帮我安装 GitHub 上的「鲁教版（五四制）7年级数学上册试卷生成器」技能，仓库地址 https://github.com/UncleKuN-pro/lujiao-math-grade7-first-semester-paper-generator ，把它克隆到 `~/.workbuddy/skills/lujiao-math-grade7-first-semester-paper-generator` 并安装 `python-docx`、`pillow` 依赖。

等效的手动命令：

```bash
git clone https://github.com/UncleKuN-pro/lujiao-math-grade7-first-semester-paper-generator.git \
  "%USERPROFILE%\.workbuddy\skills\lujiao-math-grade7-first-semester-paper-generator"
python -m pip install python-docx pillow
```

安装后**新开一个 WorkBuddy 对话**即可命中（WorkBuddy 不会自动从 GitHub 同步，后续更新在技能目录执行 `git pull`）。若家里电脑没有原先的 `H:\孩子学习\...` 真题归档，技能会自动跳过本地读取、改用联网检索；需要打印某套真题时，用 `scripts/import_paper_images.py` 把带图页面 Markdown 转成可打印 Word。

## 3. 分享给他人

- **推荐：分享上面那句"一句话安装"命令**（仓库公开，对方无需拷压缩包、无需登录 GitHub）；
- 也可直接分享本文件夹或 zip：对方解压到自己的 `~/.workbuddy/skills/` 即可，不需要本机的任何数据。
- **分享范围建议**：可分享技能本身（指令、脚本、模板、教材章节骨架与真题来源链接索引）；**不要**把下载的真题原图缓存、整套真题 Word/PDF 或教材 PDF 一并打包分发——这些资料版权归原命题单位/出版社所有，仅限个人学习与教研使用。

## 4. 发布到 GitHub

可以发布，建议按以下方式组织仓库：

```
lujiao-math-grade7-first-semester-paper-generator/
├── SKILL.md                 # 技能主指令（含 YAML frontmatter）
├── README.md
├── assets/                  # 试卷与答题卡模板
├── references/              # 教材骨架、卷体规律、真题来源索引（仅链接与统计，不含原题全文与图片）
├── scripts/                 # 全部 Python 脚本
└── LICENSE                  # 建议 MIT（仅覆盖自研代码与文档）
```

发布前检查清单：

- [ ] 不含 `image_cache/`、`figures/` 中抓取的题库原图、教材 PDF、任何整套真题 Word/PDF；
- [ ] `references/past-papers-analysis.md` 仅保留地区/学年/来源 URL/卷体统计，不贴原题全文；
- [ ] README 注明题库原题版权归命题单位所有，本工具仅作教研与个人学习用途，不绕过付费墙；
- [ ] 若希望他人直接安装为 WorkBuddy 技能，仓库根目录保留 `SKILL.md` 及其 YAML frontmatter（`name`、`description`、`display_name`）。

## 5. 文件结构

```
SKILL.md                          主指令：定位、模式路由、六步工作流、检查清单
README.md                         本说明
assets/paper-template.md          学生卷/教师卷模板
assets/answer-sheet-template.md   答题卡模板
references/textbook-outline.md    2024 审定版六章逐节骨架（已核对扫描版 PDF）
references/shandong-exam-pattern.md 山东卷体预设、命题风格、素材库、评分写法
references/past-papers-analysis.md  14 份带图真题清单、样本统计、检索渠道
references/exam-blueprints.md     期中/期末双向细目表与考点权重
references/customization-rules.md 参数解析、难度配置、定制卷型
references/paper-adaptation-rules.md 真题改编规则与溯源表
references/figure-specs.md        配图规范与避坑
scripts/make_figures.py           11 类参数化几何/函数配图
scripts/import_paper_images.py    带图原题 Markdown → 可打印 Word
scripts/paper_to_docx.py          Markdown → Word（密封线、配图、表格）
scripts/render_paper_images.py    Markdown → 逐页 A4 JPG
scripts/generate_answer_sheet.py  自动生成答题卡
scripts/validate_paper.py         分值/题号/栏目校验
scripts/verify_math.py            答案数值断言复核辅助
scripts/font_utils.py             跨平台字体探测
scripts/extract_textbook_pdf.py   PDF 文本提取降级备用
```
