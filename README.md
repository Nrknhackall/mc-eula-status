# mc-eula-status

Read the `eula` property in a Minecraft Java server `eula.txt` file and report its value, line, duplicates, or malformed entries. The tool only reads the file. It never edits the file, records agreement, or evaluates legal acceptance.

```powershell
py .\mc_eula_status.py C:\minecraft\server\eula.txt
py .\mc_eula_status.py C:\minecraft\server\eula.txt --format json
```

The last matching `eula=` or `eula:` entry is shown as the effective text value; duplicates are flagged for review. Values other than `true` or `false`, duplicate entries, absent entries, and malformed lines require review. Exit codes: `0` a recognized true/false value with no duplicates or malformed eula line, `1` missing/invalid/needs review, `2` file read error.

This utility reports file contents only. It does not determine whether a person has accepted any agreement. Requires Python 3.10+; no dependencies.

Test with:

```powershell
py -m unittest discover -s tests -v
```

MIT License. See [LICENSE](LICENSE).
