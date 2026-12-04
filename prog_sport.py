# -*- coding: utf-8 -*-
"""
TITAN RENFORCÉ — application locale de consultation et de suivi CrossFit.
Lancement : streamlit run app.py
Les données de suivi sont conservées dans titan_suivi.db (SQLite), dans le dossier de l'application.
"""
from __future__ import annotations
import sqlite3, json
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "titan_suivi.db"

st.set_page_config(page_title="Titan Renforcé", page_icon="🏋️", layout="wide")

# -------------------- PROGRAMME --------------------
BENCH = [72.5,75,77.5,65,80,82.5,85,70,87.5,90,92.5,75]
BENCH_SETS = ["4×6","4×6","5×5","3×5","4×5","4×5","5×4","3×5","5×4","4×4","4×3","3×5"]
CLOSE = [60,60,60,50,62.5,62.5,62.5,52.5,65,65,67.5,55]
CLOSE_SETS = ["3×8","3×8","3×10","2×8","3×8","3×8","3×10","2×8","3×8","3×8","3×8","2×8"]
RDL = [80,85,90,70,90,95,100,80,100,105,110,80]
DELOAD = {4,8,12}

TUE_WODS = [
("Bike + charnière de hanche","AMRAP 10 min","RPE 7",["10 calories Echo Bike, cadence régulière","12 soulevés de terre kettlebell, 24 kg si facile et propre","10 sit-ups contrôlés"],"Enchaîner sans sprint ; garder 1–2 min de marge avant la fin."),
("SkiErg + medball","EMOM 12 min","RPE 6–7",["Minutes impaires : 10–12 calories SkiErg","Minutes paires : 10 wall balls légers, amplitude confortable","Le temps restant de chaque minute sert à récupérer"],"Si le genou n'aime pas les wall balls : remplacer par 12 medball slams."),
("Haltères + Bike","AMRAP 10 min","RPE 7",["8 DB snatches alternés, charge maîtrisée","10 medball slams","10 calories Bike"],"Pas de burpees ni de saut ; mouvement propre."),
("Récupération active","8 min","RPE 4–5",["30 secondes Bike facile","30 secondes repos","Répéter 8 fois"],"Semaine allégée : finir frais."),
("Medball + cardio","AMRAP 10 min","RPE 6–7",["10 medball slams","10 calories Bike (rameur seulement si genou confortable)","Récupérer quelques secondes si la technique se dégrade"],"Pas de step-ups imposés ; amplitude confortable."),
("SkiErg + carry","Intervalles 12 min","RPE 7",["40 secondes SkiErg soutenu mais contrôlé","40 secondes farmer carry avec deux charges modérées","40 secondes repos complet","Répéter 4 cycles"],"Réduire la charge si la marche se dégrade."),
("Bike + poussée légère","AMRAP 10 min","RPE 7",["8 pompes inclinées","10 calories Bike","10 medball slams"],"Pas d'haltérophilie ajoutée au finisher."),
("Récupération active","8 min","RPE 4–5",["40 secondes Bike facile","40 secondes SkiErg facile","Répéter 4 fois"],"Aucune accélération ; semaine allégée."),
("Abdominaux + Bike","AMRAP 10 min","RPE 6–7",["5 toes-to-bar (ou 8 knee raises contrôlés)","10 calories Bike","12 deadbugs alternés (6 par côté)"],"Fractionner la gymnastique avant l'échec."),
("SkiErg + sandbag","AMRAP 10 min","RPE 7",["10 calories SkiErg","30 mètres sandbag carry, charge modérée","10 medball slams"],"Marche stable ; pas de course."),
("Poussée haut du corps + cardio","AMRAP 12 min","RPE 7–8",["8 DB push press, charge permettant des répétitions propres","10 calories Bike","10 medball slams"],"Arrêter si le gainage ou la trajectoire se dégrade."),
("Finisher allégé","8 min","RPE 5–6",["8 calories Bike","8 medball slams légers","Répéter à allure régulière, sans chercher le score"],"Semaine de décharge : priorité à la récupération.")
]
FRI_WODS = [
("Carry + medball","4 tours","RPE 7",["30 mètres farmer carry, 2×24 kg si stable","10 medball slams","8 pompes inclinées","Repos 60 à 90 secondes entre les tours"],"Arrêter si la posture se dégrade."),
("Tractions + Bike","AMRAP 10 min","RPE 7",["3–4 kipping pull-ups propres (ou ring rows 8–10 reps)","10 calories Bike","12 KB swings russes, charge légère à modérée"],"Pas d'échec sur les tractions ; swings seulement si charnière maîtrisée."),
("Haut du corps + SkiErg","EMOM 10 min","RPE 7",["Minutes impaires : 8 DB push press légers","Minutes paires : 10 calories SkiErg","Récupérer le temps restant"],"Haltères contrôlés ; pas de répétition forcée."),
("Technique facile","AMRAP 8 min","RPE 4–5",["8 ring rows","10 KB deadlifts légers","30 secondes Bike facile"],"Semaine allégée : mouvements faciles et fluides."),
("Rowing + carry","AMRAP 10 min","RPE 6–7",["8 DB rows par côté","30 mètres farmer carry","10 calories Bike"],"Pas de wall balls ni de step-ups."),
("Gymnastique + medball","4 tours","RPE 7",["4 toes-to-bar (ou 6 knee raises)","10 medball slams","10 calories Bike","Repos 60 secondes si nécessaire"],"Petites séries propres, pas d'échec."),
("Tractions + carry","AMRAP 12 min","RPE 7",["3–5 kipping pull-ups (ou ring rows)","30 mètres farmer carry","10 medball slams"],"Ne pas accélérer au détriment de la technique."),
("Récupération active","AMRAP 8 min","RPE 4–5",["30 mètres sandbag carry léger","10 deadbugs","8 ring rows faciles"],"Semaine allégée : respiration calme."),
("Tirage + SkiErg","4 tours","RPE 7",["4 chest-to-bar (ou 5 ring rows stricts)","8 DB snatches alternés légers","10 calories SkiErg"],"Fractionner la gymnastique ; ring rows si la prise fatigue."),
("Bike + carry","AMRAP 10 min","RPE 6–7",["10 calories Bike (rameur si confortable)","12 goblet squats à amplitude sans gêne (option : 12 KB deadlifts)","30 mètres farmer carry"],"Goblet squat facultatif ; remplacer par KB deadlift si le genou réagit."),
("Sled + SkiErg","5 tours","RPE 7",["20 mètres sled push léger à modéré (si genou confortable)","8 DB rows par côté","8 calories SkiErg"],"Si inconfort : remplacer sled push par 30 m farmer carry."),
("Finisher allégé","AMRAP 8 min","RPE 5–6",["8 ring rows faciles","8 KB deadlifts légers","30 secondes SkiErg facile"],"Semaine de décharge : finir frais.")
]

