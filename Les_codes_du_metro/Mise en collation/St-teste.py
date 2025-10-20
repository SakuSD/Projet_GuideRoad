import pandas as pd
import heapq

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

    def load_data(self, stations_file, relations_file):
        # Charger les données des stations à partir du fichier CSV
        stations_df = pd.read_csv(stations_file, sep=";", encoding="utf-8")
        # Charger les données des relations entre les stations à partir du fichier CSV
        relations_df = pd.read_csv(relations_file, sep=";", encoding="utf-8")

        for index, row in stations_df.iterrows():
            # Créer un objet Station à partir des données de chaque ligne du fichier
            station = Station(int(row['id']), row['nom'], row['ligne'], row['terminus'] == 'True')
            # Ajouter la station à la liste des stations du réseau de métro
            self.stations[station.id] = station

        for index, row in relations_df.iterrows():
            id1 = int(row['id1'])
            id2 = int(row['id2'])
            seconds = int(row['temps'])
            minutes = seconds // 60
            # Ajouter une connexion bidirectionnelle entre les deux stations avec le temps de trajet en minutes
            self.connections.setdefault(id1, []).append((id2, minutes))
            self.connections.setdefault(id2, []).append((id1, minutes))

    def get_connections(self, station_id):
        connections_list = []
        if station_id in self.connections:
            # Parcourir les connexions de la station spécifiée et les ajouter à la liste des connexions
            for connection in self.connections[station_id]:
                connection_dict = {
                    'station_id': connection[0],
                    'temps': connection[1]
                }
                connections_list.append(connection_dict)
        return connections_list

    def get_stations_by_line(self, line):
        line_stations = []
        for station in self.stations.values():
            # Parcourir toutes les stations du réseau de métro et ajouter celles appartenant à la ligne spécifiée
            if station.line == line:
                line_stations.append(station)
        return line_stations

    def get_correspondences(self, line1, line2):
        line1_stations = self.get_stations_by_line(line1)
        line2_stations = self.get_stations_by_line(line2)
        correspondences = []
        for station1 in line1_stations:
            for station2 in line2_stations:
                # Vérifier si deux stations ont le même nom pour trouver les correspondances
                if station1.name == station2.name:
                    correspondences.append(station1)
        return correspondences

    def dijkstra(self, start_name, end_name):
        start_id = None
        end_id = None

        for station in self.stations.values():
            # Trouver les identifiants des stations de départ et d'arrivée en fonction de leurs noms
            if station.normalized_name == start_name.lower().replace("-", " "):
                start_id = station.id
            elif station.normalized_name == end_name.lower().replace("-", " "):
                end_id = station.id

        if start_id is None or end_id is None:
            print("L'une des stations spécifiées n'existe pas.")
            return None

        distances = {station_id: float('inf') for station_id in self.stations}
        distances[start_id] = 0

        previous = {station_id: None for station_id in self.stations}

        pq = [(0, start_id)]

        while pq:
            current_distance, current_id = heapq.heappop(pq)

            if current_id == end_id:
                path = []
                while current_id is not None:
                    path.append(self.stations[current_id].name)
                    current_id = previous[current_id]
                return path[::-1]

            if current_distance > distances[current_id]:
                continue

            for neighbor_id, travel_time in self.connections.get(current_id, []):
                distance = current_distance + travel_time
                if distance < distances[neighbor_id]:
                    distances[neighbor_id] = distance
                    previous[neighbor_id] = current_id
                    heapq.heappush(pq, (distance, neighbor_id))

        print("Aucun chemin trouvé entre les deux stations.")
        return None

# Exemple d'utilisation
metro = Metro()
metro.load_data("stations.csv", "relations.csv")

start_station = input("Entrez le nom de la station de départ : ")
end_station = input("Entrez le nom de la station d'arrivée : ")

path = metro.dijkstra(start_station, end_station)
if path:
    print("Itinéraire recommandé :")
    print(" -> ".join(path))