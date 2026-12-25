#!/usr/bin/env python3
"""Ajoute à la Falaise Promontoire la suite du sentier et le pont vers Rive Est."""
from __future__ import annotations
import copy
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import animer_pont_rive_reverie as animation
import fix_rive_est_nuit_promontoire as night_helpers

PALETTES = {"aube":"Aube", "jour":"Jour", "crepuscule":"Crepuscule", "nuit":"Nuit"}
W,H,TILE=80,64,8
EXTENSION_NAME="Sentier vers le pont Rive Est"
BRIDGE_NAME="Pont vers Rive Est"
FRONT_NAME="Avant-plan du pont Rive Est"


def render_terrain(renderer, obj, layer_name):
    clone=copy.deepcopy(obj)
    layer=next(l for l in clone["Layers"] if l["Name"]==layer_name)
    clone["Layers"]=[layer]
    clone["Background"]={"BGAnim":{"AnimIndex":"","Alpha":255}}
    clone["Decorations"]=[]
    return animation.rendre(renderer,clone).convert("RGBA")


def recover_source_road_mask(road_out):
    # The existing helper returns the extracted road mirrored and shifted left
    # 64 px for East. Undo those transforms to get the original west-side mask.
    mirrored=road_out.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    source=Image.new("RGBA", mirrored.size, (0,0,0,0))
    source.alpha_composite(mirrored,(-64,0))
    return source.getchannel("A")


def full_path_mask(night_terrain, core_mask):
    """Add the brown trail rim to the gray core, while rejecting green grass."""
    core=Image.fromarray(np.where(np.asarray(core_mask)>0,255,0).astype(np.uint8))
    dilated=np.asarray(core.filter(ImageFilter.MaxFilter(7)))>0
    px=np.asarray(night_terrain)
    r,g,b,a=(px[:,:,i].astype(np.int16) for i in range(4))
    rim=(a>0)&(r>35)&(r<160)&(g>35)&(g<160)&(b>25)&(b<150)&((g-r)<=12)&((g-b)<45)
    return Image.fromarray((dilated&rim).astype(np.uint8)*255)


def make_extension(renderer, west_obj, road_mask):
    terrain=render_terrain(renderer,west_obj,"01_Promontoire_Terrain")
    src=np.asarray(terrain).copy()
    src[:,:,3]=np.where(np.asarray(road_mask)>0,src[:,:,3],0).astype(np.uint8)
    road=Image.fromarray(src)
    # Continue from the exact last full-width trail column, flipped back along
    # the road's own natural texture. This joins at the rounded tip without
    # periodically copying rectangular strips.
    strip=road.crop((260,0,384,H*TILE)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    extension=Image.new("RGBA",(W*TILE,H*TILE),(0,0,0,0))
    # Continue immediately after the original rounded tip with one non-repeating
    # textured strip (no 8-tile rectangular chunk copied over itself).
    extension.alpha_composite(strip,(388,0))
    return extension


def layer_from_image(image,name,sheet,adder):
    tiles=[]
    for x in range(W):
        col=[]
        for y in range(H):
            tile=image.crop((x*TILE,y*TILE,(x+1)*TILE,(y+1)*TILE))
            if tile.getchannel("A").getbbox() is None:
                col.append({"Layers":[]});continue
            tx,ty=adder.texloc(tile)
            col.append({"Layers":[{"Frames":[{"Sheet":sheet,"TexLoc":{"X":tx,"Y":ty}}],"FrameLength":60}]})
        tiles.append(col)
    return {"Name":name,"Layer":0,"Visible":True,"Tiles":tiles}


def mirror_layer(source_layer,reader,adder,target_sheet,new_name):
    tiles=[[{"Layers":[]} for _ in range(H)] for _ in range(W)]
    for x in range(W):
        for y in range(H):
            cell=source_layer["Tiles"][x][y]
            if not cell.get("Layers"):
                continue
            out=copy.deepcopy(cell)
            for sub in out.get("Layers") or []:
                frames=[]
                for frame in sub.get("Frames") or []:
                    loc=frame["TexLoc"]
                    tile=reader.get_tile(int(loc["X"]),int(loc["Y"]))
                    if tile is None:
                        raise RuntimeError(f"Tuile de pont manquante: {loc}")
                    tx,ty=adder.texloc(tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
                    frames.append({"Sheet":target_sheet,"TexLoc":{"X":tx,"Y":ty}})
                sub["Frames"]=frames
            dest_x=W-1-x+6
            if dest_x < W:
                tiles[dest_x][y]=out
    return {**copy.deepcopy(source_layer),"Name":new_name,"Tiles":tiles}


def refs_in(layers,sheet):
    out=set()
    for layer in layers:
        for col in layer["Tiles"]:
            for cell in col:
                for sub in cell.get("Layers") or []:
                    for f in sub.get("Frames") or []:
                        if f.get("Sheet")==sheet:
                            p=f["TexLoc"];out.add((int(p["X"]),int(p["Y"])))
    return out


def main():
    pm,renderer=animation.charger_renderer()
    west_night=animation.charger("falaise_promontoire_nuit")["Object"]
    night_terrain=render_terrain(renderer,west_night,"01_Promontoire_Terrain")
    road_out=night_helpers.composante_sentier(night_terrain)
    core_mask=recover_source_road_mask(road_out)
    road_mask=full_path_mask(night_terrain,core_mask)
    east_night=animation.charger("rive_est_reverie_nuit")["Object"]
    east_night_layers={l["Name"]:l for l in east_night["Layers"]}
    plans=[]
    for ambiance,pal in PALETTES.items():
        west_doc=animation.charger(f"falaise_promontoire_{ambiance}")
        east_obj=animation.charger(f"rive_est_reverie_{ambiance}")["Object"]
        east_layers={l["Name"]:l for l in east_obj["Layers"]}
        west_obj=west_doc["Object"]
        source_name=f"Destiny_rive_est_reverie_{ambiance}"
        target_name=f"Destiny_Promontoire_{pal}"
        source_reader=pm.SheetReader(ROOT/"game/Content/Tile"/f"{source_name}.tile")
        target_path=ROOT/"game/Content/Tile"/f"{target_name}.tile"
        tile_size,old_entries=animation.lire_banque(target_path.read_bytes())
        if tile_size!=TILE: raise RuntimeError(f"Taille de tuile incorrecte ({ambiance})")
        adder=animation.AjoutTuiles(old_entries)
        bridge=mirror_layer(east_layers["Pont Rive Est"],source_reader,adder,target_name,BRIDGE_NAME)
        front=mirror_layer(east_layers["Pont Avant-plan"],source_reader,adder,target_name,FRONT_NAME)
        extension=layer_from_image(make_extension(renderer,west_obj,road_mask),EXTENSION_NAME,target_name,adder)
        source_reader.close()
        # Remove previous generated layers before replacing them (rerunnable).
        base_layers=[l for l in west_obj["Layers"] if l["Name"] not in {EXTENSION_NAME,BRIDGE_NAME,FRONT_NAME}]
        insertion=next(i+1 for i,l in enumerate(base_layers) if l["Name"]=="01_Promontoire_Terrain")
        base_layers[insertion:insertion]=[extension,bridge,front]
        west_obj["Layers"]=base_layers
        references=refs_in([extension,bridge,front],target_name)
        old={(x,y) for x,y,_ in old_entries}
        additions=[e for e in adder.entrees if (e[0],e[1]) in references and (e[0],e[1]) not in old]
        plans.append((target_path,tile_size,list(old_entries)+additions,
                      ROOT/"game/Data/Ground"/f"falaise_promontoire_{ambiance}.rsground",
                      json.dumps(west_doc,ensure_ascii=False).encode("utf-8"),
                      sum(bool(c.get("Layers")) for col in bridge["Tiles"] for c in col),
                      sum(bool(c.get("Layers")) for col in extension["Tiles"] for c in col)))
    for bank,size,entries,ground,data,_,_ in plans:
        animation.ecrire_banque(bank,size,entries)
        ground.write_bytes(data)
    for _,_,_,ground,_,bridge_count,path_count in plans:
        print(f"{ground.stem}: pont miroir {bridge_count} cellules; raccord sentier {path_count} cellules")

if __name__=="__main__": main()
