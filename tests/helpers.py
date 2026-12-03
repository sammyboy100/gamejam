"""Juega un acto como lo haría una persona: coloca la solución, suelta y, en la defensa en vivo,
vuelve a poner el desmentido cuando se gasta."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from act import Act  # noqa: E402


def play(level, cells, difficulty=None, replace_truths=True):
    act = Act(level, difficulty)
    for r, c in cells:
        if level.zone and level.zone.contains(r, c):
            act.toggle_seed(r, c)
        else:
            act.toggle_truth(r, c)
    act.start()
    truth_card = next((i for i, k in enumerate(act.cards) if k.kind == 'truth'), None)
    for _ in range(act.gens + 5):
        res = act.step()
        if replace_truths and truth_card is not None:
            for kind, value in act.events:
                if kind == 'truth_gone':
                    act.select_card(truth_card)
                    act.place(*value, live=True)
        if res:
            return res[0]
    return 'none'