def ex(name, dose, rest, cues, category="Renforcement"):
    return {"name":name, "dose":dose, "rest":rest, "cues":cues, "category":category}

def session_for_week(w):
    week = w + 1
    deload = week in DELOAD
    tue = {
      "date": date(2027,1,5)+timedelta(weeks=w), "day":"Mardi", "title":"Haut du corps — force / push",
      "objective":"Développer la force au développé couché, compléter la poussée verticale et renforcer épaules/triceps.",
      "duration":"55–65 min", "sections":[
        ("Échauffement",[
          ex("Bike ou SkiErg","4 min","—","Démarrer facile ; augmenter légèrement la cadence, sans essoufflement.","Échauffement"),
          ex("Band pull-apart","2×15","30 s","Bras tendus, écarter l'élastique en rapprochant les omoplates.","Échauffement"),
          ex("Pompes inclinées","2×8","30–45 s","Mains sur banc/barre haute ; corps gainé, amplitude sans gêne.","Échauffement"),
          ex("Bench progressif","3–4 montées","60 s","Barre à vide puis 3–4 séries de charge croissante, sans fatigue.","Échauffement")]),
        ("Travail principal",[
          ex("Développé couché",f"{BENCH_SETS[w]} à {BENCH[w]:g} kg","2 min 30–3 min","Tempo 2–1–X : descendre en 2 s, pause 1 s, pousser avec intention. Omoplates serrées, pieds ancrés. RPE cible ≤8."),
          ex("Strict press","3×8 à 45–50 kg","2 min","Fessiers et abdos contractés ; barre proche du visage ; finir bras au-dessus de la tête sans cambrer."),
          ex("Push press technique","2×5 à 50–65 kg","2 min","Dip vertical court, extension explosive ; charge facile. Supprimer si fatigue du Strongman persiste.")]),
        ("Assistance",[
          ex("Développé incliné haltères","3×10–12","90 s","Banc à 30°. 22,5 kg/main si RPE ≤8, sinon 20 kg."),
          ex("Élévations latérales","3×12–15","60 s","6 kg/main indicatif ; monter à hauteur d'épaule sans élan."),
          ex("Extension triceps poulie","3×12–15","60 s","Coudes fixes près du corps ; tendre sans verrouillage brutal.")])
      ],
      "finisher": {"title":TUE_WODS[w][0],"format":TUE_WODS[w][1],"intensity":TUE_WODS[w][2],"moves":TUE_WODS[w][3],"note":TUE_WODS[w][4]},
      "cooldown":"Étirement doux des pectoraux 30–45 s/côté ; 2 min de marche et respiration.",
      "coach_note":"Semaine allégée : rester à RPE 5–6 et terminer frais." if deload else "Le développé couché est prioritaire. Si le RPE dépasse 8, réduire de 2,5 à 5 kg. Le finisher remplace tout autre conditioning."
    }
    wed = {
      "date":date(2027,1,6)+timedelta(weeks=w),"day":"Mercredi","title":"Chaîne postérieure & dos",
      "objective":"Renforcer ischios, fessiers, dos et stabilité du tronc sans ajouter de squat lourd ni de fentes.",
      "duration":"55–65 min","sections":[
        ("Échauffement",[
          ex("Bike ou SkiErg","5 min","—","Rythme facile ; préparer la température corporelle.","Échauffement"),
          ex("Glute bridge","2×12","30 s","Pousser dans les talons ; pause 1 s en haut, bassin sans hyperextension.","Échauffement"),
          ex("Bird-dog","2×8/côté","30 s","Tendre bras/jambe opposés ; bassin stable, mouvement lent.","Échauffement"),
          ex("RDL léger","2×10","45 s","Répéter la charnière de hanche avec charge très légère.","Échauffement")]),
        ("Travail principal",[
          ex("Romanian deadlift","%s à %g kg" % ("2×8" if deload else "3×8", RDL[w]),"2 min","Genoux légèrement fléchis ; pousser les hanches en arrière ; barre proche des cuisses ; arrêter avant d'arrondir le dos. RPE 6–7."),
          ex("Leg curl assis","3×10–12","75–90 s","Contrôler la descente ; garder le bassin en contact avec le siège."),
          ex("Rowing poitrine appuyée","3×10","90 s","Poitrine soutenue ; tirer les coudes vers les hanches ; pause courte en haut.")]),
        ("Assistance",[
          ex("Face pull","3×15","60 s","Tirer la corde vers le visage ; coudes ouverts ; contrôler le retour."),
          ex("Gainage frontal","3×30–45 s","45 s","Aligner tête, tronc et bassin ; mains ou avant-bras selon confort."),
          ex("Pallof press","2×12/côté","45 s","Pousser les mains devant soi ; résister à la rotation du tronc.")])
      ],
      "conditioning": f"Zone 2 : {18 if deload else min(32,19+2*w)} min sur Bike ou SkiErg à RPE 4–5. Rester capable de parler en phrases complètes. Rameur uniquement si la flexion du genou et de la cheville est confortable.",
      "cooldown":"Mobilité douce des ischios 30–45 s/côté ; respiration relâchée.",
      "coach_note":"Cette séance doit rester compatible avec l'haltérophilie du jeudi. Si le Strongman du lundi a été très exigeant, retirer une série de RDL."
    }
    fri = {
      "date":date(2027,1,8)+timedelta(weeks=w),"day":"Vendredi","title":"Upper hybrid",
      "objective":"Développer le volume du haut du corps, renforcer le dos et faire progresser les tractions sans aller à l'échec.",
      "duration":"55–65 min","sections":[
        ("Échauffement",[
          ex("Bike ou SkiErg","4 min","—","Facile ; cadence progressive.","Échauffement"),
          ex("Band pull-apart","2×15","30 s","Activer le haut du dos sans hausser les épaules.","Échauffement"),
          ex("Face pull léger","2×12","30 s","Tirer vers le visage, mouvement lent.","Échauffement"),
          ex("Bench prise serrée progressif","2–3 montées","60 s","Prise un peu plus étroite que le bench habituel ; augmenter progressivement.","Échauffement")]),
        ("Travail principal",[
          ex("Bench prise serrée",f"{CLOSE_SETS[w]} à {CLOSE[w]:g} kg","2 min","Poignets au-dessus des coudes ; coudes proches du buste ; descente contrôlée ; RPE ≤8."),
          ex("Landmine row / rowing barre","3×8 modéré","2 min","Buste gainé ; tirer sans rotation ni élan ; épaules basses."),
          ex("Tractions / ring rows","4×3–5 propres","90–120 s","Kipping pull-ups uniquement si chaque répétition reste maîtrisée ; sinon ring rows ou assistance. Garder 1–2 reps en réserve."),
          ex("Pompes inclinées","2×8–12","90 s","Mains sur support stable ; corps gainé ; arrêter avant perte d'alignement.")]),
        ("Assistance",[
          ex("Curl biceps haltères","2–3×10–12","60 s","Contrôler la descente ; éviter de balancer le buste."),
          ex("Reverse fly","2×15","60 s","Charge légère ; ouvrir les bras sans hausser les épaules."),
          ex("Farmer carry","3×20–30 m","60–90 s","Marcher droit, épaules basses, pas réguliers ; charge stable.")])
      ],
      "finisher":{"title":FRI_WODS[w][0],"format":FRI_WODS[w][1],"intensity":FRI_WODS[w][2],"moves":FRI_WODS[w][3],"note":FRI_WODS[w][4]},
      "cooldown":"Étirement doux du grand dorsal et des pectoraux 30–45 s/côté.",
      "coach_note":"Semaine allégée : ne pas dépasser RPE 6 et terminer frais." if deload else "Les tractions restent sous-maximales : fractionner tôt. Si les reps deviennent lentes ou désordonnées, passer aux ring rows."
    }
    sat = {
      "date":date(2027,1,9)+timedelta(weeks=w),"day":"Samedi","title":"Cardio Zone 2 — facultatif",
      "objective":"Développer la base aérobie et soutenir la dépense énergétique sans impact inutile.",
      "duration":"35–55 min","sections":[
        ("Mise en route",[
          ex("Bike","5 min","—","Commencer très facile et augmenter progressivement.","Échauffement")]),
        ("Cardio",[
          ex("Cardio Zone 2",f"{25 if deload else min(45,30+2*w)}–{30 if deload else min(50,35+2*w)} min","—","Bike/BikeErg en priorité ; SkiErg possible. Rameur uniquement si la flexion du genou/cheville est confortable. RPE 4–5 : parler en phrases complètes.","Cardio"),
          ex("Option fractionnée douce","Si besoin","—","Ex. 15–20 min Bike puis 15–20 min SkiErg ; même intensité, transition courte. Pas d'intervalles durs.","Cardio")]),
        ("Complément facultatif",[
          ex("Mobilité douce","5 min","—","Hanches et chevilles, sans chercher une amplitude douloureuse."),
          ex("Marche facile","5 min facultatives","—","Terminer en récupération, pas essoufflé.")])
      ],
      "conditioning":"Pas de finisher supplémentaire : la Zone 2 est le travail du jour.",
      "cooldown":"5 min très faciles puis hydratation.",
      "coach_note":"Supprimer cette séance si fatigue, douleurs articulaires ou semaine très chargée. Elle doit améliorer la récupération, pas l'entamer."
    }
    return [tue,wed,fri,sat]

