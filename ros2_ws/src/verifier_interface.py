# -*- coding: utf-8 -*-
"""Vérifie que le code du nœud sfm_uio respecte le contrat INTERFACE_noeud_sfm_uio.md.

Ne nécessite pas ROS 2 : lit les fichiers texte (contrat, message, paramètres, nœud).
Lancer : python verifier_interface.py (depuis le dossier ros2_ws/).
Code de sortie 0 si tout concorde, 1 sinon.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTRAT = os.path.join(HERE, "INTERFACE_noeud_sfm_uio.md")
MSG = os.path.join(HERE, "src", "sfm_uio_msgs", "msg", "DepthEstimate.msg")
PARAMS = os.path.join(HERE, "src", "sfm_uio", "config", "params.yaml")
NOEUD = os.path.join(HERE, "src", "sfm_uio", "sfm_uio", "noeud.py")

ecarts = []


def controle(ok, libelle):
    print(("  OK    " if ok else "  ECART ") + libelle)
    if not ok:
        ecarts.append(libelle)


def section(md, titre):
    """Lignes du tableau markdown sous le titre donné."""
    texte = open(md, encoding="utf-8").read()
    bloc = texte.split(f"## {titre}", 1)[1].split("\n## ", 1)[0]
    return [l for l in bloc.splitlines() if l.startswith("|") and "---" not in l][1:]


def main():
    contrat = open(CONTRAT, encoding="utf-8").read()
    msg = open(MSG, encoding="utf-8").read()
    params = open(PARAMS, encoding="utf-8").read()
    noeud = open(NOEUD, encoding="utf-8").read()

    print("1. Paramètres : contrat ↔ params.yaml ↔ noeud.py")
    noms_contrat = [re.search(r"`(\w+)`", l.split("|")[1]).group(1)
                    if re.search(r"`(\w+)`", l.split("|")[1]) else l.split("|")[1].strip()
                    for l in section(CONTRAT, "Paramètres")]
    noms_yaml = set(re.findall(r"^    (\w+):", params, re.M))
    noms_declares = set(re.findall(r'declare_parameter\("(\w+)"', noeud))
    for nom in noms_contrat:
        controle(nom in noms_yaml, f"'{nom}' présent dans params.yaml")
    for nom in noms_yaml:
        controle(nom in noms_declares, f"'{nom}' déclaré dans noeud.py")

    print("2. Message DepthEstimate : contrat ↔ fichier .msg ↔ champs remplis par le nœud")
    champs_msg = set(re.findall(r"^\S+\s+(\w+)\s*(?:#.*)?$", msg, re.M)) - {"header"} | {"header"}
    champs_msg = {c for c in champs_msg if c not in ("std_msgs/Header",)}
    for l in section(CONTRAT, "Message `DepthEstimate`"):
        for nom in re.findall(r"`(\w+)`", l.split("|")[1]):
            controle(nom in champs_msg, f"champ '{nom}' présent dans DepthEstimate.msg")
    remplis = set(re.findall(r"out\.(\w+)\s*(?:,|=)", noeud))
    for champ in sorted(champs_msg - {"header"}):
        controle(champ in remplis or champ == "ids", f"champ '{champ}' rempli par noeud.py")

    print("3. Topics : contrat ↔ noeud.py")
    topics_contrat_entree = [l.split("|")[1].strip().strip("`") for l in section(CONTRAT, "Entrées")]
    topics_contrat_sortie = [l.split("|")[1].strip().strip("`") for l in section(CONTRAT, "Sorties")]
    topics_noeud = set(re.findall(r'"(/[\w/]+)"', noeud))
    for t in topics_contrat_entree:
        controle(t in topics_noeud, f"entrée '{t}' souscrite par noeud.py")
    for t in topics_contrat_sortie:
        controle(t in topics_noeud, f"sortie '{t}' publiée par noeud.py")
    for t in sorted(topics_noeud):
        controle(t in topics_contrat_entree + topics_contrat_sortie,
                 f"topic '{t}' du code figure dans le contrat")

    print("4. Valeurs de excitation_name")
    contrat_exc = {"lacet", "recul", "approche", "translation"}
    valeurs = set(re.findall(r'excitation_name\s*=\s*"(\w+)"', noeud))
    if not valeurs:
        valeurs = set(re.findall(r'"(lacet|recul|approche|translation)"', noeud))
    controle(valeurs <= contrat_exc and {"recul", "approche"} <= valeurs,
             f"excitation_name couvre lacet, recul, approche, translation (trouvé : {sorted(valeurs)})")

    print("5. Paramètres réellement utilisés par le nœud")
    for nom in ("duree_prediction_max", "seuil_integrale_c", "frequence"):
        utilise = bool(re.search(rf'get_parameter\("{nom}"\)', noeud))
        controle(utilise, f"'{nom}' lu par noeud.py (get_parameter)")

    print()
    if ecarts:
        print(f"{len(ecarts)} écart(s) à traiter.")
        return 1
    print("Interface cohérente avec le contrat.")
    return 0


if __name__ == "__main__":
    # Pas de sys.exit : dans Spyder, il afficherait une erreur « SystemExit ».
    # Le résultat est affiché par main() ; code de retour dans la variable ci-dessous.
    resultat = main()
    print(f"Code de retour : {resultat} (0 = cohérent, 1 = écarts à traiter)")
