# shared-drive-permission-cleanup-planner

Plan a cleanup of shared-drive folder permissions: each row gives a folder, its owner, how many users can access it, how long since it was last accessed and whether it holds sensitive data — ARCHIVE when a folder has not been accessed for over 180 days, RESTRICT when a sensitive folder has more than 25 users, REVIEW when a folder has more than 50 users, otherwise OK — with ARCHIVE taking priority over the other verdicts.

Sample input is included (sample.csv with six shared folders, two to archive).

## How to run

```sh
python3 main.py sample.csv
```

## Example output

```
\\files\marketing: ARCHIVE - 45 user(s), last access 210 day(s) ago
\\files\old-projects: ARCHIVE - 30 user(s), last access 400 day(s) ago
\\files\legal: RESTRICT - sensitive folder with 40 user(s)
\\files\public: REVIEW - 120 user(s) with access
\\files\finance: OK - 12 user(s), last access 5 day(s) ago
\\files\hr-private: OK - 8 user(s), last access 2 day(s) ago
2 archive, 1 restrict, 1 review, 2 ok out of 6 folder(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
