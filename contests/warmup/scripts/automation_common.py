"""Shared API validation, process lock and delivery journal for 第十三届校赛热身赛 (USTS-13RE*)."""

import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

import requests

ROOT = Path(__file__).resolve().parents[1]
CST = dt.timezone(dt.timedelta(hours=8))


def api_data(response):
    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict) or body.get("status") != 200 or "data" not in body:
        raise ValueError("OJ API 业务失败或响应格式无效")
    return body["data"]


def definitely_rejected(response, body):
    """An invalid/missing business status on HTTP 200 is still an unknown outcome."""
    rejected = (400, 401, 403, 404, 409, 429)
    return response.status_code in rejected or (
        response.status_code == 200 and isinstance(body, dict) and body.get("status") in rejected)


def judge_extra_files(raw):
    if raw is None or raw == "":
        return None
    if not isinstance(raw, str):
        raise ValueError("Checker 附加文件配置必须为 JSON 文本")
    files = json.loads(raw)
    if not isinstance(files, dict) or any(not name or not isinstance(content, str) for name, content in files.items()):
        raise ValueError("Checker 附加文件配置无效")
    if any(name in ("spj.cpp", "spj.c", "spj") for name in files):
        raise ValueError("附加文件与 OJ Checker 编译文件冲突")
    return files or None


def checker_fingerprint(problem):
    code, language = problem.get("spjCode"), problem.get("spjLanguage")
    if problem.get("judgeMode") != "spj" or not isinstance(code, str) or not code.strip() or language not in ("C", "C++"):
        raise ValueError("Checker 源码、语言或评测模式未就绪")
    values = [code, language, judge_extra_files(problem.get("judgeExtraFile"))]
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def compile_oj_checker(session, code, pid=None, extra_files=None, *, language="C++", base_url="https://usts.fun", log=print):
    """The admin endpoint synchronously relays the actual judge compilation result."""
    log(f"等待 OJ 编译 {language} Checker（PID: {pid if pid else '未绑定，预编译'}）...")
    response = session.post(f"{base_url}/api/admin/problem/compile-spj", json={
        "pid": pid, "code": code, "language": language, "extraFiles": extra_files or None,
    }, timeout=(15, 120))
    response.raise_for_status()
    if response.status_code != 200:
        raise ValueError("编译接口没有返回同步完成的 HTTP 200，停止发布")
    result = response.json()
    if not isinstance(result, dict) or result.get("status") != 200 or "data" not in result:
        message = result.get("msg", "响应格式异常") if isinstance(result, dict) else "响应格式异常"
        raise ValueError(f"Checker 编译失败或无法确认结果: {message}")
    if result["data"] is not None and result["data"] is not True:
        raise ValueError("编译接口未确认同步完成，停止发布")
    log("OJ 已确认 Checker 编译成功")


def paginated_records(session, url, params, key="id", limit=100):
    records, seen, expected_total = [], set(), None
    page = 1
    while True:
        data = api_data(session.get(url, params={**params, "currentPage": page, "limit": limit}, timeout=15))
        if not isinstance(data, dict) or not isinstance(data.get("records"), list):
            raise ValueError("分页响应缺少 records")
        total = data.get("total")
        if type(total) is not int or total < 0 or (expected_total is not None and total != expected_total):
            raise ValueError("分页 total 无效或抓取期间发生变化，请重跑")
        expected_total = total
        for item in data["records"]:
            identity = item.get(key) if isinstance(item, dict) else None
            if identity is None or identity == "" or isinstance(identity, (dict, list, bool)) or identity in seen:
                raise ValueError("分页记录缺少标识或重复")
            seen.add(identity)
            records.append(item)
        if len(records) == total:
            return records
        if not data["records"] or len(records) > total:
            raise ValueError("分页结果不完整")
        page += 1


def positive_int(raw):
    if not str(raw).isdigit() or int(raw) <= 0:
        raise ValueError("ID 必须为正整数")
    return int(raw)


