# 赛事参赛手册与排版资源

本目录收录赛事相关官方参赛手册的 LaTeX 源码、配图、字体与成品 PDF，以及排版参考资料。

## 目录索引

| 文档 | 说明 | 源码 | 成品 PDF |
| :--- | :--- | :--- | :--- |
| 第十三届校赛参赛手册 | 正式赛赛制、日程、监考说明、考纲与交通指南 | [ustscpc-13-manual.tex](13th-ustscpc/ustscpc-13-manual.tex) | [ustscpc-13-manual.pdf](13th-ustscpc/ustscpc-13-manual.pdf) |
| 2027 天梯赛选拔赛参赛手册 | 选拔赛规则、分队方案、赛制说明与备赛考纲 | [gplt-2027-selection-manual.tex](2027-gplt-selection/gplt-2027-selection-manual.tex) | [gplt-2027-selection-manual.pdf](2027-gplt-selection/gplt-2027-selection-manual.pdf) |
| 排版参考手册 | 第 49 届 ICPC 亚洲区域赛南京站竞赛手册 | — | [icpc-nanjing-49th-manual.pdf](references/icpc-nanjing-49th-manual.pdf) |

## 编译说明

手册基于 `ctexart` 与自定义字体 `MFLiHei.ttf` 排版，需使用 **XeLaTeX** 编译两遍以生成完整目录与页眉页脚定位：

```powershell
cd docs/manuals/13th-ustscpc
xelatex ustscpc-13-manual.tex
xelatex ustscpc-13-manual.tex
```
