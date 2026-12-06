#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届校赛热身赛 本地仓库与 OJ 远端测试数据比对工具 (diff_testcases_with_oj.py)

功能与特性：
1. 专为 ACM 赛制设计：不核验分值 (score)，仅校验测试用例完整性与数据内容本身；
2. 双重校验模式：
   - 快速元数据检查 (--quick / -q)：仅通过 API 核验测试点文件名清单与数量（秒级完成）；
   - 深度哈希比对 (默认)：下载远端测试包，执行逐文件 SHA-256 字节级比对；
3. 智能语义与容差诊断：
   - 自动识别 CRLF vs LF 纯换行符差异；
   - 自动识别行尾空白容差差异；
   - 对真实内容差异精确报告首个不同行号、不同字符与大小差异；
4. 容错加载：本地优先读取 data.zip，亦可直接读取 data/sample/ 与 data/secret/；
5. 彩色终端报告与规范退出码 (0: 一致, 1: 差异/缺失, 2: 异常)。
"""

import os
import sys
import io
import re
import glob
import zipfile
import hashlib
import argparse
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple, Set

# 保证 scripts 路径可导入 automation_common 与 upload_problems_to_oj
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

if os.path.basename(SCRIPT_DIR) == "scripts":
    DEFAULT_WORKSPACE = os.path.dirname(SCRIPT_DIR)
else:
    DEFAULT_WORKSPACE = SCRIPT_DIR

from automation_common import (api_data, normalize_problem_id, problem_sort_key)
from upload_problems_to_oj import (ProblemUploader, BASE_URL, DEFAULT_GID)

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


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
    if os.getenv("NO_COLOR") or os.getenv("TERM") == "dumb":
        return False
    if os.name == "nt":
        return True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


def colorize(text: str, color_code: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    return f"{color_code}{text}{Color.RESET}"


def natural_sort_key(s: str) -> List[Any]:
    """自然排序键，确保 1.in, 2.in, 10.in 递增排列"""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]


def load_local_testcase_bytes(prob_dir: str) -> Dict[str, bytes]:
    """读取本地测试数据文件集合（优先 data.zip，其次扫描 data/ 目录）"""
    zip_path = os.path.join(prob_dir, "data.zip")
    if os.path.isfile(zip_path):
        with zipfile.ZipFile(zip_path, "r") as zf:
            return {name: zf.read(name) for name in zf.namelist() if not name.endswith("/")}

    # 兜底：直接扫描本地 data/sample 和 data/secret
    files = {}
    for folder in ("sample", "secret"):
        fdir = Path(prob_dir) / "data" / folder
        if fdir.is_dir():
            for p in fdir.iterdir():
                if p.is_file() and p.suffix in (".in", ".ans", ".out"):
                    files[p.name] = p.read_bytes()
    return files


def diagnose_content_diff(local_bytes: bytes, remote_bytes: bytes) -> Dict[str, Any]:
    """深度诊断两个不同文件的具体差异类型（换行差异、空白差异或真实内容差异）"""
    loc_norm = local_bytes.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    rem_norm = remote_bytes.replace(b"\r\n", b"\n").replace(b"\r", b"\n")

    if loc_norm == rem_norm:
        return {
            "type": "NEWLINE_DIFF",
            "msg": "纯换行符差异 (Windows CRLF vs Linux LF)，文本数值完全一致"
        }

    # 尝试按文本拆分行
    try:
        loc_text = loc_norm.decode("utf-8", errors="replace")
        rem_text = rem_norm.decode("utf-8", errors="replace")
        loc_lines = loc_text.splitlines()
        rem_lines = rem_text.splitlines()

        # 检查是否仅行尾空白差异
        loc_stripped = [l.rstrip() for l in loc_lines]
        rem_stripped = [l.rstrip() for l in rem_lines]
        if loc_stripped == rem_stripped:
            return {
                "type": "TRAILING_SPACE_DIFF",
                "msg": "纯行尾空格/末尾空白差异，核心文本数值完全一致"
            }

        # 寻找首个发生实质差异的行
        first_diff_line = None
        rem_snippet = ""
        loc_snippet = ""
        max_lines = max(len(loc_lines), len(rem_lines))
        for idx in range(max_lines):
            l_val = loc_lines[idx] if idx < len(loc_lines) else "<EOF>"
            r_val = rem_lines[idx] if idx < len(rem_lines) else "<EOF>"
            if l_val != r_val:
                first_diff_line = idx + 1
                rem_snippet = r_val[:80] + ("..." if len(r_val) > 80 else "")
                loc_snippet = l_val[:80] + ("..." if len(l_val) > 80 else "")
                break

        return {
            "type": "CONTENT_DIFF",
            "msg": f"第 {first_diff_line} 行内容不一致",
            "line": first_diff_line,
            "remote_preview": rem_snippet,
            "local_preview": loc_snippet
        }
    except Exception:
        return {
            "type": "BINARY_DIFF",
            "msg": "二进制内容差异"
        }


def compare_problem_testcases(
    uploader: ProblemUploader,
    prob_dir: str,
    pid: int,
    gid: int,
    quick_mode: bool = False,
    ignore_whitespace: bool = False,
    export_remote_dir: Optional[str] = None
) -> Dict[str, Any]:
    """比对单个题目的测试数据（ACM 赛制，无 score 校验）"""
    display_id = os.path.basename(os.path.abspath(prob_dir))
    res: Dict[str, Any] = {
        "problemId": display_id,
        "pid": pid,
        "status": "MATCH",
        "total_cases": 0,
        "local_file_count": 0,
        "remote_file_count": 0,
        "missing_on_remote": [],
        "missing_on_local": [],
        "content_diffs": [],
        "newline_diffs": [],
        "error": None
    }

    # 1. 读取本地测试数据
    local_files = load_local_testcase_bytes(prob_dir)
    res["local_file_count"] = len(local_files)
    if not local_files:
        res["status"] = "ERROR"
        res["error"] = "本地未找到测试数据 (无 data.zip 且 data/ 目录为空)"
        return res

    local_in_names = {name for name in local_files if name.endswith(".in")}
    res["total_cases"] = len(local_in_names)

    # 2. Level 1: 通过 get-problem-cases 接口获取远端清单
    cases_url = f"{BASE_URL}/api/group/get-problem-cases"
    try:
        c_resp = uploader.session.get(cases_url, params={"pid": pid, "gid": gid}, timeout=15)
        remote_cases_list = api_data(c_resp)
        if not isinstance(remote_cases_list, list):
            raise ValueError("测试点列表响应格式无效")
    except Exception as e:
        res["status"] = "ERROR"
        res["error"] = f"获取远端测试点列表失败: {e}"
        return res

    remote_file_names: Set[str] = set()
    for item in remote_cases_list:
        inp = item.get("input")
        outp = item.get("output")
        if inp and inp != "-":
            remote_file_names.add(inp)
        if outp and outp != "-":
            remote_file_names.add(outp)

    res["remote_file_count"] = len(remote_file_names)

    # 校验测试点文件名清单
    local_names = set(local_files.keys())
    res["missing_on_remote"] = sorted(local_names - remote_file_names, key=natural_sort_key)
    res["missing_on_local"] = sorted(remote_file_names - local_names, key=natural_sort_key)

    if res["missing_on_remote"] or res["missing_on_local"]:
        res["status"] = "DIFF"
        if quick_mode:
            return res

    if quick_mode:
        res["status"] = "MATCH"
        return res

    # 3. Level 2: 下载线上完整 zip 包进行字节级哈希与内容比对
    download_url = f"{BASE_URL}/api/file/download-testcase"
    try:
        d_resp = uploader.session.get(download_url, params={"pid": pid}, timeout=30)
        d_resp.raise_for_status()
        remote_zip_bytes = d_resp.content
        remote_zf = zipfile.ZipFile(io.BytesIO(remote_zip_bytes))
    except Exception as e:
        res["status"] = "ERROR"
        res["error"] = f"下载远端测试数据包失败: {e}"
        return res

    if export_remote_dir:
        out_prob_dir = os.path.join(export_remote_dir, display_id)
        os.makedirs(out_prob_dir, exist_ok=True)
        remote_zf.extractall(out_prob_dir)

    remote_files = {name: remote_zf.read(name) for name in remote_zf.namelist() if name != "info" and not name.endswith("/")}
    res["remote_file_count"] = len(remote_files)

    # 4. 逐文件比对内容
    for name in sorted(local_names & set(remote_files.keys()), key=natural_sort_key):
        l_bytes = local_files[name]
        r_bytes = remote_files[name]

        if l_bytes != r_bytes:
            diag = diagnose_content_diff(l_bytes, r_bytes)
            l_hash = hashlib.sha256(l_bytes).hexdigest()[:10]
            r_hash = hashlib.sha256(r_bytes).hexdigest()[:10]
            diff_item = {
                "file": name,
                "local_size": len(l_bytes),
                "remote_size": len(r_bytes),
                "local_hash": l_hash,
                "remote_hash": r_hash,
                "diagnosis": diag
            }

            if diag["type"] in ("NEWLINE_DIFF", "TRAILING_SPACE_DIFF"):
                res["newline_diffs"].append(diff_item)
                if not ignore_whitespace:
                    res["content_diffs"].append(diff_item)
            else:
                res["content_diffs"].append(diff_item)

    if res["content_diffs"] or res["missing_on_remote"] or res["missing_on_local"]:
        res["status"] = "DIFF"
    elif res["newline_diffs"] and not ignore_whitespace:
        res["status"] = "DIFF"
    else:
        res["status"] = "MATCH"

    return res


def main():
    parser = argparse.ArgumentParser(
        description="第十三届校赛热身赛 本地仓库与 OJ 远端测试数据比对工具 (diff_testcases_with_oj.py)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""说明:
  本工具专门针对 ACM 赛制设计，只校验测试用例文件完整性与数据内容，不比对 score 分值。
  
示例用法:
  python diff_testcases_with_oj.py              # 全量深度校验本地与远端测试数据
  python diff_testcases_with_oj.py -p A         # 仅校验 USTS-13REA
  python diff_testcases_with_oj.py -p REA       # 仅校验 USTS-13REA
  python diff_testcases_with_oj.py -p A B C     # 校验 A, B, C 三道题
  python diff_testcases_with_oj.py -q           # 快速模式：秒级比对测试点文件名清单
  python diff_testcases_with_oj.py -w           # 忽略换行符(CRLF vs LF)与行尾空白差异
  python diff_testcases_with_oj.py --brief      # 简略摘要模式（仅输出表格）
  python diff_testcases_with_oj.py --export-remote ./remote_cases/ # 导出线上数据包
"""
    )
    default_gid = int(os.getenv("OJ_GID", str(DEFAULT_GID)))

    parser.add_argument("--gid", type=int, default=default_gid, help=f"目标团队编号（默认 {default_gid}）")
    parser.add_argument("--problem", "--problems", "-p", nargs="+", help="手动指定比对的一道或多道题目（如 A、REA 或 USTS-13REA）")
    parser.add_argument("--workspace", type=str, default=DEFAULT_WORKSPACE, help="项目根目录路径")
    parser.add_argument("--quick", "-q", action="store_true", help="快速模式：仅通过接口比对测试点文件名清单，不下载测试包")
    parser.add_argument("--ignore-whitespace", "-w", action="store_true", help="比对时忽略 CRLF/LF 换行符与末尾空白差异")
    parser.add_argument("--brief", action="store_true", help="简略模式：仅打印汇总表格，不展开测试点差异明细")
    parser.add_argument("--color", action="store_true", default=None, help="强制启用彩色输出")
    parser.add_argument("--no-color", action="store_true", help="禁用彩色输出")
    parser.add_argument("--export-remote", type=str, metavar="DIR", help="将线上下载的测试包解包导出至指定目录")

    args = parser.parse_args()

    use_color = supports_color()
    if args.no_color:
        use_color = False
    elif args.color:
        use_color = True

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

    mode_str = "快速清单核对 (--quick)" if args.quick else "全量深度内容哈希比对 (SHA-256)"
    print(colorize(f"\n=================== 测试数据核验: 本地仓库 VS OJ 团队 {args.gid} ===================", Color.BOLD + Color.CYAN, use_color))
    print(f"赛制规则: ACM 赛制 (无 score 概念) | 核验模式: {mode_str} | 忽略空白: {args.ignore_whitespace}\n")

    all_results: List[Dict[str, Any]] = []
    has_diff = False

    for pdir in target_dirs:
        prob_id = os.path.basename(pdir)
        if prob_id not in remote_map:
            print(colorize(f"[-] [{prob_id}] 仅本地存在，OJ 远端尚未发布！", Color.YELLOW, use_color))
            all_results.append({
                "problemId": prob_id,
                "status": "ONLY_LOCAL",
                "total_cases": 0,
                "local_file_count": 0,
                "remote_file_count": 0,
                "missing_on_remote": [],
                "missing_on_local": [],
                "content_diffs": [],
                "newline_diffs": []
            })
            has_diff = True
            continue

        remote_pid = remote_map[prob_id]
        res = compare_problem_testcases(
            uploader=uploader,
            prob_dir=pdir,
            pid=remote_pid,
            gid=args.gid,
            quick_mode=args.quick,
            ignore_whitespace=args.ignore_whitespace,
            export_remote_dir=args.export_remote
        )
        all_results.append(res)

        st = res["status"]
        if st == "MATCH":
            file_info = f"{res['total_cases']} 组用例 ({res['local_file_count']} 个文件)"
            if res.get("newline_diffs") and args.ignore_whitespace:
                file_info += " [已忽略换行符差异]"
            print(colorize(f"[✓ MATCH] [{prob_id}] 测试数据完全一致 - {file_info}", Color.GREEN, use_color))
        elif st == "DIFF":
            has_diff = True
            diff_reasons = []
            if res["missing_on_remote"]:
                diff_reasons.append(f"线上缺失 {len(res['missing_on_remote'])} 个文件")
            if res["missing_on_local"]:
                diff_reasons.append(f"本地缺失 {len(res['missing_on_local'])} 个文件")
            if res["content_diffs"]:
                diff_reasons.append(f"{len(res['content_diffs'])} 个文件内容存在差异")

            print(colorize(f"[✗ DIFF ] [{prob_id}] 发现测试数据不一致: {'; '.join(diff_reasons)}", Color.BOLD + Color.RED, use_color))

            if not args.brief:
                print(colorize("-" * 72, Color.GRAY, use_color))
                if res["missing_on_remote"]:
                    print(colorize(f"  ▶ 线上缺失文件 (本地独有): {', '.join(res['missing_on_remote'])}", Color.YELLOW, use_color))
                if res["missing_on_local"]:
                    print(colorize(f"  ▶ 本地缺失文件 (线上残留): {', '.join(res['missing_on_local'])}", Color.YELLOW, use_color))
                if res["content_diffs"]:
                    print(colorize("  ▶ 文件内容差异明细:", Color.BOLD + Color.RED, use_color))
                    for item in res["content_diffs"]:
                        diag = item["diagnosis"]
                        dtype = diag.get("type")
                        f_name = item["file"]
                        if dtype == "NEWLINE_DIFF":
                            print(colorize(f"    - {f_name}: 纯换行符差异 (Windows CRLF vs Linux LF)。添加 -w 可忽略", Color.YELLOW, use_color))
                        elif dtype == "TRAILING_SPACE_DIFF":
                            print(colorize(f"    - {f_name}: 仅行尾空白差异。添加 -w 可忽略", Color.YELLOW, use_color))
                        elif dtype == "CONTENT_DIFF":
                            print(colorize(f"    - {f_name}: 真实内容不一致 (大小: 本地 {item['local_size']}B vs 线上 {item['remote_size']}B, 本地哈希: {item['local_hash']})", Color.RED, use_color))
                            print(colorize(f"      └─ 诊断: {diag['msg']}", Color.GRAY, use_color))
                            print(colorize(f"      └─ 线上内容: {diag['remote_preview']}", Color.RED, use_color))
                            print(colorize(f"      └─ 本地内容: {diag['local_preview']}", Color.GREEN, use_color))
                        else:
                            print(colorize(f"    - {f_name}: 二进制/未知内容差异", Color.RED, use_color))
                print(colorize("-" * 72, Color.GRAY, use_color))
        else:
            has_diff = True
            print(colorize(f"[! ERR  ] [{prob_id}] 检查出错: {res.get('error')}", Color.MAGENTA, use_color))

    # 汇总表格
    print(colorize("\n=================================== 比对结果汇总 ===================================", Color.BOLD + Color.CYAN, use_color))
    print(f"{'题号':<10} {'用例组数':<10} {'文件数(本地/线上)':<20} {'状态':<12} {'详细说明'}")
    print("-" * 75)
    for res in all_results:
        pid = res["problemId"]
        st = res["status"]
        c_count = f"{res['total_cases']} 组"
        f_counts = f"{res['local_file_count']} / {res['remote_file_count']}"
        if st == "MATCH":
            st_str = colorize("✓ MATCH", Color.GREEN, use_color)
            desc = "完全一致"
            if res.get("newline_diffs") and args.ignore_whitespace:
                desc += " (已容差 CRLF 换行)"
        elif st == "DIFF":
            st_str = colorize("✗ DIFF", Color.RED, use_color)
            desc_items = []
            if res["missing_on_remote"]:
                desc_items.append(f"缺远端文件 {len(res['missing_on_remote'])}")
            if res["missing_on_local"]:
                desc_items.append(f"缺本地文件 {len(res['missing_on_local'])}")
            if res["content_diffs"]:
                desc_items.append(f"差异文件 {len(res['content_diffs'])}")
            desc = ", ".join(desc_items)
        elif st == "ONLY_LOCAL":
            st_str = colorize("⚠ 仅本地", Color.YELLOW, use_color)
            desc = "线上尚未发布此题"
        else:
            st_str = colorize("! 异常", Color.MAGENTA, use_color)
            desc = res.get("error", "未知异常")
        print(f"{pid:<10} {c_count:<10} {f_counts:<20} {st_str:<20} {desc}")
    print("-" * 75)

    if has_diff:
        diff_pids = [r["problemId"] for r in all_results if r.get("status") in ("DIFF", "ONLY_LOCAL")]
        print(colorize("\n[提醒] 发现本地与远端测试数据存在差异或缺失。", Color.YELLOW, use_color))
        if any(r.get("newline_diffs") for r in all_results) and not args.ignore_whitespace:
            print(colorize("提示: 若仅存在 CRLF 换行符差异，可加 -w 参数验证：python diff_testcases_with_oj.py -w", Color.GRAY, use_color))
        if diff_pids:
            clean_ids = " ".join([p[7:] for p in diff_pids])
            print(colorize(f"若确认以本地为准同步更新到线上，可执行覆盖上传命令:", Color.BOLD, use_color))
            print(colorize(f"  python upload_problems_to_oj.py --update -p {clean_ids}\n", Color.BOLD + Color.GREEN, use_color))
        sys.exit(1)
    else:
        print(colorize("\n[完成] 经过核验，所有题目的本地测试数据与 OJ 远端完全一致！\n", Color.BOLD + Color.GREEN, use_color))
        sys.exit(0)


if __name__ == "__main__":
    main()
