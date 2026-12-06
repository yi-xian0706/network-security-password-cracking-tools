#!/usr/bin/env python3
"""Generate sample password hashes for the password-cracking demonstration.

All accounts listed below are local test accounts created for this assignment.
No real system, service or user account is targeted.
"""

import hashlib
import os

from Crypto.Hash import MD4

TEST_ACCOUNTS = [
    ("alice", "Password1"),
    ("bob", "qwerty123"),
    ("carol", "admin2026"),
    ("dave", "letmein!"),
    ("erin", "Summer2026"),
    ("frank", "4821"),
    ("grace", "dragon"),
    ("heidi", "Secret99"),
]

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
DATA_DIR = os.path.normpath(DATA_DIR)


def ntlm_hash(password: str) -> str:
    """Return the NTLM hash (MD4 of UTF-16LE encoded password)."""
    return MD4.new(password.encode("utf-16-le")).hexdigest()


def write_hash_file(name: str, lines: list[str]) -> None:
    path = os.path.join(DATA_DIR, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print(f"[written] {path} ({len(lines)} entries)")


def main() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)

    md5_lines, sha1_lines, sha256_lines, ntlm_lines = [], [], [], []
    for username, password in TEST_ACCOUNTS:
        md5_lines.append(f"{hashlib.md5(password.encode()).hexdigest()}:{username}")
        sha1_lines.append(f"{hashlib.sha1(password.encode()).hexdigest()}:{username}")
        sha256_lines.append(f"{hashlib.sha256(password.encode()).hexdigest()}:{username}")
        ntlm_lines.append(f"{ntlm_hash(password)}:{username}")

    write_hash_file("hashes_md5.txt", md5_lines)
    write_hash_file("hashes_sha1.txt", sha1_lines)
    write_hash_file("hashes_sha256.txt", sha256_lines)
    write_hash_file("hashes_ntlm.txt", ntlm_lines)

    plain_path = os.path.join(DATA_DIR, "plaintext_accounts.txt")
    with open(plain_path, "w", encoding="utf-8") as handle:
        for username, password in TEST_ACCOUNTS:
            handle.write(f"{username}:{password}\n")
    print(f"[written] {plain_path}")


if __name__ == "__main__":
    main()
