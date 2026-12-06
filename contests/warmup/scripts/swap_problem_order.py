#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届校赛 本地题目编号快捷交换脚本 (swap_problem_order.py)

功能：
1. 快捷交换两个本地题目的题号/顺序（如：python swap_problem_order.py A B）；
2. 支持全量或局部序列重排（如：python swap_problem_order.py --reorder B A C D ...）；
3. 自动同步更新题目目录、probhub.yaml (id)、meta.json、Solution/ 题解文件名与题解标题；
4. 自动同步更新 .automation/state.json 与 typst-statement 题单索引；
5. 提供详细列表查看 (--list) 与演练模式 (--dry-run)；
6. 自动执行 probhub lint 验证，确保交换后规范源 100% 自洽无误；
7. 可选联动 OJ 比赛（--sync-contest），同步对调线上比赛中的展示题号 (Display ID)。
"""

import os
import sys
import re
import json
import uuid
import time
import glob
import shutil
import argparse
import subprocess
from typing import Optional, Dict, Any, List, Tuple
import yaml

# 保证脚本目录与根目录可被导入
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

if os.path.basename(SCRIPT_DIR) == "scripts":
    DEFAULT_WORKSPACE = os.path.dirname(SCRIPT_DIR)
else:
    DEFAULT_WORKSPACE = SCRIPT_DIR

if DEFAULT_WORKSPACE not in sys.path:
    sys.path.insert(0, DEFAULT_WORKSPACE)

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
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', str(s))]


def problem_sort_key(prob_id_or_path: str):
    name = os.path.basename(str(prob_id_or_path)).upper()
    m = re.match(r"^USTS-13RE([A-Z]+)$", name)
    if m:
        letter_part = m.group(1)
        return (len(letter_part), letter_part)
    return (999, name)


def normalize_input_id(raw: str, known_problems: Optional[Dict[str, Dict[str, Any]]] = None) -> str:
    """
    将用户输入的题号归一化为标准的 USTS-13RE* 形式。
    支持输入：
      - 'A' / 'a' -> 'USTS-13REA'
      - 'REA' / 'rea' -> 'USTS-13REA'
      - 'USTS-13REA' / 'usts-13rea' -> 'USTS-13REA'
      - 题目中文标题（若提供 known_problems） -> 匹配题号
    """
    clean = str(raw).strip()
    if not clean:
        raise ValueError("题目编号不能为空")

    # 如果输入匹配某个题目的中文标题
    if known_problems:
        for pid, pdata in known_problems.items():
            if clean == pdata.get("name") or clean == pdata.get("display_name"):
                return pid

    upper = clean.upper()
    if upper.startswith("USTS-13RE"):
        full_id = upper
    elif upper.startswith("13RE"):
        full_id = f"USTS-{upper}"
    elif upper.startswith("RE"):
        full_id = f"USTS-13{upper}"
    elif upper.startswith("USTS-13"):
        letter = upper[len("USTS-13"):]
        if letter.startswith("RE"):
            full_id = upper
        else:
            full_id = f"USTS-13RE{letter}"
    else:
        full_id = f"USTS-13RE{upper}"

    if not re.fullmatch(r"USTS-13RE[A-Z]+", full_id):
        raise ValueError(f"无法识别的题目编号: '{raw}'。请输入如 'A'、'REA' 或 'USTS-13REA'")
    return full_id


def extract_problem_letter(prob_id: str) -> str:
    m = re.match(r"^USTS-13RE([A-Z]+)$", prob_id)
    if m:
        return m.group(1)
    return prob_id


def get_local_problems(workspace: str = DEFAULT_WORKSPACE) -> Dict[str, Dict[str, Any]]:
    """扫描本地工作区所有 USTS-13RE* 题目目录并收集元数据"""
    problems: Dict[str, Dict[str, Any]] = {}
    if not os.path.exists(workspace):
        return problems

    for entry in sorted(os.listdir(workspace)):
        dir_path = os.path.join(workspace, entry)
        if not (os.path.isdir(dir_path) and re.match(r"^USTS-13RE[A-Z]+$", entry)):
            continue

        prob_id = entry
        yaml_path = os.path.join(dir_path, "probhub.yaml")
        md_path = os.path.join(dir_path, "problem.md")
        meta_path = os.path.join(dir_path, "meta.json")
        sol_path = os.path.join(workspace, "Solution", f"{prob_id}.md")
        zip_path = os.path.join(dir_path, "data.zip")

        name = ""
        judge_type = "standard"
        time_limit = 1.0
        memory_limit = 256

        if os.path.exists(yaml_path):
            try:
                with open(yaml_path, "r", encoding="utf-8") as f:
                    ydata = yaml.safe_load(f)
                    if isinstance(ydata, dict):
                        name = ydata.get("name") or ydata.get("display_name") or ""
                        judge_conf = ydata.get("judge") or {}
                        judge_type = judge_conf.get("type", "standard")
                        limits = ydata.get("limits") or {}
                        time_limit = limits.get("time", 1.0)
                        memory_limit = limits.get("memory", 256)
            except Exception:
                pass

        if not name and os.path.exists(md_path):
            try:
                with open(md_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("# "):
                            name = line[2:].strip()
                            break
            except Exception:
                pass

        sample_cases = len(glob.glob(os.path.join(dir_path, "data", "sample", "*.in")))
        secret_cases = len(glob.glob(os.path.join(dir_path, "data", "secret", "*.in")))

        problems[prob_id] = {
            "id": prob_id,
            "letter": extract_problem_letter(prob_id),
            "dir": dir_path,
            "name": name or "(未命名)",
            "judge_type": judge_type,
            "time_limit": time_limit,
            "memory_limit": memory_limit,
            "sample_cases": sample_cases,
            "secret_cases": secret_cases,
            "has_solution": os.path.exists(sol_path),
            "has_zip": os.path.exists(zip_path),
            "has_meta": os.path.exists(meta_path)
        }

    return dict(sorted(problems.items(), key=lambda item: problem_sort_key(item[0])))


def print_problem_list(problems: Dict[str, Dict[str, Any]], use_color: bool = True):
    """格式化打印当前本地题库列表"""
    print(colorize("\n==================== 本地题库题目列表 (USTS-13) ====================", Color.BOLD + Color.CYAN, use_color))
    header = f"{'序号':<6} {'题号 (ID)':<12} {'题名':<28} {'评测模式':<12} {'时空限制':<14} {'测试点 (样例/隐藏)':<20} {'官方题解':<10} {'data.zip'}"
    print(header)
    print("-" * 115)

    idx = 1
    for pid, p in problems.items():
        sol_text = colorize("已撰写", Color.GREEN, use_color) if p["has_solution"] else colorize("缺失", Color.RED, use_color)
        zip_text = colorize("已归档", Color.GREEN, use_color) if p["has_zip"] else colorize("未打包", Color.YELLOW, use_color)
        judge_style = "SPJ" if p["judge_type"] in ("custom", "spj") else "Standard"
        limits = f"{p['time_limit']}s / {p['memory_limit']}M"
        cases = f"{p['sample_cases']} 组 / {p['secret_cases']} 组"
        print(f"{idx:<6} {pid:<12} {p['name']:<28} {judge_style:<12} {limits:<14} {cases:<20} {sol_text:<19} {zip_text}")
        idx += 1

    print("-" * 115)
    print(f"共发现 {len(problems)} 道题目。\n")


def safe_fs_rename(src: str, dst: str, max_retries: int = 5, delay: float = 0.4):
    """Windows 安全重命名，带轻微重试机制以规避瞬态文件锁定"""
    last_err = None
    for i in range(max_retries):
        try:
            os.rename(src, dst)
            return
        except (PermissionError, OSError) as e:
            last_err = e
            time.sleep(delay)
    raise last_err


def update_probhub_yaml(yaml_path: str, new_id: str):
    """更新 probhub.yaml 中的 id 字段"""
    if not os.path.exists(yaml_path):
        return
    with open(yaml_path, "r", encoding="utf-8") as f:
        content = f.read()
    new_content = re.sub(r"^(id:\s*)\S+", rf"\g<1>{new_id}", content, flags=re.MULTILINE)
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(new_content)


def update_meta_json(meta_path: str, new_id: str):
    """更新 meta.json 中的 id 字段（若存在）"""
    if not os.path.exists(meta_path):
        return
    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["id"] = new_id
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def update_solution_header(content: str, new_id: str) -> str:
    """更新 Solution 题解第一行大标题中的题号"""
    lines = content.splitlines(keepends=True)
    if lines:
        lines[0] = re.sub(r"^#\s*USTS-13(RE)?[A-Z]+", f"# {new_id}", lines[0])
    return "".join(lines)


def update_automation_state(workspace: str, id_mapping: Dict[str, str], gid: int = 1022):
    """同步更新 .automation/state.json 中的 problem 标识与哈希键"""
    state_path = os.path.join(workspace, ".automation", "state.json")
    if not os.path.exists(state_path):
        return
    try:
        from automation_common import Journal, DEFAULT_GID
        gid = gid or DEFAULT_GID
    except Exception:
        Journal = None

    try:
        with open(state_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        new_data = {}
        changed = False
        for k, val in data.items():
            if isinstance(val, dict):
                prob = val.get("problem")
                if prob in id_mapping:
                    new_prob = id_mapping[prob]
                    val["problem"] = new_prob
                    changed = True
                    if Journal is not None:
                        new_key = Journal.key("problem", gid, new_prob)
                        new_data[new_key] = val
                        continue
            new_data[k] = val
        if changed:
            with open(state_path, "w", encoding="utf-8") as f:
                json.dump(new_data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def update_typst_problems_json(workspace: str, id_mapping: Dict[str, str]):
    """同步更新 typst-statement/正式赛/problems.json 中的题目 id 映射"""
    json_path = os.path.join(workspace, "typst-statement", "正式赛", "problems.json")
    if not os.path.exists(json_path):
        return
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            changed = False
            for item in data:
                cur_id = item.get("id")
                if cur_id in id_mapping:
                    item["id"] = id_mapping[cur_id]
                    changed = True
            if changed:
                data.sort(key=lambda x: natural_sort_key(x.get("id", "")))
                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def run_probhub_lint(prob_id: str, workspace: str) -> Tuple[bool, str]:
    """运行 probhub lint 进行规范源检验"""
    try:
        bin_path = shutil.which("probhub") or "probhub"
        cmd = [bin_path, "lint", prob_id]
        res = subprocess.run(
            cmd,
            cwd=workspace,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            shell=(os.name == "nt"),
            timeout=30
        )
        return res.returncode == 0, res.stdout or res.stderr
    except Exception as e:
        return False, str(e)


def sync_contest_display_ids(swap_pairs: List[Tuple[str, str]], cid: int = 1091, gid: int = 1022, use_color: bool = True) -> bool:
    """
    联动 OJ 比赛：同步交换比赛中的展示题号 (Display ID)
    采用三步安全置换避免题号冲突
    """
    try:
        from upload_problems_to_oj import ProblemUploader, BASE_URL
        import requests
    except ImportError:
        print(colorize("[警告] 未找到 upload_problems_to_oj.py 模块，无法联动 OJ 比赛", Color.YELLOW, use_color))
        return False

    print(colorize(f"\n正在连接 OJ 同步比赛 {cid} 的展示题号 (Display ID)...", Color.BOLD + Color.CYAN, use_color))
    uploader = ProblemUploader()
    if not uploader.login():
        print(colorize("[错误] OJ 登录失败，跳过比赛题号联动", Color.RED, use_color))
        return False

    headers = {"Authorization": uploader.token}
    url_list = f"{BASE_URL}/api/group/get-contest-problem-list"
    try:
        r = requests.get(url_list, params={"cid": cid, "gid": gid}, headers=headers, timeout=15)
        res = r.json()
        if res.get("status") != 200:
            print(colorize(f"[错误] 获取比赛题目列表失败: {res.get('msg')}", Color.RED, use_color))
            return False
        cmap = res.get("data", {}).get("contestProblemMap", {})
    except Exception as e:
        print(colorize(f"[错误] 查询比赛题目接口异常: {e}", Color.RED, use_color))
        return False

    disp_to_item = {v.get("displayId"): v for v in cmap.values() if v.get("displayId")}

    for id1, id2 in swap_pairs:
        letter1 = extract_problem_letter(id1)
        letter2 = extract_problem_letter(id2)

        if letter1 not in disp_to_item or letter2 not in disp_to_item:
            print(colorize(f"[跳过] 比赛 {cid} 中未同时包含展示题号 [{letter1}] 与 [{letter2}]", Color.YELLOW, use_color))
            continue

        item1 = dict(disp_to_item[letter1])
        item2 = dict(disp_to_item[letter2])

        temp_id = f"SWAP_TMP_{uuid.uuid4().hex[:6].upper()}"
        put_url = f"{BASE_URL}/api/group/contest-problem"

        print(f"  ▶ 正在同步 OJ 比赛题号: [{letter1}] 《{item1.get('displayTitle')}》 <---> [{letter2}] 《{item2.get('displayTitle')}》")

        # 1. letter1 -> temp
        item1["displayId"] = temp_id
        r1 = requests.put(put_url, json=item1, headers=headers, timeout=15)
        # 2. letter2 -> letter1
        item2["displayId"] = letter1
        r2 = requests.put(put_url, json=item2, headers=headers, timeout=15)
        # 3. temp -> letter2
        item1["displayId"] = letter2
        r3 = requests.put(put_url, json=item1, headers=headers, timeout=15)

        if r1.status_code == 200 and r2.status_code == 200 and r3.status_code == 200:
            print(colorize(f"  [成功] 比赛 {cid} 展示题号已成功对调: {letter1} <-> {letter2}", Color.GREEN, use_color))
            # 更新本地映射缓存
            disp_to_item[letter1] = item2
            disp_to_item[letter2] = item1
        else:
            print(colorize("  [失败] 比赛展示题号更新请求未全部成功", Color.RED, use_color))

    return True


def execute_problem_swap(mapping: Dict[str, str], workspace: str, dry_run: bool = False, skip_lint: bool = False, use_color: bool = True) -> bool:
    """
    核心执行器：根据映射字典 {old_id: new_id} 安全原子化置换题目编号
    """
    # 过滤未发生变化的项
    effective_mapping = {old: new for old, new in mapping.items() if old != new}
    if not effective_mapping:
        print(colorize("\n[提示] 目标顺序与当前题目编号完全一致，无需任何变更。\n", Color.YELLOW, use_color))
        return True

    all_local = get_local_problems(workspace)

    # 校验所有 old_id 与 new_id 的有效性
    for old_id, new_id in effective_mapping.items():
        if old_id not in all_local:
            print(colorize(f"[错误] 本地不存在待置换题目: {old_id}", Color.RED, use_color))
            return False

    print(colorize("\n==================== 题目编号置换方案 ====================", Color.BOLD + Color.CYAN, use_color))
    for old_id, new_id in effective_mapping.items():
        old_title = all_local[old_id]["name"]
        print(f"  ▶ {colorize(old_id, Color.BOLD, use_color)} 《{old_title}》  --->  {colorize(new_id, Color.BOLD + Color.GREEN, use_color)}")

    print(f"\n受影响题目数量: {len(effective_mapping)} 道")

    if dry_run:
        print(colorize("\n[Dry-Run 演练模式] 已生成置换方案，未向磁盘写入任何更改。\n", Color.BOLD + Color.YELLOW, use_color))
        return True

    # 1. 预先读取并准备 Solution 题解文件的新内容
    solution_dir = os.path.join(workspace, "Solution")
    new_solution_contents: Dict[str, str] = {}
    for old_id, new_id in effective_mapping.items():
        sol_file = os.path.join(solution_dir, f"{old_id}.md")
        if os.path.exists(sol_file):
            try:
                with open(sol_file, "r", encoding="utf-8") as f:
                    orig_content = f.read()
                new_solution_contents[new_id] = update_solution_header(orig_content, new_id)
            except Exception as e:
                print(colorize(f"[错误] 读取题解文件 {sol_file} 失败: {e}", Color.RED, use_color))
                return False

    # 2. 阶段一：将所有受影响的题目目录重命名到唯一的临时中转目录
    session_id = uuid.uuid4().hex[:6]
    staged_dirs: List[Tuple[str, str, str]] = []  # (temp_path, new_id, old_id)
    rolled_back = False

    try:
        for old_id, new_id in effective_mapping.items():
            old_path = os.path.join(workspace, old_id)
            temp_name = f"_swap_tmp_{session_id}_{old_id}"
            temp_path = os.path.join(workspace, temp_name)
            safe_fs_rename(old_path, temp_path)
            staged_dirs.append((temp_path, new_id, old_id))
    except Exception as e:
        print(colorize(f"[异常] 暂存题目目录时出错: {e}，正在回滚...", Color.RED, use_color))
        # 回滚已移动的目录
        for tpath, _, orig_id in staged_dirs:
            orig_path = os.path.join(workspace, orig_id)
            try:
                safe_fs_rename(tpath, orig_path)
            except Exception:
                pass
        return False

    # 3. 阶段二：将中转目录重命名为目标题号目录
    committed_new_dirs: List[str] = []
    try:
        for temp_path, new_id, old_id in staged_dirs:
            target_path = os.path.join(workspace, new_id)
            safe_fs_rename(temp_path, target_path)
            committed_new_dirs.append(new_id)
    except Exception as e:
        print(colorize(f"[严重错误] 移动至目标题号目录时出错: {e}", Color.RED, use_color))
        return False

    # 4. 阶段三：更新各题目录内的 probhub.yaml 与 meta.json
    for new_id in committed_new_dirs:
        target_dir = os.path.join(workspace, new_id)
        yaml_file = os.path.join(target_dir, "probhub.yaml")
        meta_file = os.path.join(target_dir, "meta.json")

        update_probhub_yaml(yaml_file, new_id)
        update_meta_json(meta_file, new_id)

    # 5. 阶段四：写入新的 Solution 题解文件
    for new_id, content in new_solution_contents.items():
        target_sol = os.path.join(solution_dir, f"{new_id}.md")
        try:
            with open(target_sol, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception as e:
            print(colorize(f"[警告] 写入题解文件 {target_sol} 失败: {e}", Color.YELLOW, use_color))

    # 6. 阶段五：同步更新全局状态文件
    update_automation_state(workspace, effective_mapping)
    update_typst_problems_json(workspace, effective_mapping)

    print(colorize("\n[成功] 本地题目目录、配置文件及官方题解已全部重排就绪！", Color.BOLD + Color.GREEN, use_color))

    # 7. 阶段六：运行 probhub lint 验证
    if not skip_lint:
        print(colorize("\n正在运行 probhub lint 检验置换后题目的自洽性...", Color.BOLD, use_color))
        lint_all_ok = True
        for new_id in committed_new_dirs:
            ok, output = run_probhub_lint(new_id, workspace)
            if ok:
                print(f"  ✔ {new_id}: " + colorize("LINT PASSED", Color.GREEN, use_color))
            else:
                lint_all_ok = False
                print(f"  ✖ {new_id}: " + colorize("LINT FAILED", Color.RED, use_color))
                print(f"    {output.strip()[:200]}")

        if lint_all_ok:
            print(colorize("全部受影响题目规范检查 100% 通过！", Color.BOLD + Color.GREEN, use_color))
        else:
            print(colorize("[提醒] 部分题目 lint 报告警告/错误，请使用 probhub lint <ID> 进一步核对。", Color.YELLOW, use_color))

    return True


def main():
    parser = argparse.ArgumentParser(
        description="第十三届校赛热身赛 本地题目编号快捷交换脚本 (swap_problem_order.py)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例用法:
  python swap_problem_order.py --list                         # 查看当前本地题库题号与题名列表
  python swap_problem_order.py REA REB                        # 两两互换: 将题目 REA 与题目 REB 的题号互换
  python swap_problem_order.py A B                            # 也支持简写题号
  python swap_problem_order.py USTS-13REA USTS-13REB          # 支持完整题号形式
  python swap_problem_order.py REA REB --dry-run              # 演练预览: 查看置换计划，不写入磁盘
  python swap_problem_order.py --reorder B A C                # 全量重排: 按给出的新顺序重新指派题号
  python swap_problem_order.py REA REB --sync-contest -c <CID># 指定比赛编号进行联动同步
"""
    )

    parser.add_argument("problems", nargs="*", default=[],
                        help="待交换的题目编号（例如: A B 或 USTS-13A USTS-13B）")
    parser.add_argument("--list", "-l", action="store_true",
                        help="仅打印当前本地题库所有题目的编号与概要列表")
    parser.add_argument("--reorder", "-r", nargs="+", default=None,
                        help="按新顺序重排题目序列（输入期望排在 A, B, C... 位置的当前题号）")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="演练模式：仅打印置换方案与受影响文件，不进行实际磁盘操作")
    parser.add_argument("--no-lint", action="store_true",
                        help="跳过置换后的 probhub lint 验证")
    parser.add_argument("--sync-contest", "--sync-oj", action="store_true",
                        help="联动同步 OJ 比赛中的展示题号 (Display ID)")
    parser.add_argument("--contest", "--cid", "-c", type=int, default=1091,
                        help="联动的 OJ 比赛编号 (默认: 1091)")
    parser.add_argument("--gid", type=int, default=1022,
                        help="源团队编号 (默认: 1022)")
    parser.add_argument("--workspace", "-w", default=DEFAULT_WORKSPACE,
                        help=f"题库工作区根目录 (默认: {DEFAULT_WORKSPACE})")
    parser.add_argument("--color", action="store_true", default=None,
                        help="强制启用彩色终端输出")
    parser.add_argument("--no-color", action="store_true",
                        help="禁用彩色输出")

    args = parser.parse_args()

    use_color = supports_color()
    if args.no_color:
        use_color = False
    elif args.color:
        use_color = True

    workspace = os.path.abspath(args.workspace)
    local_problems = get_local_problems(workspace)

    if not local_problems:
        print(colorize(f"[错误] 在工作区 '{workspace}' 中未发现任何 USTS-13RE* 题目目录", Color.RED, use_color))
        sys.exit(1)

    # 1. 列表模式
    if args.list or (not args.problems and args.reorder is None):
        print_problem_list(local_problems, use_color=use_color)
        if not args.list and not args.problems and args.reorder is None:
            print("提示: 运行 'python swap_problem_order.py A B' 可快速交换题目题号。")
            print("      运行 'python swap_problem_order.py --help' 查看更多使用示例。")
        sys.exit(0)

    # 2. 解析置换映射
    mapping: Dict[str, str] = {}
    swap_pairs_for_contest: List[Tuple[str, str]] = []

    if args.reorder is not None:
        # 重排模式
        new_order_raw = args.reorder
        if len(new_order_raw) > len(local_problems):
            print(colorize(f"[错误] 重排序列长度 ({len(new_order_raw)}) 超过了本地题目总数 ({len(local_problems)})", Color.RED, use_color))
            sys.exit(2)

        # 归一化输入
        new_order_normalized = []
        for r in new_order_raw:
            try:
                norm = normalize_input_id(r, local_problems)
                new_order_normalized.append(norm)
            except ValueError as e:
                print(colorize(f"[错误] {e}", Color.RED, use_color))
                sys.exit(2)

        if len(new_order_normalized) != len(set(new_order_normalized)):
            print(colorize("[错误] 重排序列中存在重复题目编号！", Color.RED, use_color))
            sys.exit(2)

        # 目标题号字母表
        all_pids_sorted = list(local_problems.keys())
        for idx, src_pid in enumerate(new_order_normalized):
            tgt_pid = all_pids_sorted[idx]
            mapping[src_pid] = tgt_pid

    elif len(args.problems) == 2:
        # 两两互换模式
        try:
            id1 = normalize_input_id(args.problems[0], local_problems)
            id2 = normalize_input_id(args.problems[1], local_problems)
        except ValueError as e:
            print(colorize(f"[错误] {e}", Color.RED, use_color))
            sys.exit(2)

        if id1 == id2:
            print(colorize(f"[提示] 输入的两个题号相同 ({id1})，无需进行任何交换。", Color.YELLOW, use_color))
            sys.exit(0)

        mapping[id1] = id2
        mapping[id2] = id1
        swap_pairs_for_contest.append((id1, id2))

    else:
        print(colorize("[错误] 参数不正确：两两互换请输入恰好两个题目编号（如: python swap_problem_order.py A B）；", Color.RED, use_color))
        print("       多题重排请使用: python swap_problem_order.py --reorder B A C D ...")
        sys.exit(2)

    # 3. 执行本地置换
    ok = execute_problem_swap(
        mapping=mapping,
        workspace=workspace,
        dry_run=args.dry_run,
        skip_lint=args.no_lint,
        use_color=use_color
    )

    if not ok:
        sys.exit(1)

    # 4. 可选：联动 OJ 比赛同步
    if args.sync_contest and not args.dry_run:
        if swap_pairs_for_contest:
            sync_contest_display_ids(
                swap_pairs=swap_pairs_for_contest,
                cid=args.contest,
                gid=args.gid,
                use_color=use_color
            )
        else:
            print(colorize("[提示] 批量重排暂不支持自动推断两两比赛交互，建议重排后在 OJ 比赛管理页面确认。", Color.YELLOW, use_color))

    # 5. 提示后续更新建议
    if not args.dry_run:
        print(colorize("\n[提示与建议]", Color.BOLD + Color.CYAN, use_color))
        print("  1. 若已将原题目上传至 OJ 团队题库，本地题号交换后如需同步更新 OJ 团队题库内容，可运行:")
        affected = [old for old, new in mapping.items() if old != new]
        letters = " ".join([extract_problem_letter(pid) for pid in affected])
        print(f"     python upload_problems_to_oj.py -p {letters} --force")
        print("  2. 若已将题目加入比赛，亦可随时使用 --sync-contest 保持线上比赛题号同步。")
        print()


if __name__ == "__main__":
    main()
