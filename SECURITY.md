# Politique de sécurité

## Signaler une vulnérabilité

Utiliser **[GitHub Security Advisories](https://github.com/didlawowo/Tesla-BevCam-Clone/security/advisories/new)**
(onglet Security → Report a vulnerability). Le signalement reste privé jusqu'au
correctif.

Ne pas ouvrir d'issue publique pour une vulnérabilité, et ne pas y joindre de
credential : si un secret est concerné, le mentionner sans le reproduire.

Merci d'inclure la version concernée, les étapes de reproduction et l'impact constaté.

## Délais de correction

| Sévérité | Délai | Si non corrigeable dans le délai |
|----------|-------|----------------------------------|
| **CRITICAL** | 48 h | Retrait de la dépendance, ou pinning sur une version saine |
| **HIGH** | 7 jours | Ticket explicite avec date butoir |
| **MEDIUM / LOW** | Prochaine passe de mise à jour des dépendances | Documenté ici si le choix est assumé |

## Ce qui est vérifié

| Couche | Outil | Bloquant |
|--------|-------|----------|
| Secrets en clair | `gitleaks` et `detect-secrets` en pre-commit, sur le diff indexé | Oui |
| Hygiène des fichiers | `pre-commit-hooks` (YAML, JSON, gros fichiers, fins de ligne) | Oui |
| Corrections certaines du code | `ruff` au niveau socle (syntaxe, noms indéfinis) | Oui |
| Mise à jour des dépendances | `dependabot` (pip), hebdomadaire | PRs, non bloquant |

### Lacune connue

Ce dépôt n'a pas encore de CI : les contrôles ci-dessus ne tournent qu'en local, donc
seulement si `pre-commit install` a été exécuté. Les CVE des dépendances Python ne sont
couvertes par aucun scan automatique.

## Exceptions

Toute entrée dans `.trivyignore` doit porter, sur place, la raison et une date de revue.
Une exception sans justification est un défaut, pas une exception.

## Périmètre

BevTesla produit une visualisation 3D expérimentale à partir de vidéos et de caméras
locales. Ce n'est ni un système d'aide à la conduite, ni une géométrie validée pour le
contrôle d'un véhicule. Le dépôt ne contient ni vidéo, ni jeu de données, ni poids de
modèle : ils restent sur la machine qui exécute la pipeline. Les configurations locales
(`configs/*.local.json`) peuvent contenir des adresses et des identifiants de caméras et
ne doivent pas être commitées.
