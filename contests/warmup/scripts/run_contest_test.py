#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届校赛 6 账号自动化实战评测调度器 (run_contest_test.py)
比赛编号: 1091 | 团队: 1022
比赛时间: 2026-11-07 10:00:00 至 11:00:00 (封榜 10:30:00)
"""

import os
import sys
import time
import datetime
import random
import threading
import json
import requests
from typing import Dict, Any, List, Optional

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

CST = datetime.timezone(datetime.timedelta(hours=8))
BASE_URL = "https://usts.fun"
CONTEST_ID = 1091
GROUP_ID = 1022

PID_MAP = {
    'A': 3567,
    'B': 3553,
    'C': 3554,
    'D': 3555,
    'E': 3556,
    'F': 3557,
    'G': 3558,
    'H': 3559,
    'I': 3560,
    'J': 3561,
    'K': 3566,
    'L': 3568,
    'M': 3580,
}

DEFAULT_ROLES = {
    1: 'Agent 1 [AK大佬]',
    2: 'Agent 2 [罚时狂魔]',
    3: 'Agent 3 [Python同分组A]',
    4: 'Agent 4 [C++同分组B]',
    5: 'Agent 5 [封榜搞事员]',
    6: 'Agent 6 [并发安全与压力]',
}


def load_accounts() -> Dict[int, tuple]:
    """从环境变量加载测试账号（格式：TEST_ACCOUNT_1_USER / TEST_ACCOUNT_1_PASS）。"""
    accounts = {}
    missing = []
    for aid, role in DEFAULT_ROLES.items():
        user = os.getenv(f"TEST_ACCOUNT_{aid}_USER", "").strip()
        pwd = os.getenv(f"TEST_ACCOUNT_{aid}_PASS", "").strip()
        if not user or not pwd:
            missing.append(aid)
        else:
            accounts[aid] = (user, pwd, role)
    if missing:
        raise RuntimeError(
            "缺少测试账号环境变量，请设置 TEST_ACCOUNT_{1..6}_USER 与 TEST_ACCOUNT_{1..6}_PASS"
        )
    return accounts


ACCOUNTS: Dict[int, tuple] = {}

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "contest_test_live.log")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

def log(msg: str):
    now_str = datetime.datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now_str}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

def mutate_code(code: str, language: str, agent_id: int) -> str:
    salt = f"Agent_{agent_id}_{int(time.time()*1000)}_{random.randint(1000, 9999)}"
    padding = "// Padding to ensure code length exceeds HOJ 50 characters requirement\n" if "Python" not in language else "# Padding to ensure code length exceeds HOJ 50 characters requirement\n"
    if "Python" in language:
        return f"{padding}{code}\n# Salt: {salt}\n"
    else:
        return f"{padding}{code}\n// Salt: {salt}\n"

class ContestTester:
    def __init__(self):
        self.sessions: Dict[int, requests.Session] = {}
        self.tokens: Dict[int, str] = {}

    def login_all(self) -> bool:
        log("====== 开始为 6 个测试账号执行鉴权登录 ======")
        success = True
        for aid, (username, password, role) in ACCOUNTS.items():
            s = requests.Session()
            s.headers.update({"User-Agent": f"USTSContestTester-{aid}"})
            try:
                r = s.post(f"{BASE_URL}/api/login", json={"username": username, "password": password}, timeout=10)
                if r.status_code == 200 and r.json().get("status") == 200:
                    token = r.headers.get("Authorization")
                    s.headers.update({"Authorization": token})
                    self.sessions[aid] = s
                    self.tokens[aid] = token
                    log(f"  ✓ {role} ({username}) 登录成功")
                else:
                    log(f"  ✗ {role} ({username}) 登录失败: {r.text[:100]}")
                    success = False
            except Exception as e:
                log(f"  ✗ {role} ({username}) 网络连接异常: {e}")
                success = False
        return success

    def submit(self, aid: int, prob_key: str, code: str, language: str = "C++ 17", desc: str = "") -> Optional[int]:
        s = self.sessions.get(aid)
        if not s:
            log(f"[错误] 未初始化的账号: Agent {aid}")
            return None
        full_code = mutate_code(code, language, aid)
        payload = {
            "pid": prob_key,
            "cid": CONTEST_ID,
            "language": language,
            "code": full_code,
            "isRemote": False
        }
        username = ACCOUNTS[aid][0]
        log(f"  >>> [提交] Agent {aid} ({username}) -> 题 {prob_key} ({language}) | 说明: {desc}")
        try:
            r = s.post(f"{BASE_URL}/api/submit-problem-judge", json=payload, timeout=15)
            if r.status_code == 200:
                res = r.json()
                if res.get("status") == 200:
                    submit_id = res.get("data", {}).get("submitId")
                    log(f"      ✓ 提交成功! Submit ID: {submit_id}")
                    # 异步轮询结果避免阻塞主时间轴
                    threading.Thread(target=self.poll_verdict, args=(aid, submit_id), daemon=True).start()
                    return submit_id
                else:
                    log(f"      ✗ 业务被拒: {res.get('msg')}")
                    return None
            else:
                log(f"      ✗ HTTP 异常: {r.status_code} {r.text[:100]}")
                return None
        except Exception as e:
            log(f"      ✗ 提交网络异常: {e}")
            return None

    def poll_verdict(self, aid: int, submit_id: int, max_wait: int = 40):
        s = self.sessions.get(aid)
        start = time.time()
        status_map = {
            -3: "PE (格式错误)",
            -2: "CE (编译错误)",
            -1: "WA (答案错误)",
            0: "AC (通过)",
            1: "TLE (运行超时)",
            2: "MLE (内存超限)",
            3: "RE (运行错误)",
            4: "SE (系统错误)",
            5: "Pending (等待评测)",
            6: "Compiling (编译中)",
            7: "Judging (评测中)",
        }
        while time.time() - start < max_wait:
            try:
                r = s.get(f"{BASE_URL}/api/get-submission-detail", params={"submitId": submit_id}, timeout=10)
                if r.status_code == 200 and r.json().get("status") == 200:
                    info = r.json().get("data", {}).get("submission", {})
                    st = info.get("status")
                    if st not in (5, 6, 7, 9):
                        verdict_name = status_map.get(st, f"Status_{st}")
                        log(f"      [判题结果] Submit {submit_id} (Agent {aid}) 终态: {verdict_name} (耗时: {info.get('time')}ms, 内存: {info.get('memory')}KB)")
                        return
            except Exception:
                pass
            time.sleep(2)

    def print_rank_summary(self, title="当前比赛排行榜摘要"):
        s = self.sessions.get(1)
        if not s:
            return
        try:
            r = s.post(f"{BASE_URL}/api/get-contest-rank", json={"cid": CONTEST_ID, "currentPage": 1, "limit": 20, "forceRefresh": True}, timeout=15)
            if r.status_code == 200 and r.json().get("status") == 200:
                records = r.json().get("data", {}).get("records", [])
                log(f"\n==================== {title} (共 {len(records)} 名选手) ====================")
                header = f"{'名次':<4} | {'用户名':<12} | {'过题数':<6} | {'总罚时(分)':<10}"
                log(header)
                log("-" * len(header))
                for idx, row in enumerate(records):
                    u = row.get("username", "")
                    score = row.get("score", 0)
                    t_sec = row.get("totalTime", 0)
                    log(f"{idx+1:<4} | {u:<12} | {score:<6} | {t_sec//60:<10}")
                log("========================================================================\n")
        except Exception as e:
            log(f"获取榜单失败: {e}")

def read_code(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def main():
    global ACCOUNTS
    ACCOUNTS = load_accounts()
    tester = ContestTester()
    if not tester.login_all():
        log("[严重错误] 无法完成所有账号登录，中止")
        return

    # 代码库
    code_std = {c: read_code(f"USTS-13{c}/code/std.cpp") for c in "ABCDEFGHIJKLM"}
    code_py_A = "t = int(input())\nh = t // 3600\nm = (t % 3600) // 60\ns = t % 60\nprint(h, m, s)\n"
    code_py_B = "a = list(map(int, input().split()))\na.sort()\nprint(a[1])\n"
    code_ce_A = "#include <iostream>\nint main() { compile error invalid syntax }"

    code_wa_B = read_code("USTS-13B/code/wrong_lexical.cpp")
    code_tle = "#include <bits/stdc++.h>\nint main(){ while(1); }\n"
    code_re = "#include <bits/stdc++.h>\nint main(){ int* p = nullptr; *p = 1; return 0; }\n"
    code_mle = "#include <bits/stdc++.h>\n#include <vector>\nint main(){ std::vector<int> v(300*1024*1024/4); return 0; }\n"

    code_wa_C = read_code("USTS-13C/code/wrong.cpp")
    code_wa_E = read_code("USTS-13E/code/wrong.cpp")

    # 比赛基准时刻: 2026-11-07 10:00:00 CST
    start_dt = datetime.datetime(2026, 11, 7, 10, 0, 0, tzinfo=CST)
    start_ts = start_dt.timestamp()

    # 事件定义列表: (offset_seconds, lambda_fn, desc)
    events = [
        # T+10s: A 题一血并发争夺
        (10, lambda: [
            tester.submit(1, 'A', code_std['A'], "C++ 17", "抢题目 A 一血 (Agent 1)"),
            tester.submit(6, 'A', code_std['A'], "C++ 17", "抢题目 A 一血并发竞争 (Agent 6)")
        ], "开赛 10s: A 题一血并发争夺"),

        # T+120s (10:02): Agent 4 AC A, Agent 2 CE A
        (120, lambda: [
            tester.submit(4, 'A', code_std['A'], "C++ 17", "AC 题目 A (0 错, 罚时 2m)"),
            tester.submit(2, 'A', code_ce_A, "C++ 17", "题目 A 提交 CE (测试免罚时)")
        ], "10:02: Agent 4 AC 题 A，Agent 2 提交 CE"),

        # T+240s (10:04): Agent 1 AC B, Agent 2 AC A
        (240, lambda: [
            tester.submit(1, 'B', code_std['B'], "C++ 17", "AC 题目 B (Agent 1)"),
            tester.submit(2, 'A', code_std['A'], "C++ 17", "AC 题目 A (验证 CE 后 AC，罚时应为 4m)")
        ], "10:04: Agent 1 AC 题 B，Agent 2 AC 题 A"),

        # T+360s (10:06): Agent 3 AC A (Python), Agent 4 WA B
        (360, lambda: [
            tester.submit(3, 'A', code_py_A, "Python3", "AC 题目 A [Python 选手] (0 错, 罚时 6m)"),
            tester.submit(4, 'B', code_wa_B, "C++ 17", "题目 B 提交 WA (产生 1 次错误)")
        ], "10:06: Agent 3 Python AC 题 A，Agent 4 WA 题 B"),

        # T+480s (10:08): Agent 1 AC C, Agent 2 WA B
        (480, lambda: [
            tester.submit(1, 'C', code_std['C'], "C++ 17", "AC 题目 C (Agent 1)"),
            tester.submit(2, 'B', code_wa_B, "C++ 17", "题目 B 提交 WA (错误 1/4)")
        ], "10:08: Agent 1 AC 题 C，Agent 2 WA 题 B"),

        # T+600s (10:10): Agent 2 TLE B, Agent 4 AC B
        (600, lambda: [
            tester.submit(2, 'B', code_tle, "C++ 17", "题目 B 提交 TLE (错误 2/4)"),
            tester.submit(4, 'B', code_std['B'], "C++ 17", "AC 题目 B [C++ 选手] (1 错, 罚时 10+20=30m, 总结 32m)"),
            tester.print_rank_summary("10:10 榜单检查 (Agent 4 过 2 题，总罚时 32m)")
        ], "10:10: Agent 2 TLE 题 B，Agent 4 AC 题 B"),

        # T+720s (10:12): Agent 2 RE B, Agent 5 AC D
        (720, lambda: [
            tester.submit(2, 'B', code_re, "C++ 17", "题目 B 提交 RE (错误 3/4)"),
            tester.submit(5, 'D', code_std['D'], "C++ 17", "AC 题目 D (封榜前锁定 1 题, 罚时 12m)")
        ], "10:12: Agent 2 RE 题 B，Agent 5 AC 题 D"),

        # T+840s (10:14): Agent 2 MLE B, Agent 1 AC D
        (840, lambda: [
            tester.submit(2, 'B', code_mle, "C++ 17", "题目 B 提交 MLE (错误 4/4)"),
            tester.submit(1, 'D', code_std['D'], "C++ 17", "AC 题目 D (Agent 1)")
        ], "10:14: Agent 2 MLE 题 B，Agent 1 AC 题 D"),

        # T+900s (10:15): Agent 6 队列压力测试 (10 线程冲击 G) + Agent 1 提交 E
        (900, lambda: [
            log("  >>> Agent 6 发起 10 线程死循环 TLE 提交冲击评测队列..."),
            [threading.Thread(target=tester.submit, args=(6, 'G', code_tle, "C++ 17", f"队列压力冲击 #{i}"), daemon=True).start() for i in range(10)],
            time.sleep(3),
            tester.submit(1, 'E', code_std['E'], "C++ 17", "拥塞期间提交题目 E (Agent 1，检验排队时间戳)")
        ], "10:15: Agent 6 队列冲击与排队时间基准验证"),

        # T+1080s (10:18): Agent 2 AC B
        (1080, lambda: [
            tester.submit(2, 'B', code_std['B'], "C++ 17", "AC 题目 B (累计 4 错，罚时 18+80=98m)")
        ], "10:18: Agent 2 AC 题 B"),

        # T+1200s (10:20): Agent 5 WA 1 on E
        (1200, lambda: [
            tester.submit(5, 'E', code_wa_E, "C++ 17", "题目 E 提交 WA (封榜前第 1 次错误)")
        ], "10:20: Agent 5 WA 题 E"),

        # T+1320s (10:22): Agent 2 AC 后重复提交 B (2 WA + 1 AC), Agent 1 AC F
        (1320, lambda: [
            tester.submit(2, 'B', code_wa_B, "C++ 17", "题目 B AC 后重复提交 WA 1"),
            tester.submit(2, 'B', code_wa_B, "C++ 17", "题目 B AC 后重复提交 WA 2"),
            tester.submit(2, 'B', code_std['B'], "C++ 17", "题目 B AC 后重复提交 AC"),
            tester.submit(1, 'F', code_std['F'], "C++ 17", "AC 题目 F (Agent 1)")
        ], "10:22: Agent 2 AC 后提交扰动测试，Agent 1 AC 题 F"),

        # T+1440s (10:24): Agent 5 WA 2 on E
        (1440, lambda: [
            tester.submit(5, 'E', code_wa_E, "C++ 17", "题目 E 提交 WA (封榜前第 2 次错误)")
        ], "10:24: Agent 5 WA 2 题 E"),

        # T+1500s (10:25): Agent 2 WA 1 on C
        (1500, lambda: [
            tester.submit(2, 'C', code_wa_C, "C++ 17", "题目 C 提交 WA (未 AC 题罚时隔离测试 1)")
        ], "10:25: Agent 2 WA 题 C"),

        # T+1560s (10:26): Agent 3 Python AC B, Agent 1 AC G
        (1560, lambda: [
            tester.submit(3, 'B', code_py_B, "Python3", "AC 题目 B [Python 选手] (0 错, 罚时 26m, 总结 32m)"),
            tester.submit(1, 'G', code_std['G'], "C++ 17", "AC 题目 G (Agent 1)")
        ], "10:26: Agent 3 Python AC 题 B (达成 2 题 32 分钟同分镜像)"),

        # T+1680s (10:28): Agent 2 继续交 2 次 WA on C, 封榜前榜单检查
        (1680, lambda: [
            tester.submit(2, 'C', code_wa_C, "C++ 17", "题目 C 提交 WA 2"),
            tester.submit(2, 'C', code_wa_C, "C++ 17", "题目 C 提交 WA 3"),
            tester.print_rank_summary("10:28 封榜前最终真实榜单核验")
        ], "10:28: Agent 2 WA 题 C，封榜前总核验"),

        # ==================== 10:30:00 封榜进入后半小时 ====================
        (1800, lambda: [
            log("\n*********************************************************"),
            log("****** 10:30:00 封榜生效！进入最后半小时封榜测试期 ******"),
            log("*********************************************************\n"),
            tester.print_rank_summary("10:30 封榜生效瞬时榜单")
        ], "10:30: 封榜状态触发"),

        # T+1920s (10:32): Agent 5 WA D (已 AC 题), Agent 1 AC H
        (1920, lambda: [
            tester.submit(5, 'D', code_wa_E, "C++ 17", "封榜后对已 AC 题目 D 提交 WA (验证不退化为 ?)"),
            tester.submit(1, 'H', code_std['H'], "C++ 17", "AC 题目 H (Agent 1)")
        ], "10:32: 封榜后已 AC 题退化防御测试"),

        # T+2160s (10:36): Agent 5 WA 3 on E, Agent 1 AC I
        (2160, lambda: [
            tester.submit(5, 'E', code_wa_E, "C++ 17", "封榜后题目 E 提交第 3 次 WA"),
            tester.submit(1, 'I', code_std['I'], "C++ 17", "AC 题目 I (Agent 1)")
        ], "10:36: 封榜后错解累加"),

        # T+2400s (10:40): Agent 5 AC E, Agent 1 AC J
        (2400, lambda: [
            tester.submit(5, 'E', code_std['E'], "C++ 17", "封榜后题目 E 提交 AC (外部应显示 ? 或 2+2, 得分不涨)"),
            tester.submit(1, 'J', code_std['J'], "C++ 17", "AC 题目 J (Agent 1)"),
            tester.print_rank_summary("10:40 封榜期榜单核验 (确认 Agent 5 成绩未变)")
        ], "10:40: 封榜期 AC 掩码与冻结验证"),

        # T+2640s (10:44): Agent 1 AC K
        (2640, lambda: [
            tester.submit(1, 'K', code_std['K'], "C++ 17", "AC 题目 K (Agent 1)")
        ], "10:44: Agent 1 AC 题 K"),

        # T+2880s (10:48): Agent 5 AC F (从未碰过的题), Agent 1 AC L
        (2880, lambda: [
            tester.submit(5, 'F', code_std['F'], "C++ 17", "封榜后全新题目 F 提交 AC (外部应显示 ? 1 try)"),
            tester.submit(1, 'L', code_std['L'], "C++ 17", "AC 题目 L (Agent 1)")
        ], "10:48: 封榜后全新题提交验证"),

        # T+3300s (10:55): Agent 5 WA 2 次 on G, Agent 1 AC M (AK)
        (3300, lambda: [
            tester.submit(5, 'G', code_wa_C, "C++ 17", "封榜后题目 G 提交 WA 1"),
            tester.submit(5, 'G', code_wa_C, "C++ 17", "封榜后题目 G 提交 WA 2"),
            tester.submit(1, 'M', code_std['M'], "C++ 17", "AC 题目 M (Agent 1 AK 达成!)"),
            tester.print_rank_summary("10:55 比赛结束前最终封榜封存榜单")
        ], "10:55: 赛末冲击与 AK 达成"),

        # ==================== 11:00:00 比赛结束 ====================
        (3600, lambda: [
            log("\n*********************************************************"),
            log("****** 11:00:00 比赛正式结束！进入赛后拦截与对账阶段 ******"),
            log("*********************************************************\n")
        ], "11:00: 比赛结束"),

        # T+3605s (11:00:05): Agent 6 赛后提交拦截测试
        (3605, lambda: [
            tester.submit(6, 'A', code_std['A'], "C++ 17", "赛后提交拦截与标记验证")
        ], "11:00:05: 赛后提交拦截测试"),

        # T+3620s (11:00:20): 输出全量最终账单
        (3620, lambda: [
            tester.print_rank_summary("11:00:20 比赛终态官方榜单"),
            log("自动化对战脚本全流程圆满结束！请进入滚榜页面验证解封动画。")
        ], "11:00:20: 最终对账与终态报告")
    ]

    log(f"当前时间: {datetime.datetime.now(CST).strftime('%Y-%m-%d %H:%M:%S')}")
    log("进入主时间轴调度驱动...")

    executed = set()
    while True:
        now_ts = datetime.datetime.now(CST).timestamp()
        offset = now_ts - start_ts

        # 遍历待触发事件
        for idx, (target_offset, fn, desc) in enumerate(events):
            if idx not in executed and offset >= target_offset:
                log(f"\n[触发事件 T+{int(offset)}s] {desc}")
                try:
                    fn()
                except Exception as e:
                    log(f"[执行异常] 事件 {desc} 失败: {e}")
                executed.add(idx)

        if len(executed) == len(events):
            break

        time.sleep(1)

if __name__ == "__main__":
    main()
