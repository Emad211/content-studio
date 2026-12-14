"""Validate every SKILL.md front matter the way strict skill loaders do (strict YAML, name rules) and optionally fix it.
A skill whose description has an unquoted ': ' (or other YAML-breaking text) is DROPPED SILENTLY by strict loaders.

Usage (venv-light has PyYAML):  python tools/check_skills.py [--fix] [--root .claude/skills]
Checks: first line is '---'; YAML parses; name matches ^[a-z0-9]+(-[a-z0-9]+)*$ and equals the folder name; description present.
--fix rewrites a broken/plain description as a double-quoted JSON-safe string (content unchanged).
"""
import argparse, json, os, re, sys
import yaml

ap = argparse.ArgumentParser(); ap.add_argument("--fix", action="store_true"); ap.add_argument("--root", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills"))
a = ap.parse_args()
bad = 0; fixed = 0; total = 0
for d in sorted(os.listdir(a.root)):
    p = os.path.join(a.root, d, "SKILL.md")
    if not os.path.isfile(p): continue
    total += 1
    raw = open(p, encoding="utf-8").read()
    lines = raw.split("\n")
    problems = []
    if lines[0].strip() != "---": problems.append("no front matter on line 1")
    else:
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is None: problems.append("front matter not closed")
        else:
            fm = "\n".join(lines[1:end])
            try:
                meta = yaml.safe_load(fm) or {}
                if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", str(meta.get("name", ""))): problems.append("bad name %r" % meta.get("name"))
                if meta.get("name") != d: problems.append("name != folder (%s)" % d)
                if not str(meta.get("description", "")).strip(): problems.append("no description")
            except yaml.YAMLError as e:
                problems.append("YAML error: " + str(e).split("\n")[0])
                if a.fix:
                    for i in range(1, end):
                        m = re.match(r"^description:\s*(.*)$", lines[i])
                        if m:
                            val = m.group(1).strip()
                            if val[:1] in "\"'": val = val[1:-1]
                            lines[i] = "description: " + json.dumps(val, ensure_ascii=False)
                            open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines)); fixed += 1; problems[-1] += "  -> FIXED"
                            break
    if problems:
        bad += 1; print("%-28s %s" % (d, "; ".join(problems)))
print("%d skills checked, %d with problems, %d fixed" % (total, bad, fixed))
sys.exit(1 if bad and not a.fix else 0)
