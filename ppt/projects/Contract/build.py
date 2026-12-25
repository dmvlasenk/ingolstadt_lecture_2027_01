"""Build ppt/projects/Contract/Contract.pptx.

Usage:
  python ppt/projects/Contract/build.py --slide 5   # rebuild only slide 5, keep the others as they are
  python ppt/projects/Contract/build.py --insert 4  # add new slide 4, keep the others as they are
  python ppt/projects/Contract/build.py --move 4 5  # move slide 4 to position 5
  python ppt/projects/Contract/build.py --all       # rebuild the whole deck (overwrites manual edits)
The current deck is copied to ppt/projects/Contract/backup/ before every write.
Requires: python-pptx (pip install python-pptx)

Style comes from ppt/scripts/deck_style.py.
"""

import math
import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))  # shared modules

from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

from deck_cli import run  # noqa: E402
from deck_style import *  # noqa: E402,F403

TALK = "Design by Contract"
SUBTITLE = ("Vor- und Nachbedingungen sowie Invarianten "
            "in der objektorientierten Programmierung")

# Font sizes: titles TITLE (36), all text BODY (24), diagrams, code and labels DIAGRAM;
# nothing on a slide is smaller than DIAGRAM
DIAGRAM = 20
class_box = partial(class_box, size=DIAGRAM)
goal_cards = partial(goal_cards, label_size=DIAGRAM)


