"""Завдання 1. Застосування алгоритму максимального потоку для логістики.

Моделювання мережі потоків товарів зі складів до магазинів та
обчислення максимального потоку алгоритмом Едмондса-Карпа.
"""

from collections import deque, defaultdict
from typing import Dict


class MaxFlowGraph:
    """Орієнтований граф із пропускними здатностями для пошуку макс. потоку."""

    def __init__(self):
        # capacity[u][v] — залишкова пропускна здатність ребра u -> v.
        self.capacity: Dict[str, Dict[str, int]] = defaultdict(dict)
        # initial[u][v] — початкова пропускна здатність реального ребра.
        self.initial: Dict[str, Dict[str, int]] = defaultdict(dict)
        self.nodes = set()

    def add_edge(self, u: str, v: str, capacity: int) -> None:
        self.capacity[u][v] = self.capacity[u].get(v, 0) + capacity
        self.initial[u][v] = self.initial[u].get(v, 0) + capacity
        # Зворотне ребро з нульовою початковою пропускною здатністю.
        self.capacity[v].setdefault(u, 0)
        self.nodes.add(u)
        self.nodes.add(v)

    def _bfs(self, source: str, sink: str, parent: Dict[str, str]) -> bool:
        """Шукає найкоротший шлях, що збільшує потік (суть Едмондса-Карпа)."""
        visited = {source}
        queue = deque([source])
        while queue:
            current = queue.popleft()
            for neighbor, cap in self.capacity[current].items():
                if neighbor not in visited and cap > 0:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    if neighbor == sink:
                        return True
                    queue.append(neighbor)
        return False

    def edmonds_karp(self, source: str, sink: str) -> int:
        """Обчислює максимальний потік від source до sink.

        Returns:
            Значення максимального потоку.
        """
        max_flow = 0
        parent: Dict[str, str] = {}

        while self._bfs(source, sink, parent):
            # Знаходимо мінімальну залишкову пропускну здатність уздовж шляху.
            path_flow = float("inf")
            v = sink
            while v != source:
                u = parent[v]
                path_flow = min(path_flow, self.capacity[u][v])
                v = u

            # Оновлюємо залишкові пропускні здатності ребер.
            v = sink
            while v != source:
                u = parent[v]
                self.capacity[u][v] -= path_flow
                self.capacity[v][u] += path_flow
                v = u

            max_flow += path_flow
            parent = {}

        return max_flow

    def edge_flow(self, u: str, v: str) -> int:
        """Фактичний потік уздовж реального ребра u -> v після розрахунку."""
        return self.initial[u].get(v, 0) - self.capacity[u].get(v, 0)


# Пропускні здатності логістичної мережі (Від, До, Пропускна здатність).
EDGES = [
    ("Термінал 1", "Склад 1", 25),
    ("Термінал 1", "Склад 2", 20),
    ("Термінал 1", "Склад 3", 15),
    ("Термінал 2", "Склад 3", 15),
    ("Термінал 2", "Склад 4", 30),
    ("Термінал 2", "Склад 2", 10),
    ("Склад 1", "Магазин 1", 15),
    ("Склад 1", "Магазин 2", 10),
    ("Склад 1", "Магазин 3", 20),
    ("Склад 2", "Магазин 4", 15),
    ("Склад 2", "Магазин 5", 10),
    ("Склад 2", "Магазин 6", 25),
    ("Склад 3", "Магазин 7", 20),
    ("Склад 3", "Магазин 8", 15),
    ("Склад 3", "Магазин 9", 10),
    ("Склад 4", "Магазин 10", 20),
    ("Склад 4", "Магазин 11", 10),
    ("Склад 4", "Магазин 12", 15),
    ("Склад 4", "Магазин 13", 5),
    ("Склад 4", "Магазин 14", 10),
]

SOURCE = "Джерело"
SINK = "Стік"
TERMINALS = ["Термінал 1", "Термінал 2"]
STORES = [f"Магазин {i}" for i in range(1, 15)]
INF = 10**9


def build_graph() -> MaxFlowGraph:
    """Будує граф логістичної мережі із суперджерелом та суперстоком."""
    graph = MaxFlowGraph()

    # Суперджерело -> термінали (необмежена пропускна здатність).
    for terminal in TERMINALS:
        graph.add_edge(SOURCE, terminal, INF)

    # Реальні ребра мережі.
    for u, v, cap in EDGES:
        graph.add_edge(u, v, cap)

    # Магазини -> суперстік (необмежена пропускна здатність).
    for store in STORES:
        graph.add_edge(store, SINK, INF)

    return graph


def decompose_terminal_store_flows(graph: MaxFlowGraph) -> Dict[tuple, int]:
    """Розкладає загальний потік на маршрути «термінал -> магазин».

    Після розрахунку максимального потоку обходимо граф фактичних
    потоків і послідовно «знімаємо» цілі шляхи від терміналів до
    магазинів, накопичуючи обсяг доставки для кожної пари.
    """
    # Поточний нерозподілений потік на кожному реальному ребрі.
    flow = defaultdict(dict)
    for u in graph.initial:
        for v in graph.initial[u]:
            f = graph.edge_flow(u, v)
            if f > 0:
                flow[u][v] = f

    result: Dict[tuple, int] = defaultdict(int)

    for terminal in TERMINALS:
        # Поки з терміналу виходить нерозподілений потік — знімаємо шлях.
        while True:
            # DFS-пошук шляху термінал -> магазин уздовж ребер з потоком.
            path = []
            stack = [(terminal, [terminal])]
            visited = set()
            found = None
            while stack:
                node, route = stack.pop()
                if node in STORES:
                    found = route
                    break
                if node in visited:
                    continue
                visited.add(node)
                for nxt, f in flow.get(node, {}).items():
                    if f > 0:
                        stack.append((nxt, route + [nxt]))
            if not found:
                break

            path = found
            # Мінімальний потік уздовж знайденого шляху.
            bottleneck = min(
                flow[path[i]][path[i + 1]] for i in range(len(path) - 1)
            )
            for i in range(len(path) - 1):
                flow[path[i]][path[i + 1]] -= bottleneck
            result[(terminal, path[-1])] += bottleneck

    return dict(result)


def main() -> None:
    graph = build_graph()
    max_flow = graph.edmonds_karp(SOURCE, SINK)

    print("=" * 56)
    print("МАКСИМАЛЬНИЙ ПОТІК ЛОГІСТИЧНОЇ МЕРЕЖІ")
    print("=" * 56)
    print(f"Максимальний потік: {max_flow} одиниць\n")

    print("Фактичні потоки терміналів до складів:")
    for u, v, _ in EDGES:
        if u.startswith("Термінал"):
            print(f"  {u} -> {v}: {graph.edge_flow(u, v)}")

    print("\nТаблиця фактичних потоків (Термінал -> Магазин):")
    print(f"{'Термінал':<12} {'Магазин':<12} {'Фактичний потік':>16}")
    print("-" * 42)
    flows = decompose_terminal_store_flows(graph)

    def store_index(item):
        return (item[0][0], int(item[0][1].split()[1]))

    for (terminal, store), value in sorted(flows.items(), key=store_index):
        print(f"{terminal:<12} {store:<12} {value:>16}")


if __name__ == "__main__":
    main()
