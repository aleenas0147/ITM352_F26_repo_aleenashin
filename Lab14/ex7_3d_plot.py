# Exercise 7: 3D plot of fares, trip miles and dropoff area
import matplotlib.pyplot as plt
import pandas as pd
from mpl_toolkits.mplot3d import Axes3D   # enables 3D plots

trips = pd.read_json("Trips from area 8.json")
trips = trips.dropna(subset=["dropoff_community_area"])   # need a dropoff area

fig = plt.figure()
ax = fig.add_subplot(projection="3d")
ax.scatter(trips["fare"], trips["trip_miles"], trips["dropoff_community_area"])
ax.set_title("Fare, Trip Miles and Dropoff Area")
ax.set_xlabel("Fare ($)")
ax.set_ylabel("Trip miles")
ax.set_zlabel("Dropoff area")
plt.savefig("ex7_3d.png")
plt.show()
plt.close()   # start fresh for the next plot
