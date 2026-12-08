import sys
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                               QLineEdit, QPushButton, QComboBox, QLabel, QTextEdit)
from core.graph import Graph
from core.algorithms import DijkstraSolver, BellmanFordSolver

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кратчайшие пути в графе")
        self.edges_input = QLineEdit()
        self.edges_input.setPlaceholderText("A-B-1, B-C-2, A-C-5")
        self.start_input = QLineEdit()
        self.start_input.setPlaceholderText("A")
        self.algo_box = QComboBox()
        self.algo_box.addItems(["Дейкстра", "Беллман-Форд"])
        self.run_btn = QPushButton("Выполнить")
        self.output = QTextEdit()
        self.output.setReadOnly(True)

        form = QHBoxLayout()
        form.addWidget(QLabel("Рёбра:")); form.addWidget(self.edges_input)
        form.addWidget(QLabel("Старт:")); form.addWidget(self.start_input)
        form.addWidget(self.algo_box); form.addWidget(self.run_btn)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.output)
        self.run_btn.clicked.connect(self.run)

    def run(self):
        graph = Graph()
        try:
            for part in self.edges_input.text().split(","):
                u, v, w = part.strip().split("-")
                graph.add_edge(u.strip(), v.strip(), float(w))
        except Exception:
            self.output.setText("Ошибка во входных данных")
            return
        solver = DijkstraSolver() if self.algo_box.currentText() == "Дейкстра" else BellmanFordSolver()
        try:
            dist, _ = solver.solve(graph, self.start_input.text().strip())
        except ValueError as e:
            self.output.setText(str(e)); return
        self.output.setText("\n".join(f"{v}: {d}" for v, d in dist.items()))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow(); w.show()
    sys.exit(app.exec())