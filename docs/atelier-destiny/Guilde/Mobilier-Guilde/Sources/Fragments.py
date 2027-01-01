"""Remplacement borné des fragments de catalogue, avec tolérance aux guillemets JS.

Les ancrages restent uniques. Aucun remplacement global, exécution JavaScript ou
réécriture des images. Le repli ne normalise que les espaces, commentaires et
représentations des chaînes littérales ; les autres jetons doivent être identiques.
"""
import ast
import json
import re

_LEX = re.compile(r"\s+|//[^\n]*|/\*.*?\*/|'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`|[A-Za-z_$][\w$]*|[0-9]+|.", re.S)


def _jetons(texte):
    resultat = []
    for m in _LEX.finditer(texte):
        brut = m.group()
        if brut.isspace() or brut.startswith(('//', '/*')):
            continue
        valeur = ('jeton', brut)
        if brut[0] in "'\"" and len(brut) > 1:
            try:
                valeur = ('chaine', ast.literal_eval(brut))
            except (ValueError, SyntaxError):
                pass
        resultat.append((valeur, m.start(), m.end()))
    return resultat


def remplacer_fragment(texte, avant, apres):
    compte = texte.count(avant)
    if compte == 1:
        return texte.replace(avant, apres, 1)
    if compte > 1:
        raise ValueError(f'Ancrage ambigu ({compte}) : {avant[:100]}')
    cible = [t[0] for t in _jetons(avant)]
    jetons = _jetons(texte)
    n = len(cible)
    positions = [i for i in range(len(jetons)-n+1)
                 if n and [t[0] for t in jetons[i:i+n]] == cible]
    if len(positions) != 1:
        raise ValueError(f'Ancrage attendu une fois, trouvé {len(positions)} : {avant[:160]}')
    i = positions[0]
    return texte[:jetons[i][1]] + apres + texte[jetons[i+n-1][2]:]


def compatibilite_plans(script, anciennes_cles):
    """Ajoute les lecteurs hérités sans toucher aux coordonnées ni effacer l'ancien stockage."""
    if 'function normaliserMeuble(' in script:
        raise ValueError('Compatibilité déjà intégrée')
    lecteur = """
function normaliserMeuble(id){
  if(typeof id!=='string')return id;
  if(id.startsWith('hal'+'cyon-ia-'))return 'mobilier-etude-'+id.slice(11);
  if(id.startsWith('hal'+'cyon-'))return 'mobilier-'+id.slice(8);
  return id;
}
"""
    script = remplacer_fragment(script, 'function parseLayout(d){', lecteur+'function parseLayout(d){')
    script = remplacer_fragment(script, 'const a=o&&assets.get(o.meuble);', 'const meuble=o&&normaliserMeuble(o.meuble);\n      const a=o&&assets.get(meuble);')
    script = remplacer_fragment(script, 'return {id:o.id,meuble:o.meuble,x:o.x,y:o.y};', 'return {id:o.id,meuble,x:o.x,y:o.y};')
    ancien = 'try{const old=localStorage.getItem(STORE);if(old)layout=parseLayout(JSON.parse(old));}catch{saveAvailable=false;}'
    nouveau = """try{
  for(const key of [STORE, ...ANCIENNES_CLES]){
    const raw=localStorage.getItem(key);if(!raw)continue;
    try{layout=parseLayout(JSON.parse(raw));if(key!==STORE)localStorage.setItem(STORE,JSON.stringify(payload()));break;}catch{/* Une sauvegarde invalide reste intacte. */}
  }
}catch{saveAvailable=false;}"""
    script = remplacer_fragment(script, ancien, nouveau)
    return remplacer_fragment(script, '<script>', '<script>\nconst ANCIENNES_CLES='+json.dumps(anciennes_cles)+';')