def build_program():
    items = {}
    # Période de test en conditions réelles : séances standardisées et documentées.
    # Les tests sont sous-maximaux ; l'objectif est de mesurer la répétabilité et la tolérance,
    # pas de rechercher des records ou des 1RM.
    tests = {
      date(2026,12,4): {
        "day":"Vendredi", "title":"Test 1 — état initial haut du corps",
        "objective":"Établir les repères initiaux de poussée, de tirage et de tolérance. Conserver exactement les mêmes réglages et amplitudes lors des prochaines évaluations.",
        "sections":[
          ("Échauffement",[
            ex("Bike","5 min","—","RPE 3–4 ; cadence progressive, sans essoufflement.","Échauffement"),
            ex("Band pull-apart","2×15","30 s","Amplitude contrôlée, épaules basses.","Échauffement"),
            ex("Face pull léger","2×12","30 s","Préparer la ceinture scapulaire sans fatigue.","Échauffement"),
            ex("Développé couché progressif","Barre à vide × 15, puis 3–4 montées de 5 reps","60–90 s","Augmenter progressivement jusqu'à la charge de test ; aucune montée ne doit dépasser RPE 5–6.","Échauffement")]),
          ("Travail principal",[
            ex("Développé couché — série repère","1×5 à RPE 7 (3 reps en réserve)","3 min","Choisir une charge permettant 5 répétitions propres. Noter la charge exacte et le RPE réel ; pas d'échec."),
            ex("Strict press","3×6 à RPE 6","2 min","Charge constante sur les 3 séries ; noter la charge et le RPE de la dernière série."),
            ex("Rowing poitrine appuyée","3×10 à RPE 7","90 s","Même machine, réglage et prise lors des prochains tests ; pause 1 s en haut.")]),
          ("Assistance",[
            ex("Rotation externe poulie ou élastique","2×15/côté","45 s","Très léger, contrôle strict."),
            ex("Extension triceps poulie","2×12","60 s","Charge modérée, sans compensation.")])],
        "conditioning":"Pas de finisher. Retour au calme 5 min de Bike très facile.",
        "cooldown":"Marche 3 min puis mobilité douce des pectoraux et épaules.",
        "coach_note":"Test de référence. Noter les charges, le RPE, la durée, le sommeil et les sensations. Garder les mêmes réglages et la même technique aux prochains tests."
      },
      date(2026,12,5): {
        "day":"Samedi", "title":"Test 2 — référence aérobie Bike",
        "objective":"Mesurer une référence aérobie reproductible sans impact. Utiliser la même machine et les mêmes réglages le 12 décembre.",
        "sections":[
          ("Échauffement",[
            ex("Bike","5 min","—","2 min très faciles puis montée progressive à RPE 3–4.","Échauffement"),
            ex("Mobilité chevilles / hanches","2 min","—","Mobilité douce, sans douleur ni recherche d'amplitude maximale.","Échauffement")]),
          ("Travail principal",[
            ex("Bike — effort continu standardisé","20 min à RPE 4–5","—","Rester capable de parler en phrases complètes. Ne pas faire un test maximal. Noter distance, calories, cadence moyenne et fréquence cardiaque si disponible."),
            ex("Retour facile sur Bike","3 min","—","Très faible résistance, respiration qui revient au calme.","Cardio")])],
        "conditioning":"Aucun finisher. Les 20 minutes constituent le test ; ne pas ajouter d'intervalles.",
        "cooldown":"2–3 min de marche et hydratation.",
        "coach_note":"Relever machine, réglage de selle, résistance/niveau, distance, calories, cadence et FC. Reproduire les mêmes conditions le 12 décembre."
      },
      date(2026,12,8): {
        "day":"Mardi", "title":"Test 3 — capacité de traction et poussée",
        "objective":"Quantifier le niveau actuel en traction sans aller à l'échec, puis vérifier une charge de travail au développé couché.",
        "sections":[
          ("Échauffement",[
            ex("SkiErg ou Bike","4 min","—","RPE 3–4.","Échauffement"),
            ex("Scapular pull-ups","2×6","45 s","Bras tendus, mouvement scapulaire contrôlé ; arrêter si gêne.","Échauffement"),
            ex("Ring rows faciles","1×10","45 s","Choisir une inclinaison permettant une exécution parfaite.","Échauffement"),
            ex("Bench barre à vide","2×10","45 s","Puis 2–3 montées progressives avant les séries de travail.","Échauffement")]),
          ("Travail principal",[
            ex("Tractions — série de référence","1 série, arrêt avec 1 répétition en réserve","3 min","Noter le nombre de répétitions strictes propres. Si aucune répétition stricte : noter 1 tentative contrôlée, sans insister."),
            ex("Tractions assistées ou ring rows","3×5–8 ou 3×10","90 s","Choisir une variante permettant de garder 1–2 répétitions en réserve ; noter l'assistance ou l'inclinaison."),
            ex("Développé couché","3×5 à RPE 6–7","2 min 30","Charge identique sur les 3 séries si possible ; noter la charge et le RPE de la dernière série."),
            ex("Face pull","3×15","60 s","Contrôle du retour, sans élan.")])],
        "conditioning":"Bike facile 6 min à RPE 3–4 uniquement si la récupération est bonne.",
        "cooldown":"Respiration et mobilité douce des épaules 3–4 min.",
        "coach_note":"Pour les tractions, ne pas tester un maximum absolu. Noter strict/kipping, amplitude, assistance, répétitions propres et éventuelle gêne."
      },
      date(2026,12,9): {
        "day":"Mercredi", "title":"Test 4 — chaîne postérieure et dos",
        "objective":"Établir une charge de travail reproductible sur le hinge et mesurer la tolérance de la chaîne postérieure.",
        "sections":[
          ("Échauffement",[
            ex("Bike","5 min","—","RPE 3–4, cadence fluide.","Échauffement"),
            ex("Glute bridge","2×12","30 s","Pause d'une seconde en haut, bassin stable.","Échauffement"),
            ex("Bird-dog","2×8/côté","30 s","Mouvement lent, sans rotation du bassin.","Échauffement"),
            ex("RDL léger","2×10","60 s","Répéter la charnière de hanche, amplitude progressive.","Échauffement")]),
          ("Travail principal",[
            ex("Romanian deadlift","3×8 à RPE 6","2 min","Charge identique sur les séries. Descendre uniquement tant que le dos reste neutre ; noter charge et RPE final."),
            ex("Leg curl assis","3×12 à RPE 7","75–90 s","Contrôler la phase excentrique."),
            ex("Rowing poitrine appuyée","3×10 à RPE 7","90 s","Même réglage que le test du 4 décembre si possible.")]),
          ("Assistance",[
            ex("Pallof press","2×12/côté","45 s","Bassin stable, résister à la rotation."),
            ex("Gainage frontal","3×30 s","45 s","Arrêter avant perte d'alignement.")])],
        "conditioning":"Zone 2 Bike 15 min à RPE 4–5. Noter distance/calories et fréquence cardiaque si disponible.",
        "cooldown":"3 min faciles puis mobilité douce des hanches.",
        "coach_note":"Ne pas transformer le RDL en test de force. Même amplitude et même tempo ; arrêter la série si la position lombaire se dégrade."
      },
      date(2026,12,11): {
        "day":"Vendredi", "title":"Test 5 — poussée prise serrée et tirage",
        "objective":"Évaluer la tolérance du travail de poussée complémentaire et obtenir une référence de tirage horizontal.",
        "sections":[
          ("Échauffement",[
            ex("Bike","4 min","—","RPE 3–4.","Échauffement"),
            ex("Band pull-apart","2×15","30 s","Contrôle scapulaire.","Échauffement"),
            ex("Face pull léger","2×12","30 s","Sans fatigue.","Échauffement"),
            ex("Bench prise serrée progressif","Barre à vide 2×10 puis 2 montées","60 s","Prise confortable, poignets alignés.","Échauffement")]),
          ("Travail principal",[
            ex("Développé couché prise serrée","3×8 à RPE 6–7","2 min","Garder la même largeur de prise sur les prochaines séances ; noter charge et RPE final."),
            ex("Rowing landmine","3×8 à RPE 7","90 s","Noter la charge totale et la configuration de la barre."),
            ex("Ring rows","3×10","90 s","Noter la hauteur des anneaux et la position des pieds ; garder 2 reps en réserve."),
            ex("Farmer carry","3×20 m, charge légère à modérée","60–90 s","Noter la charge par main et la distance ; marche stable, sans accélérer.")])],
        "conditioning":"Pas de finisher. Bike très facile 5 min facultatives.",
        "cooldown":"Mobilité douce des épaules et des avant-bras 3 min.",
        "coach_note":"Les repères de réglage (prise, hauteur des anneaux, charge par main) sont aussi importants que les charges pour pouvoir comparer les séances."
      },
      date(2026,12,12): {
        "day":"Samedi", "title":"Test 6 — répétition du test aérobie",
        "objective":"Répéter le protocole du 5 décembre pour observer la stabilité ou l'évolution de la performance à intensité comparable.",
        "sections":[
          ("Échauffement",[
            ex("Même machine que le 5 décembre","5 min","—","Reprendre exactement le même réglage et la même progression d'échauffement.","Échauffement")]),
          ("Travail principal",[
            ex("Bike — effort continu standardisé","25 min à RPE 4–5","—","Même machine, réglage et intensité perçue que le 5 décembre. Noter distance, calories, cadence et FC ; comparer aussi la capacité à parler."),
            ex("Retour facile","3 min","—","Résistance minimale, retour au calme.","Cardio")])],
        "conditioning":"Aucun finisher ni intervalle supplémentaire.",
        "cooldown":"Marche 3 min et hydratation.",
        "coach_note":"La durée augmente de 5 min. Comparer les 20 premières minutes avec le test du 5 décembre, puis noter la tolérance sur les 5 dernières minutes."
      },
      date(2026,12,15): {
        "day":"Mardi", "title":"Test 7 — confirmation du repère développé couché",
        "objective":"Confirmer le repère du 4 décembre avec une charge légèrement supérieure seulement si la première séance était maîtrisée.",
        "sections":[
          ("Échauffement",[
            ex("Bike","5 min","—","RPE 3–4.","Échauffement"),
            ex("Mobilité épaules","2 min","—","Cercles contrôlés et mobilité thoracique douce.","Échauffement"),
            ex("Développé couché progressif","4–5 montées de 5 reps maximum","60–90 s","Monter progressivement ; dernière montée facile, sans fatigue.","Échauffement")]),
          ("Travail principal",[
            ex("Développé couché — série de confirmation","1×5 à RPE 7–8 maximum","3 min","Reprendre la charge du 4 décembre si le RPE était ≥7,5 ou si la technique était limite. N'ajouter 2,5 kg que si la série précédente était nette et ≤RPE 7."),
            ex("Strict press","2×8 à RPE 6","90 s","Charge légère à modérée, sans cambrure."),
            ex("Élévations latérales","2×15 à RPE 7","60 s","Mouvement contrôlé, sans élan.")])],
        "conditioning":"Pas de finisher intense. 5 min de Bike facile facultatives.",
        "cooldown":"3–5 min de retour au calme.",
        "coach_note":"Ce n'est pas un test maximal. La comparaison porte sur la qualité des 5 répétitions, le RPE, la stabilité et la récupération, pas uniquement sur les kilos."
      },
      date(2026,12,16): {
        "day":"Mercredi", "title":"Test 8 — volume de traction et endurance du dos",
        "objective":"Confirmer le volume de travail toléré en traction/tirage et vérifier la récupération après le test de poussée de la veille.",
        "sections":[
          ("Échauffement",[
            ex("SkiErg ou Bike","4 min","—","RPE 3–4.","Échauffement"),
            ex("Scapular pull-ups","2×6","45 s","Mouvement contrôlé, sans traction complète.","Échauffement"),
            ex("Ring rows faciles","1×10","45 s","Même hauteur d'anneaux que le 8 décembre.","Échauffement")]),
          ("Travail principal",[
            ex("Tractions ou ring rows","4 séries sous-maximales","90–120 s","Reprendre la variante du 8 décembre. Arrêter chaque série avec 1–2 répétitions en réserve. Noter reps par série et assistance/inclinaison."),
            ex("Rowing poitrine appuyée","3×10 à RPE 7","90 s","Même réglage et charge que le test initial si la technique reste propre."),
            ex("Face pull","3×15","60 s","Contrôler le retour, sans élan.")])],
        "conditioning":"Zone 2 12–15 min sur Bike à RPE 4, uniquement si les sensations sont bonnes.",
        "cooldown":"Mobilité douce épaules/dorsales 3 min.",
        "coach_note":"Comparer le total de répétitions propres et la qualité des dernières séries au 8 décembre. Pas d'échec musculaire."
      },
      date(2026,12,18): {
        "day":"Vendredi", "title":"Bilan de la période de test — facultatif",
        "objective":"Consolider les résultats des deux semaines, vérifier la tolérance articulaire et fixer les charges de départ du cycle. Séance volontairement légère avant la pause.",
        "sections":[
          ("Échauffement",[
            ex("Bike","5 min facile","—","RPE 2–3.","Échauffement"),
            ex("Mobilité douce épaules / hanches","4 min","—","Sans douleur, sans chercher de performance.","Échauffement")]),
          ("Travail principal",[
            ex("Développé couché technique","2×5 à RPE 5–6","2 min","Utiliser environ 80–85 % de la charge repère du 15 décembre, arrondie vers le bas."),
            ex("Rowing poitrine appuyée","2×10 à RPE 5–6","90 s","Charge facile, mouvement fluide."),
            ex("RDL technique","2×8 à RPE 5–6","90 s","Charge facile, amplitude confortable.")])],
        "conditioning":"Aucun finisher. 8 min de Bike facile facultatives.",
        "cooldown":"5 min de retour au calme.",
        "coach_note":"Séance facultative de bilan, pas un entraînement supplémentaire. Renseigner les douleurs genou/cheville, la fatigue, le sommeil et les charges repères avant la pause du 19 décembre au 3 janvier."
      }
    }
    for d, data in tests.items():
        items[d.isoformat()] = {"date":d, "day":data["day"], "title":data["title"],
            "objective":data["objective"], "duration":"45–65 min",
            "sections":data["sections"], "conditioning":data["conditioning"],
            "cooldown":data["cooldown"], "coach_note":data["coach_note"]}
    for w in range(12):
        for s in session_for_week(w):
            items[s["date"].isoformat()] = s
    return items

