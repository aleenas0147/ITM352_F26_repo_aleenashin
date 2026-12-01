# Lab: Creating Visualizations with matplotlib - Answers

Run each script from this folder (the data files must be in the same folder), for example `python ex1_simple_plot.py`. Each script shows its plots and saves them as .png files.

## 0. Package Check Report
```
scipy: installed
statsmodels: NOT installed  (run: pip install statsmodels)
matplotlib: installed
```
**Fix:** the AI code used the name "SciPy", but import names are lowercase ("scipy"), so SciPy was wrongly reported as missing. I changed the names to lowercase. statsmodels really was missing, and `pip install statsmodels` fixes that.

## 1-3. Plots
- `ex1_simple_plot.py` makes a line graph, a scatter plot, and a two-line graph with a title and axis labels.
- `ex2_3_histograms.py` makes a histogram of trip miles and a bar chart of total tips by payment type. For the bar chart I only dropped rows missing the payment type or tips, because dropping every NA would also remove rows that are just missing unused columns, like census tract.
- Result: most trips are short (under 3 miles). Credit card trips got almost all the tips (about $891), while cash trips show only $3. Cash tips are usually not recorded.

## 4. Fares vs Tips: Conclusions
- Higher fares usually mean higher tips, and many points fall on straight lines (about 15-20% of the fare). These are probably preset tip buttons on the card reader.
- More than half the trips (57%) show a $0 tip. Almost all of these are cash trips, because cash tips aren't recorded.

## 5. Fares vs Trip Miles: Conclusions
- Fare and miles have a strong positive relationship: longer trips cost more.
- There is a cluster around 17-19 miles and $35-45. These are probably trips to the airport (O'Hare).
- Some trips show 0 miles but a high fare, which doesn't make sense.

## 6. Anomalies
- 261 of 1,000 trips (26%) show 0 miles but still have a fare, up to $50. The meter probably didn't record the distance.
- Some trips have a high fare for a very short distance, for example $60 for 0.3 miles in 2 minutes.
- After removing trips under 2 miles, the plot becomes a clean, almost straight line. That means most of the strange points come from short or 0-mile trips.

## 7. 3D Plot
`ex7_3d_plot.py` plots fare, trip miles and dropoff area together. Most trips are short and cheap and end in nearby areas. The long, expensive trips end at area 76 (O'Hare).

## 8. Heatmap
`ex8_heatmap.py` counts trips for each pickup/dropoff pair. The busiest routes are between areas 8 (Near North Side) and 32 (Loop), then 8 to 8 and 8 to 28. Most taxi trips stay downtown.
