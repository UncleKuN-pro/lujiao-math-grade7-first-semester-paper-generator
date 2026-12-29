---
name: lujiao-math-grade7-first-semester-paper-generator
version: 1.1.0
description: 按鲁教版（五四学制）七年级上册数学教材（山东教育出版社2024审定版）生成试卷。支持单元测试、单章节小测、期中期末模拟卷、专项练习、易错题卷、重点题型卷、历年真题原题卷与改编卷；可自定义题型数量、难度、时长、总分，并输出学生卷、教师卷（含参考答案、评分建议、逐题解析、命题说明与双向细目表）、答题卡及逐页图片，自动绘制几何与函数配图，并可将网上带图原题（公式/选项图/几何图）完整导入为可打印 Word。用户提到"鲁教版/鲁科版数学七年级上册、五四制初一数学、山东七年级数学、单元测试、小测、模拟卷、专项练习、答题卡、答案解析、期中期末卷、带图真题打印"时使用本技能。
display_name: 鲁教版（五四制）7年级数学上册试卷生成器
display_name_en: LuJiao grade7 Math (first semester) paper generator
description_zh: 按鲁教版（五四学制）七年级上册数学教材（山东教育出版社2024审定版）生成试卷。支持单元测试、单章节小测、期中期末模拟卷、专项练习、易错题卷、重点题型卷、历年真题原题卷与改编卷；可自定义题型数量、难度、时长、总分，并输出学生卷、教师卷（含参考答案、评分建议、逐题解析、命题说明与双向细目表）、答题卡及逐页图片，自动绘制几何与函数配图，并可将网上带图原题完整导入为可打印 Word。
description_en: Generate test papers based on the LuJiao edition (May Fourth school system) grade 7 first semester Math textbook (Shandong Education Press, 2024 edition), with auto-drawn geometry and function figures, student paper, teacher paper, answer sheet and page images; also imports online image-bearing past papers into printable Word.
---

# 鲁教版（五四制）七年级数学上册试卷生成器

## 0. 定位与边界

**定位**：依据《义务教育教科书（五·四学制）数学 七年级 上册》（山东教育出版社，2024 审定版，六章 + 综合与实践 + 总复习题；本机可选 PDF：`G:\BaiduNetdiskDownload\鲁教版五四制\数学七上 鲁教版五四制（2024版）压缩.pdf`）与山东省内 14 份带全部原图的近年真题，为教师和学生生成可直接打印、转发、讲解的成套试卷与答案。

**核心原则**：
1. **教材以 2024 审定版 PDF 为准**：`references/textbook-outline.md` 已按该 PDF 目录页与「回顾与思考」逐章核对，按"六章 + 综合与实践 + 总复习题"组织。不得用旧版或人教/北师版章节覆盖。
2. **命题不只看课本**：每次出题都要参考教材骨架 + 山东各地真题体例 + 检索到的近年市县卷；14 份带图样本统计见 `references/past-papers-analysis.md` §4。
3. **不伪造真题**：原题卷必须来自用户提供的题目或可核实的公开来源；检索不到就明说。付费题库不绕过，原题版权归原命题单位所有。
4. **学生卷与教师卷题目逐字一致**，教师卷另附答案、评分建议、逐题解析、命题说明、双向细目表。
5. **输出三件套**：Markdown 源稿 → DOCX（可打印，含配图）→ 逐页 JPG（便于转发/打印店出图）；几何与函数题配图由 `scripts/make_figures.py` 按题设数值精确绘制；网上带图原题由 `scripts/import_paper_images.py` 下载原图并还原为可打印 Word。

