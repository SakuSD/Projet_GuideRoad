import pandas as pd
import heapq
import networkx as nx
import matplotlib.pyplot as plt

class Station:
    def __init__(self, id, name, line, terminus):
        self.id = id
        self.name = name
        self.normalized_name = name.lower().replace("_", " ")
        self.line = line
        self.terminus = terminus

class Metro:
    def __init__(self):
        self.stations = {}
        self.connections = {}
        self.graph = nx.Graph()

    def load_data(self, stations_file, relations_file):
        stations_df = pd.read_csv(stations_file, sep=";", encoding="utf-8")
        relations_df = pd.read_csv(relations_file, sep=";", encoding="utf-8")

        for index, row in stations_df.iterrows():
            station = Station(int(row['id']), row['nom'], row['ligne'], row['terminus'] == 'True')
            self.stations[station.id] = station
            self.graph.add_node(station.name)

        for index, row in relations_df.iterrows():
            id1 = int(row['id1'])
            id2 = int(row['id2'])
            seconds = int(row['temps'])
            minutes = seconds // 60
            self.connections.setdefault(id1, []).append((id2, minutes))
            self.connections.setdefault(id2, []).append((id1, minutes))
            self.graph.add_edge(self.stations[id1].name, self.stations[id2].name, weight=minutes)

    def get_connections(self, station_id):
        return self.connections.get(station_id, [])

    def get_correspondences(self, line1, line2):
        line1_stations = [station for station in self.stations.values() if station.line == line1]
        line2_stations = [station for station in self.stations.values() if station.line == line2]
        correspondences = []

        for station1 in line1_stations:
            for station2 in line2_stations:
                if station1.name == station2.name and station2.line == line2:
                    correspondences.append(station1)

        return correspondences

    def dijkstra(self, start_name, end_name, minimize_correspondences=False, minimize_lines=False):
        start_id = None
        end_id = None

        for station in self.stations.values():
            if station.normalized_name == start_name.lower().replace("-", " "):
                start_id = station.id
            elif station.normalized_name == end_name.lower().replace("-", " "):
                end_id = station.id

        if start_id is None or end_id is None:
            return None

        distances = {station_id: float('inf') for station_id in self.stations.keys()}
        distances[start_id] = 0
        previous_stations = {}
        line_changes = {station_id: 0 for station_id in self.stations.keys()}

        queue = [(0, start_id)]

        while queue:
            current_distance, current_station_id = heapq.heappop(queue)

            if current_station_id == end_id:
                path = []
                while current_station_id in previous_stations:
                    path.append(current_station_id)
                    current_station_id = previous_stations[current_station_id]
                path.append(start_id)
                path.reverse()
                return path

            if current_distance > distances[current_station_id]:
                continue

            for connection in self.get_connections(current_station_id):
                neighbor_station_id = connection[0]
                distance = current_distance + connection[1]

                if minimize_correspondences or minimize_lines:
                    correspondences = len(self.get_correspondences(self.stations[current_station_id].line, self.stations[neighbor_station_id].line))
                    distance += correspondences

                if minimize_lines:
                    if self.stations[current_station_id].line != self.stations[neighbor_station_id].line:
                        line_changes[neighbor_station_id] = line_changes[current_station_id] + 1
                        distance += 1000

                if distance < distances[neighbor_station_id]:
                    distances[neighbor_station_id] = distance
                    previous_stations[neighbor_station_id] = current_station_id
                    heapq.heappush(queue, (distance, neighbor_station_id))

        return None

    def print_path(self, path):
        if path is None:
            print("Aucun chemin trouvé.")
            return

        total_time = 0

        for i in range(len(path) - 1):
            current_station = self.stations[path[i]]
            next_station = self.stations[path[i+1]]
            connections = self.get_correspondences(current_station.line, next_station.line)

            print(f"Ligne {current_station.line}: {current_station.name}")
            if len(connections) > 0:
                print("Correspondance(s) possible(s) avec la/les ligne(s):")
                for connection in connections:
                    print(connection.name)
            total_time += self.get_connection_time(current_station.id, next_station.id)

        print(f"Ligne {next_station.line}: {next_station.name}")
        print("Nombre total de stations :", len(path))
        print("Nombre total de correspondances présentes :", len(path) - 1)
        print("Temps total du trajet :", total_time, "minutes")

    def get_connection_time(self, station_id1, station_id2):
        connections = self.get_connections(station_id1)
        for connection in connections:
            if connection[0] == station_id2:
                return connection[1]
        return None

def display_shortest_path_graph(path, metro):
    graph = nx.Graph()

    for station_id in path:
        station_name = metro.stations[station_id].name
        graph.add_node(station_name)

    for i in range(len(path) - 1):
        current_id = path[i]
        next_id = path[i + 1]
        current_name = metro.stations[current_id].name
        next_name = metro.stations[next_id].name
        connection_time = metro.get_connection_time(current_id, next_id)
        graph.add_edge(current_name, next_name, weight=connection_time)

    pos = nx.spring_layout(graph)
    labels = nx.get_edge_attributes(graph, 'weight')
    edge_labels = {(u, v): f"3 min" for (u, v, weight) in graph.edges.data('weight')}

    plt.figure(figsize=(10, 6))
    nx.draw_networkx(graph, pos, with_labels=True, node_size=400, node_color='lightblue', font_size=8)
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, font_size=6)
    plt.title("Shortest Path Graph Representation")
    plt.axis('off')
    plt.tight_layout()
    plt.show()


def main():
    metro = Metro()
    metro.load_data("stations.csv", "relations.csv")

    print("Bienvenue dans le système de recherche d'itinéraire de métro !")
    print("Veuillez entrer le nom de la station de départ et de la station d'arrivée.")
    print()

    start_name = input("Nom de la station de départ : ")
    end_name = input("Nom de la station d'arrivée : ")

    print("Recherche de l'itinéraire le plus court...")
    path = metro.dijkstra(start_name, end_name)

    print()
    metro.print_path(path)

    print()
    display_shortest_path_graph(path, metro)

if __name__ == "__main__":
    main()