## Submission — Group 12

**Module:** Network and System Security
**Assessment:** System Evaluation and Report Writing
**Topic:** Analysis and demonstration of common password cracking security tools
**Presentation slot:** Thursday, 10 December 2026, 15:55–17:35

### Group members

| Name | Student ID |
| --- | --- |
| Lu Jiaxu | W20109906 |
| Tang Yuanzhi | W20109916 |

### Delivered files

- `report/Password_Cracking_Tools_Report.docx` — full report (cover page, table of contents, introduction, theory, practical work, discussion, contributions, references)
- `report/Password_Cracking_Tools_Report.pdf` — PDF copy of the report
- `slides/Password_Cracking_Tools_Presentation.pptx` — 6-slide class presentation
- `code/` — hash generator, local demo HTTP server, end-to-end demonstration script, screenshot renderer, report and slide builders
- `data/` — test hash samples, dictionary, username list and generated wordlist
- `evidence/logs/` — raw command output for every demonstrated tool
- `evidence/screenshots/` — terminal screenshots used in the report
- `evidence/hashcat_*.pot` — Hashcat potfiles with cracked hash:password pairs

### Tools demonstrated

- hashID 3.1.4 — hash algorithm identification
- Crunch 3.6 — candidate password generation
- John the Ripper 1.9.0 — offline dictionary attack on a sha512crypt shadow file
- Hashcat 6.2.6 — dictionary attacks on MD5, SHA-1 and SHA-256; mask attack on NTLM
- THC-Hydra 9.5 — online dictionary attack against a local HTTP Basic Auth service

### Results

Seven of eight weak test passwords were recovered by dictionary attacks; the remaining four-digit numeric password was recovered by a four-digit mask attack. The online Hydra attack recovered the valid local test account from 190 username/password combinations. All targets were local test accounts; no third-party system was attacked.

### Reproduction

```bash
sudo apt install john hashcat hydra hashid crunch openssl
python -m pip install -r code/requirements.txt
python3 code/generate_hashes.py
bash code/run_demo.sh
python code/render_screenshots.py
```