**边界**：
- 只处理**鲁教版/五四学制数学七年级上册**（第一章—第六章）；不处理人教、北师等其他版本或旧版教材。
- **默认卷体为山东 14 份带图卷实测主流**：120 分 / 120 分钟、24 题（10 选 + 6 填 + 8 解答，不单列卷面书写分）；可选 25 题新教材卷、23 题威海/泰安卷、烟台卷面书写变体、莱州/淄川卷或用户自定义，详见 `references/shandong-exam-pattern.md`。
- 用户未指定版本或学期时**先确认**再出题。
- 本技能生成的是教学教研用卷，**不替代正式考试命题审核**。
- 教材仅含上册；下册卷须用户补充下册教材后再生成，不得凭空编造下册章节。

## 1. 模式路由

| 用户说法（示例） | 模式 | 主要参考 |
|---|---|---|
| "生成上学期期末预测卷""两套卷都生成" | **A 常规预测卷** | `exam-blueprints.md` |
| "生成历年试题原题卷""把莱阳期末原题整理成卷""把这套带图真题做成可打印 Word" | **B 真题原题卷 / 带图原题导入** | `past-papers-analysis.md` + `scripts/import_paper_images.py` |
| "根据真题改一改，题型别大变" | **C 轻度改编卷** | `paper-adaptation-rules.md` |
| "在真题基础上加大难度、变题型" | **D 深度改编卷** | `paper-adaptation-rules.md` |
| "生成知识重难点预测卷""高频考点卷" | **E 重难点卷** | `textbook-outline.md` |
| "生成易错题预测卷""易错陷阱卷" | **F 易错知识点卷** | `textbook-outline.md` 易错点 |
| "第二章小测""轴对称课堂小测 30 分钟" | **G 单章（节）小测卷** | `customization-rules.md` §5.1 |
| "第三章检测卷""勾股定理单元检测" | **H 单元检测卷** | `customization-rules.md` §5.2 |
| "全等三角形专项""一次函数分段函数专项" | **I 专项题型卷** | `customization-rules.md` §5.3/5.4 |
| 未说明范围/学期 | 一次性问清关键参数，或默认上学期期末 | `customization-rules.md` §1 |

**参数化叠加**：任何模式都可叠加自定义题型数量、难度、时长、分值。解析规则见 `customization-rules.md`。

## 2. 资源清单

| 文件 | 用途 |
|---|---|
| `SKILL.md` | 主指令：定位边界、模式路由、六步工作流、检查清单 |
| `references/textbook-outline.md` | **2024 版教材 PDF 核对的六章骨架**：逐节页码、重点结论、高频考点、易错点 |
| `references/shandong-exam-pattern.md` | 山东各市县七年级卷体例、可选预设、命题风格、情境素材库、评分写法 |
| `references/past-papers-analysis.md` | **14 份带全部原图的山东真题清单**、14 份样本统计与考点权重、检索渠道与关键词模板 |
| `references/paper-adaptation-rules.md` | B/C/D/E/F 改写规则、溯源表、难度阶梯 |
| `references/exam-blueprints.md` | 期中、期末两套常规卷双向细目表 + 各模式适配规则 |
| `references/customization-rules.md` | 参数解析、六章映射、难度配置、题型分值分配、四种定制卷型、答题卡规则 |
| `references/figure-specs.md` | **配图规范**：常用图形类型、参数化绘制要求、字体与标注避坑 |
| `assets/paper-template.md` | 学生卷/教师卷模板（含密封线与考场信息栏） |
| `assets/answer-sheet-template.md` | 答题卡模板：密封线、考场栏、选择填涂区、填空与解答作答区 |
| `scripts/validate_paper.py` | 校验分值、题号、栏目、草稿标记，支持自定义总分/题量 |
| `scripts/paper_to_docx.py` | Markdown → Word；支持配图、表格、Cambria 数学字体、`--sealed` 加密封线 |
| `scripts/render_paper_images.py` | Markdown → 逐页 A4 JPG（含配图） |
| `scripts/generate_answer_sheet.py` | 从试卷 Markdown 自动生成答题卡 Markdown |
| `scripts/make_figures.py` | **Pillow 参数化配图**：11 类七年级常用几何/函数图形模板，按题设数值精确绘制 |
| `scripts/verify_math.py` | 答案数值复核辅助工具（关键计算写断言，避免算错） |
| `scripts/import_paper_images.py` | **带图原题导入**：下载页面 Markdown 中的全部 `![](url)` 原图，清除网页噪音，按原题位置嵌回 A4 密封线 Word |
| `scripts/font_utils.py` | Windows/macOS/Linux 中文字体自动探测（可用环境变量覆盖） |
| `scripts/extract_textbook_pdf.py` | 纯标准库 PDF 文本提取（本教材为扫描版，仅作降级备用） |
| `README.md` | 安装、跨电脑迁移、分享与 GitHub 发布说明 |

