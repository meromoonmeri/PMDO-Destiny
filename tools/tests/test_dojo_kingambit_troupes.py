#!/usr/bin/env python3
"""Contrats exacts des entrées Kingambit : socle, packs publiés, sons et scènes.

Les packs Spawns/Méga puis Cyclones ont remplacé certains effets du socle.
Comparer leurs pixels au seul dessinateur initial imposerait de régresser ces
ressources. Les références ci-dessous sont les archives déjà publiées dans
la base fa6834ce, pas des empreintes déduites des banques runtime à tester.
Aucune banque ni image n’est écrite par ce test.
"""
from pathlib import Path
import io
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import zipfile
from PIL import Image
from executer_lua import run

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dessiner_entrees_kingambit import W,H,frames,depart,motifs,TROUPES,POSES
from synthetiser_whooshes_kingambit import DUREES


# Archives indépendantes des fichiers game/ contrôlés, antérieures à la correction.
PACKS = (
    ('Kingambit-Spawns-Mega/Kingambit-Spawns-et-Mega.zip', 'Index-Spawns.json',
     '17d058155bafeb582fc515488e8e9f92111d9a1d7dd21a8afff44165552538ba'),
    ('Kingambit-Cyclones-Meteo/Kingambit-Cyclones-Meteo.zip', 'Index-Cyclones-Meteo.json',
     '8d41e01034701090e249d3c45a86a96bac5f0b0c5ec5eb98a99aedba19993c4f'),
)


