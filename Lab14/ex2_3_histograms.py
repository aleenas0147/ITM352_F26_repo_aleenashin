# Exercises 2 and 3: trip miles histogram and tips by payment type
import matplotlib.pyplot as plt
import pandas as pd

trips = pd.read_json("Trips from area 8.json")

# Exercise 2: histogram of trip miles
plt.hist(trips["trip_miles"], bins=30)
plt.title("Trip Miles from Area 8")
plt.xlabel("Trip miles")
plt.ylabel("Frequency")
plt.savefig("ex2_trip_miles.png")
plt.show()
plt.close()   # start fresh for the next plot

# Exercise 3: sum of tips for each payment type
data = trips[["payment_type", "tips"]].dropna()
tips_by_payment = data.groupby("payment_type")["tips"].sum()

plt.bar(tips_by_payment.index, tips_by_payment.values)
plt.title("Total Tips by Payment Type")
plt.xlabel("Payment type")
plt.ylabel("Total tips ($)")
plt.savefig("ex3_tips_by_payment.png")
plt.show()
plt.close()   # start fresh for the next plot
