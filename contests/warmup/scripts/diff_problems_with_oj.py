#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届校赛热身赛 本地仓库题面与 OJ 题面对比工具 (diff_problems_with_oj.py)

功能：
1. 登录 OJ，拉取 Group 1022 (USTS-13) 团队题目详情；
2. 读取本地 USTS-13RE* 题目配置（probhub.yaml、problem.md、data/sample/）；
3. 逐项深度比对题面及配置（Title、Time/Memory Limit、Description、Input、Output、Examples、Hint）；
4. 提供类似 git diff 的友好彩色差异展示与汇总表格；
5. 支持按题号过滤 (-p)、按字段过滤 (-f)、忽略空白 (-w)、简略模式 (-q) 与 HTML 报告导出 (--html)；
6. 完善的退出码规范（0: 完全一致, 1: 存在差异或缺失, 2: 异常或登录失败）。
"""

import os
import sys
import re
import difflib
import argparse
import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import requests
import yaml

# 保证 scripts 路径可导入 automation_common 与 upload_problems_to_oj
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

# 自动推断工作区根目录
if os.path.basename(SCRIPT_DIR) == "scripts":
    DEFAULT_WORKSPACE = os.path.dirname(SCRIPT_DIR)
else:
    DEFAULT_WORKSPACE = SCRIPT_DIR

from automation_common import (api_data, normalize_problem_id, problem_sort_key, positive_int)
from upload_problems_to_oj import (ProblemUploader, BASE_URL, DEFAULT_GID, DEFAULT_SHORT_NAME,
                                   parse_problem_md, load_samples)

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# ANSI 颜色定义
class Color:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    GRAY = "\033[90m"


def supports_color() -> bool:
    """判断当前终端环境是否支持 ANSI 颜色"""
    if os.getenv("NO_COLOR") or os.getenv("TERM") == "dumb":
        return False
    if os.name == "nt":
        # Windows 10+ 虚拟终端支持
        return True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


def colorize(text: str, color_code: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    return f"{color_code}{text}{Color.RESET}"


def normalize_newlines(text: Optional[str]) -> str:
    """规范化换行符为 \n 并统一空值"""
    if text is None:
        return ""
    return str(text).replace("\r\n", "\n").replace("\r", "\n")


def clean_text_lines(text: Optional[str], ignore_whitespace: bool = False) -> List[str]:
    """拆分为行列表，支持忽略行尾空白与首尾空行"""
    norm = normalize_newlines(text)
    raw_lines = norm.split("\n")
    if ignore_whitespace:
        lines = [line.rstrip() for line in raw_lines]
        # 去除末尾多余空行
        while lines and not lines[-1]:
            lines.pop()
        return lines
    else:
        # 去除末尾单一多余空换行，便于精确比较
        if raw_lines and raw_lines[-1] == "":
            raw_lines.pop()
        return raw_lines


def parse_examples_str(examples_str: Optional[str]) -> List[Tuple[str, str]]:
    """将 <input>...</input><output>...</output> 字符串解析为样例元组列表"""
    if not examples_str:
        return []
    res: List[Tuple[str, str]] = []
    pattern = re.compile(r'<input>(.*?)</input><output>(.*?)</output>', re.DOTALL)
    for m in pattern.finditer(examples_str):
        inp = normalize_newlines(m.group(1))
        outp = normalize_newlines(m.group(2))
        res.append((inp, outp))
    return res


def load_local_problem_data(prob_dir: str) -> Dict[str, Any]:
    """读取本地题目的 YAML、Markdown 与 Sample 构造题面数据字典"""
    prob_id = os.path.basename(os.path.abspath(prob_dir))
    yaml_path = os.path.join(prob_dir, "probhub.yaml")
    md_path = os.path.join(prob_dir, "problem.md")

    if not os.path.isfile(yaml_path):
        raise FileNotFoundError(f"未找到配置文件: {yaml_path}")
    if not os.path.isfile(md_path):
        raise FileNotFoundError(f"未找到题面文件: {md_path}")

    with open(yaml_path, "r", encoding="utf-8") as f:
        yaml_cfg = yaml.safe_load(f) or {}

    md_secs = parse_problem_md(md_path)
    samples = load_samples(prob_dir)

    title = yaml_cfg.get("name") or yaml_cfg.get("display_name") or md_secs.get("title") or prob_id
    time_limit = int(yaml_cfg.get("limits", {}).get("time", 1) * 1000)
    memory_limit = int(yaml_cfg.get("limits", {}).get("memory", 256))
    difficulty = int(yaml_cfg.get("difficulty", 0))
    judge_mode = "spj" if yaml_cfg.get("judge", {}).get("type") == "custom" else "default"

    description = md_secs.get("description", "")
    input_desc = md_secs.get("input", "")
    output_desc = md_secs.get("output", "")
    hint = md_secs.get("hint", "")

    # 规范化组装样例字符串
    examples_str = "".join([f"<input>{inp}</input><output>{outp}</output>" for inp, outp in samples])

    return {
        "problemId": prob_id,
        "title": title,
        "timeLimit": time_limit,
        "memoryLimit": memory_limit,
        "difficulty": difficulty,
        "judgeMode": judge_mode,
        "description": description,
        "input": input_desc,
        "output": output_desc,
        "hint": hint,
        "examples": examples_str,
        "parsed_samples": samples
    }


def fetch_remote_problem_data(uploader: ProblemUploader, pid: int, gid: int, display_id: str) -> Dict[str, Any]:
    """从 OJ 获取远程题目的详细题面数据字典"""
    url = f"{BASE_URL}/api/group/problem"
    resp = uploader.session.get(url, params={"pid": pid, "gid": gid}, timeout=15)
    data = api_data(resp)
    if not isinstance(data, dict):
        raise ValueError(f"题目 {display_id} 远程详情响应格式无效")

    return {
        "pid": pid,
        "problemId": display_id,
        "title": data.get("title", ""),
        "timeLimit": data.get("timeLimit", 1000),
        "memoryLimit": data.get("memoryLimit", 256),
        "difficulty": data.get("difficulty", 0),
        "judgeMode": data.get("judgeMode", "default"),
        "description": data.get("description", "") or "",
        "input": data.get("input", "") or "",
        "output": data.get("output", "") or "",
        "hint": data.get("hint", "") or "",
        "examples": data.get("examples", "") or "",
        "parsed_samples": parse_examples_str(data.get("examples", "") or "")
    }


# 字段别名映射表
FIELD_ALIASES = {
    "title": "title",
    "name": "title",
    "timelimit": "timeLimit",
    "time": "timeLimit",
    "memorylimit": "memoryLimit",
    "memory": "memoryLimit",
    "meta": "meta",
    "limits": "limits",
    "desc": "description",
    "description": "description",
    "in": "input",
    "input": "input",
    "out": "output",
    "output": "output",
    "hint": "hint",
    "exp": "examples",
    "example": "examples",
    "examples": "examples",
    "sample": "examples",
    "samples": "examples"
}

ALL_STATEMENT_FIELDS = ["title", "timeLimit", "memoryLimit", "description", "input", "output", "examples", "hint"]
FRIENDLY_FIELD_NAMES = {
    "title": "题目名称 (Title)",
    "timeLimit": "时间限制 (Time Limit)",
    "memoryLimit": "内存限制 (Memory Limit)",
    "description": "题面描述 (Description)",
    "input": "输入描述 (Input)",
    "output": "输出描述 (Output)",
    "examples": "评测样例 (Examples)",
    "hint": "提示/样例解释 (Hint)"
}


def normalize_filter_fields(raw_fields: Optional[List[str]]) -> Optional[set]:
    """解析并归一化用户通过 -f 指定的字段列表"""
    if not raw_fields:
        return None
    res = set()
    for item in raw_fields:
        for sub in item.replace(",", " ").split():
            clean = sub.strip().lower()
            if not clean:
                continue
            if clean in ("meta", "limits"):
                res.add("timeLimit")
                res.add("memoryLimit")
            elif clean in ("statement", "all"):
                return set(ALL_STATEMENT_FIELDS)
            elif clean in FIELD_ALIASES:
                res.add(FIELD_ALIASES[clean])
            else:
                print(f"[警告] 未知字段别名: {clean}，已跳过")
    return res if res else None


def format_colored_diff(remote_lines: List[str], local_lines: List[str],
                        from_file: str, to_file: str, context: int = 3, use_color: bool = True) -> str:
    """生成带颜色的 unified diff"""
    diff_gen = difflib.unified_diff(
        remote_lines,
        local_lines,
        fromfile=from_file,
        tofile=to_file,
        lineterm="",
        n=context
    )
    colored_lines = []
    for line in diff_gen:
        if line.startswith("---"):
            colored_lines.append(colorize(line, Color.BOLD + Color.RED, use_color))
        elif line.startswith("+++"):
            colored_lines.append(colorize(line, Color.BOLD + Color.GREEN, use_color))
        elif line.startswith("@@"):
            colored_lines.append(colorize(line, Color.CYAN, use_color))
        elif line.startswith("+"):
            colored_lines.append(colorize(line, Color.GREEN, use_color))
        elif line.startswith("-"):
            colored_lines.append(colorize(line, Color.RED, use_color))
        else:
            colored_lines.append(line)
    return "\n".join(colored_lines)


class ProblemComparator:
    def __init__(self, use_color: bool = True, ignore_whitespace: bool = False, context: int = 3):
        self.use_color = use_color
        self.ignore_whitespace = ignore_whitespace
        self.context = context

    def compare_single_problem(self, local: Dict[str, Any], remote: Dict[str, Any],
                               fields_filter: Optional[set] = None) -> Dict[str, Any]:
        """比对单个题目的各项字段，返回详细 diff 结构"""
        diff_result = {
            "problemId": local["problemId"],
            "title": local["title"],
            "has_diff": False,
            "field_diffs": {},
            "details": []
        }

        target_fields = ALL_STATEMENT_FIELDS
        if fields_filter:
            target_fields = [f for f in ALL_STATEMENT_FIELDS if f in fields_filter]

        for field in target_fields:
            local_val = local.get(field)
            remote_val = remote.get(field)

            # 1. 标量字段（数字或单行文本）
            if field in ("title", "timeLimit", "memoryLimit"):
                is_diff = False
                if field == "title":
                    is_diff = str(local_val).strip() != str(remote_val).strip()
                else:
                    is_diff = int(local_val or 0) != int(remote_val or 0)

                if is_diff:
                    diff_result["has_diff"] = True
                    unit = " ms" if field == "timeLimit" else (" MB" if field == "memoryLimit" else "")
                    diff_result["field_diffs"][field] = {
                        "type": "scalar",
                        "remote": f"{remote_val}{unit}",
                        "local": f"{local_val}{unit}"
                    }

            # 2. 多行 Markdown 章节字段
            elif field in ("description", "input", "output", "hint"):
                loc_lines = clean_text_lines(local_val, self.ignore_whitespace)
                rem_lines = clean_text_lines(remote_val, self.ignore_whitespace)

                if loc_lines != rem_lines:
                    diff_result["has_diff"] = True
                    diff_text = format_colored_diff(
                        rem_lines, loc_lines,
                        from_file="OJ 远程 (Remote)",
                        to_file="本地仓库 (Local)",
                        context=self.context,
                        use_color=self.use_color
                    )
                    diff_result["field_diffs"][field] = {
                        "type": "text",
                        "remote_len": len(rem_lines),
                        "local_len": len(loc_lines),
                        "diff": diff_text
                    }

            # 3. 评测样例字段 (examples)
            elif field == "examples":
                loc_samples = local.get("parsed_samples", [])
                rem_samples = remote.get("parsed_samples", [])

                # 比较解析后的结构化样例内容
                samples_diff = False
                if len(loc_samples) != len(rem_samples):
                    samples_diff = True
                else:
                    for (l_in, l_out), (r_in, r_out) in zip(loc_samples, rem_samples):
                        l_in_lines = clean_text_lines(l_in, self.ignore_whitespace)
                        r_in_lines = clean_text_lines(r_in, self.ignore_whitespace)
                        l_out_lines = clean_text_lines(l_out, self.ignore_whitespace)
                        r_out_lines = clean_text_lines(r_out, self.ignore_whitespace)
                        if l_in_lines != r_in_lines or l_out_lines != r_out_lines:
                            samples_diff = True
                            break

                if samples_diff:
                    diff_result["has_diff"] = True
                    # 组装人性化的样例分块 diff
                    rem_lines = []
                    loc_lines = []
                    max_count = max(len(rem_samples), len(loc_samples))
                    for i in range(max_count):
                        rem_lines.append(f"=== 样例 #{i + 1} ===")
                        if i < len(rem_samples):
                            rem_lines.append("[输入]")
                            rem_lines.extend(clean_text_lines(rem_samples[i][0], self.ignore_whitespace))
                            rem_lines.append("[输出]")
                            rem_lines.extend(clean_text_lines(rem_samples[i][1], self.ignore_whitespace))
                        else:
                            rem_lines.append("(无样例)")
                        rem_lines.append("")

                        loc_lines.append(f"=== 样例 #{i + 1} ===")
                        if i < len(loc_samples):
                            loc_lines.append("[输入]")
                            loc_lines.extend(clean_text_lines(loc_samples[i][0], self.ignore_whitespace))
                            loc_lines.append("[输出]")
                            loc_lines.extend(clean_text_lines(loc_samples[i][1], self.ignore_whitespace))
                        else:
                            loc_lines.append("(无样例)")
                        loc_lines.append("")

                    diff_text = format_colored_diff(
                        rem_lines, loc_lines,
                        from_file=f"OJ 远程样例 ({len(rem_samples)} 组)",
                        to_file=f"本地 data/sample/ 样例 ({len(loc_samples)} 组)",
                        context=self.context,
                        use_color=self.use_color
                    )
                    diff_result["field_diffs"][field] = {
                        "type": "examples",
                        "remote_count": len(rem_samples),
                        "local_count": len(loc_samples),
                        "diff": diff_text
                    }

        return diff_result


def generate_html_report(all_diffs: List[Dict[str, Any]], output_file: str):
    """生成离线美观的 HTML 差异对比报告"""
    html_parts = [
        "<!DOCTYPE html>",
        "<html lang='zh-CN'>",
        "<head>",
        "  <meta charset='utf-8'>",
        "  <title>校赛题面对比报告 (Local vs OJ)</title>",
        "  <style>",
        "    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; margin: 24px; background: #f8fafc; color: #1e293b; }",
        "    h1 { color: #0f172a; margin-bottom: 8px; }",
        "    .time { color: #64748b; font-size: 14px; margin-bottom: 24px; }",
        "    .card { background: #fff; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); margin-bottom: 24px; padding: 20px; border-left: 6px solid #cbd5e1; }",
        "    .card.diff { border-left-color: #ef4444; }",
        "    .card.match { border-left-color: #10b981; }",
        "    .card.missing { border-left-color: #f59e0b; }",
        "    .badge { display: inline-block; padding: 4px 10px; border-radius: 9999px; font-size: 12px; font-weight: bold; margin-left: 10px; }",
        "    .badge-diff { background: #fee2e2; color: #991b1b; }",
        "    .badge-match { background: #d1fae5; color: #065f46; }",
        "    .field-diff { margin-top: 16px; border-top: 1px solid #e2e8f0; padding-top: 12px; }",
        "    .field-title { font-weight: bold; font-size: 15px; color: #334155; margin-bottom: 8px; }",
        "    table.diff-table { width: 100%; border-collapse: collapse; font-family: monospace; font-size: 13px; margin-top: 8px; }",
        "    table.diff-table th, table.diff-table td { border: 1px solid #e2e8f0; padding: 6px 10px; text-align: left; }",
        "    table.diff-table th { background: #f1f5f9; }",
        "    pre.diff-pre { background: #0f172a; color: #e2e8f0; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 13px; line-height: 1.5; }",
        "    .summary-table { width: 100%; border-collapse: collapse; margin-bottom: 24px; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }",
        "    .summary-table th, .summary-table td { padding: 10px 14px; border-bottom: 1px solid #e2e8f0; text-align: left; }",
        "    .summary-table th { background: #f8fafc; font-weight: 600; }",
        "  </style>",
        "</head>",
        "<body>",
        "  <h1>第十三届校赛 题面本地与 OJ 差分核验报告</h1>",
        f"  <div class='time'>生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>"
    ]

    # 汇总表格
    html_parts.append("<table class='summary-table'>")
    html_parts.append("<tr><th>题号</th><th>题目名称</th><th>状态</th><th>差异字段</th></tr>")
    for item in all_diffs:
        pid = item["problemId"]
        title = item["title"]
        status = item.get("status", "MATCH")
        if status == "DIFF":
            fields = ", ".join(item["field_diffs"].keys())
            status_html = "<span class='badge badge-diff'>存在差异</span>"
        elif status == "ONLY_LOCAL":
            fields = "线上缺失"
            status_html = "<span class='badge badge-diff'>仅本地存在</span>"
        elif status == "ONLY_REMOTE":
            fields = "本地缺失"
            status_html = "<span class='badge badge-diff'>仅线上存在</span>"
        else:
            fields = "-"
            status_html = "<span class='badge badge-match'>完全一致</span>"
        html_parts.append(f"<tr><td><strong>{pid}</strong></td><td>{title}</td><td>{status_html}</td><td>{fields}</td></tr>")
    html_parts.append("</table>")

    # 详细卡片
    for item in all_diffs:
        pid = item["problemId"]
        title = item["title"]
        status = item.get("status", "MATCH")
        card_class = "diff" if status == "DIFF" else ("match" if status == "MATCH" else "missing")
        html_parts.append(f"<div class='card {card_class}'>")
        html_parts.append(f"<h2>{pid} 《{title}》")
        if status == "DIFF":
            html_parts.append("<span class='badge badge-diff'>DIFF</span></h2>")
            for field, fdiff in item["field_diffs"].items():
                fname = FRIENDLY_FIELD_NAMES.get(field, field)
                html_parts.append(f"<div class='field-diff'>")
                html_parts.append(f"<div class='field-title'>📌 {fname}</div>")
                if fdiff["type"] == "scalar":
                    html_parts.append("<table class='diff-table'>")
                    html_parts.append(f"<tr><th>OJ 远程 (Remote)</th><td>{fdiff['remote']}</td></tr>")
                    html_parts.append(f"<tr><th>本地仓库 (Local)</th><td>{fdiff['local']}</td></tr>")
                    html_parts.append("</table>")
                else:
                    clean_diff = fdiff["diff"]
                    # 剥除 ANSI 控制符以适应 HTML
                    clean_diff = re.sub(r'\033\[[0-9;]*m', '', clean_diff)
                    html_parts.append(f"<pre class='diff-pre'>{clean_diff}</pre>")
                html_parts.append("</div>")
        elif status == "ONLY_LOCAL":
            html_parts.append("<span class='badge badge-diff'>仅本地存在</span></h2><p>该题目在 OJ 团队中尚未创建，请运行 upload_problems_to_oj.py 上传发布。</p>")
        elif status == "ONLY_REMOTE":
            html_parts.append("<span class='badge badge-diff'>仅线上存在</span></h2><p>本地未找到该题目目录。</p>")
        else:
            html_parts.append("<span class='badge badge-match'>MATCH</span></h2><p style='color: #10b981; font-weight: 500;'>本地题面与 OJ 远程完全一致。</p>")
        html_parts.append("</div>")

    html_parts.extend(["</body>", "</html>"])
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(html_parts))


def main():
    parser = argparse.ArgumentParser(
        description="第十三届校赛热身赛 本地仓库题面与 OJ 题面深度对比工具 (diff_problems_with_oj.py)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例用法:
  python diff_problems_with_oj.py                # 比对全量 10 道题面的差异
  python diff_problems_with_oj.py -p A           # 仅比对 USTS-13REA
  python diff_problems_with_oj.py -p REA         # 仅比对 USTS-13REA
  python diff_problems_with_oj.py -p A B C       # 比对 A, B, C 三道题
  python diff_problems_with_oj.py -f desc hint   # 仅比对题面描述与提示章节
  python diff_problems_with_oj.py -w             # 忽略每行行尾空格与空行
  python diff_problems_with_oj.py -q             # 简略摘要模式（类似 git status）
  python diff_problems_with_oj.py --html diff.html # 生成离线 HTML 网页对比报告
"""
    )
    default_gid = int(os.getenv("OJ_GID", str(DEFAULT_GID)))

    parser.add_argument("--gid", type=int, default=default_gid, help=f"目标团队编号（默认 {default_gid}）")
    parser.add_argument("--problem", "--problems", "-p", nargs="+", help="手动指定比对的一个或多个题目（如 A、REA 或 USTS-13REA）")
    parser.add_argument("--field", "-f", nargs="+", help="指定比对的字段（如 desc, input, output, hint, meta, examples）")
    parser.add_argument("--workspace", type=str, default=DEFAULT_WORKSPACE, help="项目根目录路径")
    parser.add_argument("--brief", "-q", action="store_true", help="简略模式：仅打印差异摘要列表，不输出详细 unified diff")
    parser.add_argument("--ignore-whitespace", "-w", action="store_true", help="比对时忽略行尾空白与空行差异")
    parser.add_argument("--context", "-C", type=int, default=3, help="unified diff 显示的上下文行数（默认 3）")
    parser.add_argument("--color", action="store_true", default=None, help="强制启用彩色输出")
    parser.add_argument("--no-color", action="store_true", help="禁用彩色输出")
    parser.add_argument("--html", type=str, metavar="FILE", help="导出 HTML 网页对比报告至指定文件路径")

    args = parser.parse_args()

    # 确定是否启用终端颜色
    use_color = supports_color()
    if args.no_color:
        use_color = False
    elif args.color:
        use_color = True

    fields_filter = normalize_filter_fields(args.field)
    comparator = ProblemComparator(use_color=use_color, ignore_whitespace=args.ignore_whitespace, context=args.context)

    # 1. 登录 OJ
    uploader = ProblemUploader()
    if not uploader.login():
        print(colorize("[错误] OJ 登录失败，请确认 OJ_USERNAME 与 OJ_PASSWORD 环境变量", Color.RED, use_color))
        sys.exit(2)

    # 2. 获取线上团队已有题目列表
    try:
        remote_problems = uploader.get_group_problems(args.gid)
    except Exception as e:
        print(colorize(f"[错误] 拉取团队 {args.gid} 题目列表失败: {e}", Color.RED, use_color))
        sys.exit(2)

    # 建立映射: display_id (如 USTS-13A) -> pid
    remote_map: Dict[str, int] = {}
    for p in remote_problems:
        pid_name = p.get("problemId")
        if pid_name:
            remote_map[pid_name] = p.get("id")

    # 3. 扫描本地题目
    target_dirs: List[str] = []
    if args.problem:
        for sp in args.problem:
            clean_id = normalize_problem_id(sp)
            p_dir = os.path.join(args.workspace, clean_id)
            if os.path.isdir(p_dir):
                target_dirs.append(p_dir)
            else:
                print(colorize(f"[错误] 未在本地找到题目目录: {p_dir}", Color.RED, use_color))
                sys.exit(2)
    else:
        for name in sorted(os.listdir(args.workspace)):
            if re.fullmatch(r"USTS-13RE[A-Z]+", name) and os.path.isdir(os.path.join(args.workspace, name)):
                target_dirs.append(os.path.join(args.workspace, name))

    target_dirs = sorted(set(target_dirs), key=problem_sort_key)
    if not target_dirs:
        print(colorize("[提示] 未发现任何符合规范的本地候选题目", Color.YELLOW, use_color))
        sys.exit(0)

    print(colorize(f"\n================ 题目题面比对: 本地仓库 VS OJ 团队 {args.gid} ================", Color.BOLD + Color.CYAN, use_color))
    print(f"比对题目数量: {len(target_dirs)} 道 | 忽略空白: {args.ignore_whitespace} | 过滤字段: {list(fields_filter) if fields_filter else '全部'}\n")

    all_diff_results: List[Dict[str, Any]] = []
    has_any_diff = False

    for pdir in target_dirs:
        prob_id = os.path.basename(pdir)
        # 读取本地题目
        try:
            local_data = load_local_problem_data(pdir)
        except Exception as e:
            print(colorize(f"[{prob_id}] 加载本地题目失败: {e}", Color.RED, use_color))
            all_diff_results.append({
                "problemId": prob_id,
                "title": prob_id,
                "status": "ERROR",
                "field_diffs": {},
                "error": str(e)
            })
            has_any_diff = True
            continue

        title = local_data["title"]

        # 检查远程是否存在
        if prob_id not in remote_map:
            print(colorize(f"[-] [{prob_id}] 《{title}》 仅本地存在，OJ 远程尚未创建！", Color.YELLOW, use_color))
            all_diff_results.append({
                "problemId": prob_id,
                "title": title,
                "status": "ONLY_LOCAL",
                "field_diffs": {}
            })
            has_any_diff = True
            continue

        remote_pid = remote_map[prob_id]
        # 读取远程题目
        try:
            remote_data = fetch_remote_problem_data(uploader, remote_pid, args.gid, prob_id)
        except Exception as e:
            print(colorize(f"[{prob_id}] 获取远程题面失败: {e}", Color.RED, use_color))
            all_diff_results.append({
                "problemId": prob_id,
                "title": title,
                "status": "ERROR",
                "field_diffs": {},
                "error": str(e)
            })
            has_any_diff = True
            continue

        # 执行比对
        diff_res = comparator.compare_single_problem(local_data, remote_data, fields_filter=fields_filter)
        diff_res["status"] = "DIFF" if diff_res["has_diff"] else "MATCH"
        all_diff_results.append(diff_res)

        if not diff_res["has_diff"]:
            print(colorize(f"[✓ MATCH] [{prob_id}] 《{title}》 本地与 OJ 题面完全一致", Color.GREEN, use_color))
        else:
            has_any_diff = True
            diff_fields = list(diff_res["field_diffs"].keys())
            friendly_fields = [FRIENDLY_FIELD_NAMES.get(f, f).split()[0] for f in diff_fields]
            print(colorize(f"[✗ DIFF ] [{prob_id}] 《{title}》 发现 {len(diff_fields)} 处差异: {', '.join(friendly_fields)}", Color.BOLD + Color.RED, use_color))

            # 打印详细 diff 内容
            if not args.brief:
                print(colorize("-" * 72, Color.GRAY, use_color))
                for field, fdiff in diff_res["field_diffs"].items():
                    fname = FRIENDLY_FIELD_NAMES.get(field, field)
                    print(colorize(f"  ▶ 差异字段: {fname}", Color.BOLD + Color.YELLOW, use_color))
                    if fdiff["type"] == "scalar":
                        print(colorize(f"    - OJ 远程: {fdiff['remote']}", Color.RED, use_color))
                        print(colorize(f"    + 本地仓库: {fdiff['local']}", Color.GREEN, use_color))
                    elif fdiff["type"] in ("text", "examples"):
                        # 缩进打印 diff 文本
                        for line in fdiff["diff"].splitlines():
                            print(f"    {line}")
                    print()
                print(colorize("-" * 72, Color.GRAY, use_color))

    # 输出表格总结
    print(colorize("\n============================== 比对结果汇总 ==============================", Color.BOLD + Color.CYAN, use_color))
    print(f"{'题号':<10} {'状态':<12} {'差异字段'}")
    print("-" * 60)
    for res in all_diff_results:
        pid = res["problemId"]
        st = res.get("status", "MATCH")
        if st == "MATCH":
            st_str = colorize("✓ MATCH", Color.GREEN, use_color)
            fields_str = "-"
        elif st == "DIFF":
            st_str = colorize("✗ DIFF", Color.RED, use_color)
            fields_str = ", ".join(res["field_diffs"].keys())
        elif st == "ONLY_LOCAL":
            st_str = colorize("⚠ 仅本地", Color.YELLOW, use_color)
            fields_str = "线上缺失此题"
        else:
            st_str = colorize("! 异常", Color.MAGENTA, use_color)
            fields_str = res.get("error", "未知异常")
        print(f"{pid:<10} {st_str:<20} {fields_str}")
    print("-" * 60)

    # 导出 HTML 报告
    if args.html:
        try:
            generate_html_report(all_diff_results, args.html)
            print(colorize(f"\n[成功] 已将详细 HTML 差分报告导出至: {os.path.abspath(args.html)}", Color.GREEN, use_color))
        except Exception as e:
            print(colorize(f"\n[错误] 导出 HTML 报告失败: {e}", Color.RED, use_color))

    if has_any_diff:
        print(colorize("\n[提示] 发现题面差异或缺失。若需将本地修改同步到 OJ，可执行:", Color.YELLOW, use_color))
        diff_pids = [r["problemId"] for r in all_diff_results if r.get("status") in ("DIFF", "ONLY_LOCAL")]
        if diff_pids:
            print(colorize(f"  python upload_problems_to_oj.py --update -p {' '.join([p[len('USTS-13'):] for p in diff_pids])}\n", Color.BOLD, use_color))
        sys.exit(1)
    else:
        print(colorize("\n[完成] 经过核对，本地所有候选题目与 OJ 远程完全一致！\n", Color.BOLD + Color.GREEN, use_color))
        sys.exit(0)


if __name__ == "__main__":
    main()