## 3. 工作流

### 步骤 1：解析需求（关键项一次性问清）

从用户话语中提取：教材范围、卷型、题型与题量、总分、时长、难度、是否要答案/答题卡/图片。
- 缺少关键项且无法从卷型默认值推断时，**一次性列出所有缺项提问**（模板见 `customization-rules.md` §1）。
- 用户说"第三章""第三单元"时，按 §2 六章映射规则处理（数学教材用第一章—第六章），不能确定就先确认。
- 默认范围：上期中 第一—三章（三角形、轴对称、勾股定理）｜上期末 第一—六章全册。

### 步骤 2：检索与素材准备（不可跳过）

- 预测卷/重难点/易错卷：查 `textbook-outline.md` + `shandong-exam-pattern.md` + `past-papers-analysis.md`（§4 有 14 份样本考点频次），并用 WebSearch 检索同学期近年市县卷。
- 真题/改编卷：取得原题全文（用户提供或检索所得），建立"原题—来源—考点"清单。
- 本机已归档真题（可选路径，其他电脑不存在时跳过）：`H:\孩子学习\鲁教版（五四制）七年级上册数学试卷\真题（山东省内，按来源整理）\可打印版（PDF与Word）\` 内有 14 份带全部原图的 Word，可直接读取复用。
- **带图原题抓取**：检索组卷网等页面时提示词必须写明"逐条完整保留所有 `![](URL)` 图片链接，不要用文字替代"；拿到带图 Markdown 后用 `scripts/import_paper_images.py` 一键还原为可打印 Word（示例见步骤 5）。图片链接丢失的卷只能作摘要，不得用于 B 模式原题卷。
- 检索不到时，在教师卷命题说明中如实写明。

### 步骤 3：列双向细目表再命题

写"题号—题型—考点—难度—分值—来源"表，再逐题写题干。

- 默认 **24 小题 / 120 分 / 120 分钟**（选择 10×3=30 + 填空 6×3=18 + 解答 8 题 72 分，14 份实测样本中 50% 为此结构）；25 题（9 解答）或 23 题（5 填空 + 8 解答 75 分）变体按用户参数或指定区县切换。
- 难度配比：常规 7:2:1；深度改编 5:3:2；偏难 5:3:2；小测 8:2:0。
- **七年级数学命题特别要求**：
  ① 计算题结果必须准确（先在草稿算一遍，再用 `verify_math.py` 或 Python 断言复核）；
  ② 等腰三角形注意**分类讨论**与三边关系（如两边 4、9 只能取 9 为腰）；
  ③ 全等判定不得使用 SSA，证明须写全判定条件与推理依据；
  ④ 勾股定理先确认斜边，勾股逆定理须验证最长边平方；
  ⑤ 无理数估算、平方根与算术平方根、立方根符号不要混淆；
  ⑥ 坐标关于 x/y 轴对称符号正确，最短路径用轴对称转化，端点与线段长度单位统一；
  ⑦ 一次函数分段函数写清自变量取值范围，图象信息题坐标轴刻度与追及时间一致；
  ⑧ 尺规作图保留作图痕迹，几何配图必须按题设数值精确绘制（见 `figure-specs.md`）；
  ⑨ 分值合计精确等于指定总分。

### 步骤 4：写 Markdown 与绘制配图

按模板保存到 `output/<卷名>/`：

| 文件 | 内容 |
|---|---|
| `<卷名>_学生卷.md` | 题干、选项、配图引用 `![第X题图](figures/fig_qXX.png)`、答题空，不含答案 |
| `<卷名>_教师卷.md` | 与学生卷题目逐字一致 + 参考答案 + 评分建议 + 逐题解析 + 命题说明 |
| `<卷名>_答题卡.md` | 由 `generate_answer_sheet.py` 从学生卷生成 |
| `figures/fig_qXX.png` | 由 `make_figures.py` 按题设参数生成 |

**写 MD 的格式要求（校验脚本依赖）**：
- 大题标题用三级标题且含分值：`### 一、选择题（共10小题，每小题3分，共30分）`。
- 每个题目行带分值：`1．（3分）……`；解答题子问分值写在行内。
- 学生卷不得出现"参考答案/评分标准/【解析】"；教师卷必须含"参考答案、评分标准、命题说明"三个栏目。
- 公式用规范写法（x²、√13、∛(-27)、∠α、⊥、≌、≤、≠），不出现省略号（……）或 TODO 占位，否则会被判为草稿。

