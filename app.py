import streamlit as st
import networkx as nx
import plotly.graph_objects as go
import heapq

# --- Page Configuration ---
st.set_page_config(
    page_title="Pan-India Logistics Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for Premium Look ---
st.markdown("""
    <style>
    /* Global Background and Typography */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
        font-family: 'Inter', sans-serif;
    }
    
    /* Header Styling */
    h1, h2, h3 {
        color: #e6edf3;
        font-weight: 700;
    }
    .main-header {
        font-size: 3rem;
        background: -webkit-linear-gradient(45deg, #FF4B2B, #FF416C);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0px;
        padding-bottom: 0px;
    }
    .sub-header {
        text-align: center;
        color: #8b949e;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }

    /* Metric Cards */
    div[data-testid="metric-container"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(255, 75, 43, 0.15);
        border-color: #FF4B2B;
    }
    div[data-testid="metric-container"] label {
        color: #8b949e;
        font-size: 1.1rem;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #ff7b72;
        font-weight: bold;
        font-size: 2rem;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* Expander Styling */
    .streamlit-expanderHeader {
        background-color: #21262d;
        border-radius: 8px;
    }
    
    hr {
        border-color: #30363d;
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #FF416C 0%, #FF4B2B 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: opacity 0.3s ease;
        width: 100%;
    }
    .stButton>button:hover {
        opacity: 0.9;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# --- Graph Data for India ---
# Coordinates for visualization (Approximate Longitude/Latitude mapped to Map Layout)
LOCATION_COORDS = {
    "Delhi": (77.2, 28.6),
    "Mumbai": (72.8, 19.0),
    "Bengaluru": (77.5, 12.9),
    "Chennai": (80.2, 13.0),
    "Kolkata": (88.3, 22.5),
    "Hyderabad": (78.4, 17.3),
    "Ahmedabad": (72.5, 23.0),
    "Pune": (73.8, 18.5),
    "Jaipur": (75.7, 26.9),
    "Lucknow": (80.9, 26.8),
    "Kochi": (76.2, 9.9),
    "Guwahati": (91.7, 26.1)
}

EDGES = [
    ("Delhi", "Jaipur", 5, 3),
    ("Delhi", "Lucknow", 8, 5),
    ("Delhi", "Ahmedabad", 15, 9),
    ("Jaipur", "Ahmedabad", 12, 7),
    ("Lucknow", "Kolkata", 18, 10),
    ("Kolkata", "Guwahati", 22, 10),
    ("Kolkata", "Chennai", 28, 16),
    ("Ahmedabad", "Mumbai", 9, 5),
    ("Mumbai", "Pune", 3, 1),
    ("Mumbai", "Hyderabad", 14, 7),
    ("Pune", "Bengaluru", 14, 8),
    ("Pune", "Hyderabad", 10, 5),
    ("Hyderabad", "Bengaluru", 9, 5),
    ("Hyderabad", "Chennai", 12, 6),
    ("Hyderabad", "Kolkata", 24, 14),
    ("Bengaluru", "Chennai", 6, 3),
    ("Bengaluru", "Kochi", 10, 5),
    ("Chennai", "Kochi", 12, 7)
]

# Build adjacency list
# graph[u][v] = {'time': t, 'fuel': f}
def build_graph():
    graph = {}
    for u, v, time, fuel in EDGES:
        if u not in graph: graph[u] = {}
        if v not in graph: graph[v] = {}
        graph[u][v] = {"time": time, "fuel": fuel}
        graph[v][u] = {"time": time, "fuel": fuel} # undirected
    return graph

app_graph = build_graph()

# --- Dijkstra Algorithm ---
def get_combined_graph(graph, alpha, beta):
    new_graph = {}
    for node in graph:
        new_graph[node] = {}
        for neighbor in graph[node]:
            time = graph[node][neighbor]["time"]
            fuel = graph[node][neighbor]["fuel"]
            cost = alpha * time + beta * fuel
            new_graph[node][neighbor] = cost
    return new_graph

def dijkstra(graph, start, end):
    pq = [(0, start, [])]
    visited = set()

    while pq:
        cost, node, path = heapq.heappop(pq)
        
        if node in visited:
            continue
            
        visited.add(node)
        path = path + [node]
        
        if node == end:
            return cost, path
            
        for neighbor in graph[node]:
            heapq.heappush(pq, (cost + graph[node][neighbor], neighbor, path))
            
    return float('inf'), []

def calculate_totals(original_graph, path):
    total_time = 0
    total_fuel = 0
    for i in range(len(path) - 1):
        u, v = path[i], path[i+1]
        total_time += original_graph[u][v]["time"]
        total_fuel += original_graph[u][v]["fuel"]
    return total_time, total_fuel

# --- App Layout ---

st.markdown('<h1 class="main-header">Pan-India Emergency Response Router</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Inter-State Ambulance Dispatch & Organ Transport Dashboard</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### Routing Configuration")
    
    locations = list(LOCATION_COORDS.keys())
    
    start_node = st.selectbox("Dispatch Location (Hub)", options=locations, index=locations.index("Delhi"))
    end_node = st.selectbox("Emergency Destination", options=locations, index=locations.index("Kochi"))
    
    st.markdown("---")
    st.markdown("### Optimization Weights")
    st.markdown("<small style='color:#8b949e'>Adjust weights to optimize for either the fastest time or the shortest distance (fuel efficiency).</small>", unsafe_allow_html=True)
    
    alpha = st.slider("Time Weight (α)", 0.0, 1.0, 0.7, 0.1)
    beta = st.slider("Distance/Fuel Weight (β)", 0.0, 1.0, 0.3, 0.1)

    st.markdown("---")
    st.info("Tip: Critical life-saving missions (e.g., organ transplants) utilize a high Time Weight (α) to prioritize speed over fuel efficiency.")

# Compute Shortest Path
combined_graph = get_combined_graph(app_graph, alpha, beta)
optimal_cost, optimal_path = dijkstra(combined_graph, start_node, end_node)

if optimal_path:
    total_time, total_fuel = calculate_totals(app_graph, optimal_path)
else:
    total_time, total_fuel = 0, 0


# Main Content Area
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Estimated Response Time", f"{total_time} hrs", "Critical Express" if total_time < 15 else "")
with col2:
    st.metric("Total Transit Distance", f"{total_fuel * 100} km", "Fuel Optimal" if total_fuel < 10 else "")
with col3:
    st.metric("AI Optimization Cost", f"{optimal_cost:.2f} pts")

st.markdown("### Real-Time Intelligent Route Visualization")

# --- Interactive Plotly Graph ---
def plot_graph_plotly(graph, path, coords):
    edge_x = []
    edge_y = []
    
    # Path edges
    path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
    path_edges.extend([(path[i+1], path[i]) for i in range(len(path)-1)]) # Handle undirected
    
    # Normal Edges
    for u in graph:
        for v in graph[u]:
            x0, y0 = coords[u]
            x1, y1 = coords[v]
            edge_x.append(x0)
            edge_x.append(x1)
            edge_x.append(None)
            edge_y.append(y0)
            edge_y.append(y1)
            edge_y.append(None)

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1, color='#444'),
        hoverinfo='none',
        mode='lines')

    # Path Edges
    path_x = []
    path_y = []
    for u, v in zip(path[:-1], path[1:]):
        x0, y0 = coords[u]
        x1, y1 = coords[v]
        path_x.extend([x0, x1, None])
        path_y.extend([y0, y1, None])

    path_trace = go.Scatter(
        x=path_x, y=path_y,
        line=dict(width=4, color='#FF4B2B'),
        hoverinfo='none',
        mode='lines')

    # Nodes
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    
    for node in coords:
        x, y = coords[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        
        if node == start_node:
            node_color.append('#39d353') # Green start
        elif node == end_node:
            node_color.append('#ff7b72') # Red end
        elif node in path:
            node_color.append('#f1e05a') # Yellow transit
        else:
            node_color.append('#1f6feb') # Blue default

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=node_text,
        textposition="top center",
        hoverinfo='text',
        textfont=dict(color='#c9d1d9', size=14, family="Inter"),
        marker=dict(
            showscale=False,
            color=node_color,
            size=22,
            line_width=2,
            line_color='white'
        ))

    fig = go.Figure(data=[edge_trace, path_trace, node_trace],
             layout=go.Layout(
                title='',
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20,l=5,r=5,t=40),
                plot_bgcolor='#0d1117',
                paper_bgcolor='#0d1117',
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                )
    return fig

if optimal_path:
    fig = plot_graph_plotly(app_graph, optimal_path, LOCATION_COORDS)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("### Navigation Itinerary")
    
    itinerary_html = '<div style="background-color: #161b22; padding: 20px; border-radius: 10px; border: 1px solid #30363d; display: flex; flex-wrap: wrap; gap: 10px; align-items: center;">'
    for i, step in enumerate(optimal_path):
        if i == len(optimal_path) - 1:
            itinerary_html += f'<span style="background-color: #FF4B2B; color: white; padding: 5px 15px; border-radius: 20px; font-weight: bold;">{step}</span>'
        else:
            edge_time = app_graph[step][optimal_path[i+1]]['time']
            itinerary_html += f'<span style="background-color: #1f6feb; color: white; padding: 5px 15px; border-radius: 20px;">{step}</span>'
            itinerary_html += f'<span style="color: #8b949e; font-size: 1.2rem;"> -> </span>'
            itinerary_html += f'<span style="color: #39d353; font-size: 0.9rem;"> {edge_time}h </span>'
            itinerary_html += f'<span style="color: #8b949e; font-size: 1.2rem;"> -> </span>'
            
    itinerary_html += '</div>'
    st.markdown(itinerary_html, unsafe_allow_html=True)
else:
    st.error("No valid path found between the selected locations.")

st.markdown("---")
st.markdown("<p style='text-align: center; color: #8b949e;'>Built dynamically with Streamlit & Plotly leveraging Dijkstra's Algorithm</p>", unsafe_allow_html=True)