PROGRAM = build_program()

# -------------------- SQLITE --------------------
def connect():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.execute("""CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_date TEXT UNIQUE,
        completed INTEGER DEFAULT 0, duration REAL, session_rpe REAL,
        knee_pain REAL, ankle_pain REAL, bodyweight REAL, waist REAL,
        cardio_modality TEXT, cardio_minutes REAL, cardio_distance REAL,
        notes TEXT, updated_at TEXT
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS exercise_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_date TEXT,
        exercise_name TEXT, planned TEXT, actual_load TEXT, actual_sets TEXT,
        actual_reps TEXT, rpe REAL, completed INTEGER DEFAULT 0, notes TEXT
    )""")
    # Ajout évolutif des champs de score WOD (compatible avec une base existante).
    existing = {r[1] for r in con.execute("PRAGMA table_info(sessions)").fetchall()}
    for col, typ in [("finisher_done", "INTEGER DEFAULT 0"), ("finisher_score", "TEXT"), ("finisher_notes", "TEXT"), ("finisher_rpe", "REAL")]:
        if col not in existing:
            con.execute(f"ALTER TABLE sessions ADD COLUMN {col} {typ}")
    con.commit()
    return con

con = connect()

def get_session_log(d):
    row = con.execute("SELECT completed,duration,session_rpe,knee_pain,ankle_pain,bodyweight,waist,cardio_modality,cardio_minutes,cardio_distance,notes,finisher_done,finisher_score,finisher_notes,finisher_rpe FROM sessions WHERE session_date=?",(d.isoformat(),)).fetchone()
    if not row: return {}
    keys = ["completed","duration","session_rpe","knee_pain","ankle_pain","bodyweight","waist","cardio_modality","cardio_minutes","cardio_distance","notes","finisher_done","finisher_score","finisher_notes","finisher_rpe"]
    return dict(zip(keys,row))

