#!/usr/bin/env python3
"""Build the Network and System Security group assignment report (.docx).

Output: report/Password_Cracking_Tools_Report.docx
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPORT_DIR = os.path.join(BASE, "report")
SHOT_DIR = os.path.join(BASE, "evidence", "screenshots")
os.makedirs(REPORT_DIR, exist_ok=True)

FONT = "Times New Roman"
BLACK = RGBColor(0, 0, 0)


def set_run(run, size=12, bold=False, italic=False, color=BLACK):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)


def add_body(doc, text, indent=True, justify=True, size=12, space_after=6):
    para = doc.add_paragraph()
    para.paragraph_format.line_spacing = 1.5
    para.paragraph_format.space_after = Pt(space_after)
    if indent:
        para.paragraph_format.first_line_indent = Cm(0.74)
    if justify:
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = para.add_run(text)
    set_run(run, size=size)
    return para


def add_bullet(doc, text, size=12):
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.line_spacing = 1.5
    para.paragraph_format.space_after = Pt(3)
    run = para.add_run(text)
    set_run(run, size=size)
    return para


def add_h1(doc, text):
    para = doc.add_paragraph(style="Heading 1")
    para.paragraph_format.space_before = Pt(14)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.keep_with_next = True
    run = para.add_run(text)
    set_run(run, size=16, bold=True)
    return para


def add_h2(doc, text):
    para = doc.add_paragraph(style="Heading 2")
    para.paragraph_format.space_before = Pt(11)
    para.paragraph_format.space_after = Pt(5)
    para.paragraph_format.keep_with_next = True
    run = para.add_run(text)
    set_run(run, size=14, bold=True)
    return para


def add_caption(doc, text):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(10)
    run = para.add_run(text)
    set_run(run, size=10.5)
    return para


def add_figure(doc, filename, caption, width=15.5):
    path = os.path.join(SHOT_DIR, filename)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(6)
    run = para.add_run()
    run.add_picture(path, width=Cm(width))
    add_caption(doc, caption)


def shade_cell(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def style_table(table, header_rows=1):
    table.alignment = WD_ALIGN_VERTICAL.CENTER
    table.style = "Table Grid"
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for para in cell.paragraphs:
                para.paragraph_format.line_spacing = 1.15
                para.paragraph_format.space_after = Pt(2)
                for run in para.runs:
                    set_run(run, size=10.5)
            if r_idx < header_rows:
                shade_cell(cell, "D9D9D9")


def fill_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    for c_idx, header in enumerate(headers):
        table.rows[0].cells[c_idx].text = header
    for r_idx, row in enumerate(rows, start=1):
        for c_idx, value in enumerate(row):
            table.rows[r_idx].cells[c_idx].text = value
    style_table(table)
    if widths:
        for c_idx, width in enumerate(widths):
            for row in table.rows:
                row.cells[c_idx].width = Cm(width)
    return table


def add_page_number_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    para = footer.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run(run, size=10.5)


def restart_page_numbering(section, start=1):
    sect_pr = section._sectPr
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), str(start))
    sect_pr.append(pg_num)


def add_toc(doc):
    para = doc.add_paragraph()
    run = para.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Open this document in Word and update the field to populate the table of contents."
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(placeholder)
    run._r.append(fld_end)
    set_run(run, size=12)


def main():
    doc = Document()

    # Page setup: A4, 2.5 cm margins
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    # ---------------- Cover page ----------------
    for _ in range(4):
        doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Analysis and Demonstration of Common\nPassword Cracking Security Tools")
    set_run(run, size=18, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_before = Pt(12)
    run = subtitle.add_run("Network and System Security — Group Assignment Report")
    set_run(run, size=14)

    for _ in range(4):
        doc.add_paragraph()

    cover_info = [
        "Group 12",
        "Lu Jiaxu — W20109906",
        "Tang Yuanzhi — W20109916",
        "Module: Network and System Security",
        "Lecturer: Dr Abdul Wahid",
        "Academic Year: 2026–2027",
        "Date: 7 December 2026",
    ]
    for line in cover_info:
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(4)
        run = para.add_run(line)
        set_run(run, size=12)

    # ---------------- Table of contents section ----------------
    doc.add_section(WD_SECTION.NEW_PAGE)
    toc_head = doc.add_paragraph()
    run = toc_head.add_run("Contents")
    set_run(run, size=16, bold=True)
    add_toc(doc)

    # ---------------- Body section ----------------
    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    restart_page_numbering(body_section, 1)
    add_page_number_footer(body_section)

    # 1 Introduction
    add_h1(doc, "1  Introduction")

    add_h2(doc, "1.1  Purpose of the report")
    add_body(doc,
        "This report examines common password cracking tools used by security testers "
        "and documents our hands-on evaluation of five open-source utilities: hashID, "
        "Crunch, John the Ripper, Hashcat and THC-Hydra. The work covers both offline "
        "attacks against captured password hashes and an online attack against a local "
        "demonstration service. Every target used in the experiments was a local test "
        "account created for this assignment; no production system or real user account "
        "was involved.")

    add_h2(doc, "1.2  Background and motivation")
    add_body(doc,
        "Passwords remain the most widely used authentication mechanism, even where "
        "stronger alternatives such as multi-factor authentication are available. When a "
        "service is compromised, attackers rarely obtain passwords in plaintext; they steal "
        "the credential store, such as a Unix shadow file, a Windows NTLM database or an "
        "application database, and attempt to recover the original passwords offline. "
        "Understanding how password crackers work, and how quickly weak passwords fall, "
        "is therefore central to designing secure password storage and a sound password "
        "policy. This topic was chosen because it connects theoretical background, "
        "including hash functions, salting and key stretching, with practical tool use, "
        "which matches the practical orientation of the module.")

    add_h2(doc, "1.3  Objectives and scope")
    add_body(doc, "The objectives of this report are to:")
    add_bullet(doc, "explain how passwords are stored and distinguish offline from online password cracking;")
    add_bullet(doc, "identify the hash algorithm behind unknown sample hashes;")
    add_bullet(doc, "demonstrate dictionary, mask and online dictionary attacks with representative open-source tools;")
    add_bullet(doc, "summarise the experimental results and translate them into concrete password-storage and policy recommendations.")
    add_body(doc,
        "All experiments were carried out inside a local WSL Ubuntu environment against "
        "eight test accounts. We did not attack any third-party service, and this report "
        "does not cover wireless handshake cracking, password spraying against live "
        "websites, or large-scale GPU benchmarking.")

    # 2 Background theory
    add_h1(doc, "2  Background Theory and Technical Details")

    add_h2(doc, "2.1  Password storage: hashing, salting and key stretching")
    add_body(doc,
        "A service should never store the plaintext password. Instead it stores a "
        "one-way hash: a fixed-length digest produced by a cryptographic hash function "
        "such as MD5, SHA-1 or SHA-256 [8]. A cracker computes the digest of each "
        "candidate password and compares it with the stored digest; a match indicates "
        "that the candidate is likely the original password.")
    add_body(doc,
        "A salt is a random value generated per account and stored alongside the hash. "
        "It ensures that two users with the same password have different stored hashes "
        "and defeats pre-computed rainbow tables. Key-stretching algorithms, including "
        "bcrypt, scrypt, Argon2id and PBKDF2, deliberately repeat the hash or consume "
        "memory so that each guess is expensive to compute [6]. Fast, unsalted digests "
        "such as plain MD5 are therefore much easier to crack than salted, memory-hard "
        "hashes. NTLM, the Windows challenge-response hash used in our mask-attack "
        "experiment, is itself an MD4 digest of the UTF-16LE encoded password [9].")

    add_h2(doc, "2.2  Offline versus online attacks")
    add_body(doc,
        "An offline attack is carried out after the attacker already holds the hash "
        "file. The speed of the attack is limited only by available computing power, "
        "and no login attempts reach the target service. John the Ripper and Hashcat "
        "are typical offline crackers [1, 2]. An online attack submits username and "
        "password pairs to a live service login. Each attempt is recorded in service "
        "logs and may be blocked by rate limiting or account lockout, which makes online "
        "cracking slower and noisier. THC-Hydra is a representative online login "
        "brute-forcer [3].")

    add_h2(doc, "2.3  Common attack strategies")
    add_bullet(doc, "Dictionary (straight) attack: every word in a wordlist is tried in turn. It is fast and recovers weak and common passwords.")
    add_bullet(doc, "Rule-based attack: dictionary words are mutated, for example by capitalising the first letter, appending digits or applying leet substitutions.")
    add_bullet(doc, "Mask and brute-force attack: all combinations from a defined character set are exhausted for each position. It is useful when the password length or character alphabet is known, but the keyspace grows exponentially with length.")
    add_bullet(doc, "Rainbow tables: pre-computed digest tables that trade storage for cracking time; they are largely neutralised by per-account salting.")

    add_h2(doc, "2.4  Tools examined")
    fill_table(
        doc,
        ["Tool", "Category", "Role in this report"],
        [
            ["hashID", "Hash identifier", "Recognises the algorithm of an unknown hash and lists the corresponding Hashcat mode number [4]."],
            ["Crunch", "Wordlist generator", "Builds candidate password lists from a length, character set and optional pattern [5]."],
            ["John the Ripper", "Offline cracker", "Dictionary and incremental cracking of Unix shadow entries and other hash formats [2]."],
            ["Hashcat", "Offline cracker", "CPU/GPU-accelerated dictionary, mask and rule attacks over a large range of hash formats [1]."],
            ["THC-Hydra", "Online cracker", "Parallel login brute force against network services such as HTTP, SSH and FTP [3]."],
        ],
        widths=[3.2, 3.2, 9.1],
    )
    add_caption(doc, "Table 1. Summary of the five open-source tools examined.")

    # 3 Practical work
    add_h1(doc, "3  Practical Work Carried Out")

    add_h2(doc, "3.1  Test environment")
    add_body(doc,
        "The experiments ran inside a WSL2 Ubuntu 24.04.4 LTS environment on a machine "
        "with an AMD Ryzen 7 7840HS processor and 16 threads. The tools were installed "
        "from the Ubuntu repositories: John the Ripper 1.9.0, Hashcat 6.2.6, "
        "THC-Hydra 9.5, hashID 3.1.4 and Crunch 3.6. The recorded versions are shown "
        "in Figure 1. Hashcat used the PoCL OpenCL CPU backend; no discrete GPU was "
        "required for this demonstration.")
    add_figure(doc, "01_versions.png", "Figure 1. Installed tool versions in the demonstration environment.")

    add_h2(doc, "3.2  Test accounts and generated hashes")
    add_body(doc,
        "Eight local test accounts were defined for the experiments, listed in Table 2. "
        "The generator script (code/generate_hashes.py) computes MD5, SHA-1, SHA-256 "
        "and NTLM digests for each password. A sha512crypt shadow entry was produced "
        "with openssl passwd -6 for the John the Ripper demonstration. The plaintext "
        "list was retained only to validate the cracking results and was never "
        "submitted to any external service.")
    fill_table(
        doc,
        ["Test account", "Password", "Material generated"],
        [
            ["alice", "Password1", "MD5, SHA-1, SHA-256, NTLM; sha512crypt shadow entry"],
            ["bob", "qwerty123", "MD5, SHA-1, SHA-256, NTLM"],
            ["carol", "admin2026", "MD5, SHA-1, SHA-256, NTLM"],
            ["dave", "letmein!", "MD5, SHA-1, SHA-256, NTLM"],
            ["erin", "Summer2026", "MD5, SHA-1, SHA-256, NTLM"],
            ["frank", "4821", "NTLM (used for the mask-attack demonstration)"],
            ["grace", "dragon", "MD5, SHA-1, SHA-256, NTLM; sha512crypt shadow entry"],
            ["heidi", "Secret99", "MD5, SHA-1, SHA-256, NTLM; HTTP Basic Auth test account"],
        ],
        widths=[3.0, 3.2, 9.3],
    )
    add_caption(doc, "Table 2. Local test accounts and the cryptographic material generated for each.")

    add_h2(doc, "3.3  Hash identification with hashID")
    add_body(doc,
        "Before cracking an unknown hash, its algorithm must be identified so that the "
        "correct cracker mode can be selected. hashID was run against one sample from "
        "each hash set:")
    add_bullet(doc, "hashid -m 2ac9cb7dc02b3c0083eb70898e549b63")
    add_bullet(doc, "hashid -m 70ccd9007338d6d81dd3b6271621b9cf9a97ea00")
    add_bullet(doc, "hashid -m 19513fdc9da4fb72a4a05eb66917548d3c90ff94d5419e1f2363eea89dfee1dd")
    add_body(doc,
        "As Figure 2 shows, a 32-character hex digest can correspond to several "
        "algorithms of the same length, including MD5, MD4 and NTLM, while the "
        "40-character and 64-character digests are identified as SHA-1 and SHA-256 "
        "respectively. The length alone does not remove all ambiguity, which is why "
        "the cracking tool is run with an explicit hash-type mode.")
    add_figure(doc, "02_hashid.png", "Figure 2. hashID candidate algorithms for the MD5, SHA-1, SHA-256 and NTLM samples.")

    add_h2(doc, "3.4  Candidate generation with Crunch")
    add_body(doc,
        "Crunch builds a wordlist from a minimum and maximum length, a character set "
        "and an optional pattern. The command")
    add_bullet(doc, "crunch 7 7 -t pass%%% -o data/crunch_list.txt")
    add_body(doc,
        "generates every seven-character candidate beginning with the fixed prefix "
        "“pass” followed by three digits. As Figure 3 shows, this produces 1,000 "
        "candidates, pass000 through pass999. The example demonstrates how a targeted "
        "pattern shrinks the keyspace compared with a full brute-force search over all "
        "letters and digits.")
    add_figure(doc, "03_crunch.png", "Figure 3. Crunch-generated candidate list: prefix “pass” plus three digits.")

    add_h2(doc, "3.5  Offline cracking with John the Ripper")
    add_body(doc,
        "John the Ripper was tested against the sha512crypt shadow file containing "
        "the alice and grace entries. A dictionary attack was launched with the local "
        "wordlist:")
    add_bullet(doc, "john --wordlist=data/dictionary.txt data/shadow.txt")
    add_bullet(doc, "john --show data/shadow.txt")
    add_body(doc,
        "Both entries were recovered: Password1 for alice and dragon for grace "
        "(Figure 4). Although sha512crypt is a salted crypt format, the two passwords "
        "were common single words or simple capitalisations, so a short dictionary was "
        "sufficient.")
    add_figure(doc, "04_john.png", "Figure 4. John the Ripper dictionary attack against the shadow file.")

    add_h2(doc, "3.6  Hashcat dictionary attacks against MD5, SHA-1 and SHA-256")
    add_body(doc,
        "Hashcat attack mode 0 is the dictionary (straight) mode [1]. The hash-type "
        "modes used were 0 for MD5, 100 for SHA-1 and 1400 for SHA-256. The MD5 run is "
        "representative of the three:")
    add_bullet(doc, "hashcat -m 0 -a 0 hashes_md5.txt dictionary.txt")
    add_bullet(doc, "hashcat -m 100 -a 0 hashes_sha1.txt dictionary.txt")
    add_bullet(doc, "hashcat -m 1400 -a 0 hashes_sha256.txt dictionary.txt")
    add_body(doc,
        "Seven of the eight test passwords were recovered in each offline hash set. "
        "The only password absent from the dictionary was the numeric password 4821. "
        "The recovered MD5, SHA-1 and SHA-256 pairs are shown in Figures 5 to 7.")
    add_figure(doc, "05_hashcat_md5.png", "Figure 5. Hashcat dictionary attack against MD5 hashes (mode 0).")
    add_figure(doc, "05b_hashcat_sha1.png", "Figure 6. Hashcat dictionary attack against SHA-1 hashes (mode 100).")
    add_figure(doc, "05c_hashcat_sha256.png", "Figure 7. Hashcat dictionary attack against SHA-256 hashes (mode 1400).")

    add_h2(doc, "3.7  Mask attack against NTLM hashes")
    add_body(doc,
        "The frank account used the four-digit password 4821, which was deliberately "
        "kept out of the dictionary. Hashcat mask mode (attack mode 3) was used to "
        "exhaust four decimal positions:")
    add_bullet(doc, "hashcat -m 1000 -a 3 hashes_ntlm.txt ?d?d?d?d")
    add_body(doc,
        "The mask covers only 10,000 combinations, and the NTLM hash for 4821 was "
        "recovered (Figure 8). This illustrates that even a password not present in any "
        "wordlist can fall quickly when its length and character alphabet are narrow.")
    add_figure(doc, "06_hashcat_mask.png", "Figure 8. Hashcat mask attack against the NTLM set (mode 1000, four digits).")

    add_h2(doc, "3.8  Online attack with THC-Hydra")
    add_body(doc,
        "An online attack was demonstrated against a minimal HTTP Basic Auth service "
        "written for the experiment (code/demo_http_server.py). The service binds to "
        "127.0.0.1 on port 8080 and accepts only the local test pair heidi:Secret99. "
        "Hydra was given a username list and a password list:")
    add_bullet(doc, "hydra -L data/users.txt -P data/dictionary.txt -f 127.0.0.1 -s 8080 http-get /")
    add_body(doc,
        "Hydra tried 190 username/password combinations and reported the valid pair "
        "login: heidi, password: Secret99 (Figure 9). Because this target ran on "
        "localhost, there was no network delay or protection mechanism; a real "
        "deployment would expose every attempt in its logs and could apply rate "
        "limiting or lockout.")
    add_figure(doc, "08_hydra.png", "Figure 9. THC-Hydra online dictionary attack against the local HTTP target.")

    add_h2(doc, "3.9  Results summary")
    fill_table(
        doc,
        ["Account", "Password", "Target", "Tool / attack", "Outcome"],
        [
            ["alice", "Password1", "sha512crypt shadow", "John the Ripper / dictionary", "Cracked"],
            ["grace", "dragon", "sha512crypt shadow", "John the Ripper / dictionary", "Cracked"],
            ["bob", "qwerty123", "MD5, SHA-1, SHA-256", "Hashcat / dictionary", "Cracked"],
            ["carol", "admin2026", "MD5, SHA-1, SHA-256", "Hashcat / dictionary", "Cracked"],
            ["dave", "letmein!", "MD5, SHA-1, SHA-256", "Hashcat / dictionary", "Cracked"],
            ["erin", "Summer2026", "MD5, SHA-1, SHA-256", "Hashcat / dictionary", "Cracked"],
            ["heidi", "Secret99", "MD5, SHA-1, SHA-256; HTTP Basic Auth", "Hashcat / dictionary; Hydra / online", "Cracked"],
            ["frank", "4821", "NTLM", "Hashcat / mask (?d?d?d?d)", "Cracked"],
        ],
        widths=[2.3, 2.4, 3.4, 4.3, 2.1],
    )
    add_caption(doc, "Table 3. Cracking results across the five demonstrated tools.")

    # 4 Discussion
    add_h1(doc, "4  Discussion and Conclusions")

    add_h2(doc, "4.1  Main findings")
    add_body(doc,
        "The experiments confirm several practical points. First, every weak or common "
        "password in the test set fell quickly to a dictionary attack across MD5, "
        "SHA-1, SHA-256 and sha512crypt. Second, a short numeric password that was not "
        "in the dictionary was still recovered by a four-digit mask, because that mask "
        "covers only 10,000 combinations. Third, the online attack succeeded against "
        "the local target, but each guess reaches the service: rate limiting, account "
        "lockout and logging make online attacks much slower and easier to detect than "
        "offline cracking. Finally, fast digest functions allow enormous candidate "
        "rates, while salted and memory-hard key stretching raises the cost of each "
        "guess considerably.")

    add_h2(doc, "4.2  Security recommendations")
    add_bullet(doc, "Store passwords with Argon2id; where it is not available, use scrypt or bcrypt with an appropriate work factor [6].")
    add_bullet(doc, "Generate a unique salt per account and store it with the hash; consider a server-side pepper as an additional layer.")
    add_bullet(doc, "Encourage long passwords or passphrases, reject passwords found in breached-password lists, and avoid short numeric passwords and single dictionary words.")
    add_bullet(doc, "Rate-limit and log login attempts, alert on repeated failures, and add multi-factor authentication where possible [7].")
    add_bullet(doc, "Migrate legacy unsalted or weak digest storage; rehash legacy records on the user's next successful login.")

    add_h2(doc, "4.3  Limitations of this work")
    add_body(doc,
        "The demonstration used a short custom dictionary and narrow masks. Real "
        "cracking engagements use large wordlists such as rockyou, rule-based mutation "
        "and distributed GPU hardware, none of which were benchmarked here. The test "
        "passwords are weak by design, so the report does not show recovery of strong "
        "random passphrases, which would be computationally infeasible in this setup. "
        "The online demo ran on localhost; real network latency, web application "
        "firewalls and protective login controls were not modelled.")

    # 5 Roles
    add_h1(doc, "5  Group Roles and Contributions")
    fill_table(
        doc,
        ["Member", "Student ID", "Contributions"],
        [
            ["Lu Jiaxu", "W20109906", "Background research on hash functions, salting and attack types; John the Ripper and Crunch experiments; draft of the theory section and reference list."],
            ["Tang Yuanzhi", "W20109916", "Environment setup and test-hash generation; Hashcat and Hydra demonstrations; evidence logs and screenshots; report layout and GitHub submission."],
        ],
        widths=[3.0, 2.6, 9.9],
    )
    add_body(doc,
        "Both members participated in preparing the class presentation and delivered "
        "the demonstration together.")

    # 6 References
    add_h1(doc, "6  References")
    references = [
        "Hashcat. Hashcat password recovery utility [EB/OL]. https://hashcat.net/hashcat/ ; Hashcat Wiki: supported attack modes. https://hashcat.net/wiki/doku.php?id=hashcat",
        "Solar Designer. John the Ripper password cracker [EB/OL]. Openwall. https://www.openwall.com/john/",
        "van Hauser T., Maciejak D. THC-Hydra network logon brute force cracker [EB/OL]. GitHub. https://github.com/vanhauser-thc/thc-hydra",
        "c0re (psypanda). hashID: identify hash types [EB/OL]. GitHub. https://github.com/psypanda/hashID",
        "SourceForge. Crunch wordlist generator [EB/OL]. https://sourceforge.net/projects/crunch-wordlist/",
        "OWASP. Password Storage Cheat Sheet [EB/OL]. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html",
        "NIST. SP 800-63B Digital Identity Guidelines: Authentication and Lifecycle Management [R]. 2025. https://pages.nist.gov/800-63-3/sp800-63b.html",
        "Rivest R. RFC 1321: The MD5 Message-Digest Algorithm [S]. 1992. https://www.rfc-editor.org/rfc/rfc1321 ; NIST. FIPS 180-4 Secure Hash Standard [S]. 2015. https://csrc.nist.gov/publications/fips/fips180-4/fips-180-4.pdf",
        "Rivest R. RFC 1320: The MD4 Message-Digest Algorithm [S]. 1992. https://www.rfc-editor.org/rfc/rfc1320",
    ]
    for idx, ref in enumerate(references, start=1):
        para = doc.add_paragraph()
        para.paragraph_format.line_spacing = 1.3
        para.paragraph_format.space_after = Pt(4)
        para.paragraph_format.left_indent = Cm(0.74)
        para.paragraph_format.first_line_indent = Cm(-0.74)
        run = para.add_run(f"[{idx}]  {ref}")
        set_run(run, size=10.5)

    out_path = os.path.join(REPORT_DIR, "Password_Cracking_Tools_Report.docx")
    doc.save(out_path)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
