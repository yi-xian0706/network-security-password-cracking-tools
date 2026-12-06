#!/usr/bin/env bash
# Reproducible demonstration for the "Common Password Cracking Security Tools"
# assignment. Every target account is a local test account defined in
# data/plaintext_accounts.txt; no real system is touched.
#
# Run inside WSL Ubuntu (or any Linux box) from the repository root:
#   bash code/run_demo.sh

set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA="$ROOT/data"
CODE="$ROOT/code"
LOG="$ROOT/evidence/logs"
mkdir -p "$LOG"

# ---------------------------------------------------------------------------
# 1. Record tool versions used in the demonstration environment
# ---------------------------------------------------------------------------
{
  echo "### John the Ripper"
  john 2>&1 | head -2
  echo
  echo "### Hashcat"
  hashcat --version
  echo
  echo "### THC-Hydra"
  hydra -h 2>&1 | head -1
  echo
  echo "### hashID"
  hashid --version 2>&1 | head -1
  echo
  echo "### Crunch"
  crunch -v 2>&1 | head -1
} > "$LOG/01_versions.log"

# ---------------------------------------------------------------------------
# 2. Build a Unix-style shadow file (sha512crypt) for the John demonstration
# ---------------------------------------------------------------------------
H1="$(openssl passwd -6 -salt s4ltalice Password1)"
H2="$(openssl passwd -6 -salt s4ltgrace dragon)"
{
  echo "alice:$H1"
  echo "grace:$H2"
} > "$DATA/shadow.txt"

# ---------------------------------------------------------------------------
# 3. hashID: identify the algorithm behind each sample hash
# ---------------------------------------------------------------------------
MD5=$(head -1 "$DATA/hashes_md5.txt" | cut -d: -f1)
SHA1=$(head -1 "$DATA/hashes_sha1.txt" | cut -d: -f1)
SHA256=$(head -1 "$DATA/hashes_sha256.txt" | cut -d: -f1)
NTLM=$(head -1 "$DATA/hashes_ntlm.txt" | cut -d: -f1)

{
  echo "[*] Sample hash: $MD5"
  hashid -m "$MD5"
  echo
  echo "[*] Sample hash: $SHA1"
  hashid -m "$SHA1"
  echo
  echo "[*] Sample hash: $SHA256"
  hashid -m "$SHA256"
  echo
  echo "[*] Sample hash: $NTLM"
  hashid -m "$NTLM"
} > "$LOG/02_hashid.log"

# ---------------------------------------------------------------------------
# 4. Crunch: generate a focused candidate list (prefix "pass" + 3 digits)
# ---------------------------------------------------------------------------
crunch 7 7 -t pass%%% -o "$DATA/crunch_list.txt" > "$LOG/03_crunch.log" 2>&1
{
  echo "### First 12 generated candidates"
  head -12 "$DATA/crunch_list.txt"
  echo
  echo "### Total candidates generated"
  wc -l < "$DATA/crunch_list.txt"
} >> "$LOG/03_crunch.log"

# ---------------------------------------------------------------------------
# 5. John the Ripper: dictionary attack against the shadow file
# ---------------------------------------------------------------------------
rm -f "$HOME/.john/john.pot"
john --wordlist="$DATA/dictionary.txt" "$DATA/shadow.txt" > "$LOG/04_john.log" 2>&1
john --show "$DATA/shadow.txt" >> "$LOG/04_john.log" 2>&1

# ---------------------------------------------------------------------------
# 6. Hashcat: dictionary attacks against MD5, SHA-1 and SHA-256 hash files
# ---------------------------------------------------------------------------
cut -d: -f1 "$DATA/hashes_md5.txt" > /tmp/hashes_md5_plain.txt
cut -d: -f1 "$DATA/hashes_sha1.txt" > /tmp/hashes_sha1_plain.txt
cut -d: -f1 "$DATA/hashes_sha256.txt" > /tmp/hashes_sha256_plain.txt

rm -f "$ROOT/evidence/hashcat_md5.pot"
hashcat -m 0 -a 0 /tmp/hashes_md5_plain.txt "$DATA/dictionary.txt" \
  --potfile-path="$ROOT/evidence/hashcat_md5.pot" --quiet \
  > "$LOG/05_hashcat_md5_run.log" 2>&1
hashcat -m 0 --potfile-path="$ROOT/evidence/hashcat_md5.pot" --show \
  /tmp/hashes_md5_plain.txt > "$LOG/05_hashcat_md5.log" 2>&1

rm -f "$ROOT/evidence/hashcat_sha1.pot"
hashcat -m 100 -a 0 /tmp/hashes_sha1_plain.txt "$DATA/dictionary.txt" \
  --potfile-path="$ROOT/evidence/hashcat_sha1.pot" --quiet \
  > "$LOG/05b_hashcat_sha1_run.log" 2>&1
hashcat -m 100 --potfile-path="$ROOT/evidence/hashcat_sha1.pot" --show \
  /tmp/hashes_sha1_plain.txt > "$LOG/05b_hashcat_sha1.log" 2>&1

rm -f "$ROOT/evidence/hashcat_sha256.pot"
hashcat -m 1400 -a 0 /tmp/hashes_sha256_plain.txt "$DATA/dictionary.txt" \
  --potfile-path="$ROOT/evidence/hashcat_sha256.pot" --quiet \
  > "$LOG/05c_hashcat_sha256_run.log" 2>&1
hashcat -m 1400 --potfile-path="$ROOT/evidence/hashcat_sha256.pot" --show \
  /tmp/hashes_sha256_plain.txt > "$LOG/05c_hashcat_sha256.log" 2>&1

# ---------------------------------------------------------------------------
# 7. Hashcat: mask (brute-force) attack against the NTLM file, 4 digits
# ---------------------------------------------------------------------------
cut -d: -f1 "$DATA/hashes_ntlm.txt" > /tmp/hashes_ntlm_plain.txt
rm -f "$ROOT/evidence/hashcat_ntlm.pot"
hashcat -m 1000 -a 3 /tmp/hashes_ntlm_plain.txt '?d?d?d?d' \
  --potfile-path="$ROOT/evidence/hashcat_ntlm.pot" --quiet \
  > "$LOG/06_hashcat_mask_run.log" 2>&1
hashcat -m 1000 --potfile-path="$ROOT/evidence/hashcat_ntlm.pot" --show \
  /tmp/hashes_ntlm_plain.txt > "$LOG/06_hashcat_mask.log" 2>&1

# ---------------------------------------------------------------------------
# 8. THC-Hydra: online dictionary attack against the local demo HTTP target
# ---------------------------------------------------------------------------
python3 "$CODE/demo_http_server.py" > "$LOG/07_http_server.log" 2>&1 &
SERVER_PID=$!
sleep 1.5
hydra -L "$DATA/users.txt" -P "$DATA/dictionary.txt" -f \
  127.0.0.1 -s 8080 http-get / > "$LOG/08_hydra.log" 2>&1
kill "$SERVER_PID" 2>/dev/null

echo "Demo complete. Logs are stored under: $LOG"
