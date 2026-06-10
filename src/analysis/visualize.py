import pandas as pd
import matplotlib.pyplot as plt


def plot():
    df = pd.read_csv("data/discourse_map.csv")

    plt.figure()

    scatter = plt.scatter(
        df["x"],
        df["y"],
        c=df["cluster"],
        s=40,
        alpha=0.8
    )

    plt.title("Corpus Discourse Structure (UMAP Projection)")
    plt.xlabel("Dimension 1")
    plt.ylabel("Dimension 2")

    plt.colorbar(scatter)

    plt.show()


if __name__ == "__main__":
    plot()
