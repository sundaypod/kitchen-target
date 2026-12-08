import matplotlib.pyplot as plt
import numpy as np

def generate_population_chart():
    # Sample data: population of three countries over 10 years
    countries = ['Country A', 'Country B', 'Country C']
    years = np.arange(2013, 2023)
    population_data = {
        'Country A': np.random.randint(1000000, 10000000, size=10),
        'Country B': np.random.randint(1000000, 10000000, size=10),
        'Country C': np.random.randint(1000000, 10000000, size=10)
    }

    # Create a bar chart
    fig, ax = plt.subplots()
    width = 0.25
    index = np.arange(len(years))

    bars = []
    for i, country in enumerate(countries):
        bars.append(ax.bar(index + i * width, population_data[country], width, label=country))

    ax.set_xlabel('Year')
    ax.set_ylabel('Population')
    ax.set_title('Population of Selected Countries Over 10 Years')
    ax.set_xticks(index + width / 2)
    ax.set_xticklabels(years)
    ax.legend()

    # Save the chart as a PNG file
    plt.savefig('projects/scratchpad/population_chart.png')

if __name__ == '__main__':
    generate_population_chart()
