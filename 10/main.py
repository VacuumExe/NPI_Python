import numpy as np
import matplotlib.pyplot as plt


def generate_numbers():
    return np.random.randint(30, 101, size=6)


def plot_numbers(numbers):
    plt.bar(range(1, len(numbers) + 1), numbers, color="steelblue")
    plt.title("Шесть случайных чисел")
    plt.xlabel("Номер числа")
    plt.ylabel("Значение")
    plt.xticks(range(1, len(numbers) + 1))
    plt.ylim(0, 110)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    numbers = generate_numbers()
    print("Случайные числа:", numbers)
    plot_numbers(numbers)
