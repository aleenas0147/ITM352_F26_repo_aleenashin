# Exercise 8: heatmap of trips by pickup and dropoff community area
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

trips = pd.read_csv("taxi trips Fri 7_7_2017.csv")
trips = trips.dropna(subset=["pickup_community_area", "dropoff_community_area"])

# Count trips for each pickup/dropoff pair (rows = pickup, columns = dropoff)
counts = pd.crosstab(trips["pickup_community_area"].astype(int),
                     trips["dropoff_community_area"].astype(int))

plt.figure(figsize=(12, 9))
sns.heatmap(counts, cmap="YlOrRd")
plt.title("Number of Trips by Pickup and Dropoff Area")
plt.xlabel("Dropoff community area")
plt.ylabel("Pickup community area")
plt.savefig("ex8_heatmap.png")
plt.show()
plt.close()   # start fresh for the next plot