def get_ex_logs(d):
    rows = con.execute("SELECT exercise_name,planned,actual_load,actual_sets,actual_reps,rpe,completed,notes FROM exercise_logs WHERE session_date=?",(d.isoformat(),)).fetchall()
    return {r[0]:dict(zip(["planned","actual_load","actual_sets","actual_reps","rpe","completed","notes"],r[1:])) for r in rows}

def save_session(d, values, exercise_values):
    con.execute("""INSERT INTO sessions(session_date,completed,duration,session_rpe,knee_pain,ankle_pain,bodyweight,waist,cardio_modality,cardio_minutes,cardio_distance,notes,finisher_done,finisher_score,finisher_notes,finisher_rpe,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
      ON CONFLICT(session_date) DO UPDATE SET completed=excluded.completed,duration=excluded.duration,session_rpe=excluded.session_rpe,
      knee_pain=excluded.knee_pain,ankle_pain=excluded.ankle_pain,bodyweight=excluded.bodyweight,waist=excluded.waist,
      cardio_modality=excluded.cardio_modality,cardio_minutes=excluded.cardio_minutes,cardio_distance=excluded.cardio_distance,
      notes=excluded.notes,finisher_done=excluded.finisher_done,finisher_score=excluded.finisher_score,finisher_notes=excluded.finisher_notes,finisher_rpe=excluded.finisher_rpe,
      updated_at=excluded.updated_at""",
      (d.isoformat(),int(values["completed"]),values["duration"],values["session_rpe"],values["knee_pain"],values["ankle_pain"],
       values["bodyweight"],values["waist"],values["cardio_modality"],values["cardio_minutes"],values["cardio_distance"],values["notes"],
       int(values["finisher_done"]),values["finisher_score"],values["finisher_notes"],values["finisher_rpe"],datetime.now().isoformat(timespec="seconds")))
    con.execute("DELETE FROM exercise_logs WHERE session_date=?",(d.isoformat(),))
    for e in exercise_values:
        con.execute("""INSERT INTO exercise_logs(session_date,exercise_name,planned,actual_load,actual_sets,actual_reps,rpe,completed,notes)
        VALUES(?,?,?,?,?,?,?,?,?)""",(d.isoformat(),e["name"],e["planned"],e["load"],e["sets"],e["reps"],e["rpe"],int(e["done"]),e["notes"]))
    con.commit()

