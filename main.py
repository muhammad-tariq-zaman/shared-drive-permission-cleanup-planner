"""Plan a cleanup of shared-drive folder permissions.

Usage: python3 main.py sample.csv
CSV columns: folder,owner,users_with_access,last_access_days_ago,
sensitive (yes/no). Verdicts, in priority order: ARCHIVE when a
folder has not been accessed for over 180 days; RESTRICT when a
sensitive folder has more than 25 users; REVIEW when a folder has
more than 50 users; otherwise OK. Results are sorted by verdict,
then by user count, most users first.
"""
import argparse, csv, sys

VERDICT_ORDER = {"ARCHIVE": 0, "RESTRICT": 1, "REVIEW": 2, "OK": 3}

def plan(rows):
    out = []
    skipped = 0
    for row in rows:
        try:
            folder = row["folder"].strip()
            owner = row["owner"].strip()
            users = int(row["users_with_access"])
            last_access = int(row["last_access_days_ago"])
            sensitive = row["sensitive"].strip().lower() == "yes"
            if not folder or users < 0 or last_access < 0:
                raise ValueError("bad folder")
        except (KeyError, AttributeError, ValueError, TypeError):
            skipped += 1
            continue
        if last_access > 180:
            verdict = "ARCHIVE"
            detail = (f"{users} user(s), last access "
                      f"{last_access} day(s) ago")
        elif sensitive and users > 25:
            verdict = "RESTRICT"
            detail = f"sensitive folder with {users} user(s)"
        elif users > 50:
            verdict = "REVIEW"
            detail = f"{users} user(s) with access"
        else:
            verdict = "OK"
            detail = (f"{users} user(s), last access "
                      f"{last_access} day(s) ago")
        out.append({"folder": folder, "owner": owner, "users": users,
                    "verdict": verdict, "detail": detail})
    out.sort(key=lambda f: (VERDICT_ORDER[f["verdict"]], -f["users"]))
    return out, skipped

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    args = parser.parse_args(argv)
    with open(args.path, newline="", encoding="utf-8") as f:
        results, skipped = plan(list(csv.DictReader(f)))
    for r in results:
        print(f"{r['folder']}: {r['verdict']} - {r['detail']}")
    counts = {v: sum(1 for r in results if r["verdict"] == v)
              for v in VERDICT_ORDER}
    print(f"{counts['ARCHIVE']} archive, {counts['RESTRICT']} restrict, "
          f"{counts['REVIEW']} review, {counts['OK']} ok out of "
          f"{len(results)} folder(s).")
    if skipped:
        print(f"Skipped {skipped} invalid row(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