def normalize_problem_id(raw: str) -> str:
    """规范化热身赛题目编号：如 A -> USTS-13REA, REA -> USTS-13REA, usts-13rea -> USTS-13REA"""
    clean = str(raw).strip().upper()
    if clean.startswith("USTS-13RE"):
        full_id = clean
    elif clean.startswith("13RE"):
        full_id = f"USTS-{clean}"
    elif clean.startswith("RE"):
        full_id = f"USTS-13{clean}"
    elif clean.startswith("USTS-13"):
        letter = clean[len("USTS-13"):]
        if letter.startswith("RE"):
            full_id = clean
        else:
            full_id = f"USTS-13RE{letter}"
    else:
        full_id = f"USTS-13RE{clean}"
    if not re.fullmatch(r"USTS-13RE[A-Z]+", full_id):
        raise ValueError(f"无效题目编号: {raw}（必须形如 USTS-13RE*，其中 * 为大写英文字母，如 USTS-13REA）")
    return full_id


def problem_sort_key(prob_id_or_path: str):
    """排序规则：按字母后缀长度（REA 单字母优先），再按字母升序排列"""
    name = os.path.basename(str(prob_id_or_path)).upper()
    m = re.match(r"^USTS-13RE([A-Z]+)$", name)
    if m:
        letter_part = m.group(1)
        return (len(letter_part), letter_part)
    return (999, name)


@contextlib.contextmanager
def automation_lock():
    """OS-owned lock: released even if the process crashes; fail instead of racing."""
    directory = ROOT / ".automation"
    directory.mkdir(exist_ok=True)
    with (directory / "run.lock").open("a+b") as handle:
        if handle.tell() == 0:
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise RuntimeError("另一个自动化进程正在运行，请稍后重试") from error
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


class Journal:
    """Save before a non-idempotent POST. Unknown outcomes must be reconciled."""

    def __init__(self, path=None, *, branch=None, read_only=False):
        self.path = Path(path or os.getenv("AUTOMATION_STATE_PATH", ROOT / ".automation/state.json"))
        self.branch = branch if branch is not None else os.getenv("AUTOMATION_STATE_BRANCH")
        self.read_only = read_only
        self.sha = None
        if self.branch:
            self.repo = os.environ["GITHUB_REPOSITORY"]
            self.headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
            self.url = f"https://api.github.com/repos/{self.repo}/contents/.automation/state.json"
            ref_url = f"https://api.github.com/repos/{self.repo}/git/ref/heads/{self.branch}"
            ref = requests.get(ref_url, headers=self.headers, timeout=15)
            if ref.status_code == 404:
                if read_only:
                    ref.raise_for_status()
                created = requests.post(f"https://api.github.com/repos/{self.repo}/git/refs",
                    headers=self.headers, timeout=15,
                    json={"ref": f"refs/heads/{self.branch}", "sha": os.environ["GITHUB_SHA"]})
                created.raise_for_status()
                initial = requests.put(self.url, headers=self.headers, timeout=15, json={
                    "message": "Initialize automation journal", "branch": self.branch, "content": "e30K"})
                initial.raise_for_status()
            else:
                ref.raise_for_status()
            response = requests.get(self.url, params={"ref": self.branch}, headers=self.headers, timeout=15)
            response.raise_for_status()
            import base64
            body = response.json()
            self.sha = body["sha"]
            self.data = json.loads(base64.b64decode(body["content"]))
        else:
            self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        if not isinstance(self.data, dict):
            raise ValueError("自动化状态文件损坏")
        if any(not isinstance(entry, dict) or entry.get("status") not in ("pending", "sent", "rejected") for entry in self.data.values()):
            raise ValueError("自动化状态条目损坏，禁止重放")

    @staticmethod
    def key(*parts):
        return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()

    def save(self):
        if self.read_only:
            raise RuntimeError("只读状态记录不能写入")
        content = json.dumps(self.data, ensure_ascii=False, indent=2) + "\n"
        if self.branch:
            import base64
            response = requests.put(self.url, headers=self.headers, timeout=15, json={
                "message": "Record automation delivery state", "branch": self.branch, "sha": self.sha,
                "content": base64.b64encode(content.encode()).decode(),
            })
            response.raise_for_status()
            self.sha = response.json()["content"]["sha"]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(dir=self.path.parent)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(name, self.path)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def record(self, key, status, **fields):
        self.data[key] = {"status": status, **fields}
        self.save()


def run_cli(main):
    try:
        with automation_lock():
            main()
    except (ValueError, OSError, RuntimeError, requests.RequestException, KeyError) as error:
        import sys
        print(f"[错误] 自动化未完成: {error}", file=sys.stderr)
        sys.exit(1)
