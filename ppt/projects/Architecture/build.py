"""Build ppt/projects/Architecture/Architecture.pptx: trial lecture (15 min, English)
"Making Architectural Decisions in AI-Driven Software Development".

Learning objective: you can classify a dependency risk and decide whether isolating
the library helps.

Usage:
  python ppt/projects/Architecture/build.py --slide 3   # rebuild only slide 3, keep the others as they are
  python ppt/projects/Architecture/build.py --insert 4  # add new slide 4, keep the others as they are
  python ppt/projects/Architecture/build.py --all       # rebuild the whole deck (overwrites manual edits)
The current deck is copied to ppt/projects/Architecture/backup/ before every write.
Requires: python-pptx (pip install python-pptx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))  # shared modules

from deck_cli import run  # noqa: E402
from deck_style import *  # noqa: E402,F403
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.oxml import parse_xml  # noqa: E402
from pptx.oxml.ns import nsdecls, qn  # noqa: E402

# Palette, cards and highlight colours come from deck_style (shared with the other decks).

# Font sizes as in the modularization deck: BODY (24) for slide text and headings,
# DIAGRAM for text in diagrams, labels and secondary notes.
DIAGRAM = 18

TALK = "Making Architectural Decisions in AI-Driven Software Development"
OBJECTIVE = ("You can classify a dependency risk and decide whether "
             "isolating the library helps.")


def slide_title(prs):
    """Title slide: no slide title line, large heading with a short accent rule below."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    I = Inches
    x, w = M + I(0.52), CW - I(0.6)
    # Narrower than the other lines, so that "AI-Driven" is not split at the hyphen
    add_text(s, x, I(1.8), w - I(0.8), I(2.1), TALK,
             size=48, color=INK, font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, I(4.12), I(1.6), I(0.07))
    rule.fill.solid()
    rule.fill.fore_color.rgb = ACCENT
    rule.line.fill.background()
    rule.shadow.inherit = False
    add_text(s, x, I(4.4), w, I(0.6),
             "Who Drives Whom?",
             size=BODY, color=MUTED)
    add_text(s, x, I(4.95), w, I(0.4),
             "Dr. Dmitry Vlasenko",
             size=SMALL, color=MUTED)


# Slide 2; the questions are answered on slides 5 to 9 (1), 10 and 11 (2) and 12 (3)
AGENT_GOAL = ("To become familiar with how architecture decisions arise in AI-driven "
              "development — and who should make them")
AGENT_QUESTIONS = [
    "Which trade-offs do architecture decisions involve?",
    "What are the architectural challenges of AI-generated code?",
    "What are the best practices for architecture in AI-driven development?",
]


def slide_agent_goal(prs):
    """Goal of the talk and the guiding questions, one card each."""
    s = new_slide(prs, "Today's Goal")
    goal_cards(s, AGENT_GOAL, "What we will look at", AGENT_QUESTIONS)


# Example run of the cash machine program, as on slide 3 of the Contract deck
CASH_MACHINE_RUN = ["Initial balance: 2000", "Withdrawal: 500", "Balance: 1500",
           "Withdrawal: 300", "Balance: 1200"]
TASK_DESCRIPTION = ("Add new functionality to the cash machine simulation program. "
                    "Save every transaction to an Excel file in the given format.")


# Public members of Account/src/Account/Account.cs, before the program is extended
ACCOUNT_PROPERTIES = ["+ Balance: decimal"]
ACCOUNT_METHODS = ["+ Account(initialBalance: decimal)", "+ Withdraw(withdrawal: decimal)"]


PROGRAM_DESCRIPTION = "Operates the account according to user input"
ACCOUNT_DESCRIPTION = "Holds the bank account data"

UML_NAME_H, UML_ROW_H, UML_PAD = Inches(0.6), Inches(0.36), Inches(0.12)


def uml_height(*compartments):
    """Height of a uml_class box with a description and these member compartments."""
    return UML_NAME_H + sum(n * UML_ROW_H + 2 * UML_PAD
                            for n in [1] + [len(c) for c in compartments])


