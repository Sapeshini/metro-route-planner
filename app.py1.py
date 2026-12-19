import csv
import io
import heapq
from collections import deque

import streamlit as st

# ------------------------------------------------------------------
# DATA (Chennai Metro Blue + Green lines and Suburban rail Beach-Tambaram.
# Station order is real; times and fares are simplified estimates.)
# ------------------------------------------------------------------
DATA = """station1,station2,time_min,fare,line
Wimco Nagar Depot,Wimco Nagar,2,2,Blue
Wimco Nagar,Thiruvottriyur,3,2,Blue
Thiruvottriyur,Thiruvottriyur Theradi,2,2,Blue
Thiruvottriyur Theradi,Kaladipet,2,2,Blue
Kaladipet,Tollgate,2,2,Blue
Tollgate,New Washermanpet,2,2,Blue
New Washermanpet,Tondiarpet,2,2,Blue
Tondiarpet,Sir Theagaraya College,2,2,Blue
Sir Theagaraya College,Washermanpet,2,2,Blue
Washermanpet,Mannadi,3,2,Blue
Mannadi,High Court,2,2,Blue
High Court,Chennai Central,3,2,Blue
Chennai Central,Government Estate,3,2,Blue
Government Estate,LIC,2,2,Blue
LIC,Thousand Lights,2,2,Blue
Thousand Lights,AG-DMS,2,2,Blue
AG-DMS,Teynampet,2,2,Blue
Teynampet,Nandanam,3,2,Blue
Nandanam,Saidapet,3,2,Blue
Saidapet,Little Mount,2,2,Blue
Little Mount,Guindy,2,2,Blue
Guindy,Alandur,3,2,Blue
Alandur,Nanganallur Road,3,2,Blue
Nanganallur Road,Meenambakkam,2,2,Blue
Meenambakkam,Chennai International Airport,3,2,Blue
Chennai Central,Egmore,3,2,Green
Egmore,Nehru Park,2,2,Green
Nehru Park,Kilpauk Medical College,2,2,Green
Kilpauk Medical College,Pachaiyappas College,2,2,Green
Pachaiyappas College,Shenoy Nagar,2,2,Green
Shenoy Nagar,Anna Nagar East,2,2,Green
Anna Nagar East,Anna Nagar Tower,2,2,Green
Anna Nagar Tower,Thirumangalam,3,2,Green
Thirumangalam,Koyambedu,3,2,Green
Koyambedu,CMBT,2,2,Green
CMBT,Arumbakkam,2,2,Green
Arumbakkam,Vadapalani,3,2,Green
Vadapalani,Ashok Nagar,2,2,Green
Ashok Nagar,Ekkattuthangal,3,2,Green
Ekkattuthangal,Alandur,3,2,Green
Alandur,St Thomas Mount,3,2,Green
Chennai Beach,Fort,5,1,Suburban
Fort,Park,5,1,Suburban
Park,Egmore,5,1,Suburban
Egmore,Chetpet,5,1,Suburban
Chetpet,Nungambakkam,5,1,Suburban
Nungambakkam,Kodambakkam,5,1,Suburban
Kodambakkam,Mambalam,5,1,Suburban
Mambalam,Saidapet Rail,6,1,Suburban
Saidapet Rail,Guindy,5,1,Suburban
Guindy,St Thomas Mount,5,1,Suburban
St Thomas Mount,Pazhavanthangal,5,1,Suburban
Pazhavanthangal,Meenambakkam Rail,5,1,Suburban
Meenambakkam Rail,Chennai International Airport,5,1,Suburban
Chennai International Airport,Pallavaram,6,1,Suburban
Pallavaram,Chromepet,5,1,Suburban
Chromepet,Tambaram,6,1,Suburban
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
    "(Dijkstra and BFS). Chennai Metro (Blue, Green) and Suburban rail network - "
    "station order is real, times and fares are simplified estimates."
)

graph = load_graph()
stations = sorted(graph)

col1, col2 = st.columns(2)
source = col1.selectbox("From", stations, index=stations.index("Chennai International Airport"))
destination = col2.selectbox("To", stations, index=stations.index("Chennai Central"))

options = ["Fastest", "Cheapest", "Fewest changes", "Fewest stations"]
option = st.radio("Route type", options, horizontal=True)

if "history" not in st.session_state:
    st.session_state.history = []
if "last" not in st.session_state:
    st.session_state.last = None

if st.button("Find route", type="primary"):
    if source == destination:
        st.session_state.last = None
        st.warning("Source and destination are the same. Please choose different stations.")
    else:
        path = find_path(graph, option, source, destination)
        if path is None:
            st.session_state.last = None
            st.error("No route found between these stations.")
        else:
            st.session_state.last = {
                "source": source,
                "destination": destination,
                "option": option,
            }
            total_time, total_fare, changes, _ = summarize(graph, path)
            st.session_state.history.insert(
                0,
                {
                    "From": source,
                    "To": destination,
                    "Route type": option,
                    "Time (min)": total_time,
                    "Fare (Rs)": total_fare,
                    "Changes": changes,
                },
            )
            st.session_state.history = st.session_state.history[:10]

# Show the last searched route (stays on screen even after other clicks)
last = st.session_state.last
if last is not None:
    path = find_path(graph, last["option"], last["source"], last["destination"])
    total_time, total_fare, changes, steps = summarize(graph, path)

    st.divider()
    st.success(
        f"Last searched route: {last['source']} to {last['destination']} "
        f"({last['option'].lower()})"
    )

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
            p = find_path(graph, name, last["source"], last["destination"])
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

# Recent searches
if st.session_state.history:
    st.divider()
    st.subheader("Recent searches")
    st.table(st.session_state.history)
    if st.button("Clear history"):
        st.session_state.history = []
        st.session_state.last = None
        st.rerun()
