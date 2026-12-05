# Automated File Integrity Monitoring Using Python

CYB 333 security automation final project.

## Objectives and features
Detect added, deleted and content-modified files by comparing SHA-256 hashes against a trusted JSON baseline. Recursively scan a selected folder, print categorized findings and generate a timestamped JSON report. The tool does not automatically delete or quarantine files.

## Requirements
Python 3.9 or newer, a terminal and read access to the monitored folder. No third-party packages, API keys or network access are required. VS Code is optional.

## Setup and demonstration
Open this project folder in VS Code, then open Terminal > New Terminal. On Windows, run the following commands (use `py` instead of `python` if necessary). Use only the included disposable sample files.

```cmd
python file_integrity_monitor.py init test_files
python file_integrity_monitor.py check test_files
python -m unittest -v
```

The first check should report zero changes. In VS Code Explorer, edit and save `test_files/config.txt`, delete `test_files/remove.txt`, and create `test_files/new.txt` with any sample text. Then run:

```cmd
python file_integrity_monitor.py check test_files
```

Expected: one added, one deleted and one modified file. Open `reports/latest.json` to inspect the report. The exit codes are 0 for no changes or successful initialization, 1 for detected changes, and 2 for an error. A detected change is not proof of an attack.

## Design
`hash_file` hashes files in chunks; `scan` maps relative paths to hashes; `compare` classifies differences; `main` handles command-line arguments, baseline persistence and reporting. Baseline creation refuses to overwrite an existing baseline. To deliberately start over, restore the original sample files and move the old baseline to a safe location before initializing again.

## Security and limitations
Keep baseline and report outside the monitored directory and protect them with access controls. Do not upload real file inventories, reports or credentials. The included `.gitignore` excludes generated default baseline and report files. Symbolic links are skipped; this is a point-in-time scan, not a real-time monitor. It does not detect permission-only changes or establish malicious intent. Scan a stable directory; concurrent changes may produce inconsistent results. The report is overwritten on each check. Schedule scans and protect baseline integrity separately for production use.

## Files
- `file_integrity_monitor.py`: documented main program
- `test_monitor.py`: isolated automated tests
- `test_files/`: disposable demonstration data
- `.gitignore`: exclusions for generated or sensitive files