def uml_class(s, x, y, w, name, description, *compartments):
    """UML class box: the name and, below separator lines, a one-line description and
    one compartment per member list. Returns the bottom edge."""
    name_h, row_h, pad = UML_NAME_H, UML_ROW_H, UML_PAD
    h = uml_height(*compartments)
    box = add_panel(s, x, y, w, h, CARD)
    box.adjustments[0] = 0
    box.line.color.rgb = LINE
    box.line.width = Pt(1.25)
    add_text(s, x, y, w, name_h, name, size=SMALL, color=INK, font=MONO_FONT, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cy = y + name_h
    for k, members in enumerate([[description], *compartments]):
        line(s, x, cy, x + w, cy).line.width = Pt(1.25)
        for i, member in enumerate(members):
            add_text(s, x + PAD, cy + pad + i * row_h, w - 2 * PAD, row_h, member,
                     size=DIAGRAM, color=INK, font=MONO_FONT if k else BODY_FONT, italic=k == 0,
                     align=None if k else PP_ALIGN.CENTER,
                     anchor=MSO_ANCHOR.MIDDLE)
        cy += len(members) * row_h + 2 * pad
    return y + h


def uses_arrow(s, x1, y1, x2, y2):
    """UML dependency: dashed line with an open arrowhead."""
    a = arrow(s, x1, y1, x2, y2)
    a.line.dash_style = MSO_LINE.DASH
    a.line._get_or_add_ln().find(qn("a:tailEnd")).set("type", "arrow")
    return a


def implements_arrow(s, x1, y1, x2, y2):
    """UML realization, horizontal or vertical: dashed line with a hollow triangle at
    (x2, y2). PowerPoint has no hollow arrowhead, so the triangle is a shape of its own."""
    I = Inches
    dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
    tip_x, tip_y = x2 - dx * I(0.03), y2 - dy * I(0.03)
    base_x, base_y = x2 - dx * I(0.22), y2 - dy * I(0.22)
    half_x, half_y = dy * I(0.1), dx * I(0.1)
    line(s, x1, y1, base_x, base_y).line.dash_style = MSO_LINE.DASH
    path = s.shapes.build_freeform(tip_x, tip_y)
    path.add_line_segments([(base_x - half_x, base_y - half_y),
                            (base_x + half_x, base_y + half_y)], close=True)
    head = path.convert_to_shape()
    head.name = "Implements arrowhead"
    head.fill.solid()
    head.fill.fore_color.rgb = WHITE
    head.line.color.rgb = LINE
    head.line.width = Pt(2)
    head.shadow.inherit = False


def slide_start(prs):
    """Starting point: the existing program, an example run and its class diagram."""
    s = new_slide(prs, "Starting Point")
    I = Inches
    add_text(s, M, TOP, CW, I(0.45), "Existing program (from the first talk): cash machine simulation",
             size=BODY, color=INK, bold=True)
    y = TOP + I(0.7)

    # Left: the example run
    w = I(4.65)
    add_panel(s, M, y, w, BOTTOM - y, CODE_BG)
    ty = panel_header(s, M, y, w, "EXAMPLE", CODE_DIM, label_size=DIAGRAM)
    rows = []
    for text in CASH_MACHINE_RUN:
        result = text.startswith("Balance")
        rows.append([(text, SMALL, CODE_ACCENT if result else CODE_FG, MONO_FONT, result)])
    add_rich(s, M + PAD, ty, w - 2 * PAD, BOTTOM - PAD - ty, rows, space_after=16)

    # Right: class diagram, Program depends on Account (UML: dashed line, open arrowhead)
    rx = M + w + GAP
    rw = M + CW - rx
    bw = I(5.6)
    bx = rx + (rw - bw) // 2
    cx = bx + bw // 2
    # the diagram is as high as the example panel
    account_y = BOTTOM - uml_height(ACCOUNT_PROPERTIES, ACCOUNT_METHODS)
    program_bottom = uml_class(s, bx, y, bw, "Program", PROGRAM_DESCRIPTION)
    uml_class(s, bx, account_y, bw, "Account", ACCOUNT_DESCRIPTION,
              ACCOUNT_PROPERTIES, ACCOUNT_METHODS)
    uses_arrow(s, cx, program_bottom, cx, account_y)
    add_text(s, cx + I(0.2), program_bottom, I(1.5), account_y - program_bottom, "uses",
             size=DIAGRAM, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)


TASK_QUESTION = "Let us think: how can we implement this?"
# The log file as Excel shows it, for the withdrawals of slide 3
LOG_EXAMPLE = [
    ("Time", "Withdrawal", "Balance"),
    ("2026-12-26 22:57:35", "500,00", "1500,00"),
    ("2026-12-26 22:57:39", "300,00", "1200,00"),
]


def excel_table(s, x, y, col_widths, row_h, rows):
    """Table that looks like an Excel sheet: white cells, thin grid, bold header row."""
    table = s.shapes.add_table(len(rows), len(col_widths), x, y, sum(col_widths),
                               row_h * len(rows)).table
    table.first_row = table.horz_banding = False
    for col, width in zip(table.columns, col_widths):
        col.width = width
    for i, row in enumerate(rows):
        table.rows[i].height = row_h
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_top = cell.margin_bottom = 0
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if i == 0 else PP_ALIGN.RIGHT
            add_run(p, value, SMALL, INK, BODY_FONT, i == 0, False)
            # the borders come before the fill in the cell properties
            for side in ("lnL", "lnR", "lnT", "lnB"):
                cell._tc.get_or_add_tcPr().append(parse_xml(
                    f'<a:{side} {nsdecls("a")} w="9525"><a:solidFill>'
                    f'<a:srgbClr val="BFBFBF"/></a:solidFill></a:{side}>'))
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE


def slide_task(prs):
    """The task that extends the program, an example of the log file and a question to
    the audience."""
    s = new_slide(prs, "Task for the Project Team")
    question_h = Inches(1.25)
    h = BOTTOM - TOP - GAP - question_h
    add_panel(s, M, TOP, CW, h, CARD)
    tx, tw = M + Inches(0.5), CW - Inches(1.0)
    add_rich(s, tx, TOP + Inches(0.25), tw, Inches(1.6), [
        [("Task description:", 28, ACCENT, BODY_FONT, True)],
        [(TASK_DESCRIPTION, 28, INK, BODY_FONT, False)],
    ], space_after=6)
    add_text(s, tx, TOP + Inches(1.97), tw, Inches(0.4), "Example of the Excel file:",
             size=BODY, color=ACCENT, bold=True)
    excel_table(s, tx, TOP + Inches(2.5), [Inches(3.2), Inches(2.2), Inches(2.2)],
                Inches(0.45), LOG_EXAMPLE)

    y = BOTTOM - question_h
    add_panel(s, M, y, CW, question_h, RED_BG)
    add_text(s, M + PAD, y, CW - 2 * PAD, question_h, TASK_QUESTION, size=28,
             color=HL_TEXT, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


# Slides 5 to 8: the Excel library is still open, slide 10 shows the choice of the agent
LIBRARY = "???"


# Slide 5: the first way to implement the task, Account uses the Excel library directly
# (name, description lines); each one uses the next
BEFORE_CHAIN = [    # the existing program, as on slide 3
    ("Program", ["Operates the account", "according to user input"]),
    ("Account", ["Holds the account data"]),
]
VARIANT1_CHAIN = [
    ("Program", ["Operates the account", "according to user input"]),
    ("Account", ["Holds the account data", "and writes Excel file"]),
    (LIBRARY, ["Third-party Excel library"]),
]
VARIANT1_PROS = ["Smallest change: one class, one package"]
VARIANT1_CONS = [
    "Single responsibility for Account is broken: it now has two jobs",
    "Dependency inversion is broken: Account depends directly on the Excel library",
    "Unit tests of Account now write files",
]


# Boxes that are new or changed in a variant, highlighted in dark blue; the
# third-party library is new in every variant
CHANGED = {1: {"Account", LIBRARY},
           2: {"Program", "ExcelLogWriter", LIBRARY},
           3: {"Program", "Account", "ILogWriter", "ExcelLogWriter", LIBRARY}}


def changed_key(s, y):
    """Explains the colour of the changed boxes, at the left margin."""
    key = add_panel(s, M, y, Inches(0.32), Inches(0.32), RED_BG)
    key.adjustments[0] = 0.25
    add_text(s, M + Inches(0.45), y, Inches(2.2), Inches(0.32), "new or changed",
             size=DIAGRAM, color=MUTED, anchor=MSO_ANCHOR.MIDDLE)


def described_box(s, x, y, w, h, name, description, red=False, name_size=BODY):
    """Box of a variant diagram: the name and italic description lines, as on slide 3."""
    box = class_box(s, x, y, w, h, name, description, red=red, size=DIAGRAM)
    name_p, *description_ps = box.text_frame.paragraphs
    name_p.runs[0].font.size = Pt(name_size)
    name_p.space_after = Pt(4)
    for p in description_ps:
        p.runs[0].font.italic = True
    return box


VARIANT_LIST_X = Inches(7.35)   # the lists start at the same place on every variant slide


def uses_down(s, x, top, bottom):
    """Vertical "uses" arrow of a variant diagram with its label."""
    uses_arrow(s, x, top, x, bottom)
    add_text(s, x + Inches(0.2), top, Inches(1), bottom - top, "uses", size=DIAGRAM,
             color=MUTED, anchor=MSO_ANCHOR.MIDDLE)


def variant_lists(s, pros, cons, x=VARIANT_LIST_X):
    """Advantages and disadvantages on the right of a variant slide, one list per click."""
    split = Inches(1.9)
    w = M + CW - x
    appear_on_click(
        s,
        bullet_list(s, x, TOP, w, split, "Advantages", pros),
        bullet_list(s, x, TOP + split, w, BOTTOM - TOP - split, "Disadvantages", cons))


# Diagrams before and after the change (slides 5 and 6): box height and the three rows
# below the headings
STATE_BOX_H = Inches(1.25)
STATE_ROWS = [TOP + Inches(0.6) + k * (BOTTOM - STATE_BOX_H - TOP - Inches(0.6)) // 2
              for k in range(3)]


def state_heading(s, x, w, text):
    add_text(s, x, TOP, w, Inches(0.6), text, size=BODY, color=ACCENT, bold=True,
             align=PP_ALIGN.CENTER)


def state_chain(s, x, w, heading, chain, changed=()):
    """One state of the program as a dependency chain from top to bottom."""
    state_heading(s, x, w, heading)
    for i, (name, description) in enumerate(chain):
        described_box(s, x, STATE_ROWS[i], w, STATE_BOX_H, name, description,
                      red=name in changed, name_size=SMALL)
        if i:
            uses_down(s, x + w // 2, STATE_ROWS[i - 1] + STATE_BOX_H, STATE_ROWS[i])


def state_divider(s, x):
    divider = line(s, x, TOP, x, BOTTOM)
    divider.line.color.rgb = CARD_LINE
    divider.line.width = Pt(1)


def slide_variant1(prs):
    """Variant 1: on the left the dependency chain before and after the change; the lists
    on the right."""
    s = new_slide(prs, "Variant 1: Account Writes the Excel File")
    w = Inches(2.8)
    after_x = VARIANT_LIST_X - Inches(0.35) - w
    state_chain(s, M, w, "Before", BEFORE_CHAIN)
    state_chain(s, after_x, w, "After", VARIANT1_CHAIN, CHANGED[1])
    changed_key(s, BOTTOM - Inches(0.32))
    state_divider(s, (M + w + after_x) // 2)
    variant_lists(s, VARIANT1_PROS, VARIANT1_CONS)


# Slide 6: the way the program in Account/src/Account is built, Program calls both classes
VARIANT2_PROS = [
    "Account stays unchanged",
    "Library swap: only the log class changes",
]
VARIANT2_CONS = [
    "Single responsibility for Program is broken",
    "Easy to forget logging when the program grows",
    "Hard to keep Excel file and account data consistent, e.g. on write errors",
]


def slide_variant2(prs):
    """Variant 2, the current source code: on the left the program before the change, as in
    slide_variant1; after it, Program uses Account and the log class side by side and only
    the log class uses the library. It is called ExcelTransactionLog in the code; the slide
    uses the name from slide_variant3."""
    s = new_slide(prs, "Variant 2: Program as Orchestrator")
    I = Inches
    before_w = I(2.5)
    state_chain(s, M, before_w, "Before", BEFORE_CHAIN)

    aw, bw, bh, row = I(1.6), I(2.35), STATE_BOX_H, STATE_ROWS
    ax = M + before_w + I(0.35)
    bx = ax + aw + I(0.25)
    state_divider(s, (M + before_w + ax) // 2)
    state_heading(s, ax, bx + bw - ax, "After")
    # Program spans both columns, so that both arrows go straight down
    for x, y, w, name, description in [
            (ax, row[0], bx + bw - ax, "Program",
             ["Operates the account according to", "user input and logs every withdrawal"]),
            (ax, row[1], aw, "Account", ["Holds the", "account data"]),
            (bx, row[1], bw, "ExcelLogWriter", ["Writes the Excel file"]),
            (bx, row[2], bw, LIBRARY, ["Third-party", "Excel library"])]:
        described_box(s, x, y, w, bh, name, description, red=name in CHANGED[2],
                      name_size=SMALL)
    changed_key(s, BOTTOM - I(0.32))
    uses_down(s, ax + aw // 2, row[0] + bh, row[1])
    uses_down(s, bx + bw // 2, row[0] + bh, row[1])
    uses_down(s, bx + bw // 2, row[1] + bh, row[2])
    variant_lists(s, VARIANT2_PROS, VARIANT2_CONS, x=bx + bw + I(0.25))


# Slide 7: the third way, Account owns the interface and ExcelLogWriter implements it
VARIANT3_PROS = [
    "Very easy to replace the Excel library",
    "Every withdrawal is logged",
]
VARIANT3_CONS = [
    "Larger change",
    "An initialization mechanism is needed to plug in the ExcelLogWriter",
    "Need a dummy implementation of ILogWriter for unit tests",
]


def slide_variant3(prs):
    """Variant 3: on the left the program before the change, as in slide_variant1; after it,
    Account uses the interface next to it, ExcelLogWriter below implements the interface and
    is the only part that uses the library."""
    s = new_slide(prs, "Variant 3: Adapter Pattern")
    I = Inches
    before_w = I(2.5)
    state_chain(s, M, before_w, "Before", BEFORE_CHAIN)

    aw, bw, bh, row = I(1.6), I(2.35), STATE_BOX_H, STATE_ROWS
    ax = M + before_w + I(0.3)
    bx = ax + aw + I(0.55)      # room for "uses" between the columns
    state_divider(s, (M + before_w + ax) // 2)
    state_heading(s, ax, bx + bw - ax, "After")
    for x, y, w, name, description in [
            (ax, row[0], bx + bw - ax, "Program",
             ["Operates the account", "according to user input"]),
            (ax, row[1], aw, "Account", ["Holds the", "account data"]),
            (bx, row[1], bw, "ILogWriter", ["Interface for logging"]),
            (bx, row[2], bw, "ExcelLogWriter", ["Writes the Excel file"]),
            (ax, row[2], aw, LIBRARY, ["Third-party", "Excel library"])]:
        described_box(s, x, y, w, bh, name, description, red=name in CHANGED[3],
                      name_size=SMALL)
    changed_key(s, BOTTOM - I(0.32))
    uses_down(s, ax + aw // 2, row[0] + bh, row[1])
    for y, x1, x2 in [(row[1], ax + aw, bx), (row[2], bx, ax + aw)]:
        uses_arrow(s, x1, y + bh // 2, x2, y + bh // 2)
        add_text(s, ax + aw, y + bh // 2 - I(0.4), bx - ax - aw, I(0.32), "uses",
                 size=DIAGRAM, color=MUTED, align=PP_ALIGN.CENTER)
    bc = bx + bw // 2
    implements_arrow(s, bc, row[2], bc, row[1] + bh)
    add_text(s, bc - I(1.7), row[1] + bh, I(1.5), row[2] - row[1] - bh, "implements",
             size=DIAGRAM, color=MUTED, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    variant_lists(s, VARIANT3_PROS, VARIANT3_CONS, x=bx + bw + I(0.2))


def slide_compare(prs):
    """Question to the audience: the diagrams of the three variants side by side, laid out
    as on their own slides, with class names only."""
    s = new_slide(prs, "What Should We Prefer?")
    I = Inches
    bh, top = I(0.65), TOP + I(1.3)
    space = I(0.5)                      # between the variants
    wide = (CW - 2 * space) // 3        # every variant has the same width
    lw, rw = I(1.35), I(1.8)            # boxes in a diagram with two columns
    right_dx = wide - rw                # where its right column starts

    def rows(n):
        return [top + k * (BOTTOM - bh - top) // (n - 1) for k in range(n)]

    def heading(x, w, number, name):
        for y, h, text, size, color, bold in (
                (TOP, I(0.45), f"Variant {number}", BODY, ACCENT, True),
                (TOP + I(0.45), I(0.4), name, DIAGRAM, INK, False)):
            add_text(s, x, y, w, h, text, size=size, color=color,
                     bold=bold, align=PP_ALIGN.CENTER)

    def box(variant, x, y, w, name):
        shape = class_box(s, x, y, w, bh, name, red=name in CHANGED[variant],
                          size=DIAGRAM, wrap=False)
        # narrower than MONO_FONT: two boxes and the arrow fit side by side
        shape.text_frame.paragraphs[0].runs[0].font.name = BODY_FONT

    def down(x, y1, y2):
        uses_arrow(s, x, y1 + bh, x, y2)

    # Variant 1: one chain, centred in its column
    x1, y = M, rows(3)
    heading(x1, wide, 1, "Account writes file")
    for k, name in enumerate(["Program", "Account", LIBRARY]):
        box(1, x1 + (wide - rw) // 2, y[k], rw, name)
        if k:
            down(x1 + wide // 2, y[k - 1], y[k])

    # Variant 2: Program spans both columns
    x2, y = x1 + wide + space, rows(3)
    right = x2 + right_dx
    heading(x2, wide, 2, "Program as orchestrator")
    box(2, x2, y[0], wide, "Program")
    box(2, x2, y[1], lw, "Account")
    box(2, right, y[1], rw, "ExcelLogWriter")
    box(2, right, y[2], rw, LIBRARY)
    down(x2 + lw // 2, y[0], y[1])
    down(right + rw // 2, y[0], y[1])
    down(right + rw // 2, y[1], y[2])

    # Variant 3: the adapter implements the interface
    x3, y = x2 + wide + space, rows(4)
    right = x3 + right_dx
    heading(x3, wide, 3, "Adapter pattern")
    for k, name in enumerate(["Program", "Account", "ILogWriter"]):
        box(3, x3, y[k], lw, name)
        if k:
            down(x3 + lw // 2, y[k - 1], y[k])
    box(3, right, y[2], rw, "ExcelLogWriter")
    box(3, right, y[3], rw, LIBRARY)
    implements_arrow(s, right, y[2] + bh // 2, x3 + lw, y[2] + bh // 2)
    down(right + rw // 2, y[2], y[3])

    changed_key(s, BOTTOM + I(0.1))

    for x in (x2, x3):
        divider = line(s, x - space // 2, TOP, x - space // 2, BOTTOM)
        divider.line.color.rgb = CARD_LINE
        divider.line.width = Pt(1)


# Slide 9: the questions that decide between the variants
ARCHITECT_QUESTIONS = [
    "Is this a quick demo or a long-lived, growing product?",
    "Which third-party Excel library should we use?",
    "If writing fails (e.g. file is open), do we block the withdrawal?",
    "Will other log targets follow (CSV, database)?",
    "Will the Account class be reused elsewhere?",
    "Do our other projects have a standard plug-in mechanism?",
]
ARCHITECT_DECISION = "The answers drive the decision"


def slide_questions(prs):
    """Questions of an architect in a card; the decision below, highlighted as on
    slide_task, appears on click."""
    s = new_slide(prs, "What an Architect Asks")
    decision_h = Inches(1.0)
    h = BOTTOM - TOP - GAP - decision_h
    add_panel(s, M, TOP, CW, h, CARD)
    questions = add_rich(s, M + Inches(0.5), TOP, CW - Inches(1.0), h,
                         [[(q, 28, INK, BODY_FONT, False)] for q in ARCHITECT_QUESTIONS],
                         space_after=0)
    questions.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, para in enumerate(questions.text_frame.paragraphs):
        para.space_before = Pt(14 if i else 0)
        bullet(para)

    y = BOTTOM - decision_h
    panel = add_panel(s, M, y, CW, decision_h, RED_BG)
    text = add_text(s, M + PAD, y, CW - 2 * PAD, decision_h, ARCHITECT_DECISION, size=28,
                    color=HL_TEXT, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    decision = s.shapes.add_group_shape([panel, text])
    decision.name = "Decision"
    appear_on_click(s, decision)


# Slide 10: what the agent delivered, from commit 73f2082 (all files but docs/prompts.md)
AGENT_RESULT = [    # (block, [(label, value)])
    ("Architecture decisions", [("Structure", "Program as orchestrator"),
                                ("New library", "ClosedXML 0.105.1")]),
    ("Implementation statistics", [("Files", "4 changed, 3 added"),
                                   ("Lines", "164 added, 2 removed")]),
]
# The disadvantages of the chosen variant, see slide_variant2
AGENT_MESSAGE = "The AI agent silently accepted the disadvantages of Variant 2 for us."


def slide_agent(prs):
    """The task again as the prompt, below it what the agent changed; on the right the
    number of questions it asked;
    the message below, highlighted as on slide_questions, appears on click."""
    s = new_slide(prs, "Let the AI Agent Decide")
    I = Inches
    msg_h = I(1.0)
    h = BOTTOM - TOP - GAP - msg_h
    w = I(9.2)

    # Left: the prompt (the task of slide 4), below it the decisions and the statistics
    prompt_h, gap = I(1.5), I(0.2)
    tx, tw = M + PAD, w - 2 * PAD
    add_panel(s, M, TOP, w, prompt_h, CODE_BG)
    add_text(s, tx, TOP + I(0.18), tw, I(0.35), "PROMPT", size=DIAGRAM, color=CODE_DIM, bold=True)
    add_text(s, tx, TOP + I(0.58), tw, I(0.75), TASK_DESCRIPTION, size=SMALL,
             color=CODE_FG)

    # one block under the other: the heading on the left, its values on the right
    bh = (h - prompt_h - 2 * gap) // 2
    head_w, label_w, row_h = I(2.6), I(1.75), I(0.45)
    for k, (head, rows) in enumerate(AGENT_RESULT):
        by = TOP + prompt_h + gap + k * (bh + gap)
        add_panel(s, M, by, w, bh, CARD)
        add_text(s, tx, by, head_w - PAD, bh, head, size=SMALL, color=ACCENT, bold=True,
                 anchor=MSO_ANCHOR.MIDDLE)
        y = by + (bh - len(rows) * row_h) // 2
        for label, value in rows:
            add_text(s, tx + head_w, y, label_w, row_h, label, size=BODY, color=MUTED,
                     anchor=MSO_ANCHOR.MIDDLE)
            add_text(s, tx + head_w + label_w, y, tw - head_w - label_w, row_h, value,
                     size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
            y += row_h

    # Right: the number of questions
    rx = M + w + GAP
    rw = M + CW - rx
    add_panel(s, rx, TOP, rw, h, CARD)
    add_text(s, rx + PAD, TOP + I(0.5), rw - 2 * PAD, I(1.0), "Questions asked by the AI agent:",
             size=BODY, color=INK, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, rx + PAD, TOP + I(1.5), rw - 2 * PAD, h - I(1.8), "0", size=138,
             color=ACCENT, font=HEAD_FONT, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE)

    y = BOTTOM - msg_h
    panel = add_panel(s, M, y, CW, msg_h, RED_BG)
    text = add_text(s, M + PAD, y, CW - 2 * PAD, msg_h, AGENT_MESSAGE, size=28,
                    color=HL_TEXT, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    message = s.shapes.add_group_shape([panel, text])
    message.name = "Message"
    appear_on_click(s, message)


# Slide 11: (quality, what the agent's decision affects in the example), short; the facts
# are from commit 73f2082, the packages are the transitive dependencies of ClosedXML 0.105.1
IMPACTS = [
    ("Maintainability", "Logging code inside Program"),
    ("Licensing", "License of ClosedXML"),
    ("Security", "Security audit of ClosedXML and its 7 dependencies"),
    ("Testability", "Tests for logging in Program"),
    ("Development speed", "Effort for new log targets"),
    ("Reliability", "Completeness of the log"),
]
IMPACT_RULE = "Wrong architecture decisions are costly and can kill a product."
# Slide 12: every item fits on one line
AGENT_PRACTICES = [
    "Check architecture changes during code review",
    "Give AI agents clear architecture rules (AGENTS.md, CLAUDE.md)",
    "Use tools for architecture checks",
    "Establish an architecture decision process (stakeholders, alternatives, decision)",
]
AGENT_RULE = "The architect is responsible, so the architect decides, not the AI."


CONCLUSION_H = Inches(1.0)


def conclusion(s, text):
    """Highlighted conclusion at the bottom of a slide; appears on click."""
    y = BOTTOM - CONCLUSION_H
    panel = add_panel(s, M, y, CW, CONCLUSION_H, RED_BG)
    label = add_text(s, M + PAD, y, CW - 2 * PAD, CONCLUSION_H, text, size=28, color=HL_TEXT,
                     bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    group = s.shapes.add_group_shape([panel, label])
    group.name = "Conclusion"
    appear_on_click(s, group)


def slide_impact(prs):
    """What the agent's decisions affect: one row per quality in a card, the quality on the
    left and what is affected in the example on the right; below it the conclusion."""
    s = new_slide(prs, "What the AI Agent's Decisions Affect")
    h, pad_y = BOTTOM - TOP - GAP - CONCLUSION_H, Inches(0.2)
    add_panel(s, M, TOP, CW, h, CARD)
    row_h = (h - 2 * pad_y) // len(IMPACTS)
    x, label_w = M + PAD, Inches(3.0)
    for i, (quality, affected) in enumerate(IMPACTS):
        y = TOP + pad_y + i * row_h
        add_text(s, x, y, label_w, row_h, quality, size=BODY, color=ACCENT, bold=True,
                 anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x + label_w, y, CW - 2 * PAD - label_w, row_h, affected, size=BODY,
                 color=INK, anchor=MSO_ANCHOR.MIDDLE)
    conclusion(s, IMPACT_RULE)


def slide_practices(prs):
    """Best practices in a card; the conclusion below appears on click."""
    s = new_slide(prs, "Best Practices Today")
    h, pad_y = BOTTOM - TOP - GAP - CONCLUSION_H, Inches(0.25)
    add_panel(s, M, TOP, CW, h, CARD)
    row_h = (h - 2 * pad_y) // len(AGENT_PRACTICES)
    for i, text in enumerate(AGENT_PRACTICES):
        box = add_text(s, M + PAD, TOP + pad_y + i * row_h, CW - 2 * PAD, row_h, text,
                       size=BODY, color=INK, anchor=MSO_ANCHOR.MIDDLE)
        bullet(box.text_frame.paragraphs[0])
    conclusion(s, AGENT_RULE)


GOAL = ("To become familiar with the approaches to handling the long-term risks "
        "of using third-party libraries.")
QUESTIONS = [
    "Why are third-party libraries a risk?",
    "What can we do about the risk?",
    "How do we isolate a library?",
]


def slide_goal(prs):
    """Goal of the talk and the guiding questions, one card each."""
    s = new_slide(prs, "Today's goal")
    goal_cards(s, GOAL, "What we will look at", QUESTIONS)


# Application groups, left to right
GROUPS = [("Desktop App 1", "Desktop App 2", "Desktop App 3"),
          ("Online App 1", "Online App 2")]
# Left to right: desktop, core, online
FRAMEWORKS = ["Desktop framework", "Core framework", "Online framework"]
# Third-party libraries in the order they appear, one list per click:
# Desktop App 1, Desktop App 2, core and desktop framework, online part
LIBRARY_STEPS = [
    ["UI Forms", "3D toolkit"],
    ["Charts", "Image I/O"],
    ["JSON", "XML", "Logging", "Crypto", "Database", "Reporting"],
    ["Web server", "Cloud", "Compression", "…"],
]
CHIP_W, CHIP_H, CHIP_GAP = Inches(1.22), Inches(0.42), Inches(0.1)


def chip(s, x, y, w, h, text):
    """Small card: one third-party library, styled like applications and frameworks."""
    box = add_panel(s, x, y, w, h, CARD)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = False
    no_margins(tf)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, text, DIAGRAM, INK)
    return box


def layer_box(s, x, y, w, h, name, libs):
    """Light box of an application or a framework: the name, and its third-party
    libraries as a grid of chips below it, rows centred; without libraries the name
    sits in the middle."""
    I = Inches
    add_panel(s, x, y, w, h, CARD)
    if not libs:
        add_text(s, x, y, w, h, name, size=DIAGRAM, color=INK, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        return
    add_text(s, x, y + I(0.12), w, I(0.4), name, size=DIAGRAM, color=INK, bold=True,
             align=PP_ALIGN.CENTER)
    cols = max(1, min(len(libs), (w - 2 * I(0.1) + CHIP_GAP) // (CHIP_W + CHIP_GAP)))
    gy = y + I(0.6)
    for i, lib in enumerate(libs):
        r, c = divmod(i, cols)
        in_row = min(cols, len(libs) - r * cols)
        gx = x + (w - in_row * CHIP_W - (in_row - 1) * CHIP_GAP) // 2
        chip(s, gx + c * (CHIP_W + CHIP_GAP), gy + r * (CHIP_H + CHIP_GAP),
             CHIP_W, CHIP_H, lib)


def slide_product(prs):
    """Minutes 0-3: structure of a long-lived enterprise product, built up click by click:
    Desktop App 1, Desktop App 2, core and desktop framework, the online part, the motto,
    'we depend on them'.
    Each step brings its third-party libraries."""
    s = new_slide(prs, "A long-lived enterprise product")
    I = Inches
    msg_h = I(1.2)
    label_w = I(1.9)
    x0 = M + label_w
    dw = M + CW - x0
    group_h, fw_h = I(1.3), I(0.9)
    app_y = TOP
    fw_y = app_y + group_h + I(0.45)
    lib_y = fw_y + fw_h + I(0.45)
    lib_h = BOTTOM - msg_h - I(0.25) - lib_y

    # Layer labels: applications and third-party come with the first click (together
    # with the empty library layer), frameworks with the first framework
    LAYERS = ((app_y, group_h, "APPLICATIONS", None),
              (fw_y, fw_h, "FRAMEWORKS", None),
              (lib_y, lib_h, "THIRD-PARTY", "libraries, services"))

    def layer_label(k):
        y, h, label, sub = LAYERS[k]
        rows = [[(label, DIAGRAM, MUTED, BODY_FONT, True)]]
        if sub:
            rows.append([(sub, DIAGRAM, MUTED, BODY_FONT, False)])
        box = add_rich(s, M, y, label_w - I(0.2), h, rows, space_after=2)
        box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    def dashed_frame(x, y, w, h, color=MUTED, width=Pt(1.25)):
        """Dashed outline around a group of boxes."""
        f = add_panel(s, x, y, w, h, WHITE)
        f.line.color.rgb = color
        f.line.width = width
        f.line.dash_style = MSO_LINE.DASH
        return f

    def library_layer():
        dashed_frame(x0, lib_y, dw, lib_h)

    # Geometry: two application groups, three frameworks; a lane on the outer side of
    # the frameworks lets the arrow of each group pass down to the libraries
    # All applications have the same width; a group is as wide as its applications
    group_gap = I(0.4)
    gpad, in_gap = I(0.12), I(0.12)
    n_apps = sum(len(g) for g in GROUPS)
    aw = (dw - group_gap - len(GROUPS) * 2 * gpad
          - (n_apps - len(GROUPS)) * in_gap) // n_apps
    gws = [2 * gpad + len(g) * aw + (len(g) - 1) * in_gap for g in GROUPS]
    group_x = [x0, x0 + gws[0] + group_gap]
    group_bottom = app_y + group_h
    lane, f_gap = I(0.6), I(0.3)
    side_w = I(2.6)
    fw_x = [x0 + lane, x0 + lane + side_w + f_gap, M + CW - lane - side_w]
    fw_w = [side_w, dw - 2 * lane - 2 * side_w - 2 * f_gap, side_w]

    libraries = [lib for step in LIBRARY_STEPS for lib in step]
    per_row = (len(libraries) + 1) // 2
    cgap, cpad = I(0.08), I(0.2)   # tight, so the longest name fits at DIAGRAM size
    lw = (dw - 2 * cpad - (per_row - 1) * cgap) // per_row
    row_gap = (lib_h - 2 * CHIP_H) // 3

    def libs(step):
        first = sum(len(st) for st in LIBRARY_STEPS[:step])
        for i, lib in enumerate(LIBRARY_STEPS[step], first):
            cx = x0 + cpad + (i % per_row) * (lw + cgap)
            cy = lib_y + row_gap + (i // per_row) * (CHIP_H + row_gap)
            chip(s, cx, cy, lw, CHIP_H, lib)

    def frame(g):
        dashed_frame(group_x[g], app_y, gws[g], group_h)

    def app(g, k):
        layer_box(s, group_x[g] + gpad + k * (aw + in_gap), app_y + gpad, aw,
                  group_h - 2 * gpad, GROUPS[g][k], [])

    def group_to_framework(g, f):
        """Arrow where the group and the framework overlap."""
        left = max(group_x[g], fw_x[f])
        right = min(group_x[g] + gws[g], fw_x[f] + fw_w[f])
        arrow(s, (left + right) // 2, group_bottom, (left + right) // 2, fw_y)

    def group_to_libraries(g):
        """Arrow in the outer lane: left of the frameworks for the left group,
        right of them for the right group."""
        x = x0 + lane // 2 if g == 0 else M + CW - lane // 2
        arrow(s, x, group_bottom, x, lib_y)

    def framework(f):
        layer_box(s, fw_x[f], fw_y, fw_w[f], fw_h, FRAMEWORKS[f], [])
        x = fw_x[f] + fw_w[f] // 2
        arrow(s, x, fw_y + fw_h, x, lib_y)

    def step(name, *draws):
        """Draw the parts of one click and group them."""
        n = len(s.shapes)
        for draw in draws:
            draw()
        g = s.shapes.add_group_shape(list(s.shapes)[n:])
        g.name = name
        return g

    clicks = [
        step("Desktop App 1", lambda: layer_label(0), lambda: layer_label(2),
             library_layer, lambda: frame(0), lambda: app(0, 0),
             lambda: group_to_libraries(0), lambda: libs(0)),
        step("Desktop App 2", lambda: app(0, 1), lambda: libs(1)),
        step("Core and desktop framework", lambda: layer_label(1), lambda: app(0, 2),
             lambda: framework(0), lambda: framework(1),
             lambda: group_to_framework(0, 0), lambda: group_to_framework(0, 1),
             lambda: libs(2)),
        step("Online", lambda: frame(1), lambda: app(1, 0), lambda: app(1, 1),
             lambda: framework(2), lambda: group_to_framework(1, 1),
             lambda: group_to_framework(1, 2), lambda: group_to_libraries(1),
             lambda: libs(3)),
    ]

    # Motto in two lines, the second one on its own click
    my = BOTTOM - msg_h
    tx, tw = M + PAD, CW - 2 * PAD
    line_h = I(0.45)
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    first = add_text(s, tx, my + I(0.15), tw, line_h,
                     "Millions of lines we wrote, built on dozens of libraries we didn't.",
                     size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    motto = s.shapes.add_group_shape([panel, first])
    motto.name = "Motto"
    depend = add_text(s, tx, my + msg_h - I(0.15) - line_h, tw, line_h,
                      "We don't own them, but we depend on them.",
                      size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    # With the conclusion the third-party layer is outlined in ACCENT: an outline
    # without fill over the grey one, fading in together with the second line
    outline = dashed_frame(x0, lib_y, dw, lib_h, color=ACCENT, width=Pt(2.25))
    outline.fill.background()
    depend = s.shapes.add_group_shape([outline, depend])
    depend.name = "Depend"
    appear_on_click(s, *clicks, motto, depend)


# (library, what happened, question it raises)
CASES = [
    ("3D VISUALIZATION", "Support", "Who keeps the library alive?"),
    ("RAPIDJSON", "Update", "Can we update in time?"),
    ("DATABASE", "License", "May we still use it?"),
]


def slide_cases(prs):
    """Backup: three cases from our product, then the learning objective."""
    s = new_slide(prs, "Thirty years, many libraries")
    I = Inches
    obj_h = I(1.45)
    card_h = BOTTOM - TOP - GAP - obj_h
    cw = (CW - 2 * GAP) // 3
    for i, (library, event, question) in enumerate(CASES):
        cx = M + i * (cw + GAP)
        add_panel(s, cx, TOP, cw, card_h, CARD)
        add_text(s, cx + PAD, TOP + PAD, cw - 2 * PAD, I(0.4), library,
                 size=LABEL, color=MUTED, bold=True)
        add_text(s, cx + PAD, TOP + PAD + I(0.6), cw - 2 * PAD, I(0.8), event,
                 size=40, color=ACCENT, font=HEAD_FONT, bold=True)
        add_text(s, cx + PAD, TOP + card_h - PAD - I(1.0), cw - 2 * PAD, I(1.0), question,
                 size=BODY, color=INK, anchor=MSO_ANCHOR.BOTTOM)

    oy = BOTTOM - obj_h
    add_panel(s, M, oy, CW, obj_h, CARD)
    box = add_rich(s, M + PAD, oy, CW - 2 * PAD, obj_h, [
        [("LEARNING OBJECTIVE", LABEL, MUTED, BODY_FONT, True)],
        [(OBJECTIVE, BODY, INK, BODY_FONT, True)],
    ], space_after=6)
    box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


# (risk, what it means for you, known examples)
RISKS = [
    ("License change", "New terms you cannot accept", "Terraform, MongoDB"),
    ("End of support", "No fixes, no new platforms", "Python 2"),
    ("Vulnerability", "You have to update now", "Nginx2root, PHP2Shell"),
    ("Breaking change", "The update breaks your code", "AngularJS → Angular 2"),
]


RISK_CONCLUSION = "Managing the dependency risk is a complex process."


def slide_risks(prs):
    """Minutes 3-5: four kinds of risk with known examples on the left; one number from
    research on the right (first click) and the conclusion below (second click)."""
    s = new_slide(prs, "Dependencies are a permanent risk")
    I = Inches
    th = I(0.8)                      # conclusion bar
    bottom = BOTTOM - th - GAP       # risks and research end here
    gw = I(8.5)
    rw, rh = (gw - GAP) // 2, (bottom - TOP - GAP) // 2
    for i, (risk, meaning, examples) in enumerate(RISKS):
        rx = M + (i % 2) * (rw + GAP)
        ry = TOP + (i // 2) * (rh + GAP)
        add_panel(s, rx, ry, rw, rh, CARD)
        tx, tw = rx + PAD, rw - 2 * PAD
        add_text(s, tx, ry + I(0.2), tw, I(0.5), risk,
                 size=BODY, color=INK, font=HEAD_FONT, bold=True)
        add_text(s, tx, ry + I(0.7), tw, I(0.8), meaning, size=BODY, color=INK)
        add_text(s, tx, ry + rh - I(0.2) - I(0.4), tw, I(0.4), examples,
                 size=DIAGRAM, color=MUTED, anchor=MSO_ANCHOR.BOTTOM)

    nx = M + gw + GAP
    nw = M + CW - nx
    nh = bottom - TOP
    research = [
        add_panel(s, nx, TOP, nw, nh, CARD),
        add_text(s, nx + PAD, TOP + PAD, nw - 2 * PAD, I(0.4), "RESEARCH",
                 size=DIAGRAM, color=MUTED, bold=True),
        add_text(s, nx + PAD, TOP + I(0.6), nw - 2 * PAD, I(1.2), "81.5 %",
                 size=66, color=ACCENT, font=HEAD_FONT, bold=True),
        add_text(s, nx + PAD, TOP + I(1.8), nw - 2 * PAD, I(1.2),
                 "of the studied projects keep outdated dependencies",
                 size=BODY, color=INK, bold=True),
        add_text(s, nx + PAD, TOP + nh - PAD - I(0.6), nw - 2 * PAD, I(0.6),
                 "Kula et al., Empirical Software Engineering, 2018 (open-source projects)",
                 size=DIAGRAM, color=MUTED, anchor=MSO_ANCHOR.BOTTOM),
    ]
    research = s.shapes.add_group_shape(research)
    research.name = "Research"

    # Conclusion: one line in ACCENT
    panel = add_panel(s, M, BOTTOM - th, CW, th, CARD)
    tx, tw = M + PAD, CW - 2 * PAD
    text = add_text(s, tx, BOTTOM - th, tw, th, RISK_CONCLUSION,
                    size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    conclusion = s.shapes.add_group_shape([panel, text])
    conclusion.name = "Conclusion"
    appear_on_click(s, research, conclusion)


CODE_LINE = Inches(0.33)    # height of one code line at 18 pt


def code_panel(s, x, y, w, h, label, lines, name=None, name_font=MONO_FONT, size=18):
    """Dark panel with a header line and monospace lines without line numbers."""
    add_panel(s, x, y, w, h, CODE_BG)
    cy = panel_header(s, x, y, w, label, CODE_DIM, name,
                      name_font=name_font)
    pad = Inches(0.2)
    box = add_rich(s, x + pad, cy, w - 2 * pad, y + h - cy,
                   [[(line, size, CODE_FG, MONO_FONT, False)] for line in lines],
                   space_after=2)
    box.text_frame.word_wrap = False


BEFORE = [
    "rapidjson::Value v(name.c_str(), doc.GetAllocator());",
    'doc.AddMember("name", v, doc.GetAllocator());',
    'doc.AddMember("tolerance", tol, doc.GetAllocator());',
]
AFTER = [
    'json.set("name", name);',
    'json.set("tolerance", tol);',
]
PORT = [
    "struct JsonWriter {  // port: owned by us",
    "    virtual ~JsonWriter() {}",
    "    virtual void set(const std::string& key,",
    "                     const std::string& value) = 0;",
    "    virtual void set(const std::string& key,",
    "                     double value) = 0;",
    "};",
]


def slide_isolate(prs):
    """Minutes 5-8: before / after code on top, our interface and the rule below."""
    s = new_slide(prs, "Isolate: design your own interface")
    I = Inches
    lw = I(7.9)
    rx = M + lw + GAP
    rw = M + CW - rx
    h1 = PAD + HEADER + len(BEFORE) * CODE_LINE + I(0.2)
    code_panel(s, M, TOP, lw, h1, "BEFORE", BEFORE, "library API everywhere",
               name_font=BODY_FONT)
    code_panel(s, rx, TOP, rw, h1, "AFTER", AFTER, "our API", name_font=BODY_FONT)

    y2 = TOP + h1 + GAP
    h2 = BOTTOM - y2
    code_panel(s, M, y2, lw, h2, "OUR INTERFACE", PORT, "json_writer.h")

    add_panel(s, rx, y2, rw, h2, CARD)
    add_rich(s, rx + PAD, y2 + PAD, rw - 2 * PAD, h2 - 2 * PAD, [
        [("Design the interface for your needs, not as a copy of the library.",
          BODY, INK, BODY_FONT, True)],
        [("RapidJsonWriter implements it (adapter) and is injected into the application.",
          SMALL, MUTED, BODY_FONT, False)],
    ], space_after=14)


# Risk matrix: rows = probability, columns = loss
COLUMNS = ["Low loss", "High loss"]
ROWS = [("Unlikely", ["Retain", "Transfer"]),
        ("Likely", ["Reduce", "Avoid"])]

EVENTS = [
    "Minor update of a JSON library",
    "License change of your database",
    "End of support of a 3D toolkit",
]


def slide_matrix(prs):
    """Minutes 8-13: risk matrix and three events; clicks show 'Isolate', then the rule."""
    s = new_slide(prs, "Where is your risk?")
    I = Inches
    msg_h = I(1.0)
    head_w, head_h = I(1.5), I(0.5)
    cell_w, cell_h, cell_gap = I(2.6), I(1.85), I(0.12)
    bottom = BOTTOM - msg_h - GAP
    cell_h = (bottom - TOP - head_h - cell_gap) // 2

    for c, col in enumerate(COLUMNS):
        cx = M + head_w + c * (cell_w + cell_gap)
        add_text(s, cx, TOP, cell_w, head_h, col, size=SMALL, color=MUTED, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cells = {}
    for r, (row, names) in enumerate(ROWS):
        ry = TOP + head_h + r * (cell_h + cell_gap)
        add_text(s, M, ry, head_w - I(0.15), cell_h, row, size=SMALL, color=MUTED,
                 bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        for c, name in enumerate(names):
            cx = M + head_w + c * (cell_w + cell_gap)
            avoid = name == "Avoid"
            add_panel(s, cx, ry, cell_w, cell_h, RED_BG if avoid else CARD)
            add_text(s, cx, ry + I(0.3), cell_w, I(0.6), name, size=28,
                     color=HL_TEXT if avoid else INK, font=HEAD_FONT, bold=True,
                     align=PP_ALIGN.CENTER)
            cells[name] = (cx, ry)

    # Isolation keeps the probability, lowers the loss: Avoid -> Reduce
    (ax, ay), (bx, _) = cells["Avoid"], cells["Reduce"]
    y = ay + cell_h - I(0.45)
    iso = arrow(s, ax + cell_w // 2, y, bx + cell_w // 2, y)
    iso.line.color.rgb = ACCENT
    iso.line.width = Pt(4)
    iso_label = add_text(s, bx + cell_w // 2, y - I(0.5), ax - bx, I(0.45), "Isolate",
                         size=SMALL, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    isolate = s.shapes.add_group_shape([iso, iso_label])
    isolate.name = "Isolate"

    ex = M + head_w + 2 * cell_w + cell_gap + I(0.5)
    ew = M + CW - ex
    eh = bottom - TOP
    add_panel(s, ex, TOP, ew, eh, CARD)
    ey = panel_header(s, ex, TOP, ew, "THREE EVENTS: WHERE DO THEY BELONG?", MUTED)
    step = (TOP + eh - PAD - ey) // len(EVENTS)
    for i, event in enumerate(EVENTS):
        yy = ey + i * step
        add_text(s, ex + PAD, yy, I(0.5), I(0.6), str(i + 1), size=28, color=ACCENT,
                 bold=True)
        add_text(s, ex + PAD + I(0.5), yy + I(0.05), ew - 2 * PAD - I(0.5), step, event,
                 size=BODY, color=INK)

    my = BOTTOM - msg_h
    panel = add_panel(s, M, my, CW, msg_h, CARD)
    tb = add_rich(s, M + PAD, my, CW - 2 * PAD, msg_h, [
        [("A wrapper does not make a problem less likely. ", BODY, INK, BODY_FONT, True),
         ("It makes it cheaper.", BODY, ACCENT, BODY_FONT, True)],
    ], space_after=0)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    rule = s.shapes.add_group_shape([panel, tb])
    rule.name = "Rule"

    appear_on_click(s, isolate, rule)


TAKEAWAYS = [
    ("You depend on code you don't own",
     "Every library stays with the product for years: license, support, "
     "security and updates come with it."),
    ("Manage the dependency risk",
     "Watch, prevent, and make changes cheap."),
    ("Isolate what you may have to replace",
     "A swap gets cheaper, not free: you still have to maintain the adapter."),
]


# Slide 13: the takeaways of slides 3 to 12
AGENT_TAKEAWAYS = [
    ("The right architecture decision meets your product's requirements",
     "To make it, gather information and weigh the alternatives."),
    ("AI agents may decide without asking",
     "They assume typical needs. Your requirements and constraints may be different."),
    ("The architect is responsible for architecture decisions",
     "Invest in tools, code reviews and AI agent instructions. "
     "But remember: the responsibility is yours."),
]


def slide_agent_takeaways(prs):
    takeaway_slide(prs, "Key Takeaways", AGENT_TAKEAWAYS)


def slide_summary(prs):
    """Last slide: the takeaways of the slides on dependency risks."""
    takeaway_slide(prs, "Key takeaways", TAKEAWAYS)


def takeaway_slide(prs, slide_heading, items):
    """One card with the takeaways, each a heading with its explanation below; they
    appear one per click, the card with the first one."""
    s = new_slide(prs, slide_heading)
    I = Inches
    ch = BOTTOM - TOP
    panel = add_panel(s, M, TOP, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    # Block height from its text (about 90 characters per body line); equal gaps
    # above, between and below the blocks
    head_h, line_h = I(0.6), I(0.42)
    heights = [head_h + math.ceil(len(text) / 90) * line_h for _, text in items]
    gap = (ch - sum(heights)) // (len(items) + 1)
    takeaways = []
    by = TOP + gap
    for i, ((head, text), bh) in enumerate(zip(items, heights)):
        title = add_text(s, tx, by, tw, head_h, head, size=BODY, color=INK,
                         font=HEAD_FONT, bold=True)
        body = add_text(s, tx, by + head_h, tw, bh - head_h, text, size=BODY,
                        color=MUTED)
        by += bh + gap
        group = [panel, title, body] if i == 0 else [title, body]
        takeaway = s.shapes.add_group_shape(group)
        takeaway.name = f"Takeaway {i + 1}"
        takeaways.append(takeaway)
    appear_on_click(s, *takeaways)


# slide_cases, slide_isolate and slide_matrix are not in the deck for now
# (what to do, its key points); one card per action; a key point is a text
# or (text, sub-points)
ACTIONS = [
    ("Know and watch", ["Dependency register",
                        "Automatic vulnerability and license checks"]),
    ("Prevent", [("Third-party evaluation process",
                  ["License check", "Estimation of maintenance costs", "Etc."])]),
    ("Make change cheap", ["Test automation", "CI/CD",
                           ("Architecture changes", ["Library isolation", "Etc."])]),
]
SUB_SIZE = 18   # sub-points of a key point


def bullet(para, indent=Inches(0.35), level=0):
    """Square ACCENT bullet with a hanging indent: wrapped lines start under the text.
    Level 1 puts the bullet where the text of level 0 starts."""
    pPr = para._p.get_or_add_pPr()
    pPr.set("marL", str(int(indent) * (level + 1)))
    pPr.set("indent", str(-int(indent)))
    for tag, attrs in (("a:buClr", None), ("a:buFont", {"typeface": "Arial"}),
                       ("a:buChar", {"char": "▪"})):
        el = pPr.makeelement(qn(tag), attrs or {})
        if tag == "a:buClr":
            clr = el.makeelement(qn("a:srgbClr"), {"val": str(ACCENT)})
            el.append(clr)
        pPr.append(el)


def slide_actions(prs):
    """What to do: one card with three actions, each a heading with its key points
    below; sub-points follow their key point on the same line. The actions appear one
    per click, the card with the first one."""
    s = new_slide(prs, "What can we do about the risk?")
    I = Inches
    ch = BOTTOM - TOP
    panel = add_panel(s, M, TOP, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    # Equal gaps above, between and below the actions; one line per key point
    head_h, line_h = I(0.6), I(0.45)
    heights = [head_h + len(items) * line_h for _, items in ACTIONS]
    gap = (ch - sum(heights)) // (len(ACTIONS) + 1)
    actions = []
    by = TOP + gap
    for i, ((head, items), bh) in enumerate(zip(ACTIONS, heights)):
        title = add_text(s, tx, by, tw, head_h, head, size=BODY, color=INK,
                         font=HEAD_FONT, bold=True)
        rows = []
        for item in items:
            text, subs = item if isinstance(item, tuple) else (item, [])
            row = [(text, BODY, INK, BODY_FONT, False)]
            if subs:
                row.append((": " + ", ".join(sub[0].lower() + sub[1:] for sub in subs),
                            DIAGRAM, MUTED, BODY_FONT, False))
            rows.append(row)
        body = add_rich(s, tx, by + head_h, tw, bh - head_h, rows, space_after=4)
        for para in body.text_frame.paragraphs:
            bullet(para)
        by += bh + gap
        group = [panel, title, body] if i == 0 else [title, body]
        action = s.shapes.add_group_shape(group)
        action.name = head
        actions.append(action)
    appear_on_click(s, *actions)


def layer(s, x, y, w, h, text, red=False):
    """Layer box of the isolation diagram; red: has to change when the library changes."""
    box = add_panel(s, x, y, w, h, RED_BG if red else CARD)
    box.adjustments[0] = BOX_RADIUS / min(w, h)
    box.line.color.rgb = RED_BG if red else MUTED
    box.line.width = Pt(1.25)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, text, DIAGRAM, WHITE if red else INK, bold=red)
    return box


# slide_wrap: a plain adapter, the framework still knows the adapter class
ADAPTER_PROS = [
    "Cheaper library swap: only the adapter is rewritten",
    "Our own API: the adapter is tailored to our needs",
]
ADAPTER_CONS = [
    "One more layer to write and maintain",
    "Works only if nobody bypasses the adapter",
    "Some libraries are too big to hide",
]
# slide_inversion: the adapter behind our own interface
INVERSION_PROS = [
    "Minimal product changes on a library swap: easier to build and test",
]
INVERSION_CONS = [
    "An initialization mechanism is needed to plug in the adapter",
    "Harder to follow in the debugger; virtual calls, data conversions",
]

def bullet_list(s, x, y, w, h, head, items, head_size=BODY, size=BODY):
    """Heading in ACCENT (bold) over a bullet list, in one text box."""
    rows = [[(head, head_size, ACCENT, BODY_FONT, True)]]
    rows += [[(item, size, INK, BODY_FONT, False)] for item in items]
    box = add_rich(s, x, y, w, h, rows, space_after=6)
    for para in box.text_frame.paragraphs[1:]:
        bullet(para, Inches(0.25))
    box.name = head
    return box


def slide_wrap(prs):
    """What to do, part 3: isolate the library behind an adapter."""
    s = new_slide(prs, "Isolate the library: Adapter pattern")
    I = Inches
    # boxes, rows and key as in slide_inversion: the diagrams below their headings and the
    # key below them fill the height of the slide
    bh = I(0.62)
    ky = BOTTOM - I(0.45)
    top, last = TOP + I(0.65), ky - I(0.35) - bh
    row = [top + k * (last - top) // 3 for k in range(4)]
    dw, lane_gap = I(2.0), I(0.4)   # both diagrams equally wide
    head_w = dw + I(0.6)            # headings are wider than the boxes

    # Left: without isolation, applications and framework use the library directly
    lw, lx = dw, M + lane_gap
    lc = lx + lw // 2
    lane = lx - lane_gap
    mid = lx + lw + I(0.45)
    add_text(s, lc - head_w // 2, TOP, head_w, I(0.45), "Without isolation", size=BODY,
             color=INK, bold=True, align=PP_ALIGN.CENTER)
    layer(s, lx, row[0], lw, bh, "Applications", red=True)
    layer(s, lx, row[1], lw, bh, "Framework", red=True)
    layer(s, lx, row[2], lw, bh, "Library")
    arrow(s, lc, row[0] + bh, lc, row[1])
    arrow(s, lc, row[1] + bh, lc, row[2])
    line(s, lx, row[0] + bh // 2, lane, row[0] + bh // 2)
    line(s, lane, row[0] + bh // 2, lane, row[2] + bh // 2)
    arrow(s, lane, row[2] + bh // 2, lx, row[2] + bh // 2)

    # Bottom: the key, at the left as in slide_inversion
    key = add_panel(s, lane, ky, I(0.32), I(0.32), RED_BG)
    key.adjustments[0] = 0.25
    add_text(s, lane + I(0.45), ky - I(0.04), I(5), I(0.4),
             "has to change when the library changes", size=DIAGRAM, color=MUTED)

    divider = line(s, mid, TOP, mid, row[3] + bh)
    divider.line.color.rgb = MUTED
    divider.line.width = Pt(1)
    divider.line.dash_style = MSO_LINE.DASH

    # Right: with isolation, only the adapter knows the library
    rw, rx = dw, mid + I(0.45) + lane_gap
    rc = rx + rw // 2
    rlane = rx - lane_gap   # applications call the adapter directly, past the framework
    right = [
        add_text(s, rc - head_w // 2, TOP, head_w, I(0.45), "With isolation", size=BODY,
                 color=INK, bold=True, align=PP_ALIGN.CENTER),
        layer(s, rx, row[0], rw, bh, "Applications"),
        layer(s, rx, row[1], rw, bh, "Framework"),
        layer(s, rx, row[2], rw, bh, "Adapter", red=True),
        layer(s, rx, row[3], rw, bh, "Library"),
        arrow(s, rc, row[0] + bh, rc, row[1]),
        arrow(s, rc, row[1] + bh, rc, row[2]),
        arrow(s, rc, row[2] + bh, rc, row[3]),
        line(s, rx, row[0] + bh // 2, rlane, row[0] + bh // 2),
        line(s, rlane, row[0] + bh // 2, rlane, row[2] + bh // 2),
        arrow(s, rlane, row[2] + bh // 2, rx, row[2] + bh // 2),
    ]
    with_isolation = s.shapes.add_group_shape(right)
    with_isolation.name = "With isolation"

    # Advantages and disadvantages of the adapter
    px = rx + rw + I(0.5)   # where it starts in slide_inversion
    pw, ph = M + CW - px, (BOTTOM - TOP) * 42 // 100
    pros = bullet_list(s, px, TOP, pw, ph, "Advantages", ADAPTER_PROS)
    cons = bullet_list(s, px, TOP + ph, pw, BOTTOM - TOP - ph, "Disadvantages", ADAPTER_CONS)
    appear_on_click(s, pros, cons)


def slide_inversion(prs):
    """Dependency inversion: the framework depends on our interface,
    the adapter implements it and is the only part that knows the library."""
    s = new_slide(prs, "Isolate the library: Dependency inversion")
    I = Inches
    bw, bh = I(2.0), I(0.62)
    ax = M + I(0.4)
    bx = ax + bw + I(1.4)   # room for "implements" between interface and adapter
    ac, bc = ax + bw // 2, bx + bw // 2
    # the diagram and the legend below it fill the height of the slide
    ky = BOTTOM - I(0.45)
    top, last = TOP + I(0.1), ky - I(0.35) - bh
    row = [top + k * (last - top) // 3 for k in range(4)]

    layer(s, ax, row[0], bw, bh, "Applications")
    layer(s, ax, row[1], bw, bh, "Framework")
    layer(s, ax, row[2], bw, bh, "Interface")
    layer(s, bx, row[2], bw, bh, "Adapter", red=True)
    layer(s, bx, row[3], bw, bh, "Library")

    arrow(s, ac, row[0] + bh, ac, row[1])
    arrow(s, ac, row[1] + bh, ac, row[2])
    # applications use the interface directly, past the framework, as in slide_wrap
    lane = ax - I(0.4)
    line(s, ax, row[0] + bh // 2, lane, row[0] + bh // 2)
    line(s, lane, row[0] + bh // 2, lane, row[2] + bh // 2)
    arrow(s, lane, row[2] + bh // 2, ax, row[2] + bh // 2)
    # The adapter implements our interface: the dependency points to us
    implements_arrow(s, bx, row[2] + bh // 2, ax + bw, row[2] + bh // 2)
    add_text(s, ax + bw, row[2] + bh // 2 - I(0.38), bx - ax - bw, I(0.32), "implements",
             size=DIAGRAM, color=MUTED, align=PP_ALIGN.CENTER)
    arrow(s, bc, row[2] + bh, bc, row[3])

    # Legend below the diagram, as in slide_wrap
    key = add_panel(s, lane, ky, I(0.32), I(0.32), RED_BG)
    key.adjustments[0] = 0.25
    add_text(s, lane + I(0.45), ky - I(0.04), I(5), I(0.4),
             "has to change when the library changes", size=DIAGRAM, color=MUTED)

    # Advantages and disadvantages, one box per click
    px = bx + bw + I(0.4)
    pw, ph = M + CW - px, BOTTOM - TOP
    split = ph * 2 // 5
    pros = bullet_list(s, px, TOP, pw, split, "Advantage", INVERSION_PROS)
    cons = bullet_list(s, px, TOP + split, pw, ph - split, "Disadvantages", INVERSION_CONS)
    appear_on_click(s, pros, cons)


# The builders of the former talk on dependency risks (slide_goal, slide_product, slide_risks,
# slide_actions, slide_wrap, slide_inversion, slide_summary) are not in the deck any more
SLIDES = [slide_title, slide_agent_goal, slide_start, slide_task, slide_variant1,
          slide_variant2, slide_variant3, slide_compare, slide_questions, slide_agent,
          slide_impact, slide_practices, slide_agent_takeaways]


if __name__ == "__main__":
    run(__file__, SLIDES, __doc__)
