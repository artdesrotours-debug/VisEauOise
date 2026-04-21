"""
Entry point: export de la qualite par station vers dashboard/station_quality.json.
Logique dans viseauoise.dashboard.export_station_quality.

Genere un indicateur 0-100 par station (5 criteres) consomme par analyse.html
pour afficher etoiles / stat-card Fiabilite / classement Parametres.
"""

from viseauoise.dashboard.export_station_quality import main

if __name__ == "__main__":
    main()
