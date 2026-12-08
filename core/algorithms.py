import heapq
from core.exceptions import NegativeWeightError, NegativeCycleError, VertexNotFoundError

class DijkstraSolver:
    def solve(self, graph, start):
        if start not in graph.adj:
            raise VertexNotFoundError(start)
            
        dist = {v: float('inf') for v in graph.vertices()}
        prev = {v: None for v in graph.vertices()}
        dist[start] = 0
        pq = [(0, start)]
        
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, w in graph.adj[u].items():
                if w < 0:
                    raise NegativeWeightError(u, v, w)
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
        return dist, prev

class BellmanFordSolver:
    def solve(self, graph, start):
        if start not in graph.adj:
            raise VertexNotFoundError(start)
            
        dist = {v: float('inf') for v in graph.vertices()}
        prev = {v: None for v in graph.vertices()}
        dist[start] = 0
        
        for _ in range(len(graph.vertices()) - 1):
            for u, v, w in graph.edges():
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    prev[v] = u
                    
        for u, v, w in graph.edges():
            if dist[u] + w < dist[v]:
                raise NegativeCycleError()
                
        return dist, prev