def slide_title(prs):
    """Title slide in the ThirdParties style: no slide title line, large heading
    with a short accent rule below, subtitle and author."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    I = Inches
    x, w = M + I(0.52), CW - I(0.6)
    add_text(s, x, I(1.4), w, I(2.5), TALK,
             size=40, color=INK, font=HEAD_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, I(4.12), I(1.6), I(0.07))
    rule.fill.solid()
    rule.fill.fore_color.rgb = ACCENT
    rule.line.fill.background()
    rule.shadow.inherit = False
    add_text(s, x, I(4.4), w, I(0.9), SUBTITLE, size=BODY, color=MUTED)  # up to 2 lines
    add_text(s, x, I(5.4), w, I(0.4), "Dr. Dmitry Vlasenko", size=BODY, color=MUTED)


GOAL = "Sie lernen, Verträge nach Design by Contract festzulegen."
QUESTIONS = [  # answered on the slide with the takeaways (CONTRACT_TAKEAWAYS)
    "Was ist Design by Contract?",
    "Welche Pflichten legt der Vertrag fest?",
    "Wozu brauchen wir Verträge?",
]


def slide_goal(prs):
    """Goal of the talk and the guiding questions, one card each."""
    s = new_slide(prs, "Lernziel")
    goal_cards(s, GOAL, "Leitfragen", QUESTIONS)


# Account/src/Account/Program.cs, shortened: "..." for reading the values, without the output
ACCOUNT_PROGRAM = [
    'var account = new Account(...);',
    'while (...)',
    '{',
    '    account.Withdraw(...);',
    '    var balance = account.Balance;',
    '}',
]

# What this program does with Account up to the first withdrawal of the example run
# (ACCOUNT_RUN): messages of sequence_diagram
ACCOUNT_CALLS = [
    ("new Account(initialBalance: 2000)", False, None),
    ("Withdraw(withdrawal: 500)", False, None),
    ("Balance.get()", False, None),
    ("1500", True, None),
]

# Inputs and outputs: name, then one (constraint, condition) per line
ACCOUNT_INPUTS = [("initialBalance", [("≥ 0", "")]),
                  ("withdrawal", [("> 0, ≤ Balance", "")])]
ACCOUNT_OUTPUTS = [("Balance", [("≥ 0", "")])]


PRODUCT_CODE_W = Inches(4.65)  # fits the longest code line


# The prompt for the console program Account/src/Account/Program.cs: (label, text) per line
PROGRAM_PROMPT = [
    ("", "Schreibe ein C#-Konsolenprogramm, das das Abheben von Geld an einem "
         "Geldautomaten simuliert."),
    ("Eingabe: ", "Anfangssaldo, danach beliebig viele Abhebungsbeträge"),
    ("Berechnung: ", "Saldo = Saldo – Betrag"),
    ("Ausgabe: ", "der aktuelle Saldo nach jeder Abhebung"),
    ("Struktur: ", "Die gesamte Kontologik soll in einer eigenen Klasse Account "
                  "stehen (Account.cs)."),
]

# Example run of the Account program (its withdrawal prompt shortened to fit the panel)
ACCOUNT_RUN = ["Initial balance: 2000", "Withdrawal: 500", "Balance: 1500",
               "Withdrawal: 300", "Balance: 1200"]


def program_run_panel(s, x, y, w, h, space, run_lines):
    """Code panel with the example run of the program, the balances highlighted; space:
    points between its lines."""
    add_panel(s, x, y, w, h, CODE_BG)
    ty = panel_header(s, x, y, w, "BEISPIEL", CODE_DIM, label_size=DIAGRAM, name_size=DIAGRAM)
    rows = []
    for text in run_lines:
        result = text.startswith("Balance")
        rows.append([(text, DIAGRAM, CODE_ACCENT if result else CODE_FG, MONO_FONT, result)])
    add_rich(s, x + PAD, ty, w - 2 * PAD, y + h - PAD - ty, rows, space_after=space)


def slide_program_prompt(prs):
    """The prompt for the whole program on the left, an example run on the right; the
    next slide shows its class Account."""
    s = new_slide(prs, "Beispiel: Geld abheben am Geldautomaten")
    h = BOTTOM - TOP
    pw = CW - GAP - PRODUCT_CODE_W

    # Prompt card (left)
    add_panel(s, M, TOP, pw, h, CARD)
    y = panel_header(s, M, TOP, pw, "PROMPT", MUTED, label_size=DIAGRAM, name_size=DIAGRAM)
    rows = [([(label, BODY, ACCENT, BODY_FONT, True)] if label else [])
            + [(text, BODY, INK, BODY_FONT, False)] for label, text in PROGRAM_PROMPT]
    add_rich(s, M + PAD, y, pw - 2 * PAD, BOTTOM - PAD - y, rows, space_after=14)

    program_run_panel(s, M + pw + GAP, TOP, PRODUCT_CODE_W, h, space=16,   # right
                      run_lines=ACCOUNT_RUN)


CROSS_RED = RGBColor(0xB3, 0x26, 0x1E)  # "violated" on white: 6.5:1


def sequence_diagram(s, x, y, w, h, calls, roles=None):
    """UML sequence diagram of Program calling Account. calls: (label, is it the returned
    value, (condition, whether it holds) or None); roles: a word below each class name.
    Returns the text boxes of the conditions."""
    I = Inches
    head_w, head_h, bar_w = I(1.9), I(0.75) if roles else I(0.5), I(0.16)
    tail = I(0.1) if calls[-1][1] else I(0.4)  # room for the bar of a last call without answer
    step = (h - head_h - tail) // len(calls)
    caller_x, component_x = x + head_w // 2, x + w - head_w // 2
    for i, (cx, name) in enumerate(((caller_x, "Program"), (component_x, "Account"))):
        lifeline = line(s, cx, y + head_h, cx, y + h)
        lifeline.line.color.rgb = MUTED
        lifeline.line.width = Pt(1.25)
        lifeline.line.dash_style = MSO_LINE.DASH
        lifeline._element.remove(lifeline._element.find(qn("p:style")))  # no theme shadow
        class_box(s, cx - head_w // 2, y, head_w, head_h, name, [roles[i]] if roles else ())

    def activation(cx, top, bottom):
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx - bar_w // 2, top, bar_w, bottom - top)
        bar.fill.solid()
        bar.fill.fore_color.rgb = CARD_LINE
        bar.line.color.rgb = ACCENT
        bar.line.width = CARD_BORDER
        bar.shadow.inherit = False

    ys = [y + head_h + (i + 1) * step for i in range(len(calls))]
    activation(caller_x, y + head_h + I(0.15), y + h)
    for i, (_, returned, _) in enumerate(calls):
        if not returned:    # active until the value is returned, or only briefly
            answered = i + 1 < len(ys) and calls[i + 1][1]
            activation(component_x, ys[i], ys[i + 1] if answered else ys[i] + I(0.3))

    x1, x2 = caller_x + bar_w // 2, component_x - bar_w // 2
    checks = []
    for ay, (label, returned, check) in zip(ys, calls):
        if returned:    # dashed, back to the caller
            arrow(s, x2, ay, x1, ay).line.dash_style = MSO_LINE.DASH
        else:
            arrow(s, x1, ay, x2, ay)
        label_w = I(2.4) if check else x2 - x1 - I(0.15)
        add_text(s, x1 + I(0.15), ay - I(0.38), label_w, I(0.33), label, size=DIAGRAM,
                 color=ACCENT if returned else INK, bold=returned)
        if check:
            condition, holds = check
            checks.append(add_rich(s, x1 + I(2.5), ay - I(0.38), I(1.15), I(0.33), [
                [(f"{condition} ", DIAGRAM, ACCENT, BODY_FONT, True),
                 ("✓" if holds else "✗", DIAGRAM, OK_GREEN if holds else CROSS_RED,
                  "Segoe UI Symbol", True)]], space_after=0))
    return checks


def slide_account_class(prs):
    """What Claude generated from the prompt of the slide before: on the left the program
    and below it the first withdrawal of its example run, on the right a sequence diagram of
    its calls to the class Account."""
    s = new_slide(prs, "Ablauf des Programms")
    h = Inches(3.1)         # fits the program
    dw = Inches(6.3)        # leaves room for the longest code line
    pw = CW - GAP - dw

    add_panel(s, M, TOP, pw, h, CODE_BG)
    add_text(s, M + PAD, TOP + PAD, pw - 2 * PAD, Inches(0.4), "Program.cs", size=DIAGRAM,
             color=CODE_ACCENT, font=MONO_FONT, bold=True)   # file name only
    y = TOP + PAD + HEADER
    add_rich(s, M + PAD, y, pw - 2 * PAD, TOP + h - y,
             [[(code, DIAGRAM, CODE_FG, MONO_FONT, False)] for code in ACCOUNT_PROGRAM],
             space_after=0)
    program_run_panel(s, M, TOP + h + GAP, pw, BOTTOM - TOP - h - GAP, space=6,
                      run_lines=ACCOUNT_RUN[:3])
    sequence_diagram(s, M + pw + GAP, TOP, dw, BOTTOM - TOP, ACCOUNT_CALLS)


ACCOUNT_MSG_H = Inches(0.7)    # height of the question and of the answer card
# height of the diagram and the constraint cards above them
ACCOUNT_H = BOTTOM - TOP - 2 * (ACCOUNT_MSG_H + GAP)


LIST_INDENT = Inches(0.25)


def bullet_item(p):
    """Turn the paragraph into a list item with a small ACCENT square, like in the
    Architecture deck."""
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(LIST_INDENT)))
    pPr.set("indent", str(-int(LIST_INDENT)))
    color = pPr.makeelement(qn("a:buClr"), {})
    color.append(color.makeelement(qn("a:srgbClr"), {"val": str(ACCENT)}))
    pPr.append(color)
    pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": "Arial"}))
    pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "▪"}))


def constraint_list_card(s, x, w, h, label, entries, name_w=None, top=TOP):
    """Card with a label and a bullet list of entries (name, [(constraint, condition), ...]).
    With name_w the first constraint is on the line of its name, in a column that far from
    the left, and further lines are below the name; otherwise all constraints are below the
    name. Returns their text boxes."""
    add_panel(s, x, top, w, h, CARD)
    x, w = x + PAD, w - 2 * PAD
    text_w = w + Inches(0.1)  # slightly into the right padding: the longest line just fits
    add_text(s, x, top + PAD, text_w, Inches(0.35), label, size=DIAGRAM, color=ACCENT, bold=True)
    line_h, gap = Inches(0.41), Inches(0.12)
    y = top + PAD + Inches(0.45)
    constraints = []
    for name, items in entries:
        box = add_text(s, x, y, name_w or w, line_h, name, size=BODY, color=INK)
        bullet_item(box.text_frame.paragraphs[0])
        if not name_w:
            y += line_h
        rows = [([(constraint, BODY, ACCENT, BODY_FONT, True)] if constraint else [])
                + ([(condition, BODY, INK, BODY_FONT, False)] if condition else [])
                for constraint, condition in items]
        # A single line starts in the column; of several only the first one is indented to it
        dx = name_w if name_w and len(items) == 1 else LIST_INDENT
        box = add_rich(s, x + dx, y, text_w - dx, len(items) * line_h, rows, space_after=0)
        if name_w and len(items) > 1:
            box.text_frame.paragraphs[0]._p.get_or_add_pPr().set("indent", str(int(name_w - dx)))
        constraints.append(box)
        y += len(items) * line_h + gap
    return constraints


INPUT_NAME_W = Inches(2.22)  # fits "initialBalance"


def slide_account(prs):
    """The constraints: on the left the sequence diagram of the slide before, next to it
    a card with the inputs above one with the outputs; below the question where the
    checks belong. Each click shows the constraints of the next entry, the last one the
    answer."""
    s = new_slide(prs, "Einschränkungen für Ein- und Ausgaben")
    ph = ACCOUNT_H
    w = Inches(4.6)         # fits the longest constraint
    x, h = M + CW - w, (ph - GAP) // 2
    sequence_diagram(s, M, TOP, CW - GAP - w, ph, ACCOUNT_CALLS)
    constraints = (
        constraint_list_card(s, x, w, h, "Eingaben", ACCOUNT_INPUTS, name_w=INPUT_NAME_W)
        + constraint_list_card(s, x, w, h, "Ausgaben", ACCOUNT_OUTPUTS, name_w=INPUT_NAME_W,
                               top=TOP + h + GAP))

    # Bottom: where the checks belong; the answer appears with the last click
    msg_h = ACCOUNT_MSG_H
    qy = TOP + ph + GAP
    ay = BOTTOM - msg_h
    add_panel(s, M, qy, CW, msg_h, CARD)
    add_text(s, M + PAD, qy, CW - 2 * PAD, msg_h,
             "Wo sollte die Logik für diese Einschränkungen stehen?",
             size=BODY, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    answer = s.shapes.add_group_shape([
        add_panel(s, M, ay, CW, msg_h, CARD),
        add_text(s, M + PAD, ay, CW - 2 * PAD, msg_h,
                 "Am besten in der Account-Klasse selbst: Wir brauchen einen Vertrag (Contract).",
                 size=BODY, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)])
    answer.name = "Answer"

    appear_on_click(s, *constraints, answer)


# The contract as a mutual promise: what the caller and what the component guarantees
CONTRACT_IDEA = ("Wenn Sie versprechen, die Komponente nur mit erfüllter Vorbedingung aufzurufen,",
                 "dann verspricht die Komponente, dass nach dem Aufruf die Nachbedingung gilt.")

# What holds after each call: name, then one (constraint, condition) per line
ACCOUNT_POSTCONDITIONS = [("new Account:", [("Balance == initialBalance", "")]),
                          ("Withdraw:", [("Balance == old Balance – withdrawal", "")])]


# Bertrand Meyer's idea in our own words (a paraphrase, so no quotation marks and "Vgl.")
CONTRACT_MEYER = ("Die Beziehung zwischen einer Klasse und ihren Clients (Aufrufern) wird als formale "
                  "Vereinbarung betrachtet, die die Rechte und Pflichten jeder Partei ausdrückt.")
CONTRACT_SOURCE = ("Vgl. Meyer, B. (1997): Object-Oriented Software Construction, 2. Aufl., "
                   "Prentice Hall.")


def slide_contract_idea(prs):
    """The idea of the contract: on top how Meyer defines it, below it the inputs of the
    slide before as preconditions and the postconditions of each call, at the bottom the
    mutual promise."""
    s = new_slide(prs, "Design by Contract")
    qh = Inches(1.45)
    add_panel(s, M, TOP, CW, qh, CARD)
    idea = add_rich(s, M + PAD, TOP, CW - 2 * PAD, qh, [
        [(CONTRACT_MEYER, BODY, INK, BODY_FONT, False)],
        [(CONTRACT_SOURCE, DIAGRAM, MUTED, BODY_FONT, False)]])
    idea.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    top = TOP + qh + GAP
    w, h = (CW - GAP) // 2, BOTTOM - STRATEGY_H - GAP - top
    constraint_list_card(s, M, w, h, "Vorbedingungen für die Account-Eingaben",
                         ACCOUNT_INPUTS, name_w=INPUT_NAME_W, top=top)
    constraint_list_card(s, M + w + GAP, w, h, "Nachbedingungen",
                         ACCOUNT_POSTCONDITIONS, top=top)
    strategy_message(s, CONTRACT_IDEA)


# The example: what Program does with Account and what comes back: (label, is it the
# returned value, (pre- or postcondition, whether it holds) or None)
CONTRACT_CALLS = [
    ("new Account(2000)", False, ("≥ 0", True)),
    ("Withdraw(2500)", False, ("≤ 2000", False)),
    ("Balance.get()", False, None),
    ("–500", True, None),
]

# Who is to blame when a condition is violated: (condition, remark, who, class)
BLAME = [
    ("Vorbedingung", None, "der Client", "Program"),
    ("Nachbedingung", "(bei erfüllter Vorbedingung)", "die Komponente", "Account"),
]
# The same with the invariant, for the slides after its introduction
BLAME_INVARIANT = BLAME + [("Invariante", None, "die Komponente", "Account")]
CONTRACT_BENEFITS = [  # (benefit, explanation)
    ("Klare Verantwortung:", "jede Bedingung gehört genau einer Seite"),
    ("Keine doppelten Prüfungen:", "weniger Code, weniger Komplexität"),
    ("Fehler früh finden:", "die verletzte Bedingung zeigt die Ursache"),
    ("Ausführbare Spezifikation:", "auch für KI-generierten Code"),
]
CONTRACT_MOTTO = ("Ohne Vertrag gibt es ein falsches Ergebnis.",
                  "Mit Vertrag gibt es einen Verantwortlichen.")


def blame_table(s, x, y, w, h, col, entries=BLAME):
    """Card with a small table: which violated condition is whose fault. col: width of the
    first column. Returns it as one group."""
    I = Inches
    tx, tw = x + PAD, w - 2 * PAD
    head_h = I(0.35)
    table = [add_panel(s, x, y, w, h, CARD)]
    for label_x, label in ((tx, "Verletzt"), (tx + col, "Schuld hat")):
        table.append(add_text(s, label_x, y + PAD, tw - col, head_h, label, size=DIAGRAM,
                              color=ACCENT, bold=True))
    row_y = y + PAD + head_h + I(0.1)
    row_h = (y + h - I(0.05) - row_y) // len(entries)
    for i, (condition, remark, who, cls) in enumerate(entries):
        ry = row_y + i * row_h
        rule = line(s, tx, ry, tx + tw, ry)
        rule.line.color.rgb = CARD_LINE
        rule.line.width = CARD_BORDER
        rule._element.remove(rule._element.find(qn("p:style")))  # no theme shadow
        rows = [[(condition, BODY, INK, BODY_FONT, False)]]
        if remark:
            rows.append([(remark, DIAGRAM, MUTED, BODY_FONT, False)])
        cell = add_rich(s, tx, ry, col, row_h, rows, space_after=0)
        cell.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        blamed = add_rich(s, tx + col, ry, tw - col, row_h, [
            [(f"{who}:", BODY, ACCENT, BODY_FONT, True)],
            [(cls, BODY, INK, MONO_FONT, True)]], space_after=0)
        blamed.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        table += [rule, cell, blamed]
    table = s.shapes.add_group_shape(table)
    table.name = "Blame"
    return table


def slide_contract_why(prs):
    """Why a contract: on top the example with a wrong result and the question who is to
    blame, below it on the left a sequence diagram of Program and Account with the values
    of the example, on the right the answer as a small table; at the bottom the sentence to
    remember. The checked conditions, table and sentence appear one
    per click."""
    s = new_slide(prs, "Wozu brauchen wir den Vertrag?")
    I = Inches

    # Top: the example and the question
    qy, qh = TOP, STRATEGY_H
    add_panel(s, M, qy, CW, qh, CARD)
    question = add_rich(s, M + PAD, qy, CW - 2 * PAD, qh, [
        [("Beispiel: initialBalance = 2000, withdrawal = 2500  →  ", BODY, INK, BODY_FONT, False),
         ("Balance = –500", BODY, ACCENT, BODY_FONT, True)],
        [("Wer hat den Fehler gemacht?", BODY, INK, BODY_FONT, True)]], space_after=0)
    question.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    # Left below it: caller and component
    y = qy + qh + GAP
    h = BOTTOM - STRATEGY_H - GAP - y
    dw = I(5.75)
    checks = sequence_diagram(s, M, y, dw, h, CONTRACT_CALLS, roles=("Client", "Komponente"))

    # Right: who is to blame
    bx = M + dw + GAP
    w = M + CW - bx
    table = blame_table(s, bx, y, w, h, col=I(3.33))

    # Bottom: the sentence to remember
    my = BOTTOM - STRATEGY_H
    panel = add_panel(s, M, my, CW, STRATEGY_H, RED_BG)
    text = add_rich(s, M + PAD, my, CW - 2 * PAD, STRATEGY_H,
                    [[(sentence, BODY, HL_TEXT, BODY_FONT, True)] for sentence in CONTRACT_MOTTO],
                    space_after=0)
    text.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    motto = s.shapes.add_group_shape([panel, text])
    motto.name = "Motto"

    appear_on_click(s, *checks, table, motto)


# Text with the key words marked: a list of (text, is it a key word)
INVARIANT_IDEA = [("Eine Klasseninvariante ist eine Bedingung, die die ", False),
                  ("gültigen Zustände", True),
                  (" der Objekte einer Klasse beschreibt:", False)]
# Who has to care for the invariant: list items, each with its lines
INVARIANT_DUTIES = [
    [[("Jeder Konstruktor muss sie ", False), ("herstellen", True), (".", False)]],
    [[("Jede öffentliche Methode", False)],
     [("–  darf sie am Anfang ", False), ("voraussetzen", True), (",", False)],
     [("–  muss sie am Ende ", False), ("wiederherstellen", True), (".", False)]],
]


def slide_invariant(prs):
    """The invariant: on top its definition with the duties of constructors and methods,
    below it the invariant of Account, at the bottom who is to blame. The duties, the
    example and the conclusion appear one per click."""
    s = new_slide(prs, "Invariante: Was immer gelten muss")
    I = Inches
    tx, tw = M + PAD, CW - 2 * PAD
    line_h, gap = I(0.41), I(0.12)

    def marked(parts):
        return [(text, BODY, ACCENT if key else INK, BODY_FONT, key) for text, key in parts]

    # Bottom up: the conclusion, the example, the definition in the space above them
    my = BOTTOM - ACCOUNT_MSG_H
    eh = I(1.3)
    ey = my - GAP - eh
    add_panel(s, M, TOP, CW, ey - GAP - TOP, CARD)
    y = TOP + PAD
    add_rich(s, tx, y, tw, 2 * line_h, [marked(INVARIANT_IDEA)])
    y += 2 * line_h + gap
    duties = []
    for item in INVARIANT_DUTIES:
        h = len(item) * line_h
        box = add_rich(s, tx, y, tw, h, [marked(parts) for parts in item], space_after=0)
        first, *others = box.text_frame.paragraphs
        bullet_item(first)
        for p in others:
            p._p.get_or_add_pPr().set("marL", str(int(2 * LIST_INDENT)))
        duties.append(box)
        y += h + gap

    panel = add_panel(s, M, ey, CW, eh, CARD)
    text = add_rich(s, tx, ey, tw, eh, [
        [("Jedes Account-Objekt muss diese Invariante erfüllen:", BODY, INK, BODY_FONT, False)],
        [("Balance ≥ 0", BODY, ACCENT, BODY_FONT, True)]])
    text.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    bullet_item(text.text_frame.paragraphs[1])
    example = s.shapes.add_group_shape([panel, text])
    example.name = "Example"

    conclusion = s.shapes.add_group_shape([
        add_panel(s, M, my, CW, ACCOUNT_MSG_H, RED_BG),
        add_text(s, tx, my, tw, ACCOUNT_MSG_H,
                 "Invariante verletzt → Schuld hat die Komponente: Account.",
                 size=BODY, color=HL_TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)])
    conclusion.name = "Conclusion"

    appear_on_click(s, *duties, example, conclusion)


def text_cards(s, entries, name, x=M, w=CW):
    """Cards below each other, each with a heading and its text below it: entries are
    (heading, text or list of lines). Every card has the same space around its text.
    Returns the cards as groups called "<name> <n>"."""
    lines = [[text] if isinstance(text, str) else text for _, text in entries]
    line_h = Inches(0.42)
    text_h = [(1 + len(body)) * line_h for body in lines]
    space = (BOTTOM - TOP - (len(entries) - 1) * GAP - sum(text_h)) // len(entries)
    cards = []
    y = TOP
    for i, ((heading, _), body) in enumerate(zip(entries, lines)):
        h = text_h[i] + space
        panel = add_panel(s, x, y, w, h, CARD)
        # slightly into the right padding: the longest line just fits
        text = add_rich(s, x + PAD, y, w - 2 * PAD + Inches(0.15), h,
                        [[(heading, BODY, ACCENT, BODY_FONT, True)]]
                        + [[(row, BODY, INK, BODY_FONT, False)] for row in body],
                        space_after=4 if len(body) == 1 else 0)
        text.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        card = s.shapes.add_group_shape([panel, text])
        card.name = f"{name} {i + 1}"
        cards.append(card)
        y += h + GAP
    return cards


def slide_contract_benefits(prs):
    """The benefits of the contract: on the left one card each with its explanation, one per
    click, on the right the table of the slide "Wozu brauchen wir den Vertrag?"
    with the invariant added."""
    s = new_slide(prs, "Vorteile des Vertrags")
    tw = Inches(5.6)        # narrow, with the remark on two lines: the cards need the space
    blame_table(s, M + CW - tw, TOP, tw, BOTTOM - TOP, col=Inches(2.6),
                entries=BLAME_INVARIANT)
    appear_on_click(s, *text_cards(s, CONTRACT_BENEFITS, "Benefit", w=CW - GAP - tw))


# The prompt for the tests of Account (two prompts merged and shortened), one entry per line
CONTRACT_TEST_PROMPT = [
    "Schreibe Tests für Account. Leite sie nur aus dem Vertrag ab, nicht aus dem Code.",
    "Ergänze Tests, in denen die Vorbedingungen verletzt werden.",
]
# Examples of the tests: (call, expected result, whether it passes), first those that meet the
# preconditions, then those that violate them; from Account/tests/Account.Tests/AccountTests.cs,
# run with Account before the implementation (no checks)
CONTRACT_TESTS = [
    [("new Account(100)", "Balance = 100", True),
     ("Withdraw(30.50) bei Balance = 100", "Balance = 69.50", True)],
    [("new Account(–100)", "ArgumentException", False),
     ("Withdraw(–50) bei Balance = 100", "ArgumentException, Balance = 100", False),
     ("Withdraw(2500) bei Balance = 2000", "ArgumentException, Balance = 2000", False)],
]


# The prompt for the implementation of Account, one sentence per line
CONTRACT_IMPLEMENT_PROMPT = [
    "Implementiere den Vertrag in Account.cs, sodass alle Tests bestehen.",
    "Ändere die Tests nicht.",
]
# The same tests, run with Account after the implementation: all of them pass
CONTRACT_TESTS_PASSED = [[(call, expected, True) for call, expected, _ in tests]
                         for tests in CONTRACT_TESTS]


def prompt_and_tests(prs, title, prompt, test_groups, conclusion_text):
    """On top the prompt, below it examples of the tests with their expected and actual
    result, at the bottom the conclusion. The tests that meet the preconditions, those that
    violate them and the conclusion appear one per click."""
    s = new_slide(prs, title)
    I = Inches
    tx, tw = M + PAD, CW - 2 * PAD
    ph = I(1.45)            # low: the tests need the space
    add_panel(s, M, TOP, CW, ph, CARD)
    add_text(s, tx, TOP + I(0.14), tw, I(0.35), "PROMPT", size=DIAGRAM, color=MUTED, bold=True)
    add_rich(s, tx, TOP + I(0.5), tw, ph - I(0.6),
             [[(text, BODY, INK, BODY_FONT, False)] for text in prompt],
             space_after=0)

    my = BOTTOM - ACCOUNT_MSG_H
    y = TOP + ph + GAP
    h = my - GAP - y
    head_y = y + I(0.47)    # column titles, below the label
    top = head_y + I(0.36)
    row_h = (y + h - I(0.1) - top) // sum(len(tests) for tests in test_groups)
    expected_x, mark_w = tx + I(5.2), I(1.15)
    mark_x = tx + tw - mark_w
    groups, row = [], 0
    for tests in test_groups:
        shapes = [] if groups else [    # the card and its titles come with the first tests
            add_panel(s, M, y, CW, h, CARD),
            add_text(s, tx, y + I(0.14), tw, I(0.35), "TESTS", size=DIAGRAM, color=MUTED,
                     bold=True),
            *(add_text(s, x, head_y, w, I(0.35), title, size=DIAGRAM, color=ACCENT, bold=True)
              for x, w, title in ((tx, expected_x - tx, "Aufruf"),
                                  (expected_x, mark_x - expected_x, "Erwartet"),
                                  (mark_x, mark_w, "Ergebnis")))]
        for call, expected, passed in tests:
            ry = top + row * row_h
            shapes += [
                add_text(s, tx, ry, expected_x - tx, row_h, call, size=BODY, color=INK,
                         anchor=MSO_ANCHOR.MIDDLE),
                add_text(s, expected_x, ry, mark_x - expected_x, row_h, expected, size=BODY,
                         color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE),
                add_text(s, mark_x, ry, mark_w, row_h, "✓" if passed else "✗", size=BODY,
                         color=OK_GREEN if passed else CROSS_RED, font="Segoe UI Symbol",
                         bold=True, anchor=MSO_ANCHOR.MIDDLE)]
            row += 1
        group = s.shapes.add_group_shape(shapes)
        group.name = f"Tests {len(groups) + 1}"
        groups.append(group)

    conclusion = s.shapes.add_group_shape([
        add_panel(s, M, my, CW, ACCOUNT_MSG_H, RED_BG),
        add_text(s, tx, my, tw, ACCOUNT_MSG_H,
                 conclusion_text,
                 size=BODY, color=HL_TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)])
    conclusion.name = "Conclusion"
    appear_on_click(s, *groups, conclusion)


def slide_contract_tests(prs):
    """From the contract to the tests: some of them fail."""
    prompt_and_tests(prs, "Vom Vertrag zu den Tests", CONTRACT_TEST_PROMPT, CONTRACT_TESTS,
                     "Tests schlagen fehl: Account prüft seine Vorbedingungen noch nicht.")


def slide_contract_implementation(prs):
    """From the contract to the implementation: all tests pass."""
    prompt_and_tests(prs, "Vom Vertrag zur Implementierung", CONTRACT_IMPLEMENT_PROMPT,
                     CONTRACT_TESTS_PASSED,
                     "Alle Tests bestanden: Account prüft jetzt seine Vorbedingungen.")


# Which missing check the tests find: (condition, is its check in the generated code,
# do the tests fail without the check, how to find out)
REVIEW_HEAD = (["Bedingung"], ["Prüfung im Code"], ["Schlagen Tests", "ohne Prüfung fehl?"],
               ["Kontrolle"])  # each with its lines
REVIEW_ROWS = [
    ("Vorbedingung", "sehr wahrscheinlich", "ja", "Tests"),
    ("Nachbedingung", "nicht sicher", "nein", "Code-Review"),
    ("Invariante", "nicht sicher", "nein", "Code-Review"),
]


def slide_contract_review(prs):
    """What the tests do not find: a table with one row per kind of condition, at the bottom
    the conclusion. The first two columns are there from the start; the values of the last
    two appear row by row, one value per click, then the conclusion."""
    s = new_slide(prs, "Was die Tests nicht finden")
    I = Inches
    tx, tw = M + PAD, CW - 2 * PAD
    my = BOTTOM - ACCOUNT_MSG_H
    h = my - GAP - TOP
    col_x = [tx, tx + I(2.95), tx + I(6.45), tx + I(9.6)]
    col_w = [b - a for a, b in zip(col_x, col_x[1:] + [tx + tw])]
    head_h = I(0.7)         # two lines; shorter titles stand on the lower one
    add_panel(s, M, TOP, CW, h, CARD)
    for x, w, label in zip(col_x, col_w, REVIEW_HEAD):
        head = add_rich(s, x, TOP + PAD, w, head_h,
                        [[(text, DIAGRAM, ACCENT, BODY_FONT, True)] for text in label],
                        space_after=0)
        head.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    top = TOP + PAD + head_h + I(0.1)
    row_h = (TOP + h - I(0.05) - top) // len(REVIEW_ROWS)
    answers = []
    for i, cells in enumerate(REVIEW_ROWS):
        y = top + i * row_h
        rule = line(s, tx, y, tx + tw, y)
        rule.line.color.rgb = CARD_LINE
        rule.line.width = CARD_BORDER
        rule._element.remove(rule._element.find(qn("p:style")))  # no theme shadow
        boxes = [add_text(s, x, y, w, row_h, text, size=BODY, color=ACCENT if key else INK,
                          bold=key, anchor=MSO_ANCHOR.MIDDLE)
                 for x, w, text, key in zip(col_x, col_w, cells, (False, False, True, True))]
        answers += boxes[2:]

    conclusion = s.shapes.add_group_shape([
        add_panel(s, M, my, CW, ACCOUNT_MSG_H, RED_BG),
        add_text(s, tx, my, tw, ACCOUNT_MSG_H,
                 "Nachbedingungen und Invarianten brauchen ein Code-Review.",
                 size=BODY, color=HL_TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)])
    conclusion.name = "Conclusion"
    appear_on_click(s, *answers, conclusion)


STRATEGY_H = Inches(1.0)   # height of the strategy message card


def strategy_message(s, lines=("Denken Sie über Ihre Teststrategie nach,",
                                "um die Qualität Ihres Produkts sicherzustellen!")):
    """Light card at the bottom with a two-line conclusion (default: think about your
    test strategy)."""
    bh = STRATEGY_H
    add_panel(s, M, BOTTOM - bh, CW, bh, CARD)
    box = s.shapes.add_textbox(M + PAD, BOTTOM - bh, CW - 2 * PAD, bh)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    no_margins(tf)
    p = tf.paragraphs[0]
    add_run(p, lines[0], BODY, INK, bold=True)
    p.add_line_break()
    add_run(p, lines[1], BODY, INK, bold=True)


# The takeaways of Design by Contract; they follow the guiding questions on slide 2
CONTRACT_TAKEAWAYS = [
    ("Was ist Design by Contract?",
     "Ein Vertrag regelt die Rechte und Pflichten von Client und Komponente."),
    ("Welche Pflichten legt der Vertrag fest?",
     ["– Der Client ist verpflichtet, die Vorbedingungen für die Eingaben zu erfüllen.",
      "– Die Komponente ist verpflichtet, Nachbedingungen und Invarianten zu erfüllen."]),
    ("Wozu brauchen wir Verträge?",
     ["– Die Verantwortung ist klar, Fehler werden früh gefunden.",
      "– Die KI leitet daraus Tests und Code ab. Das Code-Review bleibt nötig."]),
]


def slide_blank(prs):
    """Empty white slide."""
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE


def takeaways_slide(prs, entries):
    """One card with the takeaways, each a heading with its explanation below; the
    takeaways appear one per click, the card with the first one."""
    s = new_slide(prs, "Kernaussagen")
    I = Inches
    ch = BOTTOM - TOP
    panel = add_panel(s, M, TOP, CW, ch, CARD)
    tx, tw = M + 2 * PAD, CW - 4 * PAD
    # Block height from its text (about 90 characters per body line); equal gaps
    # above, between and below the blocks
    head_h, line_h = I(0.45), I(0.42)  # body right below its heading
    # a body is a text or a list of lines
    lines = [[text] if isinstance(text, str) else text for _, text in entries]
    heights = [head_h + sum(math.ceil(len(line) / 90) for line in body) * line_h
               for body in lines]
    gap = (ch - sum(heights)) // (len(entries) + 1)
    takeaways = []
    by = TOP + gap
    for i, ((head, _), text, bh) in enumerate(zip(entries, lines, heights)):
        title = add_text(s, tx, by, tw, head_h, head, size=BODY, color=INK,
                         font=HEAD_FONT, bold=True)
        body = add_rich(s, tx, by + head_h, tw, bh - head_h,
                        [[(line, BODY, MUTED, BODY_FONT, False)] for line in text],
                        space_after=0)
        by += bh + gap
        group = [panel, title, body] if i == 0 else [title, body]
        takeaway = s.shapes.add_group_shape(group)
        takeaway.name = f"Takeaway {i + 1}"
        takeaways.append(takeaway)
    appear_on_click(s, *takeaways)


def slide_contract_summary(prs):
    """The takeaways of Design by Contract."""
    takeaways_slide(prs, CONTRACT_TAKEAWAYS)


SLIDES = [slide_title, slide_goal, slide_program_prompt, slide_account_class,
          slide_account, slide_contract_idea, slide_contract_why, slide_invariant,
          slide_contract_benefits, slide_contract_tests, slide_contract_implementation, slide_contract_review,
          slide_contract_summary, slide_blank]


if __name__ == "__main__":
    run(Path(__file__).resolve(), SLIDES, __doc__)
