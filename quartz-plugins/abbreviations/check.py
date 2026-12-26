"""List acronyms and notation used in lessons but missing from glossary.json.

Every acronym needs an entry, because the abbreviations plugin can only explain a term it
knows. Run from the vault root:

    python3 quartz-plugins/abbreviations/check.py                   # every lesson the SWE courses link to
    python3 quartz-plugins/abbreviations/check.py path/to/lesson.md  # specific files

Exits 1 if anything is missing, printing the term and the files that use it.
Code blocks, inline code, links and compiler error codes (E0599, CS8509) are ignored.
"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
GLOSSARY = json.loads((HERE / "glossary.json").read_text())
COURSES = ["learning/swe-101/index.md", "learning/swe-102/index.md", "learning/swe-103/index.md"]

# Upper-case acronyms (SLO, OAuth-style mixed case is not caught) and percentile notation (p99).
TERM = re.compile(r"\b(?:[A-Z][A-Z0-9]{1,6}|p\d{2,3})\b")
ERROR_CODE = re.compile(r"[A-Z]{1,3}\d{3,}")
# One capital and one or two digits is a label in an example (region R1, job J2, day D14, weekend W10), not an acronym.
LABEL = re.compile(r"[A-Z]\d{1,2}")
# Language and standard names that look like acronyms but are names, not abbreviations.
NOT_ACRONYMS = {"ID", "C11", "C17", "C23", "C99", "ASP", "NET", "OK", "II", "NVIDIA",
                "NOT", "ONLY", "ALL", "NO", "AND", "OR", "WILL", "MUST",  # emphasis, not acronyms
                "PWNED",  # slang: the word attackers make a hijacked system say
                "F12", "VS",  # a keyboard key, and the "VS" in the product name "VS Code"
                "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS",  # HTTP method names are words, not abbreviations
                "III",  # the Roman numeral in "Type III error", like II
                "MAX", "MIN",  # the two players in a game tree (and SQL's function names), words not abbreviations
                "ASC", "DESC", "BY", "FOR", "ORDER", "READ",  # SQL words (ORDER BY, FOR UPDATE, READ ONLY), not abbreviations
                # GPSS/H blocks and Arena modules and functions are the languages' own words, not abbreviations
                "GENERATE", "QUEUE", "SEIZE", "DEPART", "ADVANCE", "RELEASE", "TERMINATE", "ENTER", "LEAVE",
                "GATE", "TRANSFER", "TABULATE", "START", "STORAGE", "SIMULATE",
                "CREATE", "DISPOSE", "END",  # END: a network's finish node, like START
                "PROCESS", "DECIDE", "BATCH", "SEPARATE", "ASSIGN", "RECORD",
                "ENTITY", "RESOURCE", "VARIABLE", "EXPO", "UNIF", "NORM", "TRIA", "DISC", "NQ", "MN", "MX",
                # cryptarithm puzzle words (SEND + MORE = MONEY and kin) are the puzzle's words, not abbreviations
                "AB", "APPLE", "BAD", "BAR", "BEER", "BOMB", "CAR", "CURB", "DAM", "EAT", "RAY", "RYE", "THAT",
                "IS", "FULL", "ALLOW", "IN",
                # Redis command names and SQLite keywords/plan words are those languages' own words, like SQL's
                "CONFIG", "MULTI", "EXEC", "WATCH", "EVAL", "MGET", "HGETALL", "DBSIZE", "PONG",
                "BOOLEAN", "INTO", "NORMAL", "NUMERIC", "PASSIVE", "ROWID", "SEARCH", "SHARED", "STRICT", "WITHOUT",
                # Cypher keywords and the PLACED relationship type are Cypher's own words, like SQL's (MATCH ... RETURN; MERGE; DETACH DELETE; SHOW INDEXES; PROFILE)
                "CALL", "DETACH", "INDEXES", "MATCH", "MERGE", "ON", "PLACED", "PROFILE", "RETURN", "SHOW",
                # ordinary words shouted by context, not abbreviations: DISH# single-table key prefixes, the dish JOLLOF, and the WRITTEN-NOT-RUN honesty label
                "DISH", "JOLLOF", "RUN", "WRITTEN",
                # expand-and-contract migration step words, ordinary English shouted as step names (EXPAND, DUAL WRITE, MIGRATE, CONTRACT in a LATER deploy)
                "DUAL", "EXPAND", "LATER", "MIGRATE", "WRITE",
                # NEVER as an ordinary emphatic word in prose (never paste values into SQL), not an abbreviation
                "NEVER",
                # part-of-speech tags that are whole words written in capitals
                "NOUN", "VERB"}  # English/SQl words (IS NULL; VACUUM FULL; ALLOW FILTERING; NOT IN), not acronyms


def lessons_from_courses() -> list[pathlib.Path]:
    paths = []
    for course in COURSES:
        text = pathlib.Path(course).read_text()
        for link in re.findall(r"\[\[([^\]|#]+)", text):
            p = pathlib.Path(link + ".md")
            if p.exists() and not link.startswith(("learning/", "dsa/")) and p not in paths:
                paths.append(p)
                if p.name == "index.md":                     # a lesson folder: include its companions
                    paths += [c for c in sorted(p.parent.glob("*.md")) if c not in paths]
    return paths


def prose(text: str) -> str:
    # code blocks: a fence opens and closes only at the start of a line, so a test string that
    # contains ``` mid-line doesn't end the block early
    text = re.sub(r"^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[ \t]*$", "", text, flags=re.S | re.M)
    text = re.sub(r"``.*?``|`[^`]*`", "", text)          # inline code
    text = re.sub(r"\[\[[^\]]*\]\]", "", text)           # wikilinks
    text = re.sub(r"\]\([^)]*\)", "]", text)             # markdown link targets
    text = re.sub(r"\$\$.*?\$\$", "", text, flags=re.S)  # display maths
    return re.sub(r"\$[^$\n]+\$", "", text)              # inline maths: $\frac{DS}{Q}$ is symbols, not an acronym


def main() -> int:
    files = [pathlib.Path(a) for a in sys.argv[1:]] or lessons_from_courses()
    missing: dict[str, list[str]] = {}
    for f in files:
        for term in set(TERM.findall(prose(f.read_text()))):
            if (term in GLOSSARY or term in NOT_ACRONYMS or ERROR_CODE.fullmatch(term)
                    or LABEL.fullmatch(term)):
                continue
            missing.setdefault(term, []).append(str(f))
    for term, where in sorted(missing.items()):
        print(f"{term}: {', '.join(sorted(where)[:3])}{' …' if len(where) > 3 else ''}")
    print(f"\n{len(files)} files checked, {len(missing)} terms missing from glossary.json")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
