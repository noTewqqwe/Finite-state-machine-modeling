from statistics import median
from timeit import repeat


start = "Q0"

signals = {
    "Q0": "Ожидание",
    "Q1": "Дверца открыта",
    "Q2": "Разогрев",
    "Q3": "Пауза",
    "Q4": "Пауза",
    "Q5": "Готово",
}

moves = {}
for state in signals:
    for event in ("открыть", "закрыть", "старт", "таймер"):
        moves[state, event] = state

moves.update({
    ("Q0", "открыть"): "Q1",
    ("Q0", "старт"): "Q2",
    ("Q1", "закрыть"): "Q0",
    ("Q2", "открыть"): "Q3",
    ("Q2", "таймер"): "Q5",
    ("Q3", "закрыть"): "Q4",
    ("Q4", "открыть"): "Q3",
    ("Q4", "старт"): "Q2",
    ("Q5", "открыть"): "Q1",
})

mealy_moves = {}
for key, state in moves.items():
    mealy_moves[key] = (state, signals[state])

sample = [
    "старт", "открыть", "старт", "закрыть", "таймер",
    "старт", "таймер", "открыть", "закрыть", "таймер",
]

rules = [
    ("|#t", "#", False),
    ("#t", "#", False),
    ("|#", "|", True),
    ("#", "Готово", True),
]


class MooreMachine:
    def __init__(self, start, moves, signals):
        self.state = start
        self.moves = moves
        self.signals = signals

    def process(self, event):
        self.state = self.moves[self.state, event]

    def get_output(self):
        return self.signals[self.state]


class MealyMachine:
    def __init__(self, start, moves):
        self.state = start
        self.moves = moves

    def process(self, event):
        self.state, signal = self.moves[self.state, event]
        return signal


def markov(word):
    while True:
        for old, new, stop in rules:
            if old in word:
                word = word.replace(old, new, 1)
                if stop:
                    return word
                break
        else:
            return word


def compare_speed(events):
    def run_moore():
        machine = MooreMachine(start, moves, signals)
        for event in events:
            machine.process(event)
            machine.get_output()

    def run_mealy():
        machine = MealyMachine(start, mealy_moves)
        for event in events:
            machine.process(event)

    moore_time = median(repeat(run_moore, number=1, repeat=7))
    mealy_time = median(repeat(run_mealy, number=1, repeat=7))
    print("\nСравнение времени работы")
    print(f"Число событий: {len(events)}")
    print(f"Мур:  {moore_time * 1000:.3f} мс")
    print(f"Мили: {mealy_time * 1000:.3f} мс")


def main():
    moore = MooreMachine(start, moves, signals)
    mealy = MealyMachine(start, mealy_moves)

    print("Событие   | Мур            | Мили")
    for event in sample:
        moore.process(event)
        signal = mealy.process(event)
        print(f"{event:<9} | {moore.get_output():<14} | {signal}")

    compare_speed(sample * 1000)

    print("\nАлгоритм Маркова")
    for word in ["|||#tt", "||#tt", "|#ttt"]:
        print(f"{word} → {markov(word)}")


if __name__ == "__main__":
    main()
