import matplotlib.pyplot as plt

def main():
    years = [str(year) for year in range(2014, 2024)]
    
    # Hardcoded population data in millions
    country1_pop = [318, 320, 323, 325, 327, 328, 331, 332, 333, 334] # USA
    country2_pop = [1292, 1310, 1324, 1338, 1352, 1366, 1380, 1393, 1407, 1417] # India
    country3_pop = [1364, 1371, 1378, 1386, 1392, 1397, 1402, 1412, 1412, 1411] # China
    
    x = list(range(len(years)))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create grouped bar chart
    ax.bar([i - width for i in x], country1_pop, width, label='USA')
    ax.bar(x, country2_pop, width, label='India')
    ax.bar([i + width for i in x], country3_pop, width, label='China')
    
    ax.set_xlabel('Year')
    ax.set_ylabel('Population (Millions)')
    ax.set_title('Population by Country and Year (2014-2023)')
    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.legend()
    
    fig.tight_layout()
    
    # Save the chart to a file without requiring interactive display
    plt.savefig('population_chart.png')

if __name__ == "__main__":
    main()
