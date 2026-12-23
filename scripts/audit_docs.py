"""Audit release declarations and Git-visible text without logging matched data."""
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
README, SPEC, LICENSE, UNIQUE = (
    "README.md", "GT_SPEC_AND_TASKS.md",
    "LICENSE_AND_PROVENANCE.md", "UNIQUENESS_MANIFEST.md",
)
DOCUMENTS = (README, SPEC, LICENSE, UNIQUE)

# Look for both labelled values and common unlabelled credential formats.
# Scan the auditor itself as well. Do not put sample secrets in this file.
PRIVATE = {
    "email": r"(?<![\w.])[\w.!#$%&'*+/=?^`{|}~-]{1,64}@[\w-]+(?:\.[\w-]+)+",
    "phone": (
        r"(?<![a-z0-9])(?:(?:\+?86[ .-]?)?1[3-9]\d[ .-]?\d{4}[ .-]?\d{4}"
        r"|(?:\+?1[ .-]?)?\(?[2-9]\d{2}\)?[ .-]?[2-9]\d{2}[ .-]?\d{4}"
        r"|\+[1-9](?:[ .()-]*\d){7,14})(?![a-z0-9])"
    ),
    "private path": (
        r"(?:[a-z]:)?[\\/]+(?:users|home|documents and settings)[\\/]+"
        r"|(?:%userprofile%|\$env:userprofile|\$\{?home\}?|~)[\\/]+"
    ),
    "credential": (
        r"(?<![a-z0-9])(?:[a-z0-9]+[_-])*(?:api[ _-]?(?:key|token|secret)|"
        r"(?:access|refresh|auth|session|personal|private|client|secret|id)[ _-]?(?:token|key|secret)|"
        r"token|secret|password|passwd|authorization|密钥|令牌|密码|访问凭证)"
        r"""['"`]?\s*(?:[:=]|=>|\bis\b)\s*['"`]?[^\s,'"\]})`]+"""
        r"|\bbearer\s+[a-z0-9._~+/-]{6,}"
        r"|-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----"
        r"|[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@"
    ),
    "token format": (
        r"(?<![a-z0-9])(?:sk[-_](?:proj-|ant-|live_|test_)?[a-z0-9_-]{12,}"
        r"|gh[pousr]_[a-z0-9_]{12,}|github_pat_[a-z0-9_]{12,}|glpat-[\w-]{12,}"
        r"|xox[baprs]-[\w-]{10,}|(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[\w-]{30,}"
        r"|eyJ[\w-]{6,}\.[\w-]{6,}\.[\w-]{6,})"
    ),
    "private reference": (
        r"(?:工单|订单|派单|任务|项目|客户|合同|需求|委托|招标|投标|交易|报价)"
        r"\s*(?:编号|号码|单号|号|代码|代号|ID|名称|姓名)\s*[:=#-]?\s*[\w-]+"
        r"|(?:工单|订单|派单|客户|甲方|乙方|联系人|雇主|内部编号|接单平台)\s*[:=#]\s*\S+"
        r"|(?:工单|订单|派单)\s*[#-]?\s*[a-z]*[-_]?\d+"
        r"|\b(?:work[ _-]?order|order|ticket|client|contract|job|task|project)"
        r"""[ _-]*(?:id|no\.?|number|ref|name|#)\s*['"]?\s*[:=#-]?\s*['"]?[\w-]+"""
        r"|\b(?:WO|ORD|TICKET|JOB|PO|WORKORDER)[-_#][a-z0-9_-]*\d{3,}"
        r"|\b(?:work[ _-]?order|order|ticket|job)\s*[:=#]\s*\S+"
    ),
    "price": (
        r"(?:报价|报酬|酬金|佣金|稿费|单价|总价|合同金额|成交价|预算|含税价|结算价|"
        r"\b(?:price|budget|quote|cost|payment|payout)\b)"
        r"""[\s'"`]*(?:[:=为]|约|是)?\s*(?:[a-z]{3}|人民币|[¥$€])?\s*\d"""
        r"|[¥$€]\s*\d+(?:[.,]\d+)*|\b(?:CNY|RMB|USD|EUR)\s*\d"
        r"|\d[\d,.]*\s*(?:万元|元(?:/件|/单)?|美元|人民币|美金|USD|CNY|RMB|EUR)"
    ),
}
RULES = {name: re.compile(pattern, re.I) for name, pattern in PRIVATE.items()}


