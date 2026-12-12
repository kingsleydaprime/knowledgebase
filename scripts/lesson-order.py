"""Check a subject is in strict building order (COURSE-STANDARD, 2026-12-01).

    python3 scripts/lesson-order.py . machine-learning

For one subject: list lessons in path order, and flag
 (A) links in 'Before you start' to a later lesson of the same subject,
 (B) links anywhere in the teaching body (before '## Check your understanding'/'## Related') to later lessons,
 (C) lessons without a **Next:** hand-off."""
import re,sys,pathlib
root=pathlib.Path(sys.argv[1]); subj=sys.argv[2]
files=sorted(p for p in (root/subj).rglob("*.md") if re.match(r"\d{2,3}[a-z]?-",p.parent.name if p.name=="index.md" else p.name) and not any(x in p.parts for x in ("labs","interview","data")))
# leaf lessons only
lessons=[p for p in files if not (p.name=="index.md" and any(re.match(r"\d{2,3}[a-z]?-",c.name) for c in p.parent.iterdir() if c!=p))]
key=lambda p: str(p.relative_to(root)).removesuffix("/index.md").removesuffix(".md")
pos={key(p):i for i,p in enumerate(lessons)}
link=re.compile(r"\[\[("+re.escape(subj)+r"/[^\]|#\\]+)")
for i,p in enumerate(lessons):
    s=p.read_text(); k=key(p)
    bys=re.search(r"## Before you start\n(.*?)\n## ",s,re.S); bys=bys.group(1) if bys else ""
    end=min([s.find(h) for h in ("## Check your understanding","## Before moving on","## Related") if h in s] or [len(s)])
    body=s[:end]
    later_pre=[t for t in link.findall(bys) if pos.get(t.removesuffix("/index"),-1)>i]
    later_body=sorted({t for t in link.findall(body) if pos.get(t.removesuffix("/index"),-1)>i})
    nxt="**Next:**" in s or "**Next**" in s or bool(re.search(r"^status:\s*stub\s*$",s,re.M|re.I))  # stubs have no hand-off yet
    flag=("PRE→LATER " if later_pre else "")+("" if nxt else "NO-NEXT ")
    print(f"{i+1:3d} {k.split('/',1)[1]:70s} {flag}")
    for t in later_pre: print("      prereq uses later:",t.split('/',1)[1])
    for t in later_body:
        if t not in later_pre: print("      body mentions later:",t.split('/',1)[1])