### 步骤 5：校验并导出

```bash
SKILL=<skill目录>; DIR=<输出目录>; NAME=<卷名>

python "$SKILL/scripts/validate_paper.py" "$DIR/${NAME}_学生卷.md" "$DIR/${NAME}_教师卷.md" --total 120 --duration 120 --questions 25
python "$SKILL/scripts/generate_answer_sheet.py" "$DIR/${NAME}_学生卷.md" "$DIR/${NAME}_答题卡.md"

python "$SKILL/scripts/make_figures.py" "$DIR/figures"      # 按需编辑图参数后生成配图
python "$SKILL/scripts/paper_to_docx.py" "$DIR/${NAME}_学生卷.md" "$DIR/${NAME}_学生卷.docx" --sealed
python "$SKILL/scripts/paper_to_docx.py" "$DIR/${NAME}_教师卷.md" "$DIR/${NAME}_教师卷.docx"
python "$SKILL/scripts/paper_to_docx.py" "$DIR/${NAME}_答题卡.md" "$DIR/${NAME}_答题卡.docx"

python "$SKILL/scripts/render_paper_images.py" "$DIR/${NAME}_学生卷.md" "$DIR/images_学生卷" --prefix 学生卷
python "$SKILL/scripts/render_paper_images.py" "$DIR/${NAME}_教师卷.md" "$DIR/images_教师卷" --prefix 教师卷
python "$SKILL/scripts/render_paper_images.py" "$DIR/${NAME}_答题卡.md" "$DIR/images_答题卡" --prefix 答题卡

# 可选：把网上带图原题 Markdown 直接还原为带全部原图的可打印 Word
python "$SKILL/scripts/import_paper_images.py" "$DIR/原题页.md" "$DIR/原题_可打印.docx" \
    --title "山东省……七年级期末数学试卷" --url "https://zujuan.xkw.com/2pXXXXXXX.html" \
    --marks "120 分" --duration "120 分钟" --cache "$DIR/image_cache"
```

- `--total` 按用户指定总分改（默认 120）；`--questions` 按实际题数改；小测卷可省略答题卡相关命令。
- `import_paper_images.py` 会自动并发下载图片并缓存到 `--cache`，清除网页噪音，按公式高 0.42 cm嵌入、图形选项用无边框表格对齐；输出后须抽检首页 JPG（可用 Word 导出 PDF 后转图）确认公式与选项图位置正常。
- 校验不通过必须先修正；导出后目视检查学生卷、教师卷、答题卡各 1 张 JPG，以及**每一张几何配图**（公式、上标下标、坐标刻度、密封线、填涂区是否正常）。

### 步骤 6：交付

用 present_files 展示：学生卷首页 JPG、学生卷 DOCX、教师卷 DOCX、答题卡 DOCX、教师卷首页 JPG；文字说明卷型、范围、题型题量难度时长、真题来源与文件目录。