def normalized(text):
    return unicodedata.normalize("NFKC", text).translate(
        dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff")))


def scan(text, label):
    """Only return the category, file identifier and line number."""
    for number, line in enumerate(normalized(text).splitlines(), 1):
        for kind, pattern in RULES.items():
            if pattern.search(line):
                yield f"{label}:{number} [{kind}]"


def git_paths(root, *args):
    raw = subprocess.check_output(["git", "-C", str(root), *args, "-z"],
                                  stderr=subprocess.PIPE)
    return {os.fsdecode(path) for path in raw.split(b"\0") if path}


def read_text(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    if b"\0" in raw:
        raise ValueError("unexpected binary content")
    return raw.decode("utf-8-sig")


def binary_asset(path, head):
    # Do not let an arbitrary extension hide a text file.
    return (
        (path.suffix.lower() == ".blend" and head.startswith((b"BLENDER", b"\x28\xb5\x2f\xfd", b"\x1f\x8b")))
        or (path.suffix.lower() == ".mp4" and head[4:8] == b"ftyp")
        or (path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif"}
            and head.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a")))
    )


def visible_text(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return normalized(text).replace("`", "").replace("**", "").strip()


def task_count(spec):
    """Count distinct numbered tasks with an action, a test and a target."""
    marker = re.compile(
        r"^\s*(?:#{1,6}\s*|[-+*|]\s*)?(?:\d+(?:\.\d+)*[.)、]?\s+)?"
        r"(?:(?:反向)?(?:拆解)?(?:评测)?(?:题目?|任务)|task|question|[qt])"
        r"\s*[-#:]?\s*([0-9]+|[一二三四五六七八九十]+)(?![0-9a-z])", re.I)
    listed = re.compile(r"^\s*(?:#{1,6}\s*|\|\s*)?(\d+)[.、)|]\s*")
    heading = re.compile(r"^#{1,6}\s+")
    tasks = []
    section = False
    for line in spec.splitlines():
        match = marker.match(line) or (listed.match(line) if section else None)
        if match:
            tasks.append((match.group(1), [line[match.end():]]))
        elif heading.match(line):
            section = bool(re.search(r"反向拆解|评测题|拆解任务", line))
            if tasks:
                tasks.append((None, []))
        elif tasks:
            tasks[-1][1].append(line)
    identifiers, bodies = set(), set()
    for key, lines in tasks:
        body = "".join("".join(lines).lower().split())
        if not key or body in bodies:
            continue
        action = re.search(r"恢复|重建|还原|重做|复原|修复|补齐|补全|制作|建模|重构|设计|添加|新增|建立|创建|调整|修改|设置|实现|配置|重设|拆除|替换|拆解|复现|装配|构建|rebuild|restore|create|adjust|repair", body)
        test = re.search(r"验收|验题|验证|校验|检查|检测|断言|判定|指标|标准|通过条件|--check-|assert|verify|check|[=<>≥≤±]", body)
        target = re.search(r"\d|[a-z]+_[a-z]+|bevel|mirror|solidify|boolean|array|无碰撞|零穿模|零缺失|无穿模|封闭|流形", body)
        if action and test and target:
            identifiers.add(str(int(key)) if key.isdecimal() else key)
            bodies.add(body)
    return len(identifiers)


def declarations(docs):
    errors = []
    for name in DOCUMENTS:
        if not docs.get(name):
            errors.append(f"{name} missing, ignored or empty")
    def check(source, label, pattern):
        text = "".join(source.split())
        if source and not re.search(pattern, text, re.I):
            errors.append(f"missing declaration [{label}]")

    # The overview and specification may share the technical disclosures.
    technical = "\n".join(docs.get(n, "") for n in (README, SPEC)).strip()
    check(technical, "Blender 4.5.18 LTS", r"Blender.{0,12}(?<!\d)4\.5\.18LTS")
    check(technical, "native", r"纯原生|纯Blender原生|仅(?:用|使用)原生|全原生|100%原生|nativeonly")
    check(technical, "no paid plugins",
          r"(?:零|0|无|不依赖|未使用|不使用|无需|未引入)(?:任何)?(?:第三方)?(?:商业|付费)(?:插件|扩展)|nopaidadd-?ons")
    check(technical, "no missing files",
          r"(?:零|无|0)(?:外部|外链|资源|文件|外部资源)?(?:失链|缺失|丢失|缺链|断链)|missing_files[=:]+\[\]|(?:无|零)外链|nomissingfiles")
    check(technical, "Pack", r"(?<![a-z])Pack(?:ed)?(?:Resources)?(?![a-z])|打包(?:入|进|到|至)|内嵌至")
    provenance = docs.get(LICENSE, "")
    check(provenance, "original source", r"(?<!非)原创|独立创作|从零(?:建模|设计|创建)|originalwork")
    check(provenance, "no third-party assets",
          r"(?:无|零|0|不含|未使用|未引入|未采用|未包含|没有)(?:任何)?第三方(?:外部)?(?:资产|素材|资源|模型)|第三方(?:资产|资源|素材)(?:BOM)?(?:数量|总计|清单)?[=:为]*(?:无|零|0|空)|nothird-partyassets")
    check(provenance, "written authorization", r"书面授权|书面许可|written(?:authorization|licen[cs]e)")
    for label, pattern in (
        ("AI training", r"(?:AI|人工智能)(?:大)?模型训练"),
        ("internal evaluation", r"内部(?:评测|评估)(?:及|与|和|、|/)?分析"),
        ("adaptation and task creation", r"改编(?:及|与|和|、|/|并|后)?(?:造题|出题|命题)"),
    ):
        check(provenance, label, pattern)
    compact = "".join(provenance.split())
    if re.search(r"(?:禁止|不得|不允许|不包含|不覆盖|拒绝|未获|待补|尚未|未经|不予|不授权|未授权|不含|不包括|不适用)"
                 r"[^。.;!?]{0,16}(?:书面授权|训练|内部评|改编|造题)|"
                 r"(?:书面授权|训练|内部评测分析|改编造题)[^。.;!?]{0,6}(?:除外|未授权|待定|待补|待签署)", compact):
        errors.append(f"{LICENSE} contains a pending or excluded use")
    unique = docs.get(UNIQUE, "")
    check(unique, "independent design", r"独立原创|独立(?:设计|创作|建模)|完全原创|从零原创|independentlycreated")
    check(unique, "series", r"系列|其他(?:GT|方向|项目)|其余(?:GT|方向)|otherGT")
    check(unique, "no shared template",
          r"(?:无|零|未|不|没有|从未).{0,12}(?:共用|复用|套用|沿用|共享).{0,16}(?:模板|底模)|(?:无|零|不存在).{0,6}(?:模板|底模)(?:共用|复用|共享)|nosharedtemplates?")
    if docs.get(SPEC):
        count = task_count(docs[SPEC])
        if count < 4:
            errors.append(f"{SPEC} executable tasks {count}/4 (number, action, test, target)")
    return errors


def audit(root=ROOT):
    paths = git_paths(root, "ls-files", "--cached", "--others", "--exclude-standard")
    # A working copy may already have redacted a value that is still staged.
    changed = git_paths(root, "diff", "--name-only", "--no-ext-diff")
    docs, errors = {}, []
    checked = 0
    for index, name in enumerate(sorted(paths), 1):
        label = f"file #{index}"
        name_errors = list(scan(name, label))
        errors.extend(name_errors)
        if not name_errors and name.isprintable():
            label = name
        path = root / name
        for staged in (False, True) if name in changed else (False,):
            tag = label + (" (index)" if staged else "")
            try:
                if staged:
                    raw = subprocess.check_output(
                        ["git", "-C", str(root), "cat-file", "blob", ":" + name],
                        stderr=subprocess.PIPE)
                    if binary_asset(path, raw[:16]):
                        continue
                else:
                    if path.is_symlink() or not path.resolve().is_relative_to(root):
                        raise ValueError("unresolved source")
                    if not path.exists() and name in changed:
                        continue
                    with path.open("rb") as stream:
                        head = stream.read(16)
                        if binary_asset(path, head):
                            continue
                        raw = head + stream.read()
                text = read_text(raw)
                checked += 1
                errors.extend(scan(text, tag))
                if not staged and name in DOCUMENTS:
                    docs[name] = visible_text(text)
            except (OSError, ValueError, subprocess.CalledProcessError):
                errors.append(f"{tag} could not safely read text")
    print(f"Git text versions checked {checked}, privacy/read errors {len(errors)}")
    return errors + declarations(docs)


def main():
    try:
        errors = audit()
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("FAIL Git inventory unavailable")
        return 1
    for error in errors:
        print("FAIL", error)
    if not errors:
        print("PASS documentation and privacy checks")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
