import panel as pn
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go

# Initialize Panel extension with plotting backends
pn.extension('matplotlib', 'plotly', 'tabulator')


# Example 1: Simple Hello World

simple_hello = pn.pane.Markdown("# Hello World from Panel!")

# Example 2: Interactive Dashboard with Widgets

# Create some interactive widgets
text_input = pn.widgets.TextInput(name='Enter your name', value='World')
slider = pn.widgets.IntSlider(name='Slider', start=0, end=10, value=5)
button = pn.widgets.Button(name='Click me!', button_type='primary')


# Create a function that reacts to widget changes
def create_greeting(name, number):
    return f"# Hello {name}!\n\nYou selected: **{number}**"

# Bind the function to the widgets
interactive_greeting = pn.bind(create_greeting, text_input, slider)

# Create a callback for the button
click_count = pn.widgets.StaticText(name='Button clicks', value='0')

def on_button_click(event):
    current = int(click_count.value)
    click_count.value = str(current + 1)

button.on_click(on_button_click)


# Example 3: Sample Data for Charts

# Generate sample data
np.random.seed(42)
dates = pd.date_range('2024-01-01', periods=50)
sales_data = pd.DataFrame({
    'date': dates,
    'sales': np.random.normal(1000, 200, 50).cumsum(),
    'region': np.random.choice(['North', 'South', 'East', 'West'], 50),
    'product': np.random.choice(['Product A', 'Product B', 'Product C'], 50)
})

categories = ['Category A', 'Category B', 'Category C', 'Category D']
values = [23, 45, 56, 78]


# Example 4: Interactive Charts

# Chart controls
chart_type = pn.widgets.Select(name='Chart Type', options=['Line', 'Bar', 'Scatter'], value='Line')
region_filter = pn.widgets.MultiChoice(name='Regions', options=['North', 'South', 'East', 'West'], value=['North', 'South'])
color_scheme = pn.widgets.Select(name='Color Scheme', options=['viridis', 'plasma', 'inferno', 'magma'], value='viridis')

# Matplotlib chart function
def create_matplotlib_chart(chart_type_val, regions, color_scheme_val):
    fig, ax = plt.subplots(figsize=(8, 6))

    if chart_type_val == 'Line':
        for region in regions:
            region_data = sales_data[sales_data['region'] == region]
            ax.plot(region_data['date'], region_data['sales'], label=region, marker='o')
        ax.set_title('Sales Over Time by Region')
        ax.set_xlabel('Date')
        ax.set_ylabel('Sales')
        ax.legend()

    elif chart_type_val == 'Bar':
        region_totals = sales_data[sales_data['region'].isin(regions)].groupby('region')['sales'].sum()
        ax.bar(region_totals.index, region_totals.values, color=plt.cm.get_cmap(color_scheme_val)(np.linspace(0, 1, len(region_totals))))
        ax.set_title('Total Sales by Region')
        ax.set_xlabel('Region')
        ax.set_ylabel('Total Sales')

    else:  # Scatter
        filtered_data = sales_data[sales_data['region'].isin(regions)]
        for i, region in enumerate(regions):
            region_data = filtered_data[filtered_data['region'] == region]
            ax.scatter(range(len(region_data)), region_data['sales'], label=region, alpha=0.7)
        ax.set_title('Sales Distribution by Region')
        ax.set_xlabel('Data Point')
        ax.set_ylabel('Sales')
        ax.legend()

    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig

# Plotly chart function
def create_plotly_chart(chart_type_val, regions, color_scheme_val):
    filtered_data = sales_data[sales_data['region'].isin(regions)]

    if chart_type_val == 'Line':
        fig = px.line(filtered_data, x='date', y='sales', color='region',
                     title='Sales Over Time by Region',
                     color_discrete_sequence=px.colors.qualitative.Set1)

    elif chart_type_val == 'Bar':
        region_totals = filtered_data.groupby('region')['sales'].sum().reset_index()
        fig = px.bar(region_totals, x='region', y='sales',
                    title='Total Sales by Region',
                    color='sales', color_continuous_scale=color_scheme_val)

    else:  # Scatter
        fig = px.scatter(filtered_data, x='date', y='sales', color='region',
                        title='Sales Distribution Over Time',
                        color_discrete_sequence=px.colors.qualitative.Set1)

    fig.update_layout(height=400, showlegend=True)
    return fig