# -------------------- UI --------------------
st.title("🏋️ TITAN RENFORCÉ")
st.caption("Programme quotidien • Journal d'entraînement • Suivi des progrès")
tab_today, tab_calendar, tab_history, tab_stats, tab_settings = st.tabs(["📅 Ma séance", "🗓️ Calendrier", "📓 Historique", "📈 Progression", "⚙️ Données"])

def day_status(d):
    if d.isoformat() in PROGRAM: return "Séance programmée"
    if date(2026,12,19) <= d <= date(2027,1,3): return "Pause vacances"
    if d.weekday()==0: return "Strongman coaché"
    if d.weekday()==3: return "Haltérophilie coachée"
    if d.weekday()==6: return "Repos"
    return "Pas de séance détaillée"

with tab_today:
    c1,c2,c3 = st.columns([1.2,1,1])
    with c1:
        chosen = st.date_input("Choisir une date", value=date.today(), min_value=date(2026,12,4), max_value=date(2027,3,28), key="selected_day")
    with c2:
        st.metric("Statut", day_status(chosen))
    with c3:
        if chosen.isoformat() in PROGRAM:
            st.metric("Semaine", f"S{max(0,(chosen-date(2027,1,4)).days//7+1):02d}" if chosen>=date(2027,1,4) else "Tests")
    sess = PROGRAM.get(chosen.isoformat())
    if not sess:
        if date(2026,12,19) <= chosen <= date(2027,1,3):
            st.info("Pause vacances : aucune séance obligatoire. Activité libre, marche ou mobilité douce si envie.")
        elif chosen.weekday()==0:
            st.info("Cours Strongman avec le coach. Pas de finisher ajouté.")
        elif chosen.weekday()==3:
            st.info("Cours d'haltérophilie avec le coach. Priorité à la technique ; pas de finisher ajouté.")
        elif chosen.weekday()==6:
            st.info("Repos. Marche douce facultative.")
        else:
            st.info("Aucune séance détaillée prévue à cette date.")
    else:
        st.subheader(f"{sess['day']} — {sess['title']}")
        st.write(sess["objective"])
        st.caption(f"Durée cible : {sess['duration']}")
        for section_name, exercises in sess.get("sections",[]):
            st.markdown(f"### {section_name}")
            df = pd.DataFrame([{"Exercice":e["name"],"Volume / charge":e["dose"],"Repos":e["rest"],"Consignes":e["cues"]} for e in exercises])
            st.dataframe(df, hide_index=True, use_container_width=True, column_config={
                "Exercice":st.column_config.TextColumn(width="medium"),
                "Volume / charge":st.column_config.TextColumn(width="medium"),
                "Repos":st.column_config.TextColumn(width="small"),
                "Consignes":st.column_config.TextColumn(width="large")
            })
        if "finisher" in sess:
            f=sess["finisher"]
            st.markdown("### Finisher")
            st.markdown(f"**{f['title']}** · {f['format']} · {f['intensity']}")
            for i,m in enumerate(f["moves"],1): st.markdown(f"{i}. {m}")
            st.caption("Repère : "+f["note"])
        elif sess.get("conditioning"):
            st.markdown("### Cardio / conditioning")
            st.info(sess["conditioning"])
        st.markdown("### Retour au calme")
        st.write(sess["cooldown"])
        st.warning("Consigne prioritaire : "+sess["coach_note"])

        st.divider()
        st.markdown("## Enregistrer ma séance")
        previous = get_session_log(chosen)
        old_ex = get_ex_logs(chosen)
        with st.form(f"log_{chosen.isoformat()}"):
            st.markdown("#### Charges et RPE — corps de séance")
            st.caption("Aucun suivi exercice par exercice pour l'échauffement. Les champs ci-dessous concernent uniquement le travail principal et l'assistance.")
            exercise_values=[]
            all_ex=[]
            for section_name, exercises in sess.get("sections",[]):
                if section_name.lower() not in ("échauffement", "mise en route"):
                    all_ex.extend(exercises)
            for i,e in enumerate(all_ex):
                old=old_ex.get(e["name"],{})
                with st.expander(f"{e['name']} — prévu : {e['dose']}", expanded=(i==0)):
                    a,b=st.columns(2)
                    load=a.text_input("Charge utilisée",value=old.get("actual_load",""),placeholder="ex. 80 kg",key=f"load_{chosen}_{i}")
                    rpe=b.number_input("RPE",min_value=0.0,max_value=10.0,value=float(old.get("rpe") or 0),step=0.5,key=f"rpe_{chosen}_{i}")
                    note=st.text_input("Commentaire (facultatif)",value=old.get("notes",""),key=f"enote_{chosen}_{i}")
                    exercise_values.append({"name":e["name"],"planned":e["dose"],"load":load,"sets":"","reps":"","rpe":rpe if rpe else None,"done":False,"notes":note})
            st.markdown("#### Finisher / cardio")
            a,b,c=st.columns(3)
            f_score = a.text_input("Score / résultat", value=previous.get("finisher_score", "") or "", placeholder="ex. 5 tours + 8 reps, 10:32, 1200 m")
            f_rpe = b.number_input("RPE finisher",min_value=0.0,max_value=10.0,value=float(previous.get("finisher_rpe") or 0),step=0.5)
            f_notes = c.text_input("Commentaire", value=previous.get("finisher_notes", "") or "", placeholder="Adaptation, sensations…")
            st.markdown("#### Bilan de la séance")
            a,b,c=st.columns(3)
            completed=a.checkbox("Séance terminée",value=bool(previous.get("completed",False)))
            duration=b.number_input("Durée réelle (min)",min_value=0.0,value=float(previous.get("duration") or 0),step=5.0)
            session_rpe=c.number_input("RPE global",min_value=0.0,max_value=10.0,value=float(previous.get("session_rpe") or 0),step=0.5)
            a,b,c=st.columns(3)
            knee=a.number_input("Genou (0–10)",min_value=0.0,max_value=10.0,value=float(previous.get("knee_pain") or 0),step=0.5)
            ankle=b.number_input("Cheville (0–10)",min_value=0.0,max_value=10.0,value=float(previous.get("ankle_pain") or 0),step=0.5)
            weight=c.number_input("Poids (kg)",min_value=0.0,value=float(previous.get("bodyweight") or 0),step=0.1)
            a,b,c=st.columns(3)
            waist=a.number_input("Tour de taille (cm)",min_value=0.0,value=float(previous.get("waist") or 0),step=0.5)
            modality=b.selectbox("Cardio réalisé",["—","Bike","SkiErg","Rameur","Marche inclinée","Autre"],index=(["—","Bike","SkiErg","Rameur","Marche inclinée","Autre"].index(previous.get("cardio_modality") or "—")))
            cardio_min=c.number_input("Durée cardio (min)",min_value=0.0,value=float(previous.get("cardio_minutes") or 0),step=1.0)
            cardio_dist=st.number_input("Distance / calories (valeur libre)",min_value=0.0,value=float(previous.get("cardio_distance") or 0),step=1.0)
            notes=st.text_area("Notes générales",value=previous.get("notes","") or "",height=100)
            submitted=st.form_submit_button("💾 Enregistrer le suivi",type="primary",use_container_width=True)
            if submitted:
                vals={"completed":completed,"duration":duration or None,"session_rpe":session_rpe or None,"knee_pain":knee or None,"ankle_pain":ankle or None,
                      "bodyweight":weight or None,"waist":waist or None,"cardio_modality":None if modality=="—" else modality,
                      "cardio_minutes":cardio_min or None,"cardio_distance":cardio_dist or None,"notes":notes,
                      "finisher_done":completed,"finisher_score":f_score,"finisher_notes":f_notes,"finisher_rpe":f_rpe or None}
                save_session(chosen,vals,exercise_values)
                st.success("Suivi enregistré dans la base locale.")
                st.rerun()

