import csv
import io
import heapq
from collections import deque

import streamlit as st

# ------------------------------------------------------------------
# DATA (sample dataset based on the Chennai Metro - simplified)
# ------------------------------------------------------------------
DATA = """station1,station2,time_min,fare,line
Airport,Meenambakkam,3,10,Blue
Meenambakkam,Alandur,5,20,Blue
Alandur,Guindy,3,10,Blue
Guindy,Saidapet,4,10,Blue
Saidapet,Teynampet,5,10,Blue
Teynampet,Thousand Lights,3,10,Blue
Thousand Lights,Chennai Central,6,20,Blue
Chennai Central,Egmore,3,10,Green
Egmore,Nehru Park,3,10,Green
Nehru Park,Ashok Nagar,8,30,Green
Ashok Nagar,Alandur,5,20,Green
Alandur,St Thomas Mount,3,10,Green
"""


# ------------------------------------------------------------------
# GRAPH
# ------------------------------------------------------------------
@st.cache_data
def load_graph():
    graph = {}
    reader = csv.DictReader(io.StringIO(DATA))
    for row in reader:
        a = row["station1"]
        b = row["station2"]
        time = int(row["time_min"])
        fare = int(row["fare"])
        line = row["line"]

        if a not in graph:
            graph[a] = []
        if b not in graph:
            graph[b] = []

        graph[a].append((b, time, fare, line))
        graph[b].append((a, time, fare, line))
    return graph


# ------------------------------------------------------------------
# ALGORITHMS
# ------------------------------------------------------------------
def bfs(graph, start, end):
    """Fewest stations."""
    queue = deque([start])
    visited = {start}
    parent = {start: None}

    while queue:
        current = queue.popleft()
        if current == end:
            break
        for neighbour, time, fare, line in graph[current]:
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = current
                queue.append(neighbour)

    if end not in parent:
        return None

    path = []
    station = end
    while station is not None:
        path.append(station)
        station = parent[station]
    path.reverse()
    return path


def dijkstra(graph, start, end, weight):
    """Fastest (weight='time') or cheapest (weight='fare')."""
    dist = {station: float("inf") for station in graph}
    dist[start] = 0
    parent = {start: None}
    heap = [(0, start)]

    while heap:
        current_cost, current = heapq.heappop(heap)
        if current_cost > dist[current]:
            continue
        if current == end:
            break
        for neighbour, time, fare, line in graph[current]:
            edge = time if weight == "time" else fare
            new_cost = current_cost + edge
            if new_cost < dist[neighbour]:
                dist[neighbour] = new_cost
                parent[neighbour] = current
                heapq.heappush(heap, (new_cost, neighbour))

    if dist[end] == float("inf"):
        return None

    path = []
    station = end
    while station is not None:
        path.append(station)
        station = parent[station]
    path.reverse()
    return path


def fewest_changes(graph, start, end):
    """Fewest line changes (ties broken by time)."""
    start_state = (start, "")
    best = {start_state: (0, 0)}
    parent = {start_state: None}
    heap = [(0, 0, start, "")]
    end_state = None

    while heap:
        changes, time, station, line = heapq.heappop(heap)
        state = (station, line)

        if (changes, time) > best[state]:
            continue
        if station == end:
            end_state = state
            break

        for neighbour, t, fare, new_line in graph[station]:
            extra = 1 if (line != "" and new_line != line) else 0
            new_cost = (changes + extra, time + t)
            new_state = (neighbour, new_line)
            if new_state not in best or new_cost < best[new_state]:
                best[new_state] = new_cost
                parent[new_state] = state
                heapq.heappush(heap, (new_cost[0], new_cost[1], neighbour, new_line))

    if end_state is None:
        return None

    path = []
    s = end_state
    while s is not None:
        path.append(s[0])
        s = parent[s]
    path.reverse()
    return path


# ------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------
def get_edge(graph, a, b):
    for neighbour, time, fare, line in graph[a]:
        if neighbour == b:
            return time, fare, line


def summarize(graph, path):
    total_time = 0
    total_fare = 0
    changes = 0
    last_line = None
    steps = []
    for i in range(len(path) - 1):
        time, fare, line = get_edge(graph, path[i], path[i + 1])
        total_time += time
        total_fare += fare
        if last_line is not None and line != last_line:
            changes += 1
        last_line = line
        steps.append((path[i], path[i + 1], line, time, fare))
    return total_time, total_fare, changes, steps


def find_path(graph, option, source, destination):
    if option == "Fastest":
        return dijkstra(graph, source, destination, "time")
    if option == "Cheapest":
        return dijkstra(graph, source, destination, "fare")
    if option == "Fewest changes":
        return fewest_changes(graph, source, destination)
    return bfs(graph, source, destination)


# ------------------------------------------------------------------
# USER INTERFACE
# ------------------------------------------------------------------
st.set_page_config(page_title="Metro Route Planner", page_icon="🚇")

st.title("🚇 Metro Route Planner")
st.caption(
    "Find the best route between stations using graph algorithms "
    "(Dijkstra and BFS). Sample dataset based on the Chennai Metro (simplified)."
)

graph = load_graph()
stations = sorted(graph)

col1, col2 = st.columns(2)
source = col1.selectbox("From", stations, index=stations.index("Airport"))
destination = col2.selectbox("To", stations, index=stations.index("Chennai Central"))

options = ["Fastest", "Cheapest", "Fewest changes", "Fewest stations"]
option = st.radio("Route type", options, horizontal=True)

if st.button("Find route", type="primary"):
    if source == destination:
        st.warning("Source and destination are the same. Please choose different stations.")
    else:
        path = find_path(graph, option, source, destination)
        if path is None:
            st.error("No route found between these stations.")
        else:
            total_time, total_fare, changes, steps = summarize(graph, path)

            st.success(f"Best route ({option.lower()})")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Time", f"{total_time} min")
            m2.metric("Fare", f"Rs {total_fare}")
            m3.metric("Changes", changes)
            m4.metric("Stations", len(path))

            st.subheader("Route")
            st.write("  →  ".join(path))

            st.subheader("Step by step")
            rows = [
                {
                    "From": a,
                    "To": b,
                    "Line": line,
                    "Time (min)": t,
                    "Fare (Rs)": f,
                }
                for a, b, line, t, f in steps
            ]
            st.table(rows)

            with st.expander("Compare all four route types"):
                compare = []
                for name in options:
                    p = find_path(graph, name, source, destination)
                    t, f, c, _ = summarize(graph, p)
                    compare.append(
                        {
                            "Route type": name,
                            "Time (min)": t,
                            "Fare (Rs)": f,
                            "Changes": c,
                            "Stations": len(p),
                        }
                    )
                st.table(compare)
