#!/usr/bin/env python3
"""Build the 6-slide class presentation (.pptx) for the group assignment."""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SHOT = os.path.join(BASE, "evidence", "screenshots")
OUT = os.path.join(BASE, "slides", "Password_Cracking_Tools_Presentation.pptx")

DARK_BLUE = RGBColor(0x1F, 0x38, 0x64)
BLACK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x55, 0x5B, 0x66)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_title(slide, text):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.9))
    tf = box.text_frame
    tf.word_wrap = True
    run = tf.paragraphs[0].add_run()
    run.text = text
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = DARK_BLUE
    run.font.name = "Times New Roman"
    return box


def add_bullets(slide, left, top, width, height, items, size=16):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = item
        para.space_after = Pt(10)
        para.line_spacing = 1.5
        for run in para.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = BLACK
            run.font.name = "Times New Roman"
    return box


def add_picture_fit(slide, filename, left, top, max_width, max_height):
    path = os.path.join(SHOT, filename)
    with Image.open(path) as im:
        w_px, h_px = im.size
    aspect = h_px / w_px
    width = max_width
    height = width * aspect
    if height > max_height:
        height = max_height
        width = height / aspect
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(width), Inches(height))


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_table(slide, left, top, width, headers, rows, col_widths, size=13):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(3.2))
    table = table_shape.table
    for c, w in enumerate(col_widths):
        table.columns[c].width = Inches(w)
    for c, header in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = header
        for para in cell.text_frame.paragraphs:
            for run in para.runs:
                run.font.bold = True
                run.font.size = Pt(size)
                run.font.name = "Times New Roman"
    for r, row in enumerate(rows, start=1):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = value
            for para in cell.text_frame.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(size)
                    run.font.name = "Times New Roman"
    return table_shape


# ---------------- Slide 1: Title ----------------
s = prs.slides.add_slide(BLANK)
box = s.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(1.6))
tf = box.text_frame
tf.word_wrap = True
run = tf.paragraphs[0].add_run()
run.text = "Analysis and Demonstration of Common\nPassword Cracking Security Tools"
run.font.size = Pt(34)
run.font.bold = True
run.font.color.rgb = DARK_BLUE
run.font.name = "Times New Roman"

sub = s.shapes.add_textbox(Inches(1.0), Inches(3.9), Inches(11.3), Inches(0.6))
run = sub.text_frame.paragraphs[0].add_run()
run.text = "Network and System Security — Group 12 Presentation"
run.font.size = Pt(18)
run.font.color.rgb = GRAY
run.font.name = "Times New Roman"

info = s.shapes.add_textbox(Inches(1.0), Inches(4.9), Inches(11.3), Inches(1.6))
tf = info.text_frame
for i, line in enumerate([
    "Lu Jiaxu — W20109906",
    "Tang Yuanzhi — W20109916",
    "Lecturer: Dr Abdul Wahid   |   10 December 2026",
]):
    para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    para.text = line
    para.space_after = Pt(8)
    for run in para.runs:
        run.font.size = Pt(16)
        run.font.name = "Times New Roman"
add_notes(s, "Opening (both presenters): introduce the topic, group members and the "
             "demonstration plan. All targets are local test accounts; no real system was attacked.")

# ---------------- Slide 2: Background and objectives ----------------
s = prs.slides.add_slide(BLANK)
add_title(s, "Background and Objectives")
add_bullets(s, 0.7, 1.5, 12.0, 5.4, [
    "Services store password hashes, not plaintext. An attacker who steals the credential store attempts to recover the original passwords offline.",
    "Offline attacks run at machine speed against captured hashes; online attacks submit guesses to a live service and leave logs, so rate limiting and lockout apply.",
    "Common methods: dictionary attack, rule-based mutation, mask / brute-force attack, and pre-computed rainbow tables (largely neutralised by per-account salt).",
    "Objective: evaluate five open-source cracking tools against eight local test accounts and translate the results into storage and policy recommendations.",
], size=16)
add_notes(s, "Presenter: Lu Jiaxu. Explain why weak hashing and weak passwords matter, "
             "and distinguish offline from online cracking before the tool demonstration.")

