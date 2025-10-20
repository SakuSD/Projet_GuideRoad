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
                    # Reconstruire le chemin du trajet en suivant les stations précédentes
                    path.append(current_station_id)
                    current_station_id = previous_stations[current_station_id]
                path.append(start_id)
                path.reverse()
                return path

            if current_distance > distances[current_station_id]:
                continue

            for connection in self.get_connections(current_station_id):
                neighbor_station_id = connection['station_id']
                distance = current_distance + connection['temps']

                if distance < distances[neighbor_station_id]:
                    distances[neighbor_station_id] = distance
                    previous_stations[neighbor_station_id] = current_station_id
                    heapq.heappush(queue, (distance, neighbor_station_id))

        return None

    def get_station_name(self, station_id):
        if station_id in self.stations:
            # Obtenir le nom d'une station à partir de son identifiant
            return self.stations[station_id].name
        return None

    def get_trip_info(self, path):
        trip_info = []
        current_line = None
        total_stations = 0
        total_correspondences = 0
        total_time = 0

        for i, station_id in enumerate(path):
            station = self.stations[station_id]

            if i == 0:
                # Ajouter la première station du trajet avec la ligne correspondante
                trip_info.append(f"Ligne {station.line}: {station.name}")
                current_line = station.line
            else:
                if station.line != current_line:
                    # Vérifier s'il y a une correspondance entre les lignes
                    correspondences = self.get_correspondences(current_line, station.line)
                    if correspondences:
                        trip_info.append("Correspondance(s) possible(s) avec la ligne {}: ".format(station.line))
                        for correspondence in correspondences:
                            trip_info.append(correspondence.name)
                            total_correspondences += 1
                    # Ajouter la station avec la ligne correspondante
                    trip_info.append(f"Ligne {station.line}: {station.name}")
                    current_line = station.line
                else:
                    # Ajouter la station avec la ligne correspondante
                    trip_info.append(station.name)

            total_stations += 1

        for i in range(len(path) - 1):
            current_id = path[i]
            next_id = path[i + 1]
            for connection in self.get_connections(current_id):
                if connection['station_id'] == next_id:
                    # Ajouter le temps de trajet entre deux stations consécutives
                    total_time += connection['temps']
                    break

        total_hours = total_time // 60
        total_minutes = total_time % 60

        # Ajouter les informations sur le nombre de stations, de correspondances et le temps total du trajet
        trip_info.append(f"Nombre total de stations : {total_stations}")
        trip_info.append(f"Nombre total de correspondances présentes : {total_correspondences}")
        trip_info.append(f"Temps total du trajet : {total_hours} heures, {total_minutes} minutes")

        return trip_info

metro = Metro()
metro.load_data('stations.csv', 'relations.csv')

while True:
    print("1. Afficher les stations d'une ligne")
    print("2. Afficher les correspondances possibles")
    print("3. Trouver un trajet entre stations")
    print("4. Quitter")
    choice = input("Choisissez une option : ")

    if choice == "1":
        line = input("Entrez le numéro de la ligne : ")
        line_stations = metro.get_stations_by_line(line)
        if line_stations:
            print(f"Stations de la ligne {line}:")
            for station in line_stations:
                # Afficher les noms des stations de la ligne spécifiée
                print(station.name)
        else:
            print(f"Aucune station trouvée pour la ligne {line}.")

    elif choice == "2":
        line1 = input("Entrez le numéro de la première ligne : ")
        line2 = input("Entrez le numéro de la deuxième ligne : ")
        correspondences = metro.get_correspondences(line1, line2)
        if correspondences:
            print(f"Correspondances entre la ligne {line1} et la ligne {line2}:")
            for correspondence in correspondences:
                # Afficher les noms des correspondances entre deux lignes spécifiées
                print(correspondence.name)
        else:
            print(f"Aucune correspondance trouvée entre la ligne {line1} et la ligne {line2}.")

    elif choice == "3":
        start_name = input("Entrez le nom de la station de départ : ")
        end_name = input("Entrez le nom de la station d'arrivée : ")
        path = metro.dijkstra(start_name, end_name)
        if path:
            trip_info = metro.get_trip_info(path)
            for info in trip_info:
                # Afficher les informations sur le trajet trouvé
                print(info)
        else:
            print("Aucun trajet trouvé entre les stations spécifiées.")

    elif choice == "4":
        break

    print()