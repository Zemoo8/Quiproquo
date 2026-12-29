"""
Quiproquo : le moteur de recherche, en 5 étapes.

    1. analyser      texte -> termes                     (chapitre 2)
    2. indexer       termes -> fichier inverse           (chapitre 2)
    3. peser         tf-idf                              (chapitre 2)
    4. rechercher    requête -> documents classés        (chapitre 3)
    5. trouver_sens  un mot, plusieurs sujets ?          (ajout personnel)
"""
import math
import re
from collections import Counter
from pathlib import Path

from nltk.stem import PorterStemmer

MOTS_VIDES = set("""
a about above across after again all almost along also am among an and another any are around as
at away be became because become been before being below between both but by came can could did do
does doing down during each either else even ever every everything few for from further get gets
had has have having he her here hers him himself his how i if in inside instead into is it its
itself just less let lets like long made make makes many may me more most mostly much must my near
never no nor not now of off often on once one only onto or other others our out over own per
quite rather same several she should since so some somebody soon still such than that the their
them then there therefore these they this those three through to too toward turn two under until up
upon us very was we well went were what when where whether which while who whole whom whose why
will with within without would yet you your
""".split())

SEUIL = 0.06  # deux documents plus proches que ce seuil parlent du même sujet
porter = PorterStemmer()


def lire_corpus(dossier):
    """Un fichier .txt = un document."""
    fichiers = sorted((Path(__file__).parent / dossier).glob("*.txt"))
    return {f.stem: f.read_text(encoding="utf-8") for f in fichiers}


def analyser(texte):
    """Minuscules, découpage en mots, mots vides retirés, racine de Porter."""
    mots = re.findall("[a-z]+", texte.lower())
    return [porter.stem(mot) for mot in mots if len(mot) > 1 and mot not in MOTS_VIDES]


def cosinus(u, v):
    """Proximité de deux vecteurs : 0 = rien en commun, 1 = identiques."""
    produit = sum(poids * v.get(terme, 0) for terme, poids in u.items())
    norme_u = math.sqrt(sum(poids ** 2 for poids in u.values()))
    norme_v = math.sqrt(sum(poids ** 2 for poids in v.values()))
    return produit / (norme_u * norme_v) if produit else 0


class Moteur:
    def __init__(self, corpus):
        # Le fichier inverse : terme -> {document: tf}
        self.nb_documents = len(corpus)
        self.fichier_inverse = {}
        self.mots = {}  # racine -> vrai mot, pour l'affichage : anim -> animal
        for doc, texte in corpus.items():
            for terme, tf in Counter(analyser(texte)).items():
                self.fichier_inverse.setdefault(terme, {})[doc] = tf
            for mot in re.findall("[a-z]+", texte.lower()):
                racine = porter.stem(mot)
                self.mots[racine] = min(self.mots.get(racine, mot), mot, key=len)

        # Le vecteur de chaque document : terme -> poids
        self.vecteurs = {doc: {} for doc in corpus}
        for terme, posting in self.fichier_inverse.items():
            for doc, tf in posting.items():
                self.vecteurs[doc][terme] = tf * self.idf(terme)

    def idf(self, terme):
        """Un mot rare dans le corpus pèse plus lourd."""
        return math.log10(self.nb_documents / len(self.fichier_inverse[terme]))

    def rechercher(self, requete):
        """Renvoie [(document, score)], du plus pertinent au moins pertinent."""
        termes = [t for t in analyser(requete) if t in self.fichier_inverse]
        q = {terme: tf * self.idf(terme) for terme, tf in Counter(termes).items()}

        # Le fichier inverse donne les documents qui contiennent au moins un terme.
        trouves = {doc for terme in q for doc in self.fichier_inverse[terme]}
        scores = [(doc, cosinus(q, self.vecteurs[doc])) for doc in sorted(trouves)]
        return sorted(scores, key=lambda resultat: resultat[1], reverse=True)

    def trouver_sens(self, terme, documents):
        """Range chaque document avec le premier groupe qui lui ressemble, sinon crée un groupe."""
        # On retire le mot cherché : tous les documents l'ont, il ne distingue rien.
        v = {d: {t: p for t, p in self.vecteurs[d].items() if t != terme} for d in documents}
        groupes = []
        for doc in documents:
            for groupe in groupes:
                if cosinus(v[doc], v[groupe[0]]) > SEUIL:
                    groupe.append(doc)
                    break
            else:
                groupes.append([doc])
        return groupes

    def nommer(self, groupe, terme):
        """Le mot le plus partagé par les documents du groupe, puis le plus lourd."""
        poids = Counter()
        for doc in groupe:
            poids.update(self.vecteurs[doc])
        del poids[terme]  # le mot cherché est dans tous les groupes
        nom = max(poids, key=lambda t: (sum(t in self.vecteurs[d] for d in groupe), poids[t]))
        return self.mots[nom]