## 4. 各模式要点

- **A 常规预测卷**：按 `exam-blueprints.md` 细目表命题，情境可原创，优先套山东本地素材（围棋棋谱、图书馆标志、剪纸纹样、研学调查、快递补贴、梯子与折竹）。
- **B 真题原题卷**：逐字还原题干、选项、数据，卷首标来源 URL；优先用 `import_paper_images.py` 嵌回全部原图；确实缺图才写"（原卷此处为图，需补图）"，并告知用户该卷不可直接打印。
- **C 轻度改编**：题型题序分值考点不变，换情境/人物/数据/选项，解析重写，标注"据 XX 卷改编"。
- **D 深度改编**：题型迁移、跨章整合（一章+二章全等与轴对称、三章+五章勾股与坐标、五章+六章坐标与一次函数），增干扰项，重写率 ≥80%，标注难度提升。
- **E 重难点卷**：按"真题频次×分值×难度"取前 20—25 考点，教师卷标注教材章与出现次数。
- **F 易错知识点卷**：一题一陷阱（等腰三角形漏解、SSA 误用、斜边判断错、无理数误判、平方根与算术平方根混淆、坐标对称符号反、分段函数漏范围），解析含"错因—正解—防错"三段。
- **G 单章小测卷**：一个章/节范围，10—15 题，20—40 分，20—40 分钟，绝不超纲。
- **H 单元检测卷**：一个完整章范围，覆盖该章全部知识点，附考点分布表。
- **I 专项题型卷**：按题型组织（全等证明/轴对称与最短路径/勾股应用/实数运算/坐标系/一次函数应用专项），由易到难梯度排列。

## 5. 硬性检查清单

- [ ] 教材版本为鲁教版（五四制）2024 审定版六章，未用旧版或其他版本；未指定时已确认
- [ ] 关键参数缺失时已一次性问清，或已按默认值推断并写明
- [ ] 已采用山东常见 120 分/120 分钟体例（或用户指定卷体已在命题说明标注）
- [ ] 已参考至少一份山东历年真题（A/E/F 也必须检索）；B 模式原题的公式与配图已嵌回或已明确告知缺图
- [ ] 学生卷与教师卷题目逐字一致，学生卷无答案
- [ ] 分值合计 == 指定总分；题号连续；难度配比符合要求
- [ ] 计算准确、数据合理、单位统一；等腰三角形已分类讨论；全等未用 SSA；几何证明判定条件齐全
- [ ] 不超纲（期中不含第四—六章）；作图题给出作图步骤或关键点坐标
- [ ] 几何/函数配图按题设数值精确绘制，逐张目视检查无裁切、无标注重叠
- [ ] B/C/D 标注来源与改编程度；E 标注频次；F/I 易错卷有三段解析
- [ ] 答题卡题号与学生卷一一对应，且不含答案
- [ ] 校验通过；DOCX 可打开；JPG 中公式、上标、密封线、填涂区正常

## 6. 环境说明与迁移

- 依赖：`python -m pip install python-docx pillow`；`import_paper_images.py` 还需联网下载原图。
- 字体：`font_utils.py` 自动探测 Windows / macOS / Linux 中文字体，也可用 `--font` 或环境变量 `LUJIAO_CN_FONT`、`LUJIAO_LATIN_FONT`、`LUJIAO_ITALIC_FONT` 覆盖；本技能不绑定任何用户或磁盘路径，可直接复制到其他电脑使用。
- 教材 PDF 为**扫描版（无文本层）**；章节目录与「回顾与思考」已人工核对写入 `textbook-outline.md`，如需查阅正文可用 PyMuPDF 渲染指定页为图片后阅读，页码换算：PDF 页码 ≈ 教材正文页码 + 7。
- 题库检索仅作教研参考；原题卷不得商用，卷首须标注来源，版权归原命题单位所有。分享或上传 GitHub 前请阅读 `README.md` 的版权与脱敏建议。
