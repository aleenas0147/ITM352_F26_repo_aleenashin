# Exercise 1: first simple visualizations
import matplotlib.pyplot as plt

x = [1, 2, 3, 4, 5]
y = [2, 4, 5, 4, 6]

# 1.2 Line graph
plt.plot(x, y)
plt.title("Line Graph")
plt.savefig("ex1_line.png")
plt.show()
plt.close()   # start fresh for the next plot

# 1.3 Scatter plot
plt.scatter(x, y)
plt.title("Scatter Plot")
plt.savefig("ex1_scatter.png")
plt.show()
plt.close()   # start fresh for the next plot

# 1.4 and 1.5 Two lines with a title and axis labels
x2 = [1, 2, 3, 4, 5]
y2 = [1, 3, 2, 5, 7]
plt.plot(x, y, label="Set 1")
plt.plot(x2, y2, label="Set 2")
plt.title("Two Data Sets")
plt.xlabel("X values")
plt.ylabel("Y values")
plt.legend()
plt.savefig("ex1_two_lines.png")
plt.show()
plt.close()   # start fresh for the next plot
