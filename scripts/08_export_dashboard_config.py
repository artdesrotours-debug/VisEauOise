"""
Entry point: export de la configuration UI vers dashboard/config.json.
Logique dans viseauoise.dashboard.export_config.

Genere un fichier JSON unique consomme par public.html et analyse.html,
evitant la duplication des metadonnees (PARAMS/SEUILS/QUAL_CFG/PARAM_INFO).
"""

from viseauoise.dashboard.export_config import main

if __name__ == "__main__":
    main()
