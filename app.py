"""La page web. Lancer : python app.py, puis ouvrir http://127.0.0.1:5000"""
from pathlib import Path

from flask import Flask, render_template, request, send_from_directory

from moteur import Moteur, analyser, lire_corpus

CODE = "biblio"  # code de démonstration de l'espace bibliothécaire

app = Flask(__name__)
corpus = lire_corpus("corpus")
moteur = Moteur(corpus)


# ----- Étudiant : chercher et télécharger -----
@app.get("/")
def accueil():
    requete = request.args.get("q", "")
    termes = analyser(requete)
    resultats = moteur.rechercher(requete)
    documents = [doc for doc, _ in resultats]
    # Un seul mot peut être ambigu : on cherche ses sens. Sinon, un seul groupe.
    groupes = moteur.trouver_sens(termes[0], documents) if len(termes) == 1 else [documents]
    noms = [moteur.nommer(g, termes[0]) for g in groupes] if len(groupes) > 1 else []
    return render_template("recherche.html", requete=requete, groupes=groupes, noms=noms,
                           scores=dict(resultats), corpus=corpus)


@app.get("/telecharger/<doc>")
def telecharger(doc):
    return send_from_directory("corpus", doc + ".txt", as_attachment=True)


# ----- Bibliothécaire : ajouter un livre -----
@app.route("/bibliothecaire", methods=["GET", "POST"])
def bibliothecaire():
    global corpus, moteur
    message = ""
    if request.method == "POST":
        titre = " ".join(request.form["titre"].split())
        texte = " ".join(request.form["texte"].split())
        if request.form["code"] != CODE:
            message = "Code incorrect."
        elif not titre or not analyser(texte):
            message = "Il faut un titre et un texte en anglais."
        else:
            numero = len(corpus) + 1
            while f"D{numero:02}" in corpus:
                numero += 1
            fichier = Path(app.root_path) / "corpus" / f"D{numero:02}.txt"
            fichier.write_text(f"{titre}\n{texte}", encoding="utf-8")
            corpus = lire_corpus("corpus")
            moteur = Moteur(corpus)  # on reconstruit le fichier inverse
            message = f"« {titre} » est ajouté et indexé."
    return render_template("bibliothecaire.html", message=message)


@app.get("/index")
def fichier_inverse():
    return render_template("index.html", moteur=moteur)


if __name__ == "__main__":
    app.run(port=5000)
