#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届校赛热身赛 团队题目自动导入比赛脚本 (import_problems_to_contest.py)

功能：
1. 登录 OJ，连接指定团队（默认 GID: 1022 / USTS-13）；
2. 读取指定比赛详情及当前已有题目（通过 --cid 指定，支持传入 URL）；
3. 扫描团队题库中的 USTS-13RE* 题目（如 USTS-13REA ~ USTS-13REC ...）；
4. 支持按题号指定导入单个/多个题目（-p A 或 -p USTS-13REA），或全量增量自动导入缺失题目；
5. 自动分配或按规则指定比赛内展示题号 (Display ID: A, B, C, ...)；
6. 演练模式 (--dry-run) 与检查模式 (--check)；
7. 导入完成后自动输出比赛当前题目的完整状态汇总表格。
"""

import os
import sys
import re
import argparse
from typing import Optional, Dict, Any, List, Tuple
import requests

# 保证 scripts 路径可导入 automation_common 与 upload_problems_to_oj
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

if os.path.basename(SCRIPT_DIR) == "scripts":
    DEFAULT_WORKSPACE = os.path.dirname(SCRIPT_DIR)
else:
    DEFAULT_WORKSPACE = SCRIPT_DIR

from automation_common import (api_data, normalize_problem_id, problem_sort_key, positive_int)
from upload_problems_to_oj import (ProblemUploader, BASE_URL, DEFAULT_GID, DEFAULT_SHORT_NAME)

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

DEFAULT_CID = 1091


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


def parse_contest_id(raw_input: Any) -> int:
    """从纯数字或比赛 URL 中解析出 Contest ID"""
    s = str(raw_input).strip()
    m = re.search(r'/contest/(\d+)', s)
    if m:
        return int(m.group(1))
    if s.isdigit() and int(s) > 0:
        return int(s)
    raise ValueError(f"无法识别比赛编号 (Contest ID): {raw_input}。支持格式: 1091 或 https://usts.fun/contest/1091")


class ContestImporter:
    def __init__(self, uploader: ProblemUploader, cid: int, gid: int = DEFAULT_GID, use_color: bool = True):
        self.uploader = uploader
        self.cid = cid
        self.gid = gid
        self.use_color = use_color
        self.token = uploader.token
        self.short_name = DEFAULT_SHORT_NAME
        self.contest_info: Dict[str, Any] = {}

    def init_contest_context(self) -> bool:
        """获取比赛基本信息并校验有效性"""
        url = f"{BASE_URL}/api/group/contest"
        try:
            resp = self.uploader.session.get(url, params={"cid": self.cid, "gid": self.gid}, timeout=15)
            data = api_data(resp)
            if not isinstance(data, dict):
                raise ValueError("比赛详情响应格式无效")
            self.contest_info = data
            self.short_name = self.uploader.get_group_short_name(self.gid)
            return True
        except Exception as e:
            print(colorize(f"[错误] 获取比赛 {self.cid} 详情失败: {e}", Color.RED, self.use_color))
            return False

    def get_contest_problems(self) -> Dict[str, Dict[str, Any]]:
        """获取比赛当前已有题目列表 (映射: pid -> 题目详情)"""
        url = f"{BASE_URL}/api/group/get-contest-problem-list"
        resp = self.uploader.session.get(url, params={"cid": self.cid, "gid": self.gid}, timeout=15)
        data = api_data(resp)
        if not isinstance(data, dict):
            raise ValueError("获取比赛题目列表响应无效")
        return data.get("contestProblemMap", {})

    def add_problem_to_contest(self, problem_id: str, display_id: str) -> Tuple[bool, str]:
        """
        调用团队接口向比赛导入题目
        注意：此接口请求头绝不可带有 'Url-Type: admin'，需使用纯团队认证上下文
        """
        url = f"{BASE_URL}/api/group/add-contest-problem-from-group"
        params = {
            "problemId": problem_id,
            "cid": self.cid,
            "displayId": display_id
        }
        # 构造纯净请求头（排除 Url-Type: admin）
        headers = {
            "Authorization": self.token,
            "User-Agent": "Mozilla/5.0 (USTSContestImporter/1.0)"
        }
        try:
            r = requests.post(url, params=params, headers=headers, timeout=15)
            if r.status_code == 200:
                res = r.json()
                if res.get("status") == 200:
                    return True, "导入成功"
                else:
                    return False, res.get("msg", "未知业务错误")
            return False, f"HTTP {r.status_code}: {r.text[:100]}"
        except Exception as e:
            return False, f"网络请求异常: {e}"


def main():
    parser = argparse.ArgumentParser(
        description="第十三届校赛热身赛 团队题目自动导入比赛脚本 (import_problems_to_contest.py)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例用法:
  python import_problems_to_contest.py --cid <CID>            # 自动将团队缺失热身赛题目导入比赛
  python import_problems_to_contest.py --cid <CID> -p REA     # 将 USTS-13REA 导入比赛 (题号 A)
  python import_problems_to_contest.py --cid <CID> -p A       # 支持简写题号
  python import_problems_to_contest.py --cid <CID> -p REA --display-id B # 导入比赛并指定题号为 B
  python import_problems_to_contest.py --cid <CID> --dry-run  # 演练模式：仅打印导入计划，不实际请求
  python import_problems_to_contest.py --cid <CID> --check    # 仅检查比赛已有题目与团队题库对齐状态
"""
    )

    default_gid = int(os.getenv("OJ_GID", str(DEFAULT_GID)))
    default_cid = os.getenv("OJ_CID", str(DEFAULT_CID))

    parser.add_argument("--contest", "--cid", "-c", default=default_cid,
                        help=f"目标比赛编号或 URL（默认: {default_cid}，亦可传 https://usts.fun/contest/1091）")
    parser.add_argument("--gid", type=int, default=default_gid,
                        help=f"源团队编号（默认: {default_gid}）")
    parser.add_argument("--problem", "--problems", "-p", nargs="+",
                        help="手动指定要导入的一个或多个题目（如 L 或 USTS-13L）")
    parser.add_argument("--display-id", type=str, default=None,
                        help="手动指定单题在比赛中的展示题号（如 A、B、C...，仅在导入单题时生效）")
    parser.add_argument("--dry-run", action="store_true",
                        help="演练模式：仅输出待导入题目与题号映射，不进行真实导入")
    parser.add_argument("--check", action="store_true",
                        help="检查模式：仅检查比对当前比赛与团队题库的题目对齐状态")
    parser.add_argument("--color", action="store_true", default=None,
                        help="强制启用彩色输出")
    parser.add_argument("--no-color", action="store_true",
                        help="禁用彩色输出")

    args = parser.parse_args()

    use_color = supports_color()
    if args.no_color:
        use_color = False
    elif args.color:
        use_color = True

    try:
        cid = parse_contest_id(args.contest)
    except ValueError as e:
        print(colorize(f"[错误] {e}", Color.RED, use_color))
        sys.exit(2)

    gid = positive_int(args.gid)

    # 1. 登录 OJ
    uploader = ProblemUploader()
    if not uploader.login():
        print(colorize("[错误] OJ 登录失败，请确认 OJ_USERNAME 与 OJ_PASSWORD 环境变量", Color.RED, use_color))
        sys.exit(2)

    importer = ContestImporter(uploader, cid=cid, gid=gid, use_color=use_color)
    if not importer.init_contest_context():
        sys.exit(2)

    c_info = importer.contest_info
    c_title = c_info.get("title", "未命名比赛")
    print(colorize(f"\n==================== 团队题目导入比赛: 团队 {gid} -> 比赛 {cid} ====================", Color.BOLD + Color.CYAN, use_color))
    print(f"目标比赛: [{cid}] 《{c_title}》 | 团队前缀: [{importer.short_name}] | 演练模式: {args.dry_run}\n")

    # 2. 获取比赛已有题目
    try:
        contest_map = importer.get_contest_problems()
    except Exception as e:
        print(colorize(f"[错误] 拉取比赛题目列表失败: {e}", Color.RED, use_color))
        sys.exit(2)

    existing_pids = {int(k) for k in contest_map.keys()}
    existing_display_ids = {v.get("displayId") for v in contest_map.values() if v.get("displayId")}

    # 3. 获取团队已有题目
    try:
        group_problems = uploader.get_group_problems(gid)
    except Exception as e:
        print(colorize(f"[错误] 拉取团队题目失败: {e}", Color.RED, use_color))
        sys.exit(2)

    # 题目排序与映射
    group_problems = sorted(group_problems, key=lambda p: problem_sort_key(p.get("problemId", "")))
    group_map = {p.get("problemId"): p for p in group_problems if p.get("problemId")}

    print(f"团队 {gid} 当前共有 {len(group_problems)} 道题目")
    print(f"比赛 {cid} 当前已有 {len(contest_map)} 道题目: {sorted(list(existing_display_ids))}\n")

    if args.check:
        print(colorize("================ 比赛题目当前状态核对 ================", Color.BOLD + Color.CYAN, use_color))
        print(f"{'展示题号':<10} {'PID':<8} {'团队题号':<14} {'题目名称'}")
        print("-" * 65)
        for _, v in sorted(contest_map.items(), key=lambda x: natural_sort_key(x[1].get("displayId", ""))):
            pid = v.get("pid")
            disp = v.get("displayId")
            title = v.get("displayTitle")
            t_prob = [p for p in group_problems if p.get("id") == pid]
            g_prob_id = t_prob[0].get("problemId") if t_prob else "-"
            print(f"{disp:<10} {pid:<8} {g_prob_id:<14} {title}")
        print("-" * 65)

        missing_in_contest = [p for p in group_problems if p.get("id") not in existing_pids]
        if missing_in_contest:
            print(colorize(f"\n[提醒] 团队中以下 {len(missing_in_contest)} 道题目尚未加入比赛:", Color.YELLOW, use_color))
            for p in missing_in_contest:
                print(f"  - {p.get('problemId')} 《{p.get('title')}》 (PID: {p.get('id')})")
            print(colorize(f"\n运行以下命令可一键导入缺失题目:", Color.BOLD, use_color))
            print(f"  python import_problems_to_contest.py -c {cid}\n")
        else:
            print(colorize("\n[完成] 团队题库中所有题目均已全部纳入当前比赛！\n", Color.BOLD + Color.GREEN, use_color))
        sys.exit(0)

    # 4. 确定要导入的候选题目
    plan_to_import: List[Tuple[Dict[str, Any], str]] = []

    if args.problem:
        if args.display_id and len(args.problem) > 1:
            print(colorize("[错误] 同时指定多个题目时不能使用 --display-id 参数指定单一题号", Color.RED, use_color))
            sys.exit(2)

        for raw_id in args.problem:
            full_id = normalize_problem_id(raw_id)
            if full_id not in group_map:
                print(colorize(f"[错误] 团队 {gid} 中未找到题目: {full_id}", Color.RED, use_color))
                sys.exit(2)

            p_item = group_map[full_id]
            pid = p_item.get("id")
            if pid in existing_pids:
                curr_disp = [v.get("displayId") for v in contest_map.values() if v.get("pid") == pid][0]
                print(colorize(f"[跳过] 题目 {full_id} (PID: {pid}) 已在比赛中，题号为: {curr_disp}", Color.YELLOW, use_color))
                continue

            # 确定比赛题号 (Display ID)
            if args.display_id:
                disp_id = args.display_id.upper().strip()
            else:
                # 默认优先提取 USTS-13RE 后的字母 (如 USTS-13REA -> A)
                if full_id.startswith("USTS-13RE"):
                    disp_id = full_id[len("USTS-13RE"):]
                elif full_id.startswith(importer.short_name):
                    disp_id = full_id[len(importer.short_name):]
                else:
                    disp_id = full_id

            plan_to_import.append((p_item, disp_id))
    else:
        # 全量模式：导入所有尚未进入比赛的 USTS-13RE* 热身赛题目
        for p_item in group_problems:
            pid = p_item.get("id")
            full_id = p_item.get("problemId") or ""
            if not full_id.startswith("USTS-13RE"):
                continue
            if pid in existing_pids:
                continue

            # 默认取题号后缀 (如 USTS-13REA -> A)
            if full_id.startswith("USTS-13RE"):
                disp_id = full_id[len("USTS-13RE"):]
            elif full_id.startswith(importer.short_name):
                disp_id = full_id[len(importer.short_name):]
            else:
                disp_id = full_id

            plan_to_import.append((p_item, disp_id))

    if not plan_to_import:
        print(colorize("[完成] 没有需要导入的新题目，比赛题库与团队已保持同步！", Color.BOLD + Color.GREEN, use_color))
        sys.exit(0)

    print(colorize(f"本次计划导入 {len(plan_to_import)} 道题目:", Color.BOLD, use_color))
    for p_item, disp_id in plan_to_import:
        print(f"  ▶ [{p_item.get('problemId')}] 《{p_item.get('title')}》 -> 比赛展示题号: [{disp_id}]")
    print()

    if args.dry_run:
        print(colorize("[Dry-Run] 演练模式结束，未向比赛发起实际导入请求。\n", Color.YELLOW, use_color))
        sys.exit(0)

    # 5. 执行导入
    success_count = 0
    fail_count = 0

    for p_item, disp_id in plan_to_import:
        full_id = p_item.get("problemId")
        title = p_item.get("title")

        # 检查 displayId 是否冲突
        if disp_id in existing_display_ids:
            print(colorize(f"[失败] 无法将 {full_id} 导入为题号 {disp_id}：该展示题号已在比赛中被占用！", Color.RED, use_color))
            fail_count += 1
            continue

        print(f"正在导入 [{full_id}] 《{title}》 (题号: {disp_id})... ", end="", flush=True)
        ok, msg = importer.add_problem_to_contest(problem_id=full_id, display_id=disp_id)
        if ok:
            print(colorize(f"[成功] ({msg})", Color.GREEN, use_color))
            existing_display_ids.add(disp_id)
            success_count += 1
        else:
            print(colorize(f"[失败] ({msg})", Color.RED, use_color))
            fail_count += 1

    print(colorize(f"\n================ 导入结果统计 ================", Color.BOLD + Color.CYAN, use_color))
    print(f"成功导入: {success_count} 道 | 失败/跳过: {fail_count} 道\n")

    # 6. 重新拉取最终题单并打印汇总表
    try:
        final_map = importer.get_contest_problems()
        print(colorize(f"比赛 {cid} 《{c_title}》 当前最新完整题单 (共 {len(final_map)} 题):", Color.BOLD, use_color))
        print(f"{'展示题号':<10} {'PID':<8} {'团队题号':<14} {'题目名称'}")
        print("-" * 65)
        for _, v in sorted(final_map.items(), key=lambda x: natural_sort_key(x[1].get("displayId", ""))):
            pid = v.get("pid")
            disp = v.get("displayId")
            title = v.get("displayTitle")
            t_prob = [p for p in group_problems if p.get("id") == pid]
            g_prob_id = t_prob[0].get("problemId") if t_prob else "-"
            print(f"{disp:<10} {pid:<8} {g_prob_id:<14} {title}")
        print("-" * 65 + "\n")
    except Exception:
        pass

    if fail_count > 0:
        sys.exit(1)
    else:
        sys.exit(0)


def natural_sort_key(s: str) -> List[Any]:
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]


if __name__ == "__main__":
    main()
