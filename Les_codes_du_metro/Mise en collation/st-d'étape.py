import heapq
import pandas as pd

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
        stations_df = pd.read_csv(stations_file, sep=";", encoding="utf-8")
        relations_df = pd.read_csv(relations_file, sep=";", encoding="utf-8")

        for index, row in stations_df.iterrows():
            station = Station(int(row['id']), row['nom'], row['ligne'], row['terminus'] == 'True')
            self.stations[station.id] = station

        for index, row in relations_df.iterrows():
            id1 = int(row['id1'])
            id2 = int(row['id2'])
            seconds = int(row['temps'])
            minutes = seconds // 60
            self.connections.setdefault(id1, []).append((id2, minutes, seconds))
            self.connections.setdefault(id2, []).append((id1, minutes, seconds))

    def get_connections(self, station_id):
        connections_list = []
        if station_id in self.connections:
            for connection in self.connections[station_id]:
                connection_dict = {
                    'station_id': connection[0],
                    'minutes': connection[1],
                    'seconds': connection[2]
                }
                connections_list.append(connection_dict)
        return connections_list

    def dijkstra(self, start_name, end_name, minimize_correspondences=False):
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
                neighbor_station_id = connection['station_id']
                distance = current_distance + connection['minutes']

                if minimize_correspondences:
                    correspondences = len(self.get_correspondences(self.stations[current_station_id].line, self.stations[neighbor_station_id].line))
                    distance += correspondences

                if distance < distances[neighbor_station_id]:
                    distances[neighbor_station_id] = distance
                    previous_stations[neighbor_station_id] = current_station_id
                    heapq.heappush(queue, (distance, neighbor_station_id))

        return None
    
    def get_correspondences(self, line1, line2):
        line1_stations = self.get_stations_by_line(line1)
        line2_stations = self.get_stations_by_line(line2)
        correspondences = []
        for station1 in line1_stations:
            for station2 in line2_stations:
                if station1.name == station2.name:
                    correspondences.append(station1)
        return correspondences

    def get_stations_by_line(self, line):
        stations_by_line = []
        for station in self.stations.values():
            if station.line == line:
                stations_by_line.append(station)
        return stations_by_line

    def get_trip_info(self, path):
        trip_info = []
        current_line = None
        total_stations = 0
        total_correspondences = 0
        total_minutes = 0
        total_seconds = 0

        for i, station_id in enumerate(path):
            station = self.stations[station_id]

            if i == 0:
                trip_info.append(f"Ligne {station.line}: {station.name}")
                current_line = station.line
            else:
                if station.line != current_line:
                    correspondences = self.get_correspondences(current_line, station.line)
                    if correspondences:
                        trip_info.append("Correspondance(s) possible(s) avec la ligne {}: ".format(station.line))
                        for correspondence in correspondences:
                            trip_info.append(correspondence.name)
                            total_correspondences += 1
                    trip_info.append(f"Ligne {station.line}: {station.name}")
                    current_line = station.line
                else:
                    trip_info.append(station.name)

            total_stations += 1

        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i + 1]
            for connection in self.get_connections(current_id):
                if connection['station_id'] == next_id:
                    total_minutes += connection['minutes']
                    total_seconds += connection['seconds']
                    break

        total_minutes += total_seconds // 60
        total_seconds = total_seconds % 60
        total_hours = total_minutes // 60
        total_minutes = total_minutes % 60

        trip_info.append(f"Temps du trajet : {total_hours} heures, {total_minutes} minutes, {total_seconds} secondes")

        return trip_info

metro = Metro()
metro.load_data('stations.csv', 'relations.csv')

start_name = input("Entrez le nom de la station de départ : ")
step_name = input("Entrez le nom de la station d'étape : ")
end_name = input("Entrez le nom de la station d'arrivée : ")

path1 = metro.dijkstra(start_name, step_name)
path2 = metro.dijkstra(step_name, end_name)

if path1 and path2:
    path = path1 + path2[1:]  # Combinaison des deux trajets sans la répétition de la station d'étape
    trip_info = metro.get_trip_info(path)
    for info in trip_info:
        print(info)
else:
    print("Aucun trajet trouvé entre les stations spécifiées.")
