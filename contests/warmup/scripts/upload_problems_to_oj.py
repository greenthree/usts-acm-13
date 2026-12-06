#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届校赛热身赛 本地题目自动化上传 OJ 团队脚本 (upload_problems_to_oj.py)

功能：
1. 登录 OJ（通过环境变量 OJ_USERNAME / OJ_PASSWORD 配置，或 CLI 参数读取）；
2. 获取 Group 1022（团队简称 shortName 为 USTS-13）已有的题目列表；
3. 扫描本地 USTS-13RE* (*为大写英文字母，如 USTS-13REA, USTS-13REB ...) 题目目录；
4. 针对候选题目：
   - 解析 probhub.yaml 获取时间/内存限制、难度(0)与题目名称；
   - 解析 problem.md 提取题面描述、输入描述、输出描述，并规范化提示与样例解释（problem.md 不再包含样例代码块）；
   - 从 USTS-13RE*/data/sample/ 检索并加载全部评测样例（自然序号排序、成对校验、LF 统一），自动构造 OJ 评测样例数据展示；
   - 校验 data.zip 完整平铺归档并上传测试数据包（ACM 赛制无 score 分值）；
   - custom 题目自动加载 C++ Checker 并预编译检验，通过后配置 SPJ；
   - 绑定系统 20 种默认本地评测语言；
   - 调用 POST /api/group/problem 创建团队题目（团队前缀 USTS-13，后台题目ID为去除前缀后的字母后缀，如 REA, REB...）；