# Pie chart for categories
def create_pie_chart():
    fig = go.Figure(data=[go.Pie(labels=categories, values=values, hole=.3)])
    fig.update_traces(hoverinfo='label+percent', textinfo='value', textfont_size=20)
    fig.update_layout(title_text="Sales by Category", height=400)
    return fig

# Bind charts to controls
matplotlib_chart = pn.bind(create_matplotlib_chart, chart_type, region_filter, color_scheme)
plotly_chart = pn.bind(create_plotly_chart, chart_type, region_filter, color_scheme)
pie_chart = create_pie_chart()


# Example 5: Complete Dashboard Layout

# Create a comprehensive dashboard with charts
dashboard = pn.template.MaterialTemplate(
    title="Interactive Dashboard Demo",
    sidebar=[
        pn.pane.Markdown("## 🎛️ Basic Controls"),
        text_input,
        slider,
        button,
        click_count,
        pn.pane.Markdown("---"),
        pn.pane.Markdown("## 📊 Chart Controls"),
        chart_type,
        region_filter,
        color_scheme,
    ],
    main=[
        pn.Row(
            pn.Column(
                pn.pane.Markdown("## 👋 Interactive Greeting"),
                interactive_greeting,
                width=400
            ),
            pn.Column(
                pn.pane.Markdown("## 🥧 Category Distribution"),
                pn.pane.Plotly(pie_chart),
                width=500
            )
        ),
        pn.pane.Markdown("---"),
        pn.Tabs(
            ('📈 Matplotlib Charts',
             pn.Column(
                 pn.pane.Markdown("### Interactive Matplotlib Visualization"),
                 pn.pane.Matplotlib(matplotlib_chart, dpi=100, tight=True)
             )
            ),
            ('🎯 Plotly Charts',
             pn.Column(
                 pn.pane.Markdown("### Interactive Plotly Visualization"),
                 pn.pane.Plotly(plotly_chart)
             )
            ),
            ('📊 Data Table',
             pn.Column(
                 pn.pane.Markdown("### Sales Data Sample"),
                 pn.widgets.Tabulator(sales_data.head(20), pagination='remote', page_size=10, height=400)
             )
            ),
            ('ℹ️ About',
             pn.pane.Markdown("""
### About This Dashboard

This dashboard demonstrates Panel's capabilities for creating interactive web applications:

- **Interactive Widgets**: Text inputs, sliders, buttons with real-time updates
- **Chart Integration**: Both Matplotlib and Plotly charts with live data binding
- **Responsive Layout**: Material Design template with sidebar and main content areas
- **Data Display**: Interactive data tables with pagination
- **Multi-tab Interface**: Organized content across different tabs

**Features:**
- Change chart types (Line, Bar, Scatter) dynamically
- Filter data by regions using multi-select
- Adjust color schemes for visualizations
- View raw data in paginated tables
- Real-time updates based on user input

**Libraries Used:**
- Panel for the web framework
- Matplotlib for statistical plotting
- Plotly for interactive charts
- Pandas for data manipulation
- NumPy for numerical operations
             """)
            )
        )
    ]
)


# Serve the dashboard
dashboard.servable()


if __name__ == "__main__":
    # Method 1: Show in a new browser tab
    # dashboard.show()

    # Method 2: Serve with autoreload (recommended for development)
    dashboard.servable()

    # To run this file, use:
    # panel serve hello_world_panel.py --show --autoreload

    # Or use .show() for quick testing:
    dashboard.show()
