"""Draws the diagrams used in notebook-09. Run from the project root: python images/make_diagrams.py"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BLUE, GREEN, ORANGE, GREY, PURPLE = "#dbeafe", "#dcfce7", "#ffedd5", "#f1f5f9", "#f3e8ff"


def canvas(width, height, title):
    fig, ax = plt.subplots(figsize=(width, height), dpi=130)
    ax.set_xlim(0, width * 10)
    ax.set_ylim(0, height * 10)
    ax.axis("off")
    ax.text(width * 5, height * 10 - 2, title, ha="center", va="top", fontsize=13, weight="bold")
    return fig, ax


def box(ax, x, y, w, h, text, colour=BLUE, size=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                facecolor=colour, edgecolor="#334155", linewidth=1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size)


def arrow(ax, start, end):
    ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.3))


def save(fig, name):
    fig.savefig(f"images/{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def rag_pipeline():
    fig, ax = canvas(12, 3.6, "The RAG pipeline in this notebook")
    steps = [("Question", GREY), ("Metadata filter\n(which policy?)", PURPLE), ("Hybrid search\ntop 20", BLUE),
             ("Reranker\nkeep 5", ORANGE), ("Prompt with\nnumbered context", BLUE),
             ("gpt-6-luna\nanswer + citations", GREEN)]
    for i, (text, colour) in enumerate(steps):
        x = 2 + i * 20
        box(ax, x, 18, 15, 9, text, colour)
        if i:
            arrow(ax, (x - 4.5, 22.5), (x - 0.5, 22.5))
    box(ax, 40, 3, 20, 7, "Qdrant\ndense + sparse vectors", GREY)
    arrow(ax, (50, 10.5), (50, 17.5))
    save(fig, "rag_pipeline")


def hybrid_search():
    fig, ax = canvas(11, 4.4, "Hybrid search with Reciprocal Rank Fusion (RRF)")
    box(ax, 2, 18, 15, 8, "Question", GREY)
    box(ax, 26, 28, 28, 9, "Dense search\nmeaning (OpenAI embedding)\n1) B   2) A   3) C", BLUE)
    box(ax, 26, 7, 28, 9, "Sparse search\nexact words (BM25 style)\n1) A   2) D   3) B", PURPLE)
    box(ax, 64, 16, 22, 12, "RRF\nscore = sum of\n1 / (k + rank)", ORANGE)
    box(ax, 93, 17, 15, 10, "Fused list\nA, B, D, C", GREEN)
    arrow(ax, (17.5, 24), (25.5, 32))
    arrow(ax, (17.5, 20), (25.5, 12))
    arrow(ax, (54.5, 32), (63.5, 25))
    arrow(ax, (54.5, 12), (63.5, 19))
    arrow(ax, (86.5, 22), (92.5, 22))
    save(fig, "hybrid_search")


def reranker():
    fig, ax = canvas(12, 5.8, "Reranking with the Decisions API (gpt-6-luna)")
    ax.text(15, 49, "1. Search order (fast, rough)", ha="center", fontsize=10, weight="bold")
    ax.text(100, 49, "3. New order (keep top 5)", ha="center", fontsize=10, weight="bold")
    before = [("#1  towing charges", GREY), ("#2  paint depreciation", GREY), ("#3  FIBRE GLASS 30%", GREEN),
              ("...", GREY), ("#20  ombudsman list", GREY)]
    after = [("#1  FIBRE GLASS 30%   p=1.00", GREEN), ("#2  paint depreciation   p=0.20", GREY),
             ("#3  towing charges   p=0.03", GREY), ("...", GREY), ("rest dropped", GREY)]
    for i, ((left, lc), (right, rc)) in enumerate(zip(before, after)):
        y = 39 - i * 8
        box(ax, 3, y, 24, 5.5, left, lc)
        box(ax, 85, y, 31, 5.5, right, rc)
    box(ax, 41, 14, 30, 24,
        "2. One API call\n\nPOST /v1/decisions\n\ninput: the question\n\none 'predicate' per chunk:\n"
        "'Does this passage answer it?'\n\nreturns probability 0 to 1", ORANGE)
    arrow(ax, (28, 26), (40, 26))
    arrow(ax, (72, 26), (84, 26))
    ax.text(60, 4, "Numbers are illustrative. A reranker only reorders what search found.", ha="center",
            fontsize=9, style="italic")
    save(fig, "reranker")


def metrics_map():
    fig, ax = canvas(12, 5.6, "Which part of RAG does each metric test?")
    box(ax, 4, 22, 22, 9, "Question\n(input)", GREY, 10)
    box(ax, 49, 37, 24, 9, "Retrieved chunks\n(retrieval_context)", BLUE, 10)
    box(ax, 94, 22, 22, 9, "Answer\n(actual_output)", GREEN, 10)
    box(ax, 49, 5, 24, 9, "Golden answer\n(expected_output)", ORANGE, 10)
    for start, end, label, where in [
        ((26.5, 30), (48.5, 40), "Contextual Relevancy\nis the context on topic?", (27, 40)),
        ((73.5, 40), (93.5, 30), "Faithfulness\nis the answer supported?", (94, 40)),
        ((26.5, 26.5), (93.5, 26.5), "Answer Relevancy\ndoes it address the question?", (36, 26.5)),
        ((61, 14.5), (61, 36.5), "", (0, 0)),
    ]:
        ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="<->", color="#334155", lw=1.2))
        if label:
            ax.text(*where, label, ha="center", va="center", fontsize=9, bbox=dict(facecolor="white", edgecolor="none"))
    ax.text(63, 18, "Contextual Recall: did we fetch everything the golden answer needs?\n"
            "Contextual Precision: are the useful chunks ranked first?", ha="left", fontsize=9)
    save(fig, "metrics_map")


if __name__ == "__main__":
    for draw in (rag_pipeline, hybrid_search, reranker, metrics_map):
        draw()
    print("diagrams written to images/")
