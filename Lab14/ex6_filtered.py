# Exercise 6: fares by trip miles, saved to a file, with filters
import matplotlib.pyplot as plt
import pandas as pd

trips = pd.read_json("Trips from area 8.json")

# 6.1 Save the plot of all trips to FaresXmiles.png
plt.scatter(trips["fare"], trips["trip_miles"], alpha=0.5)
plt.title("Fares by Trip Miles (all trips)")
plt.xlabel("Fare ($)")
plt.ylabel("Trip miles")
plt.savefig("FaresXmiles.png")
plt.show()
plt.close()   # start fresh for the next plot

# 6.2 Filter out trips of 0 miles
no_zero = trips[trips["trip_miles"] > 0]
plt.scatter(no_zero["fare"], no_zero["trip_miles"], alpha=0.5)
plt.title("Fares by Trip Miles (0-mile trips removed)")
plt.xlabel("Fare ($)")
plt.ylabel("Trip miles")
plt.savefig("ex6_no_zero.png")
plt.show()
plt.close()   # start fresh for the next plot

# 6.3 Filter out trips less than 2 miles
two_plus = trips[trips["trip_miles"] >= 2]
plt.scatter(two_plus["fare"], two_plus["trip_miles"], alpha=0.5)
plt.title("Fares by Trip Miles (2+ miles)")
plt.xlabel("Fare ($)")
plt.ylabel("Trip miles")
plt.savefig("ex6_two_plus.png")
plt.show()
plt.close()   # start fresh for the next plot

print("Trips with 0 miles:", (trips["trip_miles"] == 0).sum())
