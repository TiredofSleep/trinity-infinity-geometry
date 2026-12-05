"""CustomPOS-style troubleshooting: which questions should a support flow ask?

States are faults. Measurements are yes/no or short-answer checks with a cost in
seconds. Target mode only separates faults that need DIFFERENT fixes, so the flow
asks fewer questions than full identification would need."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from orthojump import Measurement, Problem

faults = {
    # fault: (fix, facts)
    "terminal unplugged":      ("reconnect", dict(screen_on=False, wifi=True,  card_reads=False, error_code=None,  receipt=True)),
    "terminal dead battery":   ("charge",    dict(screen_on=False, wifi=True,  card_reads=False, error_code=None,  receipt=True)),
    "wifi down":               ("network",   dict(screen_on=True,  wifi=False, card_reads=True,  error_code="NET", receipt=True)),
    "router DNS issue":        ("network",   dict(screen_on=True,  wifi=True,  card_reads=True,  error_code="NET", receipt=True)),
    "card reader dirty":       ("clean",     dict(screen_on=True,  wifi=True,  card_reads=False, error_code="RD",  receipt=True)),
    "chip reader failed":      ("replace",   dict(screen_on=True,  wifi=True,  card_reads=False, error_code="HW",  receipt=True)),
    "processor declined":      ("call bank", dict(screen_on=True,  wifi=True,  card_reads=True,  error_code="DCL", receipt=True)),
    "printer out of paper":    ("paper",     dict(screen_on=True,  wifi=True,  card_reads=True,  error_code=None,  receipt=False)),
    "printer offline":         ("network",   dict(screen_on=True,  wifi=False, card_reads=True,  error_code=None,  receipt=False)),
}
names = list(faults)
fact = lambda key: (lambda f: faults[f][1][key])

questions = [
    Measurement("Is the screen on?",          fact("screen_on"),  cost=5),
    Measurement("Is Wi-Fi connected?",        fact("wifi"),       cost=15),
    Measurement("Does a card read?",          fact("card_reads"), cost=20),
    Measurement("What error code shows?",     fact("error_code"), cost=10),
    Measurement("Did a receipt print?",       fact("receipt"),    cost=5),
    Measurement("Battery icon flashing?",     lambda f: f == "terminal dead battery", cost=5),
    Measurement("Printer light red?",         lambda f: f == "printer out of paper", cost=3),
]

full = Problem(names, questions)
print("Identify the exact fault (cost-aware greedy):")
print(full.greedy().report())

by_fix = Problem(names, questions, target=lambda f: faults[f][0])
print("\nOnly separate faults that need different fixes:")
sel = by_fix.greedy(); print(sel.report())
print("\ncheapest exact set for fixes:"); print(by_fix.exact(use_cost=True).report())
print("\nredundant in that set:", by_fix.redundant(sel.chosen) or "none")
