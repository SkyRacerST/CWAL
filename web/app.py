from flask import Flask, render_template, request
import json
from core.parser import parse_graph
from core.algorithms import DijkstraSolver, BellmanFordSolver
from core.exceptions import GraphError
from core.logger import log_to_csv

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    context = {
        "result": None,
        "error": None,
        "edges_text": "",
        "start_vertex": "",
        "algo": "dijkstra",
        "graph_json": "{}",
        "shortest_paths_json": "{}"
    }

    if request.method == "POST":
        edges_text = request.form.get("edges", "").strip()
        start_vertex = request.form.get("start", "").strip()
        algo_name = request.form.get("algo", "dijkstra")

        context["edges_text"] = edges_text
        context["start_vertex"] = start_vertex
        context["algo"] = algo_name

        if not edges_text or not start_vertex:
            context["error"] = "Ошибка: Заполните все поля."
            log_to_csv("Web", edges_text, start_vertex, algo_name, context["error"], True)
            return render_template("index.html", **context)

        try:
            graph = parse_graph(edges_text)
            if start_vertex not in graph.adj:
                raise GraphError(f"Вершины '{start_vertex}' нет в графе.")

            nodes = [{"id": v, "label": v, "color": "#97c2fc"} for v in graph.vertices()]
            edges = [{"from": u, "to": v, "label": str(w), "arrows": "to"} for u, v, w in graph.edges()]
            context["graph_json"] = json.dumps({"nodes": nodes, "edges": edges})

            solver = DijkstraSolver() if algo_name == "dijkstra" else BellmanFordSolver()
            dist, prev = solver.solve(graph, start_vertex)

            result_table = []
            csv_result_parts = []
            for v, d in dist.items():
                dist_str = "∞" if d == float('inf') else d
                result_table.append({"vertex": v, "distance": dist_str})
                csv_result_parts.append(f"{v}:{dist_str}")
            
            context["result"] = result_table

            paths = [{"from": parent, "to": target} for target, parent in prev.items() if parent is not None]
            context["shortest_paths_json"] = json.dumps(paths)

            # Логируем успех
            log_to_csv("Web", edges_text, start_vertex, algo_name, ", ".join(csv_result_parts), False)

        except GraphError as e:
            context["error"] = str(e)
            # Логируем ошибку
            log_to_csv("Web", edges_text, start_vertex, algo_name, context["error"], True)

    return render_template("index.html", **context)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)