with tab_calendar:
    st.subheader("Vue du programme")
    month = st.date_input("Mois à afficher", value=date(2027,1,1), min_value=date(2026,12,1), max_value=date(2027,3,1), key="month_view")
    first=month.replace(day=1)
    next_month=(first.replace(day=28)+timedelta(days=4)).replace(day=1)
    days=(next_month-first).days
    cal=[]
    for i in range(days):
        d=first+timedelta(days=i)
        cal.append({"Date":d.strftime("%d/%m/%Y"),"Jour":d.strftime("%A"),"Programme":day_status(d)})
    st.dataframe(pd.DataFrame(cal),hide_index=True,use_container_width=True)
    st.caption("Séances détaillées : mardi, mercredi, vendredi et samedi facultatif. Lundi Strongman, jeudi haltérophilie, dimanche repos.")

with tab_history:
    st.subheader("Journal des séances")
    hist=pd.read_sql_query("SELECT session_date AS Date, completed AS Terminée, duration AS Durée_min, session_rpe AS RPE, knee_pain AS Genou, ankle_pain AS Cheville, bodyweight AS Poids_kg, waist AS Tour_taille_cm, cardio_modality AS Cardio, cardio_minutes AS Cardio_min, notes AS Notes FROM sessions ORDER BY session_date DESC",con)
    if hist.empty:
        st.info("Aucun suivi enregistré pour le moment. Enregistre ta première séance dans l'onglet « Ma séance ».")
    else:
        hist["Date"]=pd.to_datetime(hist["Date"]).dt.strftime("%d/%m/%Y")
        st.dataframe(hist,hide_index=True,use_container_width=True)
        csv=hist.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ Exporter l'historique en CSV",csv,"historique_titan.csv","text/csv")