# ---------------- Slide 3: Tools and environment ----------------
s = prs.slides.add_slide(BLANK)
add_title(s, "Tools and Test Environment")
add_table(
    s, 0.7, 1.5, 7.4,
    ["Tool", "Role"],
    [
        ["hashID", "Identify the hash algorithm"],
        ["Crunch", "Generate candidate wordlists"],
        ["John the Ripper", "Offline dictionary cracking"],
        ["Hashcat", "Dictionary and mask attacks"],
        ["THC-Hydra", "Online login brute force"],
    ],
    col_widths=[2.4, 5.0],
)
add_bullets(s, 8.5, 1.7, 4.2, 4.0, [
    "Environment: WSL2 Ubuntu 24.04.4 LTS",
    "John the Ripper 1.9.0",
    "Hashcat 6.2.6",
    "THC-Hydra 9.5",
    "hashID 3.1.4, Crunch 3.6",
], size=15)
add_notes(s, "Presenter: Lu Jiaxu. Walk through the five tools and the versions recorded in "
             "the environment. Note Hashcat ran on the CPU OpenCL backend for this demo.")

# ---------------- Slide 4: Offline dictionary cracking ----------------
s = prs.slides.add_slide(BLANK)
add_title(s, "Offline Cracking: Dictionary Attacks")
add_bullets(s, 0.7, 1.5, 5.0, 5.0, [
    "John the Ripper: dictionary attack on the sha512crypt shadow file recovered alice:Password1 and grace:dragon.",
    "Hashcat dictionary mode (-a 0) on MD5, SHA-1 and SHA-256 recovered 7 of 8 weak passwords.",
    "The only password missing from the dictionary was the numeric password 4821.",
], size=15)
add_picture_fit(s, "04_john.png", 6.0, 1.5, 6.7, 2.6)
add_picture_fit(s, "05_hashcat_md5.png", 6.0, 4.3, 6.7, 2.4)
add_notes(s, "Presenter: Tang Yuanzhi. Show the John output first, then the Hashcat MD5 "
             "results. Emphasise that common and simple passwords fall to a short dictionary.")

# ---------------- Slide 5: Mask and online attacks ----------------
s = prs.slides.add_slide(BLANK)
add_title(s, "Mask Attack and Online Attack")
add_bullets(s, 0.7, 1.5, 5.0, 5.0, [
    "Hashcat mask mode (-a 3, ?d?d?d?d) exhausted 10,000 four-digit combinations and recovered the NTLM hash for frank:4821.",
    "THC-Hydra attacked a local HTTP Basic Auth service: 190 username/password combinations, then reported heidi:Secret99.",
    "The online target ran on localhost; real deployments would log, rate-limit and lock out repeated attempts.",
], size=15)
add_picture_fit(s, "06_hashcat_mask.png", 6.0, 1.6, 6.7, 1.2)
add_picture_fit(s, "08_hydra.png", 6.0, 3.1, 6.7, 3.0)
add_notes(s, "Presenter: Tang Yuanzhi. Explain that a narrow mask still cracks short numeric "
             "passwords, and contrast the Hydra online attack with the offline hash attacks.")

# ---------------- Slide 6: Conclusions ----------------
s = prs.slides.add_slide(BLANK)
add_title(s, "Conclusions and Recommendations")
add_bullets(s, 0.7, 1.45, 12.0, 3.2, [
    "Weak and common passwords fall instantly to dictionary attacks across MD5, SHA-1, SHA-256 and sha512crypt.",
    "Short numeric passwords are recovered by a small mask; online attacks are slower and easier to detect than offline cracking.",
    "Store passwords with Argon2id (or scrypt / bcrypt), use a unique salt per account, and reject breached passwords.",
    "Rate-limit and log login attempts and add multi-factor authentication where possible.",
], size=15)
roles = s.shapes.add_textbox(Inches(0.7), Inches(5.4), Inches(12.0), Inches(1.4))
tf = roles.text_frame
tf.word_wrap = True
para = tf.paragraphs[0]
para.text = "Group contributions"
for run in para.runs:
    run.font.bold = True
    run.font.size = Pt(14)
    run.font.name = "Times New Roman"
for line in [
    "Lu Jiaxu: background research, John the Ripper and Crunch experiments, theory section and references.",
    "Tang Yuanzhi: environment setup, Hashcat and Hydra demonstrations, evidence logs, report and slides.",
]:
    p = tf.add_paragraph()
    p.text = line
    p.space_after = Pt(4)
    for run in p.runs:
        run.font.size = Pt(13)
        run.font.name = "Times New Roman"
add_notes(s, "Closing (both presenters): summarise the findings and recommendations, then "
             "state each member's contribution. Invite questions from the class.")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f"[saved] {OUT} ({len(prs.slides._sldIdLst)} slides)")
