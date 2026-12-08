class Graph:
    def __init__(self):
        self.adj = {}          # {u: {v: weight}}

    def add_edge(self, u, v, w):
        self.adj.setdefault(u, {})[v] = w
        self.adj.setdefault(v, {})   # вершина без исходящих рёбер

    def vertices(self):
        return list(self.adj.keys())

    def edges(self):
        for u, neighbors in self.adj.items():
            for v, w in neighbors.items():
                yield u, v, w