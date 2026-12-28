-- Répliques d'actualité du Marché noir : chaque habitant accuse réception
-- une fois par étape de l'histoire, puis revient à son dialogue local.
local M = {}

local ROLE = {
  Ectoplasma = 'marchand', Roublenard = 'marchand',
  Corboss = 'patron',
  Mimiqui = 'guide',
  CornebreGuet = 'vigie',
  Cornebre = 'habitant', Gloupti = 'habitant', Farfuret = 'habitant',
  Scorvol = 'habitant', Tenefix = 'habitant',
  Fouinar = 'fouineur', Cradopaud = 'fouineur', Miaouss = 'fouineur',
}

local ACTUALITES = {
  {
    key = 'nilo_preparatifs', emotion = 'Worried',
    when = function(d) return d.AlerteShinx == 'a_secourir' and not d.DepartShinxAccepte end,
    lines = {
      marchand = 'La nouvelle de Nilo a traversé jusqu’ici. Préparez-vous avant de partir : aucune trouvaille ne vaut une équipe mal préparée.',
      patron = 'Lyra attend des nouvelles de Nilo. Si vous partez l’aider, ne laissez pas les rumeurs des comptoirs vous détourner.',
      guide = 'Même dans nos galeries, on parle de Nilo. Gardez le passage en tête ; il vous ramènera ici quand vous aurez de ses nouvelles.',
      vigie = 'Je garde un œil sur l’entrée. Si vous partez chercher Nilo, revenez nous dire qu’il va bien.',
      habitant = 'Le marché est plus calme depuis qu’on a appris pour Nilo. On espère qu’il sera retrouvé bientôt.',
      fouineur = 'J’ai entendu parler de Nilo. Pour une fois, ma serrure peut attendre : préparez-vous bien.',
    },
  },
  {
    key = 'nilo_depart', emotion = 'Determined',
    when = function(d) return d.AlerteShinx == 'a_secourir' and d.DepartShinxAccepte == true end,
    lines = {
      marchand = 'Vous avez accepté d’aider Nilo ? Le meilleur choix, aujourd’hui, c’est de partir bien préparés — pas de vous charger de trouvailles.',
      patron = 'Alors vous partez pour Nilo. Pas de détour par les caisses : la mission d’abord, les affaires après.',
      guide = 'Le passage restera là. Gardez le chemin en mémoire et ramenez-nous vite de bonnes nouvelles.',
      vigie = 'Départ noté. Je garderai l’entrée libre jusqu’à votre retour.',
      habitant = 'Bon courage ! On gardera le marché animé pendant votre absence.',
      fouineur = 'Revenez entiers. J’aurai peut-être réussi à ouvrir cette fichue serrure d’ici là.',
    },
  },
  {
    key = 'nilo_revenu', emotion = 'Happy',
    when = function(d) return d.AlerteShinx == 'termine' end,
    lines = {
      marchand = 'Nilo est rentré sain et sauf ? Voilà une nouvelle qui vaut plus que toutes les raretés de mes étagères.',
      patron = 'Vous avez ramené Nilo. Cette fois, la meilleure affaire du marché, c’est que tout le monde soit rentré.',
      guide = 'J’ai entendu que Nilo était revenu. Le passage paraît moins sombre avec une bonne nouvelle à rapporter.',
      vigie = 'Nilo est rentré. Voilà enfin quelque chose de réjouissant à surveiller.',
      habitant = 'Tout le monde parle du retour de Nilo. On peut souffler un peu, maintenant.',
      fouineur = 'Nilo est sain et sauf ? Tant mieux. Je peux retourner à mes clés sans avoir l’air égoïste.',
    },
  },
  {
    key = 'cafe_rouvert', emotion = 'Happy',
    when = function(d) return d.CafeRenovationTerminee == true end,
    lines = {
      marchand = 'Le Café Spinda a rouvert ? Les voyageurs vont reprendre leurs habitudes. Ici, on compte sur eux pour nous rapporter des histoires.',
      patron = 'Le café est de nouveau ouvert ? Je vais devoir rappeler à mes habitués que mes prix ne se paient pas en boissons.',
      guide = 'Le café accueille de nouveau les voyageurs. Pour retrouver le marché, suis les voix jusqu’à la galerie.',
      vigie = 'Avec le café rouvert, le quartier va circuler davantage. Je garde l’œil sur les deux passages.',
      habitant = 'Le Café Spinda a rouvert ! On va enfin parler d’autre chose que des travaux.',
      fouineur = 'Le café a rouvert ? Bonne nouvelle. Il me faut bien un endroit pour réfléchir à cette serrure.',
    },
  },
  {
    key = 'cafe_visite', emotion = 'Normal',
    when = function(d) return d.VisiteCafeSpinda == 'terminee' and d.CafeRenovationTerminee ~= true end,
    lines = {
      marchand = 'Tu as rencontré Spinda ? Même pendant les travaux, son accueil attirait déjà les curieux.',
      patron = 'Spinda vous a reçus ? Il sait transformer un chantier en salle de conversation. Ici, on appelle ça de la concurrence.',
      guide = 'L’accueil du Café Spinda est un bon endroit pour se renseigner. La galerie de gauche ramène vers Réverie.',
      vigie = 'Vous avez trouvé le Café Spinda. Ses visiteurs se perdent rarement jusqu’ici… sauf quand ils suivent une rumeur.',
      habitant = 'Tu es passé au Café Spinda ? Même fermé, il avait déjà plus de visiteurs que ma caisse.',
      fouineur = 'Le café est encore en travaux, mais Spinda reçoit déjà du monde. Moi, je n’ai même pas fini cette serrure.',
    },
  },
  {
    key = 'exploration_reverie', emotion = 'Normal',
    when = function(d) return d.ExplorationReverie == true end,
    lines = {
      marchand = 'Les explorateurs reviennent avec des trouvailles et des récits. Ici, les deux trouvent toujours preneur.',
      patron = 'Une équipe est rentrée d’exploration ? Qu’elle raconte d’abord son trajet ; les affaires peuvent attendre une minute.',
      guide = 'Les nouvelles du dehors arrivent jusque dans nos galeries. C’est comme ça qu’on sait quand un passage mérite le détour.',
      vigie = 'Les équipes rentrent des donjons ? Je surveille l’entrée : on ne veut perdre personne dans les couloirs.',
      habitant = 'Les explorateurs ont encore de nouvelles histoires. Le marché n’a jamais manqué de quoi écouter.',
      fouineur = 'Une expédition rapporte toujours quelque chose. Moi, je cherche encore la bonne clé.',
    },
  },
  {
    key = 'ville_decouverte', emotion = 'Normal',
    when = function(d) return d.VisiteVille == 'terminee' and d.ExplorationReverie ~= true end,
    lines = {
      marchand = 'Tu as découvert Réverie ? Ici, les règles sont un peu différentes : compare les offres et prends ton temps.',
      patron = 'Vous avez fait le tour de la ville. Le marché en est une autre facette : on observe d’abord, on négocie ensuite.',
      guide = 'Maintenant que tu connais le centre, tu sais où mène la galerie de gauche. Les deux quartiers font partie de Réverie.',
      vigie = 'Vous avez visité la ville ? Alors vous connaissez les deux entrées. Je veille à ce que personne ne se perde entre elles.',
      habitant = 'Tu as vu Réverie Town ? Les rumeurs du centre finissent toujours par arriver jusqu’ici.',
      fouineur = 'Tu as parcouru Réverie ? Alors tu sais peut-être où l’on vend une clé qui marche.',
    },
  },
}

