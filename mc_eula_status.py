"""Report the text state of a Minecraft Java server eula.txt without editing it."""
from __future__ import annotations
import argparse,json,re,sys
from pathlib import Path
from typing import Any
_LINE=re.compile(r"^\s*eula\s*(?:=|:)\s*(.*?)\s*$",re.IGNORECASE)

def inspect(path:str|Path)->dict[str,Any]:
    p=Path(path)
    text=p.read_text(encoding="utf-8-sig")
    entries=[]; malformed=[]
    for number,line in enumerate(text.splitlines(),1):
        stripped=line.lstrip()
        if not stripped or stripped.startswith(("#","!")): continue
        match=_LINE.match(line)
        if match:
            value=match.group(1).strip()
            entries.append({"line":number,"value":value})
        elif re.match(r"^\s*eula\b",line,re.IGNORECASE):
            malformed.append({"line":number,"reason":"eula property must use key=value or key:value"})
    effective=entries[-1]["value"] if entries else None
    recognized=effective.casefold() if effective is not None else None
    if not entries: status="missing"
    elif recognized=="true": status="true"
    elif recognized=="false": status="false"
    else: status="invalid"
    return {"file":str(p),"status":status,"effective_value":effective,"effective_line":entries[-1]["line"] if entries else None,"entry_count":len(entries),"duplicate_entries":max(0,len(entries)-1),"entries":entries,"malformed_lines":malformed,"needs_review":bool(malformed or len(entries)>1 or status in ("missing","invalid"))}

def main(argv:list[str]|None=None)->int:
    p=argparse.ArgumentParser(description="Read eula.txt and report its eula property; never edits it or accepts the EULA.")
    p.add_argument("file",help="path to eula.txt")
    p.add_argument("--format",choices=("text","json"),default="text")
    a=p.parse_args(argv)
    try: result=inspect(a.file)
    except (OSError,UnicodeError) as exc:
        if a.format=="json": print(json.dumps({"file":a.file,"error":str(exc)},ensure_ascii=True,indent=2))
        else: print(f"error: {exc}",file=sys.stderr)
        return 2
    if a.format=="json": print(json.dumps(result,ensure_ascii=True,indent=2))
    else:
        print(f"eula value: {result['status']}")
        if result["effective_line"] is not None: print(f"effective line: {result['effective_line']}")
        if result["duplicate_entries"]: print(f"review: {result['duplicate_entries']} duplicate eula entries; last entry shown")
        for item in result["malformed_lines"]: print(f"review line {item['line']}: {item['reason']}")
        print("This reports file text only; it does not assess or accept the EULA.")
    return 0 if result["status"] in ("true","false") and not result["needs_review"] else 1
if __name__=="__main__": raise SystemExit(main())