5. 支持命令行指定单独或多个题号 (--problem / -p，如 USTS-13REA 或直接指定 REA 或 A)；
6. 支持演练模式 (--dry-run)、覆盖更新模式 (--update) 与存在性检查模式 (--check-only)。
"""

import os
import sys
import re
import glob
import time
import argparse
import datetime
from typing import Optional, Dict, Any, List, Tuple
import requests
import yaml
import copy
import hashlib
import json
import zipfile
from pathlib import Path

# 保证 scripts 路径可导入 automation_common
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from automation_common import (api_data, definitely_rejected, paginated_records, positive_int,
                               compile_oj_checker, judge_extra_files, Journal, run_cli,
                               normalize_problem_id, problem_sort_key)

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

CST = datetime.timezone(datetime.timedelta(hours=8))
BASE_URL = "https://usts.fun"
DEFAULT_GID = 1022
DEFAULT_SHORT_NAME = "USTS-13"
SPJ_LANGUAGE = "C++"

# 自动推断工作区根目录（如果在 scripts/ 目录下则取上一层，否则取当前脚本所在目录）
if os.path.basename(SCRIPT_DIR) == "scripts":
    DEFAULT_WORKSPACE = os.path.dirname(SCRIPT_DIR)
else:
    DEFAULT_WORKSPACE = SCRIPT_DIR

LOG_DIR = os.path.join(DEFAULT_WORKSPACE, "logs")


def log(msg: str):
    now_str = datetime.datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now_str}] {msg}"
    print(line)
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        log_file = os.path.join(LOG_DIR, "problem_upload.log")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def extract_standard_hint(raw_hint: str, raw_examples: str = '') -> str:
    """
    清洗并规范化题目提示 (hint) 字段：
    1. 彻底剔除冗余的样例输入/输出代码块（```text ... ```、**样例输入：**、**样例输出：**、**【样例 X】** 等）；
    2. 将分散或合并的样例解释统一规范提取为标准四级标题格式：
       #### 样例解释 #1：
       <解释内容>
       #### 样例解释 #2：
       <解释内容>
    3. 保留非样例的额外解题提示/说明（如 **【解题提示】** 等）。
    """
    text = raw_hint.strip()
    if not text:
        text = raw_examples.strip()
    if not text:
        return ''

    # 若已是标准 #### 样例解释 #N： 且不包含冗余样例输入输出代码块，直接规范化标题标点即可
    if re.search(r'####\s*样例解释\s*#?\d+[：:]?', text) and '样例输入' not in text and '```text' not in text:
        res = re.sub(r'####\s*样例解释\s*#?(\d+)[：:]?', r'#### 样例解释 #\1：', text)
        return res.strip()

    # 提取非样例专属的解题提示/说明（如 **【解题提示】**）
    extra_notes = ''
    m_extra = re.search(r'((?:\*\*【(?:解题)?提示】\*\*|#{2,4}\s*解题提示)[\s\S]*)', text)
    if m_extra:
        extra_notes = m_extra.group(1).strip()
        text = text[:m_extra.start()].strip()

    explanations: List[Tuple[int, str]] = []

    # 结构 1：集中式列表解释（**样例解释：** 下按 `- **样例 1**：...` 列举）
    idx_exp = text.find('样例解释')
    if idx_exp != -1:
        after_exp = text[idx_exp:]
        bullet_pattern = re.compile(r'^[ \t]*(?:[-*]|\d+\.)\s*\*{0,2}样例\s*(\d+)[：:]?\*{0,2}[：:]?\s*(.*)$', re.MULTILINE)
        bullet_matches = list(bullet_pattern.finditer(after_exp))
        if bullet_matches:
            for i, bm in enumerate(bullet_matches):
                num = int(bm.group(1))
                first_line = bm.group(2).strip()
                start_pos = bm.end()
                end_pos = bullet_matches[i+1].start() if i + 1 < len(bullet_matches) else len(after_exp)
                sub_lines = after_exp[start_pos:end_pos].splitlines()
                item_lines = []
                if first_line:
                    item_lines.append(first_line)
                for sl in sub_lines:
                    if sl.startswith('  '):
                        item_lines.append(sl[2:])
                    else:
                        item_lines.append(sl)
                item_content = '\n'.join(item_lines).strip()
                explanations.append((num, item_content))

    # 结构 2：分块式解释（每个样例各自包含 **【样例 X】** ... **样例解释：**）
    if not explanations:
        sample_pattern = re.compile(r'(?:\*\*【样例\s*|#{2,3}\s*样例\s*)(\d+)(?:】\*{0,2})?')
        sample_chunks = sample_pattern.split(text)
        if len(sample_chunks) > 1:
            for i in range(1, len(sample_chunks), 2):
                num = int(sample_chunks[i])
                chunk = sample_chunks[i+1].strip()
                m_exp = re.search(r'(?:\*\*样例解释[：:]\*\*|样例解释[：:])\s*(.*)', chunk, re.DOTALL)
                if m_exp:
                    exp_text = m_exp.group(1).strip()
                    exp_text = re.split(r'\*\*【', exp_text)[0].strip()
                    exp_text = re.split(r'\n#{2,3}\s+', exp_text)[0].strip()
                    if exp_text:
                        explanations.append((num, exp_text))
        else:
            # 结构 3：单样例未显式编号的解释
            m_exp = re.search(r'(?:\*\*样例解释[：:]\*\*|样例解释[：:])\s*(.*)', text, re.DOTALL)
            if m_exp:
                exp_text = m_exp.group(1).strip()
                exp_text = re.split(r'\*\*【', exp_text)[0].strip()
                exp_text = re.split(r'\n#{2,3}\s+', exp_text)[0].strip()
                if exp_text:
                    explanations.append((1, exp_text))

    # 组装为标准的四级标题格式
    blocks: List[str] = []
    for num, exp_content in sorted(explanations, key=lambda x: x[0]):
        blocks.append(f"#### 样例解释 #{num}：\n{exp_content}")

    if extra_notes:
        blocks.append(extra_notes)

    # 兜底：若未识别出独立样例解释，但原文存在非代码块说明，剔除样例代码块后保留纯提示
    if not blocks:
        cleaned = re.sub(r'```text[\s\S]*?```', '', text)
        cleaned = re.sub(r'\*\*【样例\s*\d+】|\*\*样例输入[：:]\*\*|\*\*样例输出[：:]\*\*', '', cleaned)
        cleaned = re.sub(r'###\s*样例\s*\d+', '', cleaned)
        cleaned = cleaned.strip()
        if cleaned:
            blocks.append(cleaned)

    return '\n\n'.join(blocks).strip()


def parse_problem_md(md_path: str) -> Dict[str, str]:
    """解析 problem.md 的标题与核心章节内容，并清洗规范 hint"""
    if not os.path.exists(md_path):
        return {}

    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    sections: Dict[str, str] = {}
    current_sec = 'header'
    lines: List[str] = []

    for line in content.splitlines():
        m = re.match(r'^(#{1,3})\s+(.*)$', line.strip())
        if m:
            level = len(m.group(1))
            heading = m.group(2).strip()
            if level == 1:
                sections['title'] = heading
                continue

            clean_heading = heading.replace(' ', '')
            matched_key = None
            if any(k in clean_heading for k in ['题面描述', '题目描述']):
                matched_key = 'description'
            elif any(k in clean_heading for k in ['输入描述', '输入格式']):
                matched_key = 'input'
            elif any(k in clean_heading for k in ['输出描述', '输出格式']):
                matched_key = 'output'
            elif clean_heading in ['样例', '样例描述']:
                matched_key = 'examples_sec'
            elif any(k in clean_heading for k in ['提示', '说明']):
                matched_key = 'hint'

            if matched_key:
                if current_sec and lines:
                    sections[current_sec] = '\n'.join(lines).strip()
                current_sec = matched_key
                lines = []
                continue
        lines.append(line)

    if current_sec and lines:
        sections[current_sec] = '\n'.join(lines).strip()

    # 提取与清洗纯净规范的提示内容（杜绝冗余样例塞入 hint）
    raw_hint = sections.get('hint', '')
    raw_examples = sections.get('examples_sec', '')
    sections['hint'] = extract_standard_hint(raw_hint, raw_examples)

    return sections


def natural_sort_key(p: Path) -> List[Any]:
    """提取路径文件名中的数字序列，支持数字与字母混合的自然顺序排序（如 1.in, 2.in, 10.in）"""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', p.stem)]


def load_samples(prob_dir: str) -> List[Tuple[str, str]]:
    """
    从题目目录下的 data/sample/ 检索并加载全部评测样例输入输出（因 problem.md 不再包含样例代码块）。

    规则：
    1. 自动定位 USTS-13*/data/sample/ 目录；
    2. 检索所有 *.in 输入文件，并按照自然序号（1, 2, ..., 10）严格升序排列；
    3. 匹配对应的答案文件（优先 *.ans，兼容 *.out）；
    4. 严格校验输入输出成对性，严禁出现孤立或缺失文件；
    5. 读取输入输出内容，统一规范换行符为 LF ('\n')。
    """
    prob_id = os.path.basename(os.path.abspath(prob_dir))
    sample_dir = Path(prob_dir) / "data" / "sample"
    if not sample_dir.is_dir():
        raise ValueError(f"题目 {prob_id} 未找到样例目录: {sample_dir}")

    inputs = sorted(sample_dir.glob("*.in"), key=natural_sort_key)
    if not inputs:
        raise ValueError(f"题目 {prob_id} 的样例目录为空，未在 {sample_dir} 找到任何 *.in 样例输入文件")

    # 汇总所有输出文件（优先 .ans，兼容 .out）
    ans_map: Dict[str, Path] = {}
    for p in sample_dir.iterdir():
        if p.is_file() and p.suffix in (".ans", ".out"):
            if p.stem not in ans_map or p.suffix == ".ans":
                ans_map[p.stem] = p

    samples: List[Tuple[str, str]] = []
    for in_path in inputs:
        stem = in_path.stem
        ans_path = ans_map.get(stem)
        if ans_path is None or not ans_path.is_file():
            raise ValueError(f"题目 {prob_id} 的样例文件输入输出不成对: {in_path.name} 缺少对应的 {stem}.ans 或 {stem}.out 输出文件")

        in_content = in_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        ans_content = ans_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        samples.append((in_content, ans_content))

    # 检查是否有未匹配输入的孤立输出文件
    orphan_outputs = set(ans_map.keys()) - {p.stem for p in inputs}
    if orphan_outputs:
        raise ValueError(f"题目 {prob_id} 的样例目录存在未匹配输入的孤立输出文件: {', '.join(sorted(orphan_outputs))}")

    return samples


def validate_archive(prob_dir: str):
    """严格校验 data.zip 是否为 sample 与 secret 数据直接平铺的归档"""
    files = {}
    for folder in ("sample", "secret"):
        directory = Path(prob_dir) / "data" / folder
        paths = [path for path in directory.iterdir() if path.suffix in (".in", ".ans")]
        if not paths or {path.stem for path in paths if path.suffix == ".in"} != {path.stem for path in paths if path.suffix == ".ans"}:
            raise ValueError(f"{folder} 数据为空或不成对")
        for path in paths:
            if path.name in files:
                raise ValueError("sample/secret 平铺名称冲突")
            files[path.name] = path.read_bytes()
    
    zip_file = Path(prob_dir) / "data.zip"
    if not zip_file.exists():
        raise ValueError(f"未找到测试数据归档 {zip_file}，请先执行打包命令")
    with zipfile.ZipFile(zip_file) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(files):
            raise ValueError("data.zip 不是完整、无重复的平铺数据归档（不得含子文件夹）")
        for name, content in files.items():
            if archive.read(name) != content:
                raise ValueError(f"data.zip 与当前数据不一致: {name}")


def load_judge_config(config: dict, prob_dir: str):
    """加载并检验评测配置（支持 standard 和 custom SPJ）"""
    judge = config.get("judge")
    if not isinstance(judge, dict) or judge.get("type") not in ("standard", "custom") or judge.get("interactor"):
        raise ValueError("当前上传器仅支持 standard/custom，不支持交互题")
    if judge["type"] == "standard":
        if judge.get("checker"):
            raise ValueError("配置 checker 时必须声明 judge.type: custom")
        return "default", None
    checker = judge.get("checker")
    if not isinstance(checker, str) or not checker.strip():
        raise ValueError("custom 题目必须声明 judge.checker")
    relative = Path(checker)
    code_dir = (Path(prob_dir) / "code").resolve()
    source = (Path(prob_dir) / relative).resolve()
    if relative.is_absolute() or not code_dir.is_relative_to(Path(prob_dir).resolve()) \
            or not source.is_relative_to(code_dir) or source.suffix.lower() != ".cpp":
        raise ValueError("Checker 必须是题目 code/ 内的 C++ .cpp 源文件")
    content = source.read_text(encoding="utf-8")
    if not content.strip() or "\x00" in content:
        raise ValueError("Checker 源码为空或不是有效文本")
    return "spj", content


class ProblemUploader:
    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        self.username = username or os.getenv("OJ_USERNAME")
        self.password = password or os.getenv("OJ_PASSWORD")
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0 (USTS13ProblemUploader/1.0)"})
        self.token: Optional[str] = None
        self.local_languages: List[Dict[str, Any]] = []

    def login(self) -> bool:
        if not self.username or not self.password:
            log("[错误] 必须配置 OJ_USERNAME 和 OJ_PASSWORD 环境变量，或通过参数指定")
            return False
        login_url = f"{BASE_URL}/api/login"
        payload = {"username": self.username, "password": self.password}
        try:
            r = self.session.post(login_url, json=payload, timeout=15)
            if r.status_code == 200:
                res = r.json()
                if res.get("status") == 200:
                    self.token = r.headers.get("Authorization")
                    if not self.token:
                        raise ValueError("登录响应缺少 Authorization")
                    self.session.headers.update({
                        "Authorization": self.token,
                        "Url-Type": "admin"
                    })
                    log(f"管理员账号 [{self.username}] 登录成功！")
                    return True
                else:
                    log(f"登录失败: {res.get('msg')}")
            else:
                log(f"登录 HTTP 状态码异常: {r.status_code}")
        except Exception as e:
            log(f"登录网络异常: {e}")
        return False

    def init_languages(self) -> bool:
        """获取系统语言列表（保留 oj == 'ME' 的本地运行语言）"""
        url = f"{BASE_URL}/api/languages"
        all_langs = api_data(self.session.get(url, timeout=15))
        if not isinstance(all_langs, list) or any(not isinstance(item, dict) for item in all_langs):
            raise ValueError("语言接口响应无效")
        self.local_languages = [item for item in all_langs if item.get("oj") == "ME"]
        if not self.local_languages:
            raise ValueError("没有可用的本地评测语言")
        log(f"成功加载 {len(self.local_languages)} 种本地评测语言")
        return True

    def get_group_short_name(self, gid: int = DEFAULT_GID) -> str:
        """获取团队简称前缀（如 USTS-13）"""
        url = f"{BASE_URL}/api/get-group-detail"
        data = api_data(self.session.get(url, params={"gid": gid}, timeout=15))
        if not isinstance(data, dict) or not isinstance(data.get("shortName"), str) or not data["shortName"]:
            raise ValueError(f"团队 {gid} 详情缺少 shortName")
        return data["shortName"]

    def get_group_problems(self, gid: int = DEFAULT_GID) -> List[Dict[str, Any]]:
        """完整读取团队题目列表；查询失败时中止，不能视为远程题目不存在。"""
        return paginated_records(self.session, f"{BASE_URL}/api/group/get-admin-problem-list", {"gid": gid}, key="problemId")

    def compile_checker(self, code: str, pid: Optional[int] = None, extra_files=None):
        """调用管理员编译接口验证 Checker 语法或绑定编译"""
        compile_oj_checker(self.session, code, pid, extra_files, language=SPJ_LANGUAGE, base_url=BASE_URL, log=log)

    def confirm_checker(self, display_id: str, gid: int, existing_pid: Optional[int], code: str, extra_files=None):
        pid = existing_pid
        if pid is None:
            matches = [item for item in self.get_group_problems(gid) if item.get("problemId") == display_id]
            if len(matches) != 1:
                raise ValueError("创建后无法确认唯一团队题目，Checker 编译尚未完成")
            pid = positive_int(matches[0].get("id"))
        remote = api_data(self.session.get(f"{BASE_URL}/api/group/problem", params={"pid": pid, "gid": gid}, timeout=15))
        if not isinstance(remote, dict) or remote.get("id") != pid or remote.get("gid") != gid \
                or remote.get("problemId") != display_id or remote.get("judgeMode") != "spj" \
                or remote.get("spjCode") != code or remote.get("spjLanguage") != SPJ_LANGUAGE:
            raise ValueError("远程题目或 Checker 读回不符，禁止向其他目标编译")
        if json.loads(remote.get("judgeExtraFile") or "{}") != (extra_files or {}):
            raise ValueError("远程 Checker 附加文件读回不符，停止编译")
        self.compile_checker(code, pid=pid, extra_files=extra_files)
        return pid

    def upload_testcase_zip(self, zip_path: str, gid: int = DEFAULT_GID, max_retries: int = 3) -> Tuple[Optional[str], List[Dict[str, Any]]]:
        """上传测试数据 data.zip 到 OJ 并生成初始测试点结构（ACM 赛制无 score 分值）"""
        url = f"{BASE_URL}/api/file/upload-testcase-zip"
        params = {"gid": gid, "mode": "default"}

        try:
            with open(zip_path, 'rb') as f:
                file_bytes = f.read()
        except Exception as e:
            log(f"读取测试数据包 {zip_path} 失败: {e}")
            return None, []

        file_size_mb = len(file_bytes) / (1024 * 1024)
        filename = os.path.basename(zip_path)

        for attempt in range(1, max_retries + 1):
            try:
                log(f"正在上传测试数据包: {filename} ({file_size_mb:.2f} MB，第 {attempt}/{max_retries} 次尝试)...")
                files = {"file": (filename, file_bytes, "application/zip")}
                r = self.session.post(url, params=params, files=files, timeout=None)
                if r.status_code == 200:
                    res = r.json()
                    if res.get("status") == 200:
                        d = res.get("data", {})
                        file_list_dir = d.get("fileListDir")
                        file_list = d.get("fileList", [])

                        # ACM 赛制：题目类型为 ACM，无测试点得分概念 (score 统一设为 0)
                        count = len(file_list)
                        for i, item in enumerate(file_list):
                            item['score'] = 0
                            if not item.get('output'):
                                item['output'] = '-'
                            item['pid'] = None
                            item['index'] = i + 1

                        log(f"成功上传测试数据包: {filename} (包含 {count} 个测试点，服务端路径: {file_list_dir})")
                        return file_list_dir, file_list
                    else:
                        log(f"测试数据上传失败: {res.get('msg')}")
                else:
                    log(f"测试数据上传 HTTP 异常: {r.status_code}")
            except Exception as e:
                log(f"测试数据上传异常 (第 {attempt}/{max_retries} 次): {e}")

            if attempt < max_retries:
                wait_sec = attempt * 3
                log(f"等待 {wait_sec} 秒后重试上传...")
                time.sleep(wait_sec)

        return None, []

    def upload_single_problem(self, prob_dir: str, gid: int = DEFAULT_GID, short_name: str = DEFAULT_SHORT_NAME,
                              dry_run: bool = False, update: bool = False, existing_pid: Optional[int] = None) -> bool:
        """解析并上传单道校赛题目"""
        display_id = os.path.basename(os.path.abspath(prob_dir))
        yaml_path = os.path.join(prob_dir, "probhub.yaml")
        md_path = os.path.join(prob_dir, "problem.md")
        zip_path = os.path.join(prob_dir, "data.zip")

        try:
            with open(yaml_path, encoding="utf-8") as handle:
                yaml_cfg = yaml.safe_load(handle)
            if not isinstance(yaml_cfg, dict) or yaml_cfg.get("id") != display_id or not yaml_cfg.get("name"):
                raise ValueError("规范源缺少 id/name 或 id 与目录名不一致")
            judge_mode, checker_code = load_judge_config(yaml_cfg, prob_dir)
            if judge_mode == "spj" and not any(language.get("name") == SPJ_LANGUAGE and language.get("isSpj")
                                               for language in self.local_languages):
                raise ValueError("OJ 未启用 C++ 特判编译语言")
            limits = yaml_cfg.get("limits", {})
            if not isinstance(limits, dict) or any(type(limits.get(key)) not in (int, float) or limits[key] <= 0 for key in ("time", "memory")):
                raise ValueError("必须声明有效的 time/memory 限制")
            md_secs = parse_problem_md(md_path)
            if any(not md_secs.get(key) for key in ("title", "description", "input", "output")):
                raise ValueError("题面源文件缺失或必要章节为空")
            if md_secs["title"] != yaml_cfg["name"]:
                raise ValueError(f"题面标题 ({md_secs['title']}) 与 probhub.yaml 声明 ({yaml_cfg['name']}) 不一致")
            validate_archive(prob_dir)
            samples = load_samples(prob_dir)
            log(f"[{display_id}] 从 data/sample/ 成功检索并加载 {len(samples)} 组评测样例")
            remote = None
            extra_files = None
            if existing_pid and update:
                problem = api_data(self.session.get(f"{BASE_URL}/api/group/problem",
                    params={"pid": existing_pid, "gid": gid}, timeout=15))
                if not isinstance(problem, dict) or problem.get("id") != existing_pid or problem.get("gid") != gid or problem.get("problemId") != display_id:
                    raise ValueError("远程详情身份与目标团队题目不符")
                if problem.get("judgeMode") not in ("default", "spj") or problem.get("isRemote") or problem.get("isFileIO"):
                    raise ValueError("远程题目评测模式不兼容，禁止覆盖")
                if problem.get("judgeMode") == "spj" and judge_mode != "spj":
                    raise ValueError("远程题目为 SPJ，禁止用 standard 配置隐式移除 Checker")
                if judge_mode == "spj" and problem.get("judgeExtraFile"):
                    extra_files = judge_extra_files(problem["judgeExtraFile"])
                remote = {"problem": problem}
                for key, endpoint in (("tags", "get-problem-tags"), ("codeTemplates", "get-problem-code-template"),
                                      ("languages", "get-problem-languages")):
                    values = api_data(self.session.get(f"{BASE_URL}/api/{endpoint}", params={"pid": existing_pid}, timeout=15))
                    if not isinstance(values, list) or any(not isinstance(value, dict) for value in values):
                        raise ValueError(f"远程 {key} 响应不完整，禁止覆盖")
                    remote[key] = values
                if not remote["languages"]:
                    raise ValueError("远程语言配置为空，禁止覆盖更新")
        except (OSError, ValueError, yaml.YAMLError, zipfile.BadZipFile, requests.RequestException) as error:
            log(f"[失败] {display_id} 发布前校验失败: {error}")
            return False

        # 3. 确定题目基本信息
        title = yaml_cfg.get("name") or yaml_cfg.get("display_name") or md_secs.get("title") or display_id
        time_limit = int(yaml_cfg.get("limits", {}).get("time", 1) * 1000)
        memory_limit = int(yaml_cfg.get("limits", {}).get("memory", 256))
        stack_limit = int(yaml_cfg.get("limits", {}).get("stack", 128))
        difficulty = yaml_cfg.get("difficulty", 0)  # 校赛题目难度规范默认为 0

        description = md_secs.get("description", "")
        input_desc = md_secs.get("input", "")
        output_desc = md_secs.get("output", "")
        hint = md_secs.get("hint", "")

        # 4. 加载样例数据
        examples_str = "".join([f"<input>{inp}</input><output>{outp}</output>" for inp, outp in samples])

        # 5. 计算去除团队前缀后的题目展示 ID（例如 display_id: USTS-13A, short_name: USTS-13 -> clean_problem_id: A）
        if not short_name or not display_id.startswith(short_name):
            raise ValueError(f"题目编号 [{display_id}] 与团队前缀 [{short_name}] 不一致，禁止生成非预期远程题号")
        clean_problem_id = display_id[len(short_name):]
        if not clean_problem_id:
            raise ValueError(f"题目编号 [{display_id}] 缺少字母后缀")

        action_name = "覆盖更新" if (existing_pid and update) else "新建上传"
        exp_count = len(re.findall(r'#### 样例解释 #\d+：', hint))
        log(f"准备{action_name}题目: [{display_id}] 《{title}》 (后台题号: {clean_problem_id}, 时间: {time_limit}ms, 内存: {memory_limit}MB, 样例数: {len(samples)}, 样例解释数: {exp_count})")

        if dry_run:
            log(f"[Dry-Run] 题目 {display_id} 校验通过，评测模式 {judge_mode}；演练模式跳过编译、数据上传和题目写入")
            return True

        journal = None
        if not (existing_pid and update) or judge_mode == "spj":
            journal = Journal()
            key = journal.key("problem", gid, display_id)
            if not (existing_pid and update) and journal.data.get(key, {}).get("status") in ("pending", "sent"):
                raise ValueError("之前新建请求结果不明且团队未查到题目，请人工核对后处理状态记录")

        if judge_mode == "spj":
            try:
                # 预编译检验
                self.compile_checker(checker_code, extra_files=extra_files)
            except (ValueError, requests.RequestException) as error:
                log(f"[失败] {display_id} Checker 预编译未通过，未上传数据或修改题目: {error}")
                return False

        # 6. 上传 data.zip 测试数据
        upload_dir, file_list = self.upload_testcase_zip(zip_path, gid=gid)
        if not upload_dir or not file_list:
            log(f"[失败] 题目 {display_id} 上传测试数据包失败，终止操作")
            return False

        # 7. 组装提交请求体
        problem_payload = {
            "problem": {
                "id": existing_pid if (existing_pid and update) else None,
                "problemId": clean_problem_id,
                "title": title,
                "author": self.username,
                "type": 0,
                "judgeMode": judge_mode,
                "judgeCaseMode": "default",
                "timeLimit": time_limit,
                "memoryLimit": memory_limit,
                "stackLimit": stack_limit,
                "description": description,
                "input": input_desc,
                "output": output_desc,
                "examples": examples_str,
                "isRemote": False,
                "source": "",  # 来源严格留空
                "difficulty": difficulty,
                "hint": hint,
                "auth": 1,
                "ioScore": 100,
                "codeShare": True,
                "spjCode": checker_code,
                "spjLanguage": SPJ_LANGUAGE if judge_mode == "spj" else None,
                "userExtraFile": None,
                "judgeExtraFile": None,
                "isRemoveEndBlank": True,
                "openCaseResult": True,
                "isUploadCase": True,
                "uploadTestcaseDir": upload_dir,
                "gid": gid,
                "isFileIO": False,
                "ioReadFileName": None,
                "ioWriteFileName": None
            },
            "codeTemplates": [],
            "tags": [],
            "languages": self.local_languages,
            "isUploadTestCase": True,
            "uploadTestcaseDir": upload_dir,
            "judgeMode": judge_mode,
            "samples": file_list,
            "changeJudgeCaseMode": False
        }

        if remote is not None:
            # Preserve all fields outside the source-owned content/limits/testcases.
            merged = copy.deepcopy(remote)
            for key in ("problemId", "title", "timeLimit", "memoryLimit", "description", "input", "output", "examples", "hint", "isUploadCase", "uploadTestcaseDir"):
                merged["problem"][key] = problem_payload["problem"][key]
            for key in ("isUploadTestCase", "uploadTestcaseDir", "samples", "changeJudgeCaseMode"):
                merged[key] = problem_payload[key]
            if judge_mode == "spj":
                for name in ("judgeMode", "spjCode", "spjLanguage"):
                    merged["problem"][name] = problem_payload["problem"][name]
            merged["judgeMode"] = judge_mode
            problem_payload = merged

        if judge_mode == "spj":
            previous = remote["problem"] if remote else {}
            problem_payload["changeModeCode"] = (previous.get("judgeMode") != "spj" or previous.get("spjCode") != checker_code
                                                 or previous.get("spjLanguage") != SPJ_LANGUAGE)

        # 8. 发送请求（新建为 POST，更新为 PUT）
        url = f"{BASE_URL}/api/group/problem"
        if journal is not None:
            journal.record(key, "pending", problem=display_id, judge_mode=judge_mode, phase="publish")
        try:
            if existing_pid and update:
                r = self.session.put(url, json=problem_payload, timeout=60)
            else:
                r = self.session.post(url, json=problem_payload, timeout=60)
            res = r.json()
            if r.status_code == 200 and res.get("status") == 200:
                if judge_mode == "spj":
                    journal.record(key, "pending", problem=display_id, judge_mode="spj", phase="compile",
                                   checker_sha256=hashlib.sha256(checker_code.encode()).hexdigest())
                    pid = self.confirm_checker(display_id, gid, existing_pid, checker_code, extra_files)
                    journal.record(key, "sent", problem=display_id, judge_mode="spj", pid=pid, phase="complete",
                                   checker_sha256=hashlib.sha256(checker_code.encode()).hexdigest())
                elif journal is not None:
                    journal.record(key, "sent", problem=display_id)
                log(f"【成功】题目 [{display_id} - {title}] 已成功{action_name}至团队 {gid}！")
                return True
            else:
                if journal is not None and definitely_rejected(r, res):
                    journal.record(key, "rejected", problem=display_id)
                log(f"【失败】题目 {display_id} {action_name}失败: {res.get('msg')}")
        except Exception as e:
            log(f"【未完成】题目 {display_id} {action_name}失败: {e}")
            if judge_mode == "spj":
                log(f"题目可能已保存；请核对状态后使用 --update --problem {display_id} 完成 Checker 部署")

        return False

    def scan_and_upload(self, workspace: str, gid: int = DEFAULT_GID, specified_problems: Optional[List[str]] = None,
                        dry_run: bool = False, update: bool = False, check_only: bool = False) -> int:
        """扫描本地题目目录并上传至 OJ 团队；检查模式下只返回缺失数量。"""
        short_name = None
        if not check_only:
            short_name = self.get_group_short_name(gid)
            log(f"团队 {gid} 题目短名称前缀为: [{short_name}]")

        # 获取远程已有题目映射 (problemId -> pid)
        group_problems = self.get_group_problems(gid)
        existing_problem_map = {p.get("problemId"): p.get("id") for p in group_problems if p.get("problemId")}
        existing_ids = set(existing_problem_map.keys())
        log(f"团队 {gid} 当前已有 {len(existing_ids)} 道题目: {sorted(list(existing_ids), key=problem_sort_key)}")

        # 扫描本地题目
        target_dirs: List[str] = []
        if specified_problems:
            for sp in specified_problems:
                sp_clean = normalize_problem_id(sp)
                prob_path = os.path.join(workspace, sp_clean)
                if os.path.isdir(prob_path):
                    target_dirs.append(prob_path)
                else:
                    raise ValueError(f"未在本地找到指定的题目目录: {prob_path}")
        else:
            for name in sorted(os.listdir(workspace)):
                if re.fullmatch(r"USTS-13RE[A-Z]+", name) and os.path.isdir(os.path.join(workspace, name)):
                    target_dirs.append(os.path.join(workspace, name))

        target_dirs = sorted(set(target_dirs), key=problem_sort_key)
        log(f"本次扫描范围内共有 {len(target_dirs)} 道本地候选题目: {[os.path.basename(p) for p in target_dirs]}")

        if check_only:
            missing = sorted({os.path.basename(pdir) for pdir in target_dirs} - existing_ids,
                             key=problem_sort_key)
            lines = ["## OJ 题目存在性检查", "",
                     f"已检查团队 {gid} 中的 {len(target_dirs)} 道本地题目。", ""]
            if missing:
                command = f"python scripts/upload_problems_to_oj.py --gid {gid} --problem {' '.join(missing)}"
                lines.extend(["以下题目尚未在 OJ 团队题库中存在，请在本地项目根目录运行上传脚本：", "",
                              *[f"- `{problem_id}`" for problem_id in missing], "",
                              "```text", command, "```"])
                log(f"[提醒] OJ 团队 {gid} 缺少题目: {', '.join(missing)}")
                log(f"请在本地项目根目录运行: {command}")
                if os.getenv("GITHUB_ACTIONS") == "true":
                    print(f"::error title=OJ 题目缺失::请在本地上传以下题目：{', '.join(missing)}。上传命令见任务摘要。")
            else:
                lines.append("检查通过：所选本地题目均已在 OJ 团队题库中存在。")
                log("[检查通过] 所选本地题目均已在 OJ 团队题库中存在")
            summary_path = os.getenv("GITHUB_STEP_SUMMARY")
            if summary_path:
                with open(summary_path, "a", encoding="utf-8") as summary:
                    summary.write("\n".join(lines) + "\n")
            return len(missing)

        uploaded_count = 0
        failures = []
        for pdir in target_dirs:
            display_id = os.path.basename(pdir)
            if display_id in existing_ids and not update:
                if not dry_run:
                    journal = Journal()
                    entry = journal.data.get(journal.key("problem", gid, display_id), {})
                    if entry.get("status") == "pending" and entry.get("judge_mode") == "spj":
                        raise ValueError(f"{display_id} 的 Checker 部署尚未确认成功，请运行 --update --problem {display_id} 完成部署")
                log(f"[跳过] 题目 {display_id} 已在团队 {gid} 中存在，无需重复上传")
                continue

            log(f"\n>>> 开始处理新题目: {display_id}")
            existing_pid = existing_problem_map.get(display_id)
            if display_id in existing_ids and update:
                existing_pid = positive_int(existing_pid)
            ok = self.upload_single_problem(pdir, gid=gid, short_name=short_name, dry_run=dry_run, update=update, existing_pid=existing_pid)
            if ok:
                uploaded_count += 1
            else:
                failures.append(display_id)

        log(f"\n================ 处理完毕 ================")
        log(f"共发现/指定候选题目: {len(target_dirs)} 道，本次成功处理/上传: {uploaded_count} 道\n")
        if failures:
            raise ValueError("以下题目上传失败: " + ", ".join(failures))
        return uploaded_count


def main():
    parser = argparse.ArgumentParser(description="第十三届校赛热身赛 本地题目上传至 OJ 团队脚本")
    default_gid = int(os.getenv("OJ_GID", str(DEFAULT_GID)))

    parser.add_argument("--gid", type=int, default=default_gid, help=f"目标团队编号（默认 {default_gid}）")
    parser.add_argument("--problem", "--problems", "-p", nargs="+", help="手动指定上传的一个或多个题目（如 USTS-13REA 或直接指定 REA 或 A）")
    parser.add_argument("--workspace", type=str, default=DEFAULT_WORKSPACE, help="项目根目录路径")
    parser.add_argument("--dry-run", action="store_true", help="演练模式，仅打印检测流程，不进行真实上传")
    parser.add_argument("--update", action="store_true", help="若题目已存在是否强制覆盖更新")
    parser.add_argument("--check-only", action="store_true", help="仅检查 OJ 是否存在题目，发现缺失时提醒本地上传并返回退出码 2")

    args = parser.parse_args()
    if args.check_only and args.update:
        parser.error("--check-only 不能与 --update 同时使用")
    positive_int(args.gid)
    if not os.getenv("OJ_USERNAME") or not os.getenv("OJ_PASSWORD"):
        log("[错误] 需要设置环境变量 OJ_USERNAME 和 OJ_PASSWORD")
        sys.exit(1)

    uploader = ProblemUploader()
    if not uploader.login():
        sys.exit(1)

    try:
        if not args.check_only and not uploader.init_languages():
            sys.exit(1)
        count = uploader.scan_and_upload(
            workspace=args.workspace,
            gid=args.gid,
            specified_problems=args.problem,
            dry_run=args.dry_run,
            update=args.update,
            check_only=args.check_only
        )
    except (requests.RequestException, ValueError, OSError) as e:
        log(f"[错误] 题目检查或上传未完成: {e}")
        sys.exit(1)
    if args.check_only and count:
        sys.exit(2)


if __name__ == "__main__":
    run_cli(main)