with tab_stats:
    st.subheader("Progression et régularité")
    hist=pd.read_sql_query("SELECT * FROM sessions ORDER BY session_date",con)
    if hist.empty:
        st.info("Les graphiques apparaîtront après tes premiers suivis.")
    else:
        hist["session_date"]=pd.to_datetime(hist["session_date"])
        a,b,c=st.columns(3)
        a.metric("Séances enregistrées",len(hist))
        b.metric("Séances terminées",int(hist["completed"].fillna(0).sum()))
        avg=hist["session_rpe"].dropna()
        c.metric("RPE moyen",f"{avg.mean():.1f}" if len(avg) else "—")
        if hist["bodyweight"].notna().any():
            st.markdown("#### Poids")
            st.line_chart(hist.dropna(subset=["bodyweight"]).set_index("session_date")["bodyweight"])
        if hist["waist"].notna().any():
            st.markdown("#### Tour de taille")
            st.line_chart(hist.dropna(subset=["waist"]).set_index("session_date")["waist"])
        p=hist[["session_date","knee_pain","ankle_pain"]].dropna(how="all",subset=["knee_pain","ankle_pain"]).set_index("session_date")
        if not p.empty:
            st.markdown("#### Tolérance articulaire (0–10)")
            st.line_chart(p)
        if hist["duration"].notna().any():
            st.markdown("#### Durée des séances")
            st.bar_chart(hist.dropna(subset=["duration"]).set_index("session_date")["duration"])

with tab_settings:
    st.subheader("Données et sauvegarde")
    st.write(f"Base de données locale : `{DB_PATH.name}`")
    st.write("Toutes les données de suivi restent dans ce dossier. Fais une copie du fichier SQLite pour sauvegarder tes historiques.")
    if DB_PATH.exists():
        with open(DB_PATH,"rb") as f:
            st.download_button("⬇️ Télécharger une sauvegarde de mes données",f.read(),"titan_suivi_backup.db","application/octet-stream")
    st.markdown("#### Repères du programme")
    st.markdown("- Cycle principal : **4 janvier au 28 mars 2027**")
    st.markdown("- Tests : **4 au 17 décembre 2026**")
    st.markdown("- Vacances : **19 décembre 2026 au 3 janvier 2027**")
    st.markdown("- Séances détaillées : **mardi, mercredi, vendredi et samedi facultatif**")
    st.markdown("- Lundi : Strongman coaché ; jeudi : haltérophilie coachée ; dimanche : repos.")
    st.caption("Version initiale : application locale, mono-utilisateur, stockage SQLite.")
