# Exercise 5: fares by trip miles, three ways
import matplotlib.pyplot as plt
import pandas as pd

trips = pd.read_json("Trips from area 8.json")
fare = trips["fare"]
miles = trips["trip_miles"]

# 5.1 Using plt.scatter()
plt.scatter(fare, miles)
plt.title("Fares by Trip Miles (scatter)")
plt.xlabel("Fare ($)")
plt.ylabel("Trip miles")
plt.savefig("ex5_scatter.png")
plt.show()
plt.close()   # start fresh for the next plot

# 5.2 Same plot using plt.plot() with no line and dot markers
plt.plot(fare, miles, linestyle="none", marker=".")
plt.title("Fares by Trip Miles (plot)")
plt.xlabel("Fare ($)")
plt.ylabel("Trip miles")
plt.savefig("ex5_plot.png")
plt.show()
plt.close()   # start fresh for the next plot

# 5.3 Fancier: "v" marker, cyan, 0.2 transparency
plt.plot(fare, miles, linestyle="none", marker="v", color="cyan", alpha=0.2)
plt.title("Fares by Trip Miles (fancy)")
plt.xlabel("Fare ($)")
plt.ylabel("Trip miles")
plt.savefig("ex5_fancy.png")
plt.show()
plt.close()   # start fresh for the next plot
