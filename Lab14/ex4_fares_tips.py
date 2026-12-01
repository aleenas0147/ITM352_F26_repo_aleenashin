# Exercise 4: scatter plot of fares and tips
import matplotlib.pyplot as plt
import pandas as pd

trips = pd.read_json("Trips_Fri07072017T4 trip_miles gt1.json")

plt.scatter(trips["fare"], trips["tips"])
plt.title("Fares vs Tips")
plt.xlabel("Fare ($)")
plt.ylabel("Tip ($)")
plt.savefig("ex4_fares_tips.png")
plt.show()
plt.close()   # start fresh for the next plot
