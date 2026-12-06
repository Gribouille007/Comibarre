"""
Remet les dates des fichiers d'apres leur nom (demande de l'utilisateur,
6 decembre 2026).

Les formats « date, heure et code » et « date et heure » (renommage.py)
inscrivent dans le nom de chaque photo l'instant de sa prise de vue :
2026-08-24_14-03-27_K7F2.jpg. Une copie, un envoi ou une synchronisation
changent souvent les dates du fichier (modification, et creation sous
Windows), et l'explorateur classe alors les photos au moment de la copie.
Le nom, lui, ne change pas : il suffit de le relire pour redonner a chaque
fichier sa date.

Seules les dates du fichier sont changees. Les donnees EXIF, inscrites dans
l'image par l'appareil, ne sont pas touchees : les reecrire obligerait a
reenregistrer la photo.

Ce module ne touche jamais a l'interface et peut tourner sur un fil
d'arriere-plan.
"""

import os
import re
from datetime import datetime

from fichiers import dater_le_fichier

# Debut du nom : annee-mois-jour_heure-minute-seconde. La suite (-1 pour une
# rafale, _K7F2 pour le code, l'extension) n'importe pas ici.
DEBUT_DU_NOM = re.compile(r"^(\d{4})-(\d{2})-(\d{2})_(\d{2})-(\d{2})-(\d{2})")


def date_du_nom(nom_fichier):
    """Instant (en secondes) inscrit au debut du nom, ou None s'il n'y en a pas.

    Le nom donne l'heure locale de la prise de vue, comme le renommage l'a
    ecrite (datetime.fromtimestamp) : on la relit donc en heure locale.
    """
    trouve = DEBUT_DU_NOM.match(nom_fichier)
    if trouve is None:
        return None
    try:
        # datetime refuse une date impossible (mois 13...), que time.mktime
        # aurait reportee sans rien dire sur le mois suivant.
        return datetime(*(int(valeur) for valeur in trouve.groups())).timestamp()
    except (OverflowError, ValueError, OSError):
        return None     # date impossible (mois 13...) ou d'avant 1970 sous Windows


def dater_d_apres_les_noms(dossier, avancement=None):
    """Donne a chaque fichier du dossier et de ses sous-dossiers la date de son nom.

    Renvoie {"dates": nombre de fichiers dates, "sans_date": nombre de
    fichiers dont le nom ne commence pas par une date, "echecs": noms des
    fichiers qui n'ont pas pu etre dates (fichier occupe...)}.
    """
    compte = {"dates": 0, "sans_date": 0, "echecs": []}
    for dossier_courant, _, noms in os.walk(dossier):
        for nom in noms:
            date = date_du_nom(nom)
            if date is None:
                compte["sans_date"] += 1
                continue
            try:
                dater_le_fichier(os.path.join(dossier_courant, nom), date)
                compte["dates"] += 1
            except OSError:
                compte["echecs"].append(nom)
            if avancement:
                avancement("Fichiers dates : %d" % compte["dates"])
    return compte
