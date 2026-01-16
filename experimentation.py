from model import load, create_data_loader, test
import numpy as np 
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline

length = 50
master_array = []
x_vals = []
for i in range(3):
    if i == 0:
        name = "low"
    elif i == 1:
        name = "moderate"
    elif i == 2:
        name = "high"
    print(name)
    model = load(f"{name}.pth")
    array = []
    for j in range(length):     
        noiser = round(j * 0.01, 2)
        if len(x_vals) != length:
         x_vals.append(noiser)

        dataset, loader = create_data_loader(name=name, noiser=noiser)
        avg_loss = test(model=model, test_loader=loader, visualize=False)
        array.append(avg_loss)
        print(f"Average loss (for noiser {noiser}, name {name}): {avg_loss:.4f}")

    master_array.append(array)

x_vals = np.array(x_vals)

datasets = [
    (x_vals, np.array(master_array[0])),
    (x_vals, np.array(master_array[1])),
    (x_vals, np.array(master_array[2]))
]

plt.figure()

for i, (x, y) in enumerate(datasets):
    if i == 0:
        name = "slightly crowded"
    elif i == 1:
        name = "moderately crowded"
    elif i == 2:
        name = "highly crowded"
    idx = np.argsort(x)
    x_sorted = x[idx]
    y_sorted = y[idx]

    spline = make_interp_spline(x_sorted, y_sorted, k=3)

    x_fine = np.linspace(x_sorted.min(), x_sorted.max(), 300)
    y_fine = spline(x_fine)

    plt.scatter(x, y)
    plt.plot(x_fine, y_fine, label=f"{name}")


plt.legend()

plt.xlabel("Noise Magnitude (n)")       # x-axis label
plt.ylabel("Loss (SmoothL1)")      # y-axis label

plt.title("Resnet18 Loss vs Noise for Asteroid Location Predictions")

plt.grid(True)

plt.show()