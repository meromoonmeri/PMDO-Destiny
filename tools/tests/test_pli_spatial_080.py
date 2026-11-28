#!/usr/bin/env python3
"""Contrôles de raccordement du rendu de pli au moteur du donjon."""
from pathlib import Path
R=Path(__file__).resolve().parents[2]
engine=R/'engine/RogueEssence/RogueEssence'
draw=(engine/'Dungeon/BaseDungeonScene.cs').read_text(encoding='utf-8-sig')
effect=(engine/'PliSpatial/Effet.cs').read_text(encoding='utf-8-sig')
marker='PliSpatial.Effet.Dessiner(this, spriteBatch, gameScreen, drawScale);'
assert draw.count(marker)==1
assert draw.index('spriteBatch.Draw(gameScreen, new Vector2(), Color.White);') < draw.index(marker) < draw.index('spriteBatch.End();',draw.index(marker))
assert 'public static void Demarrer(Character cible, int duree)' in effect
assert 'public static void Nettoyer()' in effect
assert 'ReferenceEquals(o.Map, ZoneManager.Instance.CurrentMap)' in effect
assert 'DateTime.UtcNow > o.Expire' in effect
print('OK : rendu du pli raccordé au moteur, durée et changement de carte bornés.')