local function prochaine_actualite(d, nom)
  local role = ROLE[nom]
  if role == nil then return nil end
  local seen_all = d.MarcheNoirActualitesVues or {}
  local seen = seen_all[nom] or {}
  for _, actualite in ipairs(ACTUALITES) do
    if actualite.when(d) and not seen[actualite.key] then
      local texte = actualite.lines[role]
      if texte ~= nil then return actualite.key, actualite.emotion, texte end
    end
  end
  return nil
end

local function afficher(scene, acteur, emotion, texte)
  scene.SetBusy(true)
  local ok, err = pcall(function()
    local emotes = {Happy = 'happy', Worried = 'question', Determined = 'exclaim'}
    local emote = emotes[emotion]
    if emote ~= nil and GROUND.CharSetEmote ~= nil then
      pcall(function() GROUND:CharSetEmote(acteur, emote, 1) end)
    end
    UI:SetSpeaker(acteur)
    if UI.SetSpeakerEmotion ~= nil then UI:SetSpeakerEmotion(emotion, false) end
    UI:WaitShowDialogue(texte)
    UI:ResetSpeaker()
  end)
  if not ok then pcall(function() UI:ResetSpeaker() end) end
  scene.SetBusy(false)
  if not ok then print('[Destiny] Actualité du Marché noir ignorée : ' .. tostring(err)) end
  return ok
end

function M.Brancher(scene, names)
  for _, nom in ipairs(names) do
    local nom_action = nom
    local cle_action = nom_action .. '_Action'
    local action_base = scene[cle_action]
    if action_base ~= nil then
      scene[cle_action] = function(acteur, activator)
        if scene.IsBusy ~= nil and scene.IsBusy() then return end
        if activator ~= nil and activator.EntName ~= 'PLAYER' then return end
        local d = SV ~= nil and SV.Destiny or nil
        if d ~= nil and acteur ~= nil then
          local key, emotion, texte = prochaine_actualite(d, nom_action)
          if key ~= nil then
            if afficher(scene, acteur, emotion, texte) then
              d.MarcheNoirActualitesVues = d.MarcheNoirActualitesVues or {}
              d.MarcheNoirActualitesVues[nom_action] = d.MarcheNoirActualitesVues[nom_action] or {}
              d.MarcheNoirActualitesVues[nom_action][key] = true
            end
            return
          end
        end
        action_base(acteur, activator)
      end
    end
  end
end

return M