def lire_dir(raw, cellule, poses, grille):
    length=struct.unpack_from('<q',raw)[0]
    assert 0 < length == len(raw)-24
    w,h,orient,n=struct.unpack_from('<iiii',raw,length+8)
    assert (w,h,orient,n)==(*cellule,0,poses)
    cols,rows=grille
    assert cols>0 and rows>0 and cols*rows>=n
    with Image.open(io.BytesIO(raw[8:length+8])) as a:
        assert a.mode=='RGBA' and a.size==(w*cols,h*rows)
        return [a.crop((i%cols*w,i//cols*h,(i%cols+1)*w,(i//cols+1)*h)) for i in range(n)]


def references_publiees():
    refs={};indices=[]
    for chemin,index_name,empreinte in PACKS:
        raw=(ROOT/'docs/atelier-destiny/Reverie-Kingambit'/chemin).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==empreinte, chemin
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            index=json.loads(z.read(index_name));indices.append(index)
            for typ,fiche in index.items():
                for nom,r in fiche['calques'].items():
                    assert r['banque']==f'Kingambit_Entree_{typ}_{nom}'
                    rel=Path(r['dossier'])/(r['banque']+'.dir')
                    banque=z.read('Content/'+rel.as_posix())
                    if 'sha256' in r:
                        assert hashlib.sha256(banque).hexdigest()==r['sha256']
                    # Contrôle aussi de la planche publiée, indépendante du runtime.
                    with Image.open(io.BytesIO(z.read('Planches/'+rel.with_suffix('.png').as_posix()))) as planche:
                        assert planche.mode=='RGBA'
                        sheet=planche.copy()
                    if index_name=='Index-Cyclones-Meteo.json':
                        # Conversion native déjà documentée par animer_cyclones_meteo.py:
                        # planche éditable en alpha droit, banque en alpha prémultiplié.
                        sheet=Image.frombytes('RGBA',sheet.size,bytes(v for rr,gg,bb,aa in struct.iter_unpack('4B',sheet.tobytes()) for v in ((rr*aa+127)//255,(gg*aa+127)//255,(bb*aa+127)//255,aa)))
                    xs=lire_dir(banque,r['cellule_px'],r['poses'],(r['colonnes'],r['lignes']))
                    cols=r['colonnes'];w,h=r['cellule_px']
                    assert sheet.size==(w*cols,h*r['lignes'])
                    for i,x in enumerate(xs):
                        assert x.tobytes()==sheet.crop((i%cols*w,i//cols*h,(i%cols+1)*w,(i//cols+1)*h)).tobytes(), (chemin,rel,i)
                    refs[rel]=(r,banque,xs)
    assert set(indices[0])==set(TROUPES)
    assert set(indices[1])=={'flying','dragon','water','fire'}
    assert len(refs)==38
    return refs,indices[0]


def verifier_reference(raw,r,attendu):
    # Comparaison de TOUS les octets, pas une tolérance ou un hash réactualisé.
    assert raw==attendu
    return lire_dir(raw,r['cellule_px'],r['poses'],(r['colonnes'],r['lignes']))


def verifier_rejets(refs):
    # Preuve que le nouveau contrat refuse toujours pixel/alpha, géométrie,
    # troncature et données inattendues. Les mutations restent en mémoire.
    r,raw,_=refs[Path('Particle/Kingambit_Entree_normal_Sol.dir')]
    length=struct.unpack_from('<q',raw)[0]
    bad_header=bytearray(raw);struct.pack_into('<i',bad_header,length+8,r['cellule_px'][0]+1)
    changements=[]
    with Image.open(io.BytesIO(raw[8:length+8])) as sheet:
        # Vrais changements RGBA, puis PNG valide réencodé, pas seulement un CRC cassé.
        for channel in (0,3):
            altered=sheet.copy();px=list(altered.getpixel((0,0)));px[channel]^=1
            altered.putpixel((0,0),tuple(px));png=io.BytesIO();altered.save(png,format='PNG')
            payload=png.getvalue();changements.append(struct.pack('<q',len(payload))+payload+raw[length+8:])
    for bad in (bytes(bad_header),*changements,raw[:-1],raw+b'!'):
        try:verifier_reference(bad,r,raw)
        except (AssertionError,struct.error):pass
        else:raise AssertionError('Banque altérée acceptée')


def assets():
    d=ROOT/'game/Content';p=d/'Particle';son=d/'Sound/Battle'
    im=motifs(ROOT/'art/dojo_kingambit_troupes'); expected=set()
    refs,index=references_publiees();verifier_rejets(refs)
    assert im['petale-cerisier'].getbbox() and im['prisme'].getbbox() and im['ombre'].getbbox()
    dep=p/'Kingambit_Entree_psychic_Depart.dir';expected.add(dep)
    assert [a.tobytes() for a in lire_dir(dep.read_bytes(),(W,H),6,(3,2))]==[depart(i,im['prisme']).tobytes() for i in range(6)]
    reconstruites=0;publiees=0;poses=6
    for typ in TROUPES:
        for nom,ref in zip(('Sol','Air'),frames(typ,im)):
            bank=p/f'Kingambit_Entree_{typ}_{nom}.dir';expected.add(bank)
            rel=bank.relative_to(d)
            if rel in refs:
                r,attendu,_=refs[rel]
                xs=verifier_reference(bank.read_bytes(),r,attendu);publiees+=1
            else:
                xs=lire_dir(bank.read_bytes(),(W,H),POSES,(4,4))
            # Reconstruction initiale maintenue pour TOUS les calques non remplacés.
            if index[typ]['inchange'] or rel not in refs:
                assert [x.tobytes() for x in xs]==[y.tobytes() for y in ref]
                assert all(set(x.getchannel('A').tobytes())<={0,255} for x in xs)
                reconstruites+=1
            poses+=len(xs)
            assert xs[-1].getbbox() is None and len({x.tobytes() for x in xs})>=8
            for x in xs:
                assert not any(a and rr>138 and bb>138 and rr-g>74 and bb-g>74 for rr,g,bb,a in struct.iter_unpack('4B',x.tobytes()))
    assert set(p.glob('Kingambit_Entree_*.dir'))==expected
    # Les écrans météo/brume, absents de l'ancien contrat, sont aussi vérifiés.
    ecrans={}
    for rel,(r,attendu,_) in refs.items():
        if rel.parts[0]!='BG':continue
        bank=d/rel;ecrans[bank]=r;xs=verifier_reference(bank.read_bytes(),r,attendu)
        assert xs[-1].getbbox() is None and len({x.tobytes() for x in xs})>=8
        poses+=len(xs);publiees+=1
        assert all(not any(a and rr>138 and bb>138 and rr-g>74 and bb-g>74 for rr,g,bb,a in struct.iter_unpack('4B',x.tobytes())) for x in xs)
    assert len(ecrans)==4
    assert set((d/'BG').glob('Kingambit_Entree_*.dir'))==set(ecrans)
    assert publiees==38 and reconstruites>0
    print(f'PASS 37 particules + 4 écrans / {poses} poses : 38 banques identiques aux packs publiés, {reconstruites} calques du socle reconstruits, départ Psy exact, altérations rejetées.')
    assert {x.name for x in son.glob('Kingambit_Whoosh_*.ogg')}=={f'Kingambit_Whoosh_{t}.ogg' for t in TROUPES}
    distincts=set()
    ffprobe=shutil.which('ffprobe')
    for typ,dur in DUREES.items():
        path=son/f'Kingambit_Whoosh_{typ}.ogg'; data=path.read_bytes();distincts.add(data)
        assert data.startswith(b'OggS') and b'vorbis' in data[:256]
        if ffprobe:
            o=json.loads(subprocess.check_output([ffprobe,'-v','error','-show_entries','stream=codec_name,channels,sample_rate,duration',
                                                '-of','json',str(path)]))['streams']
            assert len(o)==1 and (o[0]['codec_name'],o[0]['channels'],o[0]['sample_rate'])==('vorbis',2,'44100')
            assert abs(float(o[0]['duration'])-dur)<.005, o
    assert len(distincts)==18
    print('PASS 18 whooshes de synthèse indépendants.' + (' Ogg Vorbis stéréo 44,1 kHz décodables.' if ffprobe else ''))


if __name__=='__main__':
    assets()
    run(Path(__file__).with_suffix('.lua'),ROOT